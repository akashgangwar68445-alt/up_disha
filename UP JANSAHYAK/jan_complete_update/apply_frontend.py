"""Add the inline scheme directory to an existing UP JanSahayak frontend."""
from pathlib import Path
from datetime import datetime
import argparse, re, shutil, sys

PACKAGE = Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,help='Existing frontend directory containing index.html and jan-catalog.js')
    args=parser.parse_args()
    if args.root:
        roots=[args.root.resolve()]
    else:
        roots=list(dict.fromkeys(p.resolve() for b in (Path.cwd(),Path.cwd().parent,PACKAGE,PACKAGE.parent) for p in (b,b/'frontend',b/'Frontend',b/'UP JANSAHYAK',b/'UP JANSAHAYAK')))
    roots=[p for p in roots if (p/'index.html').is_file() and (p/'jan-catalog.js').is_file()]
    if len(roots)!=1:
        sys.exit('Cannot uniquely identify frontend. Run with --root "C:/path/to/UP JANSAHYAK". No files changed.')
    root=roots[0]; page=root/'index.html'; catalog=root/'jan-catalog.js'
    html=page.read_text(encoding='utf-8-sig'); js=catalog.read_text(encoding='utf-8-sig')
    if not re.search(r'function\s+createPhoto\s*\(\s*scheme\s*\)\s*\{',js) or 'janFullCatalog' not in js or 'window.JanCatalog' not in js:
        sys.exit('Existing catalog is different from the saved version. No files changed. Share jan-catalog.js.')
    if not re.search(r'</head\s*>',html,re.I) or not re.search(r'</body\s*>',html,re.I):
        sys.exit('Invalid index.html. No files changed.')
    if not re.search(r'''\bid\s*=\s*["']janFullCatalog["']''',html):
        anchor=re.search(r'''<section\b[^>]*\bid\s*=\s*["']eligibility["'][^>]*>''',html,re.I) or re.search(r'</main\s*>',html,re.I) or re.search(r'</body\s*>',html,re.I)
        html=html[:anchor.start()]+'\n<section id="janFullCatalog" aria-label="Government schemes"></section>\n'+html[anchor.start():]
    if not re.search(r'''<script\b[^>]*\bsrc\s*=\s*["'][^"']*jan-catalog\.js(?:\?[^"']*)?["']''',html,re.I):
        html=re.sub(r'</body\s*>','<script defer src="jan-catalog.js"></script>\n</body>',html,count=1,flags=re.I)
    if 'jan-inline-catalog.css' not in html:
        html=re.sub(r'</head\s*>','<link rel="stylesheet" href="jan-inline-catalog.css">\n</head>',html,count=1,flags=re.I)
    if 'jan-inline-catalog.js' not in html:
        html=re.sub(r'</body\s*>','<script defer src="jan-inline-catalog.js"></script>\n</body>',html,count=1,flags=re.I)
    # Load the homepage design before the more specific catalog overrides.
    if 'jan-premium.css' not in html:
        html=html.replace('<link rel="stylesheet" href="jan-inline-catalog.css">','<link rel="stylesheet" href="jan-premium.css">\n<link rel="stylesheet" href="jan-inline-catalog.css">',1)
        if 'jan-premium.css' not in html: html=re.sub(r'</head\s*>','<link rel="stylesheet" href="jan-premium.css">\n</head>',html,count=1,flags=re.I)
    if 'jan-premium.js' not in html:
        html=re.sub(r'</body\s*>','<script defer src="jan-premium.js"></script>\n</body>',html,count=1,flags=re.I)
    marker='/* JAN INLINE PHOTO HOOK */'
    if marker not in js:
        js=re.sub(r'(function\s+createPhoto\s*\(\s*scheme\s*\)\s*\{)',r'\1\n        '+marker+'\n        if (typeof window.JanInlinePhoto === "function") return window.JanInlinePhoto(scheme);',js,count=1)
    files={page:html.encode(),catalog:js.encode()}
    for name in ('jan-inline-catalog.css','jan-inline-catalog.js','scheme-image-map.json','jan-premium.css','jan-premium.js'):
        source=PACKAGE/name
        if not source.is_file():sys.exit('Missing package file '+name+'. Extract entire ZIP first. No files changed.')
        if name=='scheme-image-map.json' and (root/name).exists():continue
        files[root/name]=source.read_bytes()
    assets=list((PACKAGE/'assets'/'jan-catalog').glob('*.webp'))
    if len(assets)!=13:sys.exit('Missing bundled category images. Extract entire ZIP first. No files changed.')
    for p in assets:files[root/'assets'/'jan-catalog'/p.name]=p.read_bytes()
    for p in (PACKAGE/'assets'/'jan-premium').iterdir():
        if p.is_file(): files[root/'assets'/'jan-premium'/p.name]=p.read_bytes()
    files={p:v for p,v in files.items() if not p.is_file() or p.read_bytes()!=v}
    if not files:print('Already installed. Refresh browser.');return
    backup=root/('.jan-inline-backup-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    backup.mkdir()
    existing=set()
    for p in files:
        if p.exists():
            existing.add(p); b=backup/p.relative_to(root); b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,b)
    done=[]
    try:
        for p,v in files.items():
            p.parent.mkdir(parents=True,exist_ok=True);done.append(p);p.write_bytes(v)
    except Exception:
        for p in reversed(done):
            if p in existing:shutil.copy2(backup/p.relative_to(root),p)
            else:p.unlink(missing_ok=True)
        raise
    print('SUCCESS: Premium homepage and same-page schemes installed in',root)
    print('Backup:',backup)
    print('Keep Flask running, open index.html via Live Server, Ctrl+F5. Click View All Schemes.')
if __name__=='__main__': main()
