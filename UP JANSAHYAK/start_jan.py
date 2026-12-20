"""Start an existing local JanSahayak project. Does not edit any project files."""
from pathlib import Path
import os, sys, socket, webbrowser, threading
HERE = Path(__file__).resolve().parent
def locate():
    for root in (Path.cwd(), Path.cwd().parent, HERE, HERE.parent,
                 Path.home()/'Desktop'/'TrainX Mern',Path.home()/'OneDrive'/'Desktop'/'TrainX Mern'):
        if not (root/'backend'/'jan_account_service.py').is_file() or not (root/'backend'/'app.py').is_file():
            continue
        pages=[p for p in (root/'index.html',*root.glob('*/index.html'))
               if p.is_file() and (p.parent/'jan-account.js').is_file()
               and (p.parent/'jan-portal.js').is_file() and 'backup' not in p.parent.name.lower()]
        if len(pages)==1:
            return (root/'backend').resolve(), pages[0].parent.resolve()
    raise SystemExit('Open a terminal in TrainX Mern. Check backend/app.py and index.html beside jan-account.js and jan-portal.js.')
def main():
    backend,front=locate()
    with socket.socket() as probe:
        if probe.connect_ex(('127.0.0.1',5000))==0:
            raise SystemExit('Port 5000 is in use. Stop the old Flask terminal with Ctrl+C and run this file again.')
    os.chdir(backend)
    sys.path.insert(0,str(backend))
    from flask import send_from_directory, abort, request
    from app import app
    routes={r.rule for r in app.url_map.iter_rules()}
    for name in ('me','login','workspace'):
        if '/api/account/'+name not in routes:
            raise SystemExit('Missing route: /api/account/'+name+'. Check your portal installation.')
    allowed={'.js','.css','.png','.webp','.jpg','.jpeg','.gif','.ico','.woff','.woff2','.ttf','.svg','.avif','.mp3','.wav','.webm','.mp4','.mjs'}
    @app.route('/jan/',defaults={'asset':'index.html'})
    @app.route('/jan/<path:asset>')
    def jan_local_frontend(asset):
        if request.host!='127.0.0.1:5000':abort(403)
        path=(front/asset).resolve()
        if front not in path.parents or backend==path or backend in path.parents:abort(404)
        if any(p.startswith('.') or 'backup' in p.lower() for p in path.relative_to(front).parts):abort(404)
        if asset!='index.html' and path.suffix.lower() not in allowed:abort(404)
        response=send_from_directory(str(front),asset,conditional=False)
        response.headers['Cache-Control']='no-store'
        return response
    with app.test_client() as client:
        for route in ('/api/account/me','/jan/','/jan/jan-account.js','/jan/jan-portal.js'):
            res=client.get(route,base_url='http://127.0.0.1:5000')
            if res.status_code!=200 or (route.endswith('/me') and not res.is_json):
                raise SystemExit('Startup check failed: '+route+' status '+str(res.status_code))
            res.close()
    url='http://127.0.0.1:5000/jan/'
    print('Frontend:',front,flush=True)
    print('Open '+url+'  |  Keep this terminal running.',flush=True)
    if not os.environ.get('JAN_NO_BROWSER'):
        threading.Timer(1.2,webbrowser.open,args=(url,)).start()
    app.run(host='127.0.0.1',port=5000,debug=False,use_reloader=False,threaded=True)
if __name__=='__main__':main()