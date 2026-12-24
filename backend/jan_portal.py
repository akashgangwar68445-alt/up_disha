"""Local simulation only. No live government submissions."""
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
    # Vercel Functions have ephemeral local storage. Do not initialize
    # the local SQLite workspace database during function import.
    import os
    if os.getenv('VERCEL') != '1':
        with closing(connect()) as db, db:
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
