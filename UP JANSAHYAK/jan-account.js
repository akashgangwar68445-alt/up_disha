(() => {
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
        #janProfile label:first-child,#janProfile label:nth-child(7),#janProfile label:nth-child(4),#janProfile label:nth-child(5),#janProfile label:nth-child(6){grid-column:1/-1}
        #janAccountBox #janProfile select{display:block;box-sizing:border-box;width:100%;min-width:0;font:inherit;font-size:16px;padding:10px;margin-top:4px;border:1px solid #aebfce;border-radius:9px;color:#142637;background:#fff}
        #janAccountBox #janProfile select:focus{outline:2px solid #127364;outline-offset:2px}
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
      ["tehsil","Tehsil","तहसील",40],
      ["occupation","Occupation","पेशा",70],
      ["income","Annual family income (₹)","वार्षिक पारिवारिक आय (₹)",10],
      ["education","Education","शिक्षा",70],
      ["gender","Gender","लिंग",40],
      ["category","Category (optional)","वर्ग (वैकल्पिक)",40]
    ];

    const profileChoices={"district": [["Agra", "आगरा"], ["Aligarh", "अलीगढ़"], ["Ambedkar Nagar", "अम्बेडकर नगर"], ["Amethi", "अमेठी"], ["Amroha", "अमरोहा"], ["Auraiya", "औरैया"], ["Ayodhya", "अयोध्या"], ["Azamgarh", "आज़मगढ़"], ["Baghpat", "बागपत"], ["Bahraich", "बहराइच"], ["Ballia", "बलिया"], ["Balrampur", "बलरामपुर"], ["Banda", "बांदा"], ["Barabanki", "बाराबंकी"], ["Bareilly", "बरेली"], ["Basti", "बस्ती"], ["Bhadohi", "भदोही"], ["Bijnor", "बिजनौर"], ["Budaun", "बदायूँ"], ["Bulandshahr", "बुलंदशहर"], ["Chandauli", "चंदौली"], ["Chitrakoot", "चित्रकूट"], ["Deoria", "देवरिया"], ["Etah", "एटा"], ["Etawah", "इटावा"], ["Farrukhabad", "फर्रुखाबाद"], ["Fatehpur", "फतेहपुर"], ["Firozabad", "फिरोजाबाद"], ["Gautam Buddha Nagar", "गौतम बुद्ध नगर"], ["Ghaziabad", "गाजियाबाद"], ["Ghazipur", "गाज़ीपुर"], ["Gonda", "गोंडा"], ["Gorakhpur", "गोरखपुर"], ["Hamirpur", "हमीरपुर"], ["Hapur", "हापुड़"], ["Hardoi", "हरदोई"], ["Hathras", "हाथरस"], ["Jalaun", "जालौन"], ["Jaunpur", "जौनपुर"], ["Jhansi", "झांसी"], ["Kannauj", "कन्नौज"], ["Kanpur Dehat", "कानपुर देहात"], ["Kanpur Nagar", "कानपुर नगर"], ["Kasganj", "कासगंज"], ["Kaushambi", "कौशाम्बी"], ["Kushinagar", "कुशीनगर"], ["Lakhimpur Kheri", "लखीमपुर खीरी"], ["Lalitpur", "ललितपुर"], ["Lucknow", "लखनऊ"], ["Maharajganj", "महराजगंज"], ["Mahoba", "महोबा"], ["Mainpuri", "मैनपुरी"], ["Mathura", "मथुरा"], ["Mau", "मऊ"], ["Meerut", "मेरठ"], ["Mirzapur", "मिर्जापुर"], ["Moradabad", "मुरादाबाद"], ["Muzaffarnagar", "मुज़फ्फरनगर"], ["Pilibhit", "पीलीभीत"], ["Pratapgarh", "प्रतापगढ़"], ["Prayagraj", "प्रयागराज"], ["Rae Bareli", "रायबरेली"], ["Rampur", "रामपुर"], ["Saharanpur", "सहारनपुर"], ["Sambhal", "सम्भल"], ["Sant Kabir Nagar", "संत कबीर नगर"], ["Shahjahanpur", "शाहजहाँपुर"], ["Shamli", "शामली"], ["Shravasti", "श्रावस्ती"], ["Siddharthnagar", "सिद्धार्थनगर"], ["Sitapur", "सीतापुर"], ["Sonbhadra", "सोनभद्र"], ["Sultanpur", "सुल्तानपुर"], ["Unnao", "उन्नाव"], ["Varanasi", "वाराणसी"]], "tehsil": [["Bareilly", "बरेली"], ["Aonla", "आंवला"], ["Bahedi", "बहेड़ी"], ["Fareedpur", "फरीदपुर"], ["Meerganj", "मीरगंज"], ["Nawabganj", "नवाबगंज"]], "occupation": [["Student", "विद्यार्थी"], ["Defence", "रक्षा सेवाएँ"], ["Railway", "रेलवे"], ["Ex-serviceman", "पूर्व सैनिक"], ["Police", "पुलिस"], ["Paramilitary", "अर्धसैनिक बल"], ["Government employee", "सरकारी कर्मचारी"], ["Private employee", "निजी कर्मचारी"], ["Farmer", "किसान"], ["Agricultural labourer", "खेतिहर मज़दूर"], ["Dairy farmer", "दुग्ध उत्पादक"], ["Construction worker", "निर्माण श्रमिक"], ["Daily wage worker", "दिहाड़ी मज़दूर"], ["Factory worker", "कारखाना श्रमिक"], ["Teacher", "शिक्षक"], ["Doctor", "चिकित्सक"], ["Nurse", "नर्स"], ["ASHA worker", "आशा कार्यकर्ता"], ["Anganwadi worker", "आंगनवाड़ी कार्यकर्ता"], ["Engineer", "इंजीनियर"], ["IT professional", "आईटी पेशेवर"], ["Bank employee", "बैंक कर्मचारी"], ["Lawyer", "वकील"], ["Accountant", "लेखाकार"], ["Business owner", "व्यवसायी"], ["Shopkeeper", "दुकानदार"], ["Street vendor", "रेहड़ी-पटरी विक्रेता"], ["Artisan", "कारीगर"], ["Driver", "चालक"], ["Delivery worker", "डिलीवरी कर्मी"], ["Domestic worker", "घरेलू कामगार"], ["Self-employed", "स्वरोज़गार"], ["Freelancer", "फ्रीलांसर"], ["Homemaker", "गृहिणी या गृह प्रबंधक"], ["Retired", "सेवानिवृत्त"], ["Unemployed", "बेरोज़गार"], ["Other", "अन्य"]], "gender": [["Male", "पुरुष"], ["Female", "महिला"], ["Other", "अन्य"]], "education": [["No formal education", "औपचारिक शिक्षा नहीं"], ["Primary", "प्राथमिक"], ["Middle school", "मिडिल स्कूल"], ["Class 10", "कक्षा 10"], ["Class 12", "कक्षा 12"], ["ITI", "आईटीआई"], ["Diploma", "डिप्लोमा"], ["B.Tech", "बीटेक"], ["B.Sc", "बीएससी"], ["B.Com", "बीकॉम"], ["BA", "बीए"], ["BCA", "बीसीए"], ["BBA", "बीबीए"], ["MBBS", "एमबीबीएस"], ["Other undergraduate", "अन्य स्नातक"], ["M.Tech", "एमटेक"], ["MBA", "एमबीए"], ["MCA", "एमसीए"], ["Other postgraduate", "अन्य स्नातकोत्तर"], ["PhD", "पीएचडी"], ["Other", "अन्य"]], "category": [["General", "सामान्य"], ["OBC", "अन्य पिछड़ा वर्ग"], ["SC", "अनुसूचित जाति"], ["ST", "अनुसूचित जनजाति"], ["Other", "अन्य"]]};
    function setChoice(key,value){
      const select=editor.elements.namedItem(key);
      if(!profileChoices[key]){select.value=value;return}
      const menu=profileChoices[key];
      select.replaceChildren(new Option(t("Select…","चुनें…"),""));
      for(const [en,hindi] of menu) select.add(new Option(t(en,hindi),en));
      if(value && !menu.some(row=>row[0]===value)){
        select.add(new Option(value+t(" (saved)"," (सहेजा गया)"),value));
      }
      select.value=value;
    }
    function toggleTehsil(){
      const district=editor.elements.namedItem("district").value.trim().toLowerCase();
      const tehsil=editor.elements.namedItem("tehsil");
      tehsil.parentElement.hidden=!["bareilly","बरेली"].includes(district);
      if(tehsil.parentElement.hidden)tehsil.value="";
    }
    let stamp="", editing=false;
    for(const [key,en,hindi,max] of fields){
      const label=document.createElement("label"), input=document.createElement(profileChoices[key]?"select":"input");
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
      for(const key of Object.keys(profileChoices)){
        setChoice(key,editing?editor.elements.namedItem(key).value:"");
      }
      toggleTehsil();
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
    editor.addEventListener("change",()=>{toggleTehsil();progress()});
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
          for(const [key] of fields)setChoice(key,key==="name"?data.name:data.details[key]||"");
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
