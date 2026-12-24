"""Local JanSahayak account service. Account data stays outside Live Server."""
import hashlib
import os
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
    vercel_environment = os.getenv("VERCEL") == "1"
    folder = Path.home() / ".jansahayak"
    database = folder / "accounts.sqlite3"
    if not vercel_environment:
        folder.mkdir(mode=0o700, exist_ok=True)
    cookie = "jan_account_v1"
    ttl = 8 * 3600
    def connect():
        return sqlite3.connect(database, timeout=5)
    if not vercel_environment:
        with closing(connect()) as db, db:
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
        if vercel_environment:
            return jsonify(error="Citizen accounts are disabled on Vercel until a persistent database is configured."),503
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
    if not vercel_environment:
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
                        "income":10,"education":70,"gender":40,"category":40,"tehsil":40}
                data.setdefault("tehsil",json.loads(raw or '{}').get("tehsil",""))
                if set(data)!=set(limits)|{"version"}:
                    return jsonify(error="Unexpected or missing fields."),400
                details={}
                for key,limit in limits.items():
                    value=data[key]
                    if not isinstance(value,str) or len(value)>limit or any(ord(c)<32 for c in value):
                        return jsonify(error="Invalid "+key),400
                    details[key]=value.strip()
                if details["district"].lower() not in ("bareilly","बरेली"):
                    details["tehsil"]=""
                elif details["tehsil"] and details["tehsil"] not in ['Bareilly', 'Aonla', 'Bahedi', 'Fareedpur', 'Meerganj', 'Nawabganj']:
                    return jsonify(error="Select a valid Bareilly tehsil."),400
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

    from jan_portal import attach
    attach(api,connect,cookie,digest)
    app.register_blueprint(api)
