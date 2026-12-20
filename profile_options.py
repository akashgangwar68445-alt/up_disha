"""Upgrade only the Edit Details form of the local JanSahayak citizen profile."""
from pathlib import Path
from datetime import datetime
from shutil import copy2
import os, sys, json
# District count: https://nri.up.gov.in/en/page/district-profiles
# Tehsils: https://bareilly.nic.in/tehsil/
choices = {
'district':"""Agra|आगरा
Aligarh|अलीगढ़
Ambedkar Nagar|अम्बेडकर नगर
Amethi|अमेठी
Amroha|अमरोहा
Auraiya|औरैया
Ayodhya|अयोध्या
Azamgarh|आज़मगढ़
Baghpat|बागपत
Bahraich|बहराइच
Ballia|बलिया
Balrampur|बलरामपुर
Banda|बांदा
Barabanki|बाराबंकी
Bareilly|बरेली
Basti|बस्ती
Bhadohi|भदोही
Bijnor|बिजनौर
Budaun|बदायूँ
Bulandshahr|बुलंदशहर
Chandauli|चंदौली
Chitrakoot|चित्रकूट
Deoria|देवरिया
Etah|एटा
Etawah|इटावा
Farrukhabad|फर्रुखाबाद
Fatehpur|फतेहपुर
Firozabad|फिरोजाबाद
Gautam Buddha Nagar|गौतम बुद्ध नगर
Ghaziabad|गाजियाबाद
Ghazipur|गाज़ीपुर
Gonda|गोंडा
Gorakhpur|गोरखपुर
Hamirpur|हमीरपुर
Hapur|हापुड़
Hardoi|हरदोई
Hathras|हाथरस
Jalaun|जालौन
Jaunpur|जौनपुर
Jhansi|झांसी
Kannauj|कन्नौज
Kanpur Dehat|कानपुर देहात
Kanpur Nagar|कानपुर नगर
Kasganj|कासगंज
Kaushambi|कौशाम्बी
Kushinagar|कुशीनगर
Lakhimpur Kheri|लखीमपुर खीरी
Lalitpur|ललितपुर
Lucknow|लखनऊ
Maharajganj|महराजगंज
Mahoba|महोबा
Mainpuri|मैनपुरी
Mathura|मथुरा
Mau|मऊ
Meerut|मेरठ
Mirzapur|मिर्जापुर
Moradabad|मुरादाबाद
Muzaffarnagar|मुज़फ्फरनगर
Pilibhit|पीलीभीत
Pratapgarh|प्रतापगढ़
Prayagraj|प्रयागराज
Rae Bareli|रायबरेली
Rampur|रामपुर
Saharanpur|सहारनपुर
Sambhal|सम्भल
Sant Kabir Nagar|संत कबीर नगर
Shahjahanpur|शाहजहाँपुर
Shamli|शामली
Shravasti|श्रावस्ती
Siddharthnagar|सिद्धार्थनगर
Sitapur|सीतापुर
Sonbhadra|सोनभद्र
Sultanpur|सुल्तानपुर
Unnao|उन्नाव
Varanasi|वाराणसी""",
'tehsil':"""Bareilly|बरेली
Aonla|आंवला
Bahedi|बहेड़ी
Fareedpur|फरीदपुर
Meerganj|मीरगंज
Nawabganj|नवाबगंज""",
'occupation':"""Student|विद्यार्थी
Defence|रक्षा सेवाएँ
Railway|रेलवे
Ex-serviceman|पूर्व सैनिक
Police|पुलिस
Paramilitary|अर्धसैनिक बल
Government employee|सरकारी कर्मचारी
Private employee|निजी कर्मचारी
Farmer|किसान
Agricultural labourer|खेतिहर मज़दूर
Dairy farmer|दुग्ध उत्पादक
Construction worker|निर्माण श्रमिक
Daily wage worker|दिहाड़ी मज़दूर
Factory worker|कारखाना श्रमिक
Teacher|शिक्षक
Doctor|चिकित्सक
Nurse|नर्स
ASHA worker|आशा कार्यकर्ता
Anganwadi worker|आंगनवाड़ी कार्यकर्ता
Engineer|इंजीनियर
IT professional|आईटी पेशेवर
Bank employee|बैंक कर्मचारी
Lawyer|वकील
Accountant|लेखाकार
Business owner|व्यवसायी
Shopkeeper|दुकानदार
Street vendor|रेहड़ी-पटरी विक्रेता
Artisan|कारीगर
Driver|चालक
Delivery worker|डिलीवरी कर्मी
Domestic worker|घरेलू कामगार
Self-employed|स्वरोज़गार
Freelancer|फ्रीलांसर
Homemaker|गृहिणी या गृह प्रबंधक
Retired|सेवानिवृत्त
Unemployed|बेरोज़गार
Other|अन्य""",
'gender':"""Male|पुरुष
Female|महिला
Other|अन्य""",
'education':"""No formal education|औपचारिक शिक्षा नहीं
Primary|प्राथमिक
Middle school|मिडिल स्कूल
Class 10|कक्षा 10
Class 12|कक्षा 12
ITI|आईटीआई
Diploma|डिप्लोमा
B.Tech|बीटेक
B.Sc|बीएससी
B.Com|बीकॉम
BA|बीए
BCA|बीसीए
BBA|बीबीए
MBBS|एमबीबीएस
Other undergraduate|अन्य स्नातक
M.Tech|एमटेक
MBA|एमबीए
MCA|एमसीए
Other postgraduate|अन्य स्नातकोत्तर
PhD|पीएचडी
Other|अन्य""",
'category':"""General|सामान्य
OBC|अन्य पिछड़ा वर्ग
SC|अनुसूचित जाति
ST|अनुसूचित जनजाति
Other|अन्य"""}
options={k:[x.split('|') for x in v.splitlines()] for k,v in choices.items()}
assert len({x[0] for x in options['district']})==75
code=r"""
    const profileChoices=OPTIONS;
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
""".replace("OPTIONS",json.dumps(options,ensure_ascii=False,indent=None))
def patch(text,old,new):
    if text.count(old)!=1:
        raise SystemExit("Different profile version. No files changed. Missing marker: "+old[:45])
    return text.replace(old,new)
def install():
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
    if root.name.lower() in ('backend','up jansahayak','frontend'):root=root.parent
    backend=root/'backend'/'jan_account_service.py'
    matches=[p for p in [root/'jan-account.js',*root.glob('*/jan-account.js')] if p.is_file() and 'backup' not in p.parent.name.lower()]
    if len(matches)!=1 or not backend.is_file():
        raise SystemExit("Open PowerShell in TrainX Mern. Expected one jan-account.js and backend/jan_account_service.py.")
    front=matches[0]
    js=front.read_text(encoding='utf-8-sig')
    py=backend.read_text(encoding='utf-8-sig')
    if 'const profileChoices=' in js and '"tehsil":40' in py:
        print('Profile dropdowns already installed.');return
    js=patch(js,'    let stamp="", editing=false;',code+'    let stamp="", editing=false;')
    js=patch(js,'["occupation","Occupation"', '["tehsil","Tehsil","तहसील",40],\n      ["occupation","Occupation"')
    js=patch(js,'input=document.createElement("input");','input=document.createElement(profileChoices[key]?"select":"input");')
    js=patch(js,'#janProfile label:nth-child(6)', '#janProfile label:nth-child(7),#janProfile label:nth-child(4),#janProfile label:nth-child(5),#janProfile label:nth-child(6)')
    js=patch(js,'#janProfile progress{','''#janAccountBox #janProfile select{display:block;box-sizing:border-box;width:100%;min-width:0;font:inherit;font-size:16px;padding:10px;margin-top:4px;border:1px solid #aebfce;border-radius:9px;color:#142637;background:#fff}
        #janAccountBox #janProfile select:focus{outline:2px solid #127364;outline-offset:2px}
        #janProfile progress{''')
    js=patch(js,'    editor.oninput=progress;', '''    editor.oninput=progress;
    editor.addEventListener("change",()=>{toggleTehsil();progress()});''')
    js=patch(js,'    function panelText(){','''    function panelText(){
      for(const key of Object.keys(profileChoices)){
        setChoice(key,editing?editor.elements.namedItem(key).value:"");
      }
      toggleTehsil();''')
    js=patch(js,'for(const [key] of fields)editor.elements.namedItem(key).value=key==="name"?data.name:data.details[key]||"";', 'for(const [key] of fields)setChoice(key,key==="name"?data.name:data.details[key]||"");')
    py=patch(py,'"gender":40,"category":40}', '''"gender":40,"category":40,"tehsil":40}
                data.setdefault("tehsil",json.loads(raw or '{}').get("tehsil",""))''')
    py=patch(py,'                name=details.pop("name")','''                if details["district"].lower() not in ("bareilly","बरेली"):
                    details["tehsil"]=""
                elif details["tehsil"] and details["tehsil"] not in TEHSILS:
                    return jsonify(error="Select a valid Bareilly tehsil."),400
                name=details.pop("name")'''.replace("TEHSILS",repr([x[0] for x in options["tehsil"]])))
    compile(py,str(backend),'exec')
    backup=Path.home()/'.jansahayak'/'backups'/datetime.now().strftime('dropdowns-%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True)
    for p in (front,backend):copy2(p,backup/p.name)
    try:
        for p,content in ((backend,py),(front,js)):
            tmp=p.with_name(p.name+'.'+backup.name)
            tmp.write_text(content,encoding='utf-8')
            os.replace(tmp,p)
    except Exception:
        for p in (front,backend):copy2(backup/p.name,p)
        raise
    print("Profile dropdowns installed. Backup:",backup)
if __name__=='__main__':install()