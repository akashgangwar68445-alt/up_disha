"""Local JanSahayak simulation. Install once or use --officer to create a reviewer."""
PY = r'''"""Local simulation only. No live government submissions."""
import json, re, secrets, hashlib, sqlite3, time
from contextlib import closing
from pathlib import Path
from flask import request,jsonify
from urllib.parse import urlsplit

def catalog():
    path=Path(__file__).parent/'data'/'schemes.json'
    try:
        raw=json.loads(path.read_text(encoding='utf-8-sig'))
    except (ValueError,OSError):
        return {}
    rows=raw.get('schemes') if isinstance(raw,dict) else raw
    result={}
    for s in rows if isinstance(rows,list) else []:
        if not isinstance(s,dict):continue
        name=str(s.get('name') or s.get('scheme_name') or '').strip()
        if not name:continue
        key=hashlib.sha256(name.casefold().encode()).hexdigest()[:18]
        docs=s.get('documents') or s.get('documents_hindi') or []
        if isinstance(docs,str):docs=[docs]
        docs=[d.strip() for d in docs if isinstance(d,str) and d.strip()] if isinstance(docs,list) else []
        link=str(s.get('official_website') or s.get('source_url') or s.get('website') or '')
        try:
            u=urlsplit(link)
            if u.scheme!='https' or not (u.hostname or '').endswith(('.gov.in','.nic.in')):link=''
        except ValueError:link=''
        result[key]=dict(id=key,name=name,docs=docs,link=link,
          benefit=str(s.get('benefits') or s.get('description') or '')[:600],
          criteria=str(s.get('eligibility') or '')[:600],
          tags=' '.join(str(s.get(k,'')) for k in ('name','category','keywords','name_hindi')).lower())
    return result

def suggestions(p,rows):
    occ=str(p.get('occupation','')).lower()
    age=str(p.get('age',''))
    criteria=[
      ('student|विद्यार्थी|छात्र','scholar|student|education|tablet|छात्र|शिक्षा','Student support'),
      ('farm|किसान','farm|kisan|agricult|किसान|कृषि','Agriculture'),
      ('defence|ex-service|paramilitary|रक्षा','sainik|military|veteran|defence|सैनिक','Defence services'),
      ('railway|रेलवे','railway|रेलवे','Railway workers'),
      ('construction|निर्माण','bocw|construction worker|निर्माण श्रमिक','Construction workers'),
      ('business|self-employed|shopkeeper|artisan|स्वरोजगार','enterprise|udyam|business|artisan|msme|उद्यम','Self-employment'),
      ('unemployed|बेरोजगार','skill|training|employment|कौशल','Training and employment'),
      ('street vendor','svanidhi|street vendor','Street vendors')]
    tests=[(tag,label) for pattern,tag,label in criteria if re.search(pattern,occ)]
    if age.isdecimal() and int(age)>=60:tests.append(('old age|senior citizen|वृद्ध','Senior support'))
    if p.get('gender') in ('Female','महिला'):tests.append(('women|mahila|महिला','Women’s programmes'))
    if 'tech' in str(p.get('education','')).lower():tests.append(('technical education|engineering|tablet','Technical education'))
    matches=[]
    for s in rows.values():
        reasons=[label for pattern,label in tests if re.search(pattern,s['tags'])]
        if reasons:matches.append(dict(id=s['id'],why=', '.join(reasons),score=len(reasons)))
    return sorted(matches,key=lambda r:-r['score'])

def attach(api,connect,cookie,digest):
    with closing(connect()) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS jp_roles(uid INTEGER PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS jp_home(uid INTEGER PRIMARY KEY,fid TEXT UNIQUE,members TEXT,saved TEXT);
        CREATE TABLE IF NOT EXISTS jp_apps(id TEXT PRIMARY KEY,uid INTEGER,member TEXT,scheme TEXT,state TEXT,data TEXT,history TEXT,seen INTEGER,UNIQUE(uid,member,scheme));
        """)
    @api.route('/workspace',methods=['GET','POST'])
    def workspace():
        def fail(msg,code=400):return jsonify(error=msg),code
        sid=digest(request.cookies.get(cookie,''))
        rows=catalog()
        with closing(connect()) as db,db:
            db.row_factory=sqlite3.Row
            db.execute('BEGIN IMMEDIATE')
            row=db.execute("""SELECT users.id,name,details FROM sessions JOIN users ON users.id=sessions.uid
              LEFT JOIN citizen_profiles p ON p.uid=users.id WHERE digest=? AND expires>?""",(sid,time.time())).fetchone()
            if not row:return fail('Log in first.',401)
            uid=row['id']
            officer=bool(db.execute('SELECT 1 FROM jp_roles WHERE uid=?',(uid,)).fetchone())
            key=digest('workspace:'+sid)
            data=request.get_json(silent=True) if request.method=='POST' else {}
            if request.method=='POST' and (not isinstance(data,dict) or data.get('key')!=key):
                return fail('Account changed. Reopen the dashboard.',409)
            def field(k):
                v=data.get(k)
                return v.strip() if isinstance(v,str) else ''
            op=field('op')
            now=time.strftime('%Y-%m-%d %H:%M UTC',time.gmtime())
            def event(state,note):
                return dict(state=state,note=note,at=now,actor=('Officer ' if officer else 'Citizen ')+str(uid))
            def applications():
                sql="SELECT id,state,data,history,seen FROM jp_apps"
                args=()
                if not officer:sql+=' WHERE uid=?';args=(uid,)
                return [dict(id=r['id'],state=r['state'],history=json.loads(r['history']),seen=bool(r['seen']),**json.loads(r['data']))
                    for r in db.execute(sql+' ORDER BY rowid DESC',args)]
            if officer:
                if op and op!='review':return fail('Officer access only.',403)
                if op:
                    app=db.execute('SELECT * FROM jp_apps WHERE id=?',(field('id'),)).fetchone()
                    if not app or app['state']!='Pending':return fail('No pending application.',409)
                    history=json.loads(app['history'])
                    if data.get('rev')!=len(history):return fail('Application changed. Refresh.',409)
                    decision=field('decision')
                    note=field('note')
                    if decision not in ('Approved','Rejected','Correction requested') or not 1<=len(note)<=500:
                        return fail('Choose a decision and enter a reason.')
                    history.append(event(decision,note))
                    db.execute('UPDATE jp_apps SET state=?,history=?,seen=0 WHERE id=?',(decision,json.dumps(history),app['id']))
                return jsonify(key=key,officer=True,apps=applications(),name=row['name'])
            if op=='review':return fail('Officer account required.',403)
            db.execute('INSERT OR IGNORE INTO jp_home VALUES(?,?,?,?)',(uid,'FAM-'+secrets.token_hex(6).upper(),'{}','[]'))
            home=db.execute('SELECT * FROM jp_home WHERE uid=?',(uid,)).fetchone()
            members=json.loads(home['members']);saved=json.loads(home['saved'])
            details=json.loads(row['details'] or '{}')
            people={'self':dict(name=row['name'],relation='Self',**{k:details.get(k,'') for k in ['age','occupation','gender','education','district']}),**members}
            m=field('member');s=field('scheme')
            if op=='member':
                if m and m not in members:return fail('Unknown member.',404)
                if not m and len(members)>=25:return fail('Family limit reached.')
                p={k:field(k) for k in ['name','age','relation','occupation','education','gender']}
                if any(len(v)>80 for v in p.values()) or not all(p[k] for k in ('name','relation','occupation')) or not re.fullmatch('[0-9]{1,3}',p['age']) or int(p['age'])>120:
                    return fail('Check name, relation, occupation and age (0–120).')
                m=m or secrets.token_hex(8)
                members[m]=people[m]=p
            elif op=='remove':
                if m not in members:return fail('Unknown member.',404)
                if db.execute("SELECT 1 FROM jp_apps WHERE uid=? AND member=? AND state IN ('Pending','Correction requested')",(uid,m)).fetchone():
                    return fail('Finish the open application before removal.')
                del members[m];del people[m]
            elif op=='save':
                if s in saved:saved.remove(s)
                elif s in rows:saved.append(s)
                else:return fail('Scheme not found.')
            elif op=='seen':
                db.execute('UPDATE jp_apps SET seen=1 WHERE uid=?',(uid,))
            elif op=='apply':
                if m not in people or s not in rows:return fail('Unknown applicant or scheme.',404)
                if data.get('confirm') is not True:return fail('Confirm the simulated application.')
                old=db.execute('SELECT * FROM jp_apps WHERE uid=? AND member=? AND scheme=?',(uid,m,s)).fetchone()
                if old and old['state']!='Correction requested':return fail('Application already exists.',409)
                note=field('note')
                if len(note)>500 or (old and not note):return fail('Explain the correction in 1–500 characters.')
                docs=rows[s]['docs']
                checks=data.get('checked',[])
                if not isinstance(checks,list) or any(x not in docs for x in checks):return fail('Check the document list.')
                payload=dict(person=people[m],member=m,scheme=s,title=rows[s]['name'],docs=docs,checked=[x for x in docs if x in checks],family=home['fid'])
                history=json.loads(old['history']) if old else []
                if old and data.get('rev')!=len(history):return fail('Refresh before resubmitting.',409)
                history.append(event('Pending',note or 'Submitted for simulated review'))
                if old:
                    db.execute("UPDATE jp_apps SET state='Pending',data=?,history=?,seen=1 WHERE id=?",(json.dumps(payload),json.dumps(history),old['id']))
                else:
                    db.execute("INSERT INTO jp_apps VALUES(?,?,?,?,'Pending',?,?,1)",('APP-'+secrets.token_hex(6).upper(),uid,m,s,json.dumps(payload),json.dumps(history)))
            elif op:return fail('Unknown action.')
            if op:db.execute('UPDATE jp_home SET members=?,saved=? WHERE uid=?',(json.dumps(members),json.dumps(saved),uid))
            return jsonify(key=key,officer=False,name=row['name'],family=home['fid'],members=people,saved=saved,apps=applications(),
                recommendations={k:suggestions(v,rows) for k,v in people.items()},
                catalog={k:{a:b for a,b in v.items() if a!='tags'} for k,v in rows.items()})
'''
JS = r'''(()=>{
"use strict";
if(document.getElementById('jpDesk'))return;
const desk=document.createElement('dialog');
desk.id='jpDesk';
desk.setAttribute('aria-label','JanSahayak dashboard');
desk.innerHTML=`<style>
#jpDesk{margin:auto;padding:0;width:min(930px,96vw);max-height:92dvh;border:0;border-radius:20px;color:#143046;background:#f3f7f7;box-shadow:0 24px 90px #00192766;font:15px/1.5 system-ui;text-align:left;color-scheme:light}
#jpDesk::backdrop{background:#081b2abb}
#jpDesk *{box-sizing:border-box;overflow-wrap:anywhere}
#jpDesk .top{background:#10384b;color:white;padding:17px 20px;border-top:4px solid #ffae53}
#jpDesk .top button{float:right;color:#fff;background:#27556a}
#jpDesk .tabs{display:flex;gap:6px;flex-wrap:wrap;padding:12px 18px;background:white}
#jpDesk button,#jpLaunch{font:600 14px system-ui;background:#e2f1ee;color:#105749;border:none;border-radius:10px;cursor:pointer;padding:10px 13px;margin:3px}
#jpDesk button.primary,#jpLaunch{background:#0b6658;color:white}
#jpDesk button:hover,#jpLaunch:hover{filter:brightness(.9)}
#jpDesk .body{padding:16px 20px 26px}
#jpDesk .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(265px,100%),1fr));gap:12px}
#jpDesk .card{background:white;border:1px solid #dbe7e7;border-radius:14px;padding:16px;margin:6px 0}
#jpDesk h3{font:700 18px system-ui;margin:4px 0 10px;color:#10384b}
#jpDesk p{color:#374f61;font:15px/1.5 system-ui;margin:7px 0}
#jpDesk label{display:block;color:#203c4f;margin:9px 0;font:600 14px system-ui}
#jpDesk input:not([type=checkbox]),#jpDesk select{width:100%;padding:10px;background:white;color:#143046;border:1px solid #b9ccd2;border-radius:9px;font:16px system-ui;margin-top:5px}
#jpDesk input[type=checkbox]{width:auto;accent-color:#0b6658;margin-right:8px}
#jpDesk .notice{color:#863819;padding:0 20px;background:#fff3df;position:sticky;top:0}
#jpDesk a{color:#105749;text-decoration:underline}
#jpDesk .tag{color:#0b6658;font-weight:bold}
#jpLaunch{display:block;margin:12px auto;padding:12px 22px}
</style><div class="top"><button type="button" aria-label="Close">✕</button><strong>UP JANSAHAYAK</strong><div>Local simulation · No government submission · Use sample details</div></div><div class="tabs"></div><div role="status" class="notice"></div><div class="body"></div>`;
document.body.append(desk);
const q=s=>desk.querySelector(s),body=q('.body'),tabs=q('.tabs'),notice=q('.notice');
const el=(p,tag,text='',cls='')=>{const x=document.createElement(tag);x.className=cls;x.textContent=text;p.append(x);return x};
const btn=(p,label,fn,active=false)=>{const b=el(p,'button',label,active?'primary':'');b.type='button';b.onclick=fn;return b};
const card=(p,title)=>{const c=el(p,'div','','card');el(c,'h3',title);return c};
const para=(p,v)=>el(p,'p',v);
const clear=()=>{body.replaceChildren();notice.textContent='';desk.scrollTop=0};
const input=(p,label,v='',opts=null)=>{
 const box=el(p,'label',label),x=el(box,opts?'select':'input');
 if(opts)for(const [k,l] of opts)x.add(new Option(l,k));
 x.value=v;return x;
};
const check=(p,label,on)=>{const l=el(p,'label',label),c=document.createElement('input');c.type='checkbox';c.checked=on;l.prepend(c);return c};
let S=null,member='self',tab='Home',busy=false,cycle=0;
const launch=btn(document.body,'My dashboard  ·  मेरी प्रोफ़ाइल',()=>openDesk());
launch.id='jpLaunch';(document.querySelector('main')||document.body).prepend(launch);
q('.top button').onclick=()=>desk.close();
function wipe(){cycle++;S=null;busy=false;member='self';tabs.replaceChildren();clear()}
desk.onclose=wipe;
window.addEventListener('storage',e=>{if(e.key==='janAccountChanged'){desk.close();wipe()}});
window.addEventListener('pagehide',()=>{desk.close();wipe()});
async function load(data,done){
 if(busy)return;
 const id=++cycle;busy=true;notice.textContent='Loading…';
 try{
  const r=await fetch('http://'+location.hostname+':5000/api/account/workspace',{credentials:'include',cache:'no-store',signal:AbortSignal.timeout(12000),...(data?{method:'POST',headers:{'Content-Type':'application/json','X-Jan-Account':'1'},body:JSON.stringify({...data,key:S.key})}:{})});
  if(id!==cycle)return;
  if(r.status===401){wipe();para(body,'Please sign in to access your private dashboard.');btn(body,'Login',()=>{desk.close();document.getElementById('janAccount')?.click()},true);return}
  const res=await r.json();
  if(id!==cycle)return;
  if(!r.ok){if(r.status===409){clear();tabs.replaceChildren();btn(body,'Reload',()=>openDesk())}throw Error(res.error||'Could not save')}
  S=res;notice.textContent='';done();
 }catch(e){if(id===cycle)notice.textContent=e instanceof SyntaxError?'Check the updated Flask server on port 5000.':e.message}
 finally{if(id===cycle)busy=false}
}
function openDesk(page='Home',question=''){
 if(!desk.open)desk.showModal();
 wipe();load(null,()=>{view(page);if(question&&!S.officer)answer(question)});
}
const change=(data,page)=>load(data,()=>view(page));
const unread=()=>S.apps.filter(x=>!x.seen);
function view(page){
 clear();tabs.replaceChildren();tab=S.officer?'Review':page;
 if(!S.officer&&!S.members[member])member='self';
 for(const label of S.officer?['Review']:['Home','Family','Schemes','Saved','Applications','Disha']){
 btn(tabs,label,()=>view(label),tab===label)}
 btn(tabs,'↻ Refresh',()=>load(null,()=>view(tab)));
 if(S.officer){el(body,'h3','Officer review · '+S.name);listApps();return}
 if(tab==='Home'){
 el(body,'h3','Welcome, '+S.name);
 para(body,'Family ID · '+S.family+'  (local)');
 const grid=el(body,'div','','grid');
 for(const [label,n,page] of [['Family members',Object.keys(S.members).length,'Family'],['Suggested for you',S.recommendations.self.length,'Schemes'],['Saved schemes',S.saved.length,'Saved'],['Applications',S.apps.length,'Applications']]){
 const c=card(grid,label);btn(c,String(n)+'  →',()=>{member='self';view(page)},true)}
 const c=card(body,'Notifications · '+unread().length);
 if(!unread().length)para(c,'No new decisions. Refresh to check for updates.');
 for(const a of unread())para(c,a.title+' · '+a.state+' · '+a.history.at(-1).note);
 if(unread().length)btn(c,'Mark all read',()=>change({op:'seen'},'Home'));
 btn(body,'Edit my profile',()=>{desk.close();document.getElementById('janAccount')?.click();document.getElementById('janEdit')?.click()});
 btn(body,'Ask Disha',()=>view('Disha'),true);
 }else if(tab==='Family'){
 btn(body,'+ Add family member',()=>family(''),true);
 const grid=el(body,'div','','grid');
 for(const [k,p] of Object.entries(S.members)){
 const c=card(grid,p.name);para(c,summary(p));
 btn(c,'Find schemes',()=>{member=k;view('Schemes')},true);
 if(k!=='self'){btn(c,'Edit',()=>family(k));btn(c,'Remove',()=>{if(confirm('Remove '+p.name+'? Past applications keep their snapshots.'))change({op:'remove',member:k},'Family')})}}
 }else if(tab==='Applications')listApps();
 else if(tab==='Disha'){
 picker();const c=card(body,'Disha · Personal assistant');
 para(c,'Local questions in Hindi, Hinglish or English. Choose a person above. Your main chatbot remains available for general questions.');
 const x=input(c,'Question');x.placeholder='Mummy ke liye kaun si yojana hai?';
 btn(c,'Ask',()=>answer(x.value),true);x.onkeydown=e=>{if(e.key==='Enter')answer(x.value)};
 for(const s of ['My schemes','Application status','Missing documents','Fill form'])btn(c,s,()=>answer(s));
 el(body,'div','','reply');
 }else schemes();
}
const summary=p=>[p.relation,p.age&&('Age '+p.age),p.occupation,p.education,p.gender,p.district].filter(Boolean).join(' · ');
function family(k){
 clear();const p=S.members[k]||{},c=card(body,k?'Edit member':'Add family member');
 para(c,'Use sample details. Name, relationship, age and occupation are required.');
 const fields={};for(const [key,label] of Object.entries({name:'Name',relation:'Relationship (e.g. Mother)',age:'Age',occupation:'Occupation (e.g. Farmer)',education:'Education',gender:'Gender'})){
 fields[key]=input(c,label,p[key]||'');fields[key].maxLength=80}
 btn(c,'Save member',()=>change({op:'member',member:k,...Object.fromEntries(Object.entries(fields).map(([n,v])=>[n,v.value]))},'Family'),true);
 btn(c,'Cancel',()=>view('Family'));
}
function picker(){
 const x=input(body,'Applicant',member,Object.entries(S.members).map(([id,p])=>[id,p.name+' · '+p.relation]));
 x.onchange=()=>{member=x.value;view(tab)};
}
function schemes(){
 picker();para(body,'Profile matches are suggestions only. Verify eligibility, benefits and dates with the department.');
 const search=input(body,'Search catalogue'), grid=el(body,'div','','grid');
 function paint(){
  grid.replaceChildren();const ids=S.recommendations[member].map(r=>r.id);
  const all=[...new Set([...ids,...Object.keys(S.catalog)])];
  for(const id of all){
   const s=S.catalog[id];if(tab==='Saved'&&!S.saved.includes(id))continue;
   if(!s.name.toLowerCase().includes(search.value.trim().toLowerCase()))continue;
   schemeCard(grid,id,member);
  }
  if(!grid.children.length)para(grid,all.length?'No schemes in this selection.':'No catalogue loaded. Check backend/data/schemes.json.');
 }
 search.oninput=paint;paint();
}
function schemeCard(grid,id,m){
 const s=S.catalog[id],c=card(grid,s.name),rec=S.recommendations[m].find(x=>x.id===id);
 if(rec)el(c,'div','Suggested · '+rec.why,'tag');
 para(c,s.benefit||'Details unavailable');
 if(s.criteria){const info=el(c,'details');el(info,'summary','Check criteria');para(info,s.criteria)}
 if(s.link){const a=el(c,'a','Department source ↗');a.href=s.link;a.target='_blank';a.rel='noopener noreferrer';el(c,'br')}
 btn(c,S.saved.includes(id)?'★ Remove':'☆ Save',()=>change({op:'save',scheme:id},tab==='Disha'?'Saved':tab));
 const old=S.apps.find(a=>a.member===m&&a.scheme===id);
 btn(c,old?'Track application':'Prepare form',()=>old?view('Applications'):prepare(m,id),true);
}
function prepare(m,id,old){
 const s=S.catalog[id];if(!s){notice.textContent='Scheme no longer in catalogue';return}
 clear();const c=card(body,s.name),p=S.members[m];para(c,'Applicant · '+p.name+' · '+summary(p));
 para(c,'Review the auto-filled details. Only the selected profile summary, local family ID, checklist and note go to the local officer.');
 para(c,s.criteria||'Eligibility rules unavailable. Verify separately.');
 el(c,'h3','Document checklist · self-reported');
 if(!s.docs.length)para(c,'No list available. Confirm documents on the department portal.');
 const checks=s.docs.map(d=>check(c,d,!!old?.checked.includes(d)));
 const note=input(c,old?'Explain your correction':'Note (optional)');note.maxLength=500;
 const confirmBox=check(c,'I confirm this is a simulated application. No files are uploaded.',false);
 btn(c,old?'Resubmit':'Submit for local review',()=>change({op:'apply',member:m,scheme:id,checked:s.docs.filter((_,i)=>checks[i].checked),note:note.value,confirm:confirmBox.checked,rev:old?.history.length},'Applications'),true);
 btn(c,'Cancel',()=>view(tab));
}
function receipt(a){
 const text=['JANSAHAYAK · SIMULATION ONLY','No government submission',a.id,a.title,a.person.name,summary(a.person),a.state,...a.history.map(h=>h.at+' · '+h.state+' · '+h.note)].join('\n');
 const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));link.download=a.id+'.txt';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000);
}
function listApps(){
 if(!S.apps.length)para(body,'No applications yet.');
 for(const a of S.apps){
 const c=card(body,a.title);el(c,'div',a.state+' · '+a.id,'tag');para(c,a.person.name+' · '+summary(a.person));
 para(c,'Self-reported documents · '+(a.docs.length?a.checked.length+' / '+a.docs.length:'list unavailable'));
 for(const d of a.docs)para(c,(a.checked.includes(d)?'✓ ':'○ ')+d);
 for(const h of a.history)para(c,h.at+' · '+h.actor+' · '+h.state+' · '+h.note);
 if(S.officer&&a.state==='Pending'){
 const decision=input(c,'Decision','',[['','Choose…'],['Approved','Approve'],['Correction requested','Request correction'],['Rejected','Reject']]);
 const note=input(c,'Reason (required)');note.maxLength=500;
 btn(c,'Record decision',()=>change({op:'review',id:a.id,decision:decision.value,note:note.value,rev:a.history.length},'Review'),true)
 }else if(!S.officer){
 if(a.state==='Correction requested')btn(c,'Correct and resubmit',()=>prepare(a.member,a.scheme,a),true);
 btn(c,'Download receipt',()=>receipt(a));
 }}
}
function answer(raw){
 const target=q('.reply');if(!target)return;
 target.replaceChildren();const ask=raw.trim().toLowerCase();
 const rel=/mummy|mother|मम्मी|माता|माँ/.test(ask)?/mother|mummy|मम्मी|माता|माँ/:/papa|father|पापा|पिता/.test(ask)?/father|papa|पापा|पिता/:null;
 const found=Object.keys(S.members).filter(k=>rel?rel.test(S.members[k].relation.toLowerCase()):ask.split(/\s+/).includes(S.members[k].name.toLowerCase()));
 if(rel&&found.length!==1){para(target,'Add the family member or select them above and use a quick question.');return}
 const m=found.length===1?found[0]:member;
 el(target,'h3',S.members[m].name);
 if(/status|track|स्थिति|दस्तावेज|document|कागज/.test(ask)){
 const apps=S.apps.filter(a=>a.member===m);
 if(!apps.length)para(target,'No application for this person.');
 for(const a of apps){const missing=a.docs.filter(d=>!a.checked.includes(d));para(target,a.title+' · '+a.state+' · '+a.history.at(-1).note);
 para(target,!a.docs.length?'Document list unavailable.':missing.length?'Unchecked: '+missing.join(', '):'All checklist items marked.')}
 btn(target,'Open applications',()=>view('Applications'));return}
 if(!/scheme|yoj|योजन|स्कीम|form|फॉर्म|भर|eligible|पात्र|recommend|suggest|kisan|किसान|scholar|छात्र/.test(ask)){
 para(target,'Try a quick question above. For general questions, use your main Disha chat.');return}
 const matches=S.recommendations[m];
 para(target,matches.length?'Possible matches · confirm requirements with the department.':'No direct match. Complete the profile or browse the catalogue.');
 for(const r of matches.slice(0,4))schemeCard(target,r.id,m);
 btn(target,'Browse all schemes',()=>{member=m;view('Schemes')});
}
document.addEventListener('click',e=>{
 const link=e.target.closest('a[href^="#"]');if(!link)return;
 const page={'#familyRecommendation':'Schemes','#applicationAssistant':'Schemes','#applicationTracking':'Applications'}[link.hash];
 if(page){e.preventDefault();e.stopImmediatePropagation();openDesk(page)}
},true);
function connect(){
 const area=document.querySelector('#janAccountBox section');
 if(area&&!area.querySelector('.jpEntry')){
 const b=btn(area,'My dashboard · मेरा डैशबोर्ड',()=>{area.closest('dialog').close();openDesk()});b.className='jpEntry action'}
 const bar=document.getElementById('dishaCommands');
 if(bar&&!bar.querySelector('.jpAsk')){
 const b=btn(document.getElementById('dishaBody')||bar,'My Disha · Personal',()=>openDesk('Disha',document.querySelector('#dishaCommands input')?.value||''));b.className='jpAsk';b.style.cssText='padding:7px;background:white;color:#123;border-radius:8px;margin:6px 0;cursor:pointer'}
}
connect();window.addEventListener('load',connect);
for(const id of ['familyRecommendation','applicationAssistant','applicationTracking']){
 const hide=()=>{const x=document.getElementById(id);if(x)x.style.setProperty('display','none','important')};
 hide();window.addEventListener('load',hide);
 if(!document.getElementById(id)){
 const observer=new MutationObserver(()=>{if(document.getElementById(id)){hide();observer.disconnect()}});
 observer.observe(document.body,{childList:true,subtree:true});setTimeout(()=>observer.disconnect(),15000)
 }
}
})();
'''
from pathlib import Path
import os,sqlite3,sys,shutil,json,re,secrets
from datetime import datetime
from contextlib import closing
BASE=Path.home()/'.jansahayak'
def officer():
    from getpass import getpass
    from werkzeug.security import generate_password_hash
    database=BASE/'accounts.sqlite3'
    if not database.exists():raise SystemExit('Start your updated Flask app first.')
    with closing(sqlite3.connect(database)) as db, db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='jp_roles'").fetchone():
            raise SystemExit('Restart the upgraded backend once before creating an officer.')
        email='officer-'+secrets.token_hex(4)+'@example.test'
        pw=getpass('Set a NEW local officer password (10-128 characters, hidden): ')
        if not 10<=len(pw)<=128 or pw!=getpass('Repeat password: '):raise SystemExit('Passwords did not match or length was invalid. No officer created.')
        uid=db.execute('INSERT INTO users(name,email,password_hash) VALUES(?,?,?)',('Local review officer',email,generate_password_hash(pw,method='pbkdf2:sha256:600000'))).lastrowid
        db.execute('INSERT INTO jp_roles VALUES(?)',(uid,))
    print('Officer created. Save this login email:',email)
def install():
    roots=[Path.cwd(),Path.cwd().parent,Path(__file__).resolve().parent,Path.home()/'Desktop'/'TrainX Mern']
    for root in roots:
        service=root/'backend'/'jan_account_service.py'
        if not service.is_file():continue
        pages=[p for p in [root/'index.html',*root.glob('*/index.html')] if p.is_file() and (p.parent/'jan-account.js').is_file() and 'backup' not in p.parent.name.lower()]
        if len(pages)==1:break
    else:raise SystemExit('Run inside TrainX Mern with the working citizen profile installed.')
    html=pages[0]
    src=service.read_text(encoding='utf-8-sig')
    page=html.read_text(encoding='utf-8-sig')
    if 'citizen_profiles' not in src or 'jan-account.js' not in page:raise SystemExit('Citizen profile version not detected.')
    catalog=service.parent/'data'/'schemes.json'
    try:
        data=json.loads(catalog.read_text(encoding='utf-8-sig'))
        if isinstance(data,dict):data=data.get('schemes')
        if not isinstance(data,list) or not any(isinstance(x,dict) and (x.get('name') or x.get('scheme_name')) for x in data):raise ValueError
    except (OSError,ValueError):raise SystemExit('Check backend/data/schemes.json. No files changed.')
    anchor='    app.register_blueprint(api)'
    if 'from jan_portal import attach' not in src:
        if src.count(anchor)!=1:raise SystemExit('Unknown backend version. No changes.')
        src=src.replace(anchor,'    from jan_portal import attach\n    attach(api,connect,cookie,digest)\n'+anchor)
    if 'jan-portal.js' not in page:
        if not re.search(r'</body\s*>',page,re.I):raise SystemExit('No closing body tag.')
        page=re.sub(r'</body\s*>','<script defer src="./jan-portal.js?v=1"></script>\n</body>',page,count=1,flags=re.I)
    compile(src,str(service),'exec');compile(PY,'jan_portal.py','exec')
    files={service.with_name('jan_portal.py'):PY,html.with_name('jan-portal.js'):JS,service:src,html:page}
    for p,x in list(files.items())[:2]:
        if p.exists() and p.read_text(encoding='utf8')!=x:raise SystemExit('File already exists with other content: '+str(p))
    backup=BASE/'backups'/datetime.now().strftime('portal-%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True)
    for p in files:
        if p.exists():shutil.copy2(p,backup/p.name)
    changed=[]
    try:
        for p,x in files.items():
            tmp=p.with_name(p.name+'.'+backup.name)
            tmp.write_text(x,encoding='utf8')
            os.replace(tmp,p);changed.append(p)
    except Exception:
        for p in changed:
            if (backup/p.name).exists():shutil.copy2(backup/p.name,p)
            else:p.unlink()
        raise
    print('Portal installed.',html,'Backup:',backup)
if __name__=='__main__':
    if '--officer' in sys.argv:officer()
    else:install()