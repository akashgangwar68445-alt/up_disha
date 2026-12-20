"""Install or upgrade JanSahayak local accounts and profiles."""
BACKEND = r'''"""Local JanSahayak account service. Account data stays outside Live Server."""
import hashlib
import re
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

def install_accounts(app):
    api = Blueprint("jan_accounts", __name__, url_prefix="/api/account")
    folder = Path.home() / ".jansahayak"
    folder.mkdir(mode=0o700, exist_ok=True)
    database = folder / "accounts.sqlite3"
    cookie = "jan_account_v1"
    ttl = 8 * 3600
    def connect():
        return sqlite3.connect(database, timeout=5)
    with closing(connect()) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY, name TEXT NOT NULL,
          email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(
          digest TEXT PRIMARY KEY, uid INTEGER NOT NULL, expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts(ip TEXT, created INTEGER);
        """)
    def digest(token):
        return hashlib.sha256(token.encode()).hexdigest()
    def allowed():
        origin = request.headers.get("Origin", "")
        try:
            url = urlsplit(origin)
            return (url.scheme == 'http' and url.hostname in ('127.0.0.1','localhost')
                    and url.hostname == request.host.split(':')[0]
                    and (url.port == 5000 or 5500 <= (url.port or 0) <= 5510)
                    and origin == 'http://' + url.netloc and not url.username)
        except ValueError:
            return False

    @api.before_request
    def validate():
        if request.host.split(':')[0] not in ('localhost','127.0.0.1'):
            return jsonify(error="Use localhost or 127.0.0.1."),403
        if (request.method != "GET" or request.headers.get("Origin")) and not allowed():
            return jsonify(error="Open the page with Live Server on port 5500–5510."),403
        if request.method == "POST":
            if not request.is_json or request.headers.get("X-Jan-Account") != "1":
                return jsonify(error="Invalid request."),403
            if not request.content_length or request.content_length > 4096:
                return jsonify(error="Invalid request size."),400

    @api.after_request
    def headers(response):
        response.headers["Cache-Control"]="no-store"
        if allowed():
            response.headers.update({
                "Access-Control-Allow-Origin":request.headers["Origin"],
                "Access-Control-Allow-Credentials":"true",
                "Access-Control-Allow-Headers":"Content-Type, X-Jan-Account",
                "Access-Control-Allow-Methods":"GET, POST, OPTIONS",
                "Vary":"Origin"})
        return response

    @api.get("/me")
    def me():
        with closing(connect()) as db:
            user=db.execute("""SELECT name,email FROM users JOIN sessions
              ON users.id=sessions.uid WHERE digest=? AND expires>?""",
              (digest(request.cookies.get(cookie,"")),time.time())).fetchone()
        return jsonify(user=dict(name=user[0],email=user[1]) if user else None)

    @api.post("/logout")
    def logout():
        with closing(connect()) as db, db:
            db.execute("DELETE FROM sessions WHERE digest=?",(digest(request.cookies.get(cookie,"")),))
        out=jsonify(user=None)
        out.delete_cookie(cookie,path='/api/account',httponly=True,samesite="Strict")
        return out

    @api.post("/register")
    @api.post("/login")
    def authenticate():
        data=request.get_json(silent=True)
        if not isinstance(data,dict) or any(not isinstance(data.get(k,""),str) for k in ("name","email","password")):
            return jsonify(error="Invalid details."),400
        name=data.get("name","").strip()
        email=data.get("email","").strip().lower()
        password=data.get("password","")
        register=request.path.endswith("/register")
        if len(email)>254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email):
            return jsonify(error="Enter a valid email."),400
        if register and not 1<=len(name)<=80:
            return jsonify(error="Enter your name."),400
        if not 10<=len(password)<=128:
            return jsonify(error="Use 10–128 characters for your password."),400
        now=int(time.time())
        ip=request.remote_addr
        with closing(connect()) as db, db:
            db.execute("DELETE FROM attempts WHERE created<?",(now-60,))
            if db.execute("SELECT count(*) FROM attempts WHERE ip=?",(ip,)).fetchone()[0]>=15:
                return jsonify(error="Please wait a minute before trying again."),429
            db.execute("INSERT INTO attempts VALUES(?,?)",(ip,now))
        with closing(connect()) as db, db:
            if register:
                hashed=generate_password_hash(password,method="pbkdf2:sha256:600000")
                try:
                    uid=db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                                   (name,email,hashed)).lastrowid
                except sqlite3.IntegrityError:
                    return jsonify(error="Account already exists. Please log in."),409
            else:
                row=db.execute("SELECT id,name,password_hash FROM users WHERE email=?",(email,)).fetchone()
                if not row or not check_password_hash(row[2],password):
                    return jsonify(error="Incorrect email or password."),401
                uid,name=row[:2]
            token=secrets.token_urlsafe(32)
            db.execute("DELETE FROM sessions WHERE expires<=? OR digest=?",
                       (now,digest(request.cookies.get(cookie,""))))
            db.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(token),uid,now+ttl))
        out=jsonify(user=dict(name=name,email=email))
        out.set_cookie(cookie,token,max_age=ttl,httponly=True,samesite="Strict",path="/api/account")
        return out
    import json
    with closing(connect()) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS citizen_profiles(
            uid INTEGER PRIMARY KEY REFERENCES users(id), details TEXT NOT NULL,
            revision INTEGER NOT NULL)""")

    @api.route("/profile",methods=["GET","POST"])
    def citizen_profile():
        sid=digest(request.cookies.get(cookie,""))
        writing=request.method=="POST"
        with closing(connect()) as db, db:
            if writing:
                db.execute("BEGIN IMMEDIATE")
            row=db.execute("""SELECT users.id,name,email,details,revision
                  FROM sessions JOIN users ON users.id=sessions.uid
                  LEFT JOIN citizen_profiles p ON p.uid=users.id
                  WHERE sessions.digest=? AND sessions.expires>?""",(sid,time.time())).fetchone()
            if not row:
                return jsonify(error="Session expired. Log in again."),401
            uid,name,email,raw,rev=row
            rev=rev or 0
            details=json.loads(raw or '{}')
            def version():
                return digest('profile:'+sid+':'+str(rev))
            if writing:
                data=request.get_json(silent=True)
                if not isinstance(data,dict) or data.get("version")!=version():
                    return jsonify(error="Profile changed. Close and reopen it."),409
                limits={"name":80,"mobile":10,"age":3,"district":60,"occupation":70,
                        "income":10,"education":70,"gender":40,"category":40}
                if set(data)!=set(limits)|{"version"}:
                    return jsonify(error="Unexpected or missing fields."),400
                details={}
                for key,limit in limits.items():
                    value=data[key]
                    if not isinstance(value,str) or len(value)>limit or any(ord(c)<32 for c in value):
                        return jsonify(error="Invalid "+key),400
                    details[key]=value.strip()
                name=details.pop("name")
                if not name:
                    return jsonify(error="Please enter a name."),400
                for field in ("mobile","age","income"):
                    val=details[field]
                    if val and not re.fullmatch("[0-9]+",val):
                        return jsonify(error="Use digits for "+field),400
                if details["mobile"] and len(details["mobile"])!=10:
                    return jsonify(error="Use a 10-digit mobile number."),400
                if details["age"] and not 0<=int(details["age"])<=120:
                    return jsonify(error="Age must be 0–120."),400
                rev+=1
                db.execute("UPDATE users SET name=? WHERE id=?",(name,uid))
                db.execute("""INSERT INTO citizen_profiles(uid,details,revision) VALUES(?,?,?)
                   ON CONFLICT(uid) DO UPDATE SET details=excluded.details,revision=excluded.revision""",
                   (uid,json.dumps(details),rev))
            return jsonify(user=dict(name=name,email=email,details=details,version=version()))

    app.register_blueprint(api)
'''
FRONTEND = r'''(() => {
  function start() {
    const old = document.getElementById("loginOpen");
    if (!old || document.getElementById("janAccount")) return;
    old.style.setProperty("display","none","important");
    const trigger = document.createElement("button");
    trigger.type="button";
    trigger.id="janAccount";
    trigger.className="login-btn";
    trigger.setAttribute("aria-haspopup","dialog");
    old.after(trigger);
    const dialog=document.createElement("dialog");
    dialog.id="janAccountBox";
    dialog.setAttribute("aria-labelledby","janAccountTitle");
    dialog.innerHTML=`
      <style>
      #janAccount.signed{display:inline-grid;place-items:center;background:#125b51;color:white;border:2px solid white;box-shadow:0 0 0 2px #158172;border-radius:50%;width:44px;height:44px;padding:0;font:bold 16px system-ui;cursor:pointer}
      #janAccountBox{margin:auto;box-sizing:border-box;width:min(92vw,390px);background:#fff;color:#15304a;border:none;border-radius:21px;padding:30px;font:15px/1.5 system-ui;box-shadow:0 24px 80px #00183445}
      #janAccountBox::backdrop{background:#051c37a6}
      #janAccountBox [hidden]{display:none!important}
      #janAccountBox button{cursor:pointer;font:inherit;border:none;border-radius:10px;padding:10px;background:transparent;color:#11665b;font-weight:600}
      #janAccountBox button:disabled{opacity:.6}
      #janAccountBox .action{background:#105b50;color:white;width:100%;margin-top:18px}
      #janAccountBox label{display:block;margin-top:12px;color:inherit}
      #janAccountBox input{display:block;width:100%;box-sizing:border-box;background:#fff;color:#142637;border:1px solid #aebfce;padding:11px;border-radius:9px;margin-top:4px;font:inherit}
      #janAccountBox h2{font:bold 24px system-ui;color:inherit;margin:12px 0;overflow-wrap:anywhere}
      #janAccountBox small{color:#136c60;font-weight:bold;letter-spacing:1px}
      #janAccountBox p{overflow-wrap:anywhere;color:inherit}
      #janAccountBox .error{color:#ac3323;margin:5px 0}
      #janAccountBox .closeAccount{position:absolute;right:12px;top:6px;font-size:22px}
      #janAccountBox .switchAccount{width:100%;margin-top:5px}
      </style>
      <button class="closeAccount" aria-label="Close">×</button>
      <small>UP JANSAHAYAK</small>
      <h2 id="janAccountTitle"></h2>
      <form>
        <label hidden>Full name / पूरा नाम<input autocomplete="name" maxlength="80"></label>
        <label>Email / ईमेल<input type="email" autocomplete="email" maxlength="254" required></label>
        <label>Password / पासवर्ड<input type="password" minlength="10" maxlength="128" required></label>
        <button class="action" type="submit"></button>
        <button class="switchAccount" type="button"></button>
      </form>
      <section hidden><p></p><button class="action"></button></section>
      <p class="error" role="alert"></p>`;
    document.body.append(dialog);
    const find=s=>dialog.querySelector(s);
    const form=find("form"), [name,email,password]=form.querySelectorAll("input");
    const profile=find("section"), error=find(".error");
    const hi=()=>localStorage.getItem("janLanguage")==="hi";
    const t=(a,b)=>hi()?b:a;
    let user=null, signup=false, version=0, busy=false;
    const base="http://"+location.hostname+":5000/api/account/";
    async function api(route,body){
      const controller=new AbortController();
      const timer=setTimeout(()=>controller.abort(),10000);
      try {
        const res=await fetch(base+route,{credentials:"include",cache:"no-store",
          signal:controller.signal,...(body?{method:"POST",headers:{"Content-Type":"application/json","X-Jan-Account":"1"},body:JSON.stringify(body)}:{})});
        const data=await res.json();
        if(!res.ok) throw Object.assign(new Error(data.error||"Request failed"),{status:res.status});
        return data.user;
      } catch(e){
        if(e instanceof TypeError || e instanceof SyntaxError || e.name==="AbortError")
          throw new Error("Check Flask on port 5000 and open Live Server on port 5500.");
        throw e;
      } finally {clearTimeout(timer)}
    }
    const edit=document.createElement("button");
    edit.type="button";edit.className="action";edit.id="janEdit";
    const logout=find("section button");
    logout.before(edit);
    logout.className="logout";
    const editor=document.createElement("form");
    editor.hidden=true; editor.id="janProfile";editor.autocomplete="off";
    editor.innerHTML=`
      <style>
        #janAccountBox {max-height:90vh;overflow:auto;width:min(94vw,440px);text-align:left}
        #janAccountBox section{display:block;padding:0;margin:0;background:transparent;color:inherit}
        #janAccountBox #janProfile:not([hidden]){display:block}
        #janProfile .janFields{display:grid;grid-template-columns:1fr 1fr;gap:0 12px}
        #janProfile label{font-size:14px;min-width:0}
        #janProfile label:first-child,#janProfile label:nth-child(6){grid-column:1/-1}
        #janProfile progress{width:100%;accent-color:#105b50}
        #janProfile .janHint{font-size:13px;margin:4px 0}
        #janAccountBox .logout,#janAccountBox #janBack{width:100%;margin-top:6px}
        @media(max-width:450px){#janProfile .janFields{grid-template-columns:1fr}}
      </style>
      <p class="janHint"></p><strong></strong><progress max="100"></progress>
      <div class="janFields"></div>
      <button class="action" type="submit"></button>
      <button type="button" id="janBack"></button>`;
    error.before(editor);
    const fields=[
      ["name","Full name *","पूरा नाम *",80],
      ["age","Age","उम्र",3],
      ["mobile","Mobile","मोबाइल",10],
      ["district","District","ज़िला",60],
      ["occupation","Occupation","पेशा",70],
      ["income","Annual family income (₹)","वार्षिक पारिवारिक आय (₹)",10],
      ["education","Education","शिक्षा",70],
      ["gender","Gender","लिंग",40],
      ["category","Category (optional)","वर्ग (वैकल्पिक)",40]
    ];
    let stamp="", editing=false;
    for(const [key,en,hindi,max] of fields){
      const label=document.createElement("label"), input=document.createElement("input");
      label.append(document.createElement("span"),input);
      input.name=key;input.maxLength=max;input.required=key==="name";
      if(["age","mobile","income"].includes(key)){
        input.inputMode="numeric";input.pattern=key==="mobile"?"[0-9]{10}":"[0-9]+";
      }
      editor.querySelector(".janFields").append(label);
    }
    function progress(){
      const core=["name","age","district","education","occupation"];
      const value=core.filter(k=>editor.elements.namedItem(k).value.trim()).length*20;
      editor.querySelector("progress").value=value;
      editor.querySelector("strong").textContent=t("Basic profile","मूल प्रोफ़ाइल")+" · "+value+"%";
    }
    function panelText(){
      edit.textContent=t("My profile · Edit details","मेरी प्रोफ़ाइल · जानकारी बदलें");
      editor.querySelector(".janHint").textContent=t("Only your name is required. Use test data on a shared computer.","केवल नाम ज़रूरी है। साझा कंप्यूटर पर काल्पनिक जानकारी भरें।");
      editor.querySelector(".action").textContent=t("Save profile","प्रोफ़ाइल सहेजें");
      find("#janBack").textContent=t("Cancel","रद्द करें");
      fields.forEach(([k,en,hindi])=>editor.elements.namedItem(k).previousElementSibling.textContent=t(en,hindi));
      progress();
    }
    function resetProfile(){
      editing=false;stamp="";editor.reset();editor.hidden=true;
    }
    editor.oninput=progress;
    find("#janBack").onclick=()=>{resetProfile();error.textContent="";render()};
    async function profileRequest(save){
      if(busy||!user)return;
      ++version; busy=true;error.textContent="";
      const buttons=dialog.querySelectorAll("button");
      buttons.forEach(b=>b.disabled=true);
      try{
        const payload=save?{...Object.fromEntries(new FormData(editor)),version:stamp}:undefined;
        const data=await api("profile",payload);
        if(!dialog.open || user.email!==data.email){resetProfile();user=null;dialog.close();render();return}
        user={email:data.email,name:data.name};
        if(save){
          resetProfile();render();
          error.style.color="#105b50";error.textContent=t("Profile saved","प्रोफ़ाइल सहेजी गई");
          localStorage.setItem("janAccountChanged",String(Date.now()));
        } else {
          stamp=data.version;editing=true;
          for(const [key] of fields)editor.elements.namedItem(key).value=key==="name"?data.name:data.details[key]||"";
          render();dialog.scrollTop=0;
        }
      }catch(e){
        if(e.status===401||e.status===409){resetProfile();user=null;render()}
        error.style.color="";error.textContent=e.message;error.scrollIntoView({block:"nearest"});
      }finally{
        buttons.forEach(b=>b.disabled=false);busy=false;
      }
    }
    edit.onclick=()=>profileRequest(false);
    editor.onsubmit=e=>{e.preventDefault();e.stopPropagation();profileRequest(true)};
    function render(){
      panelText();error.style.color="";
      const login=t("Login","लॉगिन"), create=t("Create account","खाता बनाएं");
      trigger.classList.toggle("signed",!!user);
      trigger.textContent=user?user.name.split(/\s+/).slice(0,2).map(x=>Array.from(x)[0]).join("").toUpperCase():login;
      trigger.title=user?t("My profile","मेरी प्रोफ़ाइल")+" · "+user.name:login;
      trigger.setAttribute("aria-label",trigger.title);
      form.hidden=!!user;
      profile.hidden=!user||editing;editor.hidden=!user||!editing;
      find("h2").textContent=user?user.name:(signup?create:login);
      find("section p").textContent=user?user.email:"";
      logout.textContent=t("Log out","लॉग आउट");
      name.parentElement.hidden=!signup;
      name.required=signup;
      password.autocomplete=signup?"new-password":"current-password";
      password.placeholder=t("At least 10 characters","कम से कम 10 अक्षर");
      find("form .action").textContent=signup?create:login;
      find(".switchAccount").textContent=signup?t("Already registered? Log in","पहले से खाता है? लॉगिन करें"):t("New here? Create account","नया खाता बनाएं");
    }
    async function refresh(){
      if(busy)return;
      const id=++version;
      try {const u=await api("me"); if(id===version){if(!u||u.email!==user?.email)resetProfile();user=u; error.textContent="";render()}}
      catch(e){if(id===version){resetProfile();user=null;render();error.textContent=e.message}}
    }
    async function submit(route,body){
      if(busy)return;
      ++version;busy=true;error.textContent="";
      const buttons=dialog.querySelectorAll("button:not(.closeAccount)");
      buttons.forEach(b=>b.disabled=true);
      try {
        user=await api(route,body);
        signup=false; form.reset();render(); dialog.close();
        localStorage.setItem("janAccountChanged",String(Date.now()));
      } catch(e){error.textContent=e.message}
      finally {password.value="";busy=false;buttons.forEach(b=>b.disabled=false)}
    }
    trigger.onclick=()=>{if(busy)return;signup=false;resetProfile();render();dialog.showModal();refresh()};
    old.addEventListener("click",e=>{e.preventDefault();e.stopImmediatePropagation();trigger.click()},true);
    find(".closeAccount").onclick=()=>dialog.close();
    dialog.onclose=()=>{resetProfile();form.reset();error.textContent="";render()};
    find(".switchAccount").onclick=()=>{signup=!signup;error.textContent="";password.value="";render();(signup?name:email).focus()};
    form.onsubmit=e=>{e.preventDefault();e.stopPropagation();submit(signup?"register":"login",{name:name.value,email:email.value,password:password.value})};
    logout.onclick=()=>submit("logout",{});
    window.addEventListener("storage",e=>{if(e.key==="janAccountChanged")refresh()});
    window.addEventListener("jan:languagechange",render);
    document.getElementById("languageToggle")?.addEventListener("click",()=>setTimeout(render,0));
    window.addEventListener("focus",refresh);
    render();refresh();
  }
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",start);
  else start();
})();
'''
from pathlib import Path
import re, shutil, sys, tempfile
from datetime import datetime

def install():
    here=Path.cwd()
    roots=[here,here.parent,Path(__file__).resolve().parent,Path.home()/'Desktop'/'TrainX Mern']
    if len(sys.argv)==3:
        app,page=map(Path,sys.argv[1:])
    else:
        for root in roots:
            app=root/'backend'/'app.py'
            if not app.is_file(): continue
            pages=[d/'index.html' for d in [root,*root.iterdir()] if (d/'index.html').is_file()
                   and 'backup' not in d.name.lower() and 'loginOpen' in (d/'index.html').read_text(encoding='utf-8-sig',errors='replace')]
            if len(pages)==1:
                page=pages[0]
                break
        else: raise SystemExit('Select the exact files with python citizen_profile.py "backend/app.py" "UP JANSAHAYAK/index.html"')
    print('Using',app.resolve(),page.resolve())
    py=app.read_text(encoding='utf-8-sig')
    html=page.read_text(encoding='utf-8-sig')
    if not re.search(r"""id\s*=\s*["']loginOpen["']""",html):
        raise SystemExit('No #loginOpen in this page. No changes made.')
    if 'jan_account_service' not in py:
        match=re.search(r'(?m)^app\s*=\s*Flask\([^\n]*\)[ \t]*(?:#.*)?$',py)
        if not match: raise SystemExit('Could not locate app = Flask(...). No changes made.')
        pos=match.end()
        py=py[:pos]+'\nfrom jan_account_service import install_accounts\ninstall_accounts(app)\n'+py[pos:]
    if 'jan-account.js' not in html:
        if not re.search(r'</body\s*>',html,re.I): raise SystemExit('Missing closing body tag.')
        html=re.sub(r'</body\s*>','<script defer src="./jan-account.js?v=1"></script>\n</body>',html,count=1,flags=re.I)
    html=html.replace("jan-account.js?v=1","jan-account.js?v=2")
    compile(py,str(app),'exec')
    compile(BACKEND,'jan_account_service.py','exec')
    files={app.with_name('jan_account_service.py'):BACKEND,page.with_name('jan-account.js'):FRONTEND,app:py,page:html}
    import hashlib
    previous=['8616d410f02062035eeec2b59a385a21002374a1a3860638292d4883c3668172', '04f2eb0639de7326ea6a45f7d2bae69be759e2f898e2999ee48a8c97a88084c6']
    for (path,content),expected in zip(list(files.items())[:2],previous):
        if not path.exists(): continue
        before=path.read_text(encoding='utf-8-sig').strip()
        if before!=content.strip() and hashlib.sha256(before.encode()).hexdigest()!=expected:
            raise SystemExit('Existing file differs: '+str(path)+' . No changes made.')
    backup=Path.home()/'.jansahayak'/'backups'/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True)
    for path in files:
        if path.exists(): shutil.copy2(path,backup/path.name)
    changed=[]
    try:
        for path,content in files.items():
            changed.append(path)
            path.write_text(content,encoding='utf8')
    except Exception:
        for path in changed:
            if (backup/path.name).exists(): shutil.copy2(backup/path.name,path)
            elif path.exists():path.unlink()
        raise
    print('Citizen profile installed. Backup:',backup)
    print('Restart',app,'and open',page,'with Live Server on port 5500.')
if __name__=='__main__': install()