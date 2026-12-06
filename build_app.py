"""Make the installable app's index.html from the claude.ai page (../cmad-mcq/index.html).

Run:  python3 build_app.py
It adds the home-screen / offline bits, copies questions.json, and bumps the offline cache
version in sw.js so phones fetch the new files. Then commit and push to publish.
"""
import pathlib, re, shutil

HERE = pathlib.Path(__file__).parent
SRC = HERE.parent / 'cmad-mcq'
page = (SRC / 'index.html').read_text()

HEAD = '''<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#2c4d93">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="MCQ Drill">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/icon-180.png">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">'''

CSS = '''header .wrap{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:20px;padding-block:max(26px,calc(env(safe-area-inset-top,0px) + 14px)) 22px}
.wrap{padding-left:max(4vw,16px,env(safe-area-inset-left,0px));padding-right:max(4vw,16px,env(safe-area-inset-right,0px))}
main.wrap{padding-bottom:max(40px,env(safe-area-inset-bottom,0px))}
.tip{background:var(--hl);color:var(--hlink);font-size:14px}
.tip .wrap{display:flex;gap:12px;align-items:center;justify-content:space-between;padding-block:8px}
.tip button{all:unset;cursor:pointer;font-weight:600;min-width:44px;min-height:44px;display:grid;place-items:center}
.tip .ib{min-height:40px;padding:0 16px;border-radius:10px;background:var(--hlink);color:var(--hl)}
@media(hover:none){.keys{display:none}}'''

TIP = '''</div></header>
<div class="tip" id="tip" hidden><div class="wrap"><span id="tipText"></span><span style="display:flex;gap:6px;align-items:center"><button class="ib" id="installBtn" type="button" hidden>Install</button><button type="button" id="tipX" aria-label="Dismiss">✕</button></span></div></div>'''

JS = '''load();
// install tip and offline support
const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
let dismissed=false;try{dismissed=localStorage.getItem('mcq-tip')==='x'}catch(e){}
const ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
let deferred=null;
if(!standalone&&!dismissed&&ios){$('tipText').textContent='Install on iPhone: in Safari, tap the Share button, then “Add to Home Screen”. It then works offline like an app.';$('tip').hidden=false}
addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferred=e;if(standalone||dismissed)return;$('tipText').textContent='Install this as an app on your phone. It works offline.';$('installBtn').hidden=false;$('tip').hidden=false});
$('installBtn').addEventListener('click',async()=>{if(!deferred)return;deferred.prompt();try{await deferred.userChoice}catch(e){}deferred=null;$('tip').hidden=true});
$('tipX').addEventListener('click',()=>{$('tip').hidden=true;try{localStorage.setItem('mcq-tip','x')}catch(e){}});
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
}
</script>'''

REPL = [
    ('<meta name="viewport" content="width=device-width, initial-scale=1">', HEAD),
    ('header .wrap{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:20px;padding-block:26px 22px}', CSS),
    ('</div></header>', TIP),
    ('<span class="small" id="sync">Progress saved in this browser.</span>', '<span class="small" id="sync">Progress is saved on this device.</span>'),
    ('load();\n}\n</script>', JS),
]
for old, new in REPL:
    assert page.count(old) == 1, 'pattern not found once: ' + old[:60]
    page = page.replace(old, new)
(HERE / 'index.html').write_text(page)
shutil.copy(SRC / 'questions.json', HERE / 'questions.json')

sw = (HERE / 'sw.js').read_text()
m = re.search(r"mcq-drill-v(\d+)", sw)
sw = sw.replace(m.group(0), 'mcq-drill-v%d' % (int(m.group(1)) + 1))
(HERE / 'sw.js').write_text(sw)
print('built app; offline cache now', 'v%d' % (int(m.group(1)) + 1))
