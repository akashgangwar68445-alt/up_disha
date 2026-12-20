/* Existing JanCatalog is still responsible for data, filters and details. */
(()=>{
'use strict';
const $=id=>document.getElementById(id);
const root=$('janFullCatalog'); if(!root)return;
const hi=()=>localStorage.getItem('janLanguage')==='hi';
const t=(en,h)=>hi()?h:en;
const standalone=/\/all-schemes\.html$/i.test(location.pathname);
const normal=v=>String(v??'').normalize('NFKC').trim().toLowerCase();
const base=new URL('./assets/jan-catalog/',document.baseURI);
let imageMap={};
const validFiles=new Set(['farmer','housing','health','education','scholarship','women','pension','skill','business','employment','child','girl','senior']);
function imageKey(s){const v=normal([s.name,s.scheme_name,s.name_hi,s.name_hindi,s.scheme_name_hi,s.scheme_name_hindi,s.category].filter(Boolean).join(' '));
if(/scholarship|छात्रवृत्ति/.test(v))return 'scholarship';
if(/kanya|कन्या|बालिका|girl/.test(v))return 'girl';
if(/awas|housing|आवास/.test(v))return 'housing';
if(/ayushman|health|medical|hospital|आयुष्मान|स्वास्थ्य|disability|दिव्यांग/.test(v))return 'health';
if(/kisan|farmer|agri|fasal|कृषि|किसान|फसल/.test(v))return 'farmer';
if(/education|student|tablet|smartphone|शिक्षा|छात्र|टैबलेट/.test(v))return 'education';
if(/pension|senior|वृद्ध|पेंशन/.test(v))return 'pension';
if(/skill|training|कौशल/.test(v))return 'skill';
if(/women|woman|ujjwala|lpg|महिला|उज्ज्वला/.test(v))return 'women';
if(/bank|insurance|mudra|business|loan|उद्यम|ऋण/.test(v))return 'business';
if(/employment|worker|job|रोजगार|रोज़गार/.test(v))return 'employment';
return 'child';}
function safeURL(value){try{const u=new URL(value,document.baseURI);if(u.protocol==='https:'||(u.origin===location.origin&&u.protocol==='http:'))return u.href}catch{}return null;}
function custom(s){for(const x of [s.id,s.scheme_id,s.name,s.scheme_name,s.name_hi,s.name_hindi,s.scheme_name_hi,s.scheme_name_hindi]){if(x!=null&&Object.hasOwn(imageMap,normal(x))){const v=imageMap[normal(x)];const u=safeURL(typeof v==='string'?v:v?.url);if(u)return u;}}return null;}
function makePhoto(s){const w=document.createElement('div');w.className='jc-image';const im=document.createElement('img');const k=imageKey(s);const fallback=new URL((validFiles.has(k)?k:'child')+'.webp',base).href;im.loading='lazy';im.decoding='async';im.alt=t('Illustrative scheme image','योजना की प्रतिनिधि तस्वीर');const provided=custom(s);im.src=provided||fallback;im.onerror=()=>{im.onerror=null;im.src=fallback};const label=document.createElement('span');label.className='jc-image-credit';label.textContent=t('Representative image','प्रतिनिधि तस्वीर');w.append(im,label);return w;}
window.JanInlinePhoto=makePhoto;
fetch(new URL('scheme-image-map.json',document.baseURI)).then(r=>r.ok?r.json():{}).then(data=>{if(data&&typeof data==='object'&&!Array.isArray(data)){imageMap=Object.fromEntries(Object.entries(data).map(([k,v])=>[normal(k),v]));refreshPhotos();}}).catch(()=>{});
function records(){return window.JanCatalog?.getRecords?.()||window.JanSchemes?.getRecords?.()||[];}
function refreshPhotos(){for(const card of root.querySelectorAll('.jc-item')){const title=normal(card.querySelector('h3')?.textContent);const s=records().find(x=>[x.name,x.scheme_name,x.name_hi,x.name_hindi,x.scheme_name_hi,x.scheme_name_hindi].some(n=>normal(n)===title));if(!s)continue;const old=card.querySelector(':scope > .jc-image');if(old)old.replaceWith(makePhoto(s));}}
function offset(){const h=document.querySelector('header.header,header');root.style.setProperty('--jan-catalog-offset',Math.min(300,(h?.getBoundingClientRect().height||100)+16)+'px');}
function reveal(){root.hidden=false;offset();}
function show(query){reveal();if(typeof query==='string'&&window.JanCatalog?.search){window.JanCatalog.search(query);root.scrollIntoView({behavior:'smooth',block:'start'});}else root.scrollIntoView({behavior:'smooth',block:'start'});}
window.JanShowAllSchemes=show;
window.addEventListener('jan:catalogsearch',reveal);
function setup(){offset();const engine=window.JanCatalog;
if(engine&&!engine.__inlineWrapped){for(const k of ['search','open']){const fn=engine[k];if(typeof fn==='function')engine[k]=function(...args){reveal();return fn.apply(this,args)};}engine.__inlineWrapped=true;}
if(!standalone){const entry=document.createElement('div');entry.className='jan-inline-entry';const launch=document.createElement('button');launch.type='button';launch.className='jc-close-inline';launch.textContent=t('View All Schemes ↓','सभी योजनाएँ देखें ↓');launch.onclick=()=>show();entry.append(launch);root.before(entry);window.addEventListener('jan:languagechange',()=>launch.textContent=t('View All Schemes ↓','सभी योजनाएँ देखें ↓'));if(location.hash!=='#janFullCatalog'&&!new URLSearchParams(location.search).has('q'))root.hidden=true;document.addEventListener('click',e=>{const el=e.target.closest('a,button');if(!el||root.contains(el))return;const href=el.getAttribute('href')||'';const label=normal(el.textContent).replace(/[→›»↓\p{Emoji_Presentation}\uFE0F]/gu,'').trim();let target=false,query;
try{const u=new URL(href,location.href);if(href&&u.origin===location.origin&&/\/all-schemes\.html$/i.test(u.pathname)){target=true;query=u.searchParams.get('q')??undefined}}catch{}
if(/^(#janFullCatalog|#schemes)$/i.test(href)||/^(view all(?: schemes)?|all schemes|explore all schemes|explore schemes|find schemes|सभी योजनाएँ देखें|सभी योजनाएं देखें|सभी योजनाएँ|सभी योजनाएं|योजनाएँ देखें|योजना खोजें)$/.test(label))target=true;
if(target){e.preventDefault();e.stopImmediatePropagation();show(query);}},true);
const form=$('heroSearchForm');form?.addEventListener('submit',()=>reveal(),true);
if(location.hash==='#janFullCatalog')show();
}
const bar=root.querySelector('.jc-result-bar');if(bar&&!standalone){const close=document.createElement('button');close.type='button';close.className='jc-close-inline';close.textContent=t('Collapse schemes','योजनाएँ बंद करें');close.onclick=()=>{root.hidden=true;const top=$('popularSchemes')||$('jpFeatured')||$('home');top?.scrollIntoView({behavior:'smooth'});};bar.append(close);window.addEventListener('jan:languagechange',()=>close.textContent=t('Collapse schemes','योजनाएँ बंद करें'));}
window.addEventListener('resize',offset,{passive:true});}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',setup,{once:true});else setup();
})();
