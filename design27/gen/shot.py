# 手元で見え方を確かめる：node render.js で直したHTMLを開いて、画像にする。あふれ（下が切れていないか）も調べる
# 使い方: python3 shot.py Name[:stateJSON] ...   →  /tmp/t29/<Name>[-n].png
import sys,json,os,subprocess,re
from playwright.sync_api import sync_playwright
G=os.path.dirname(os.path.abspath(__file__));P=os.path.join(G,'..','project');A=json.load(open(os.path.join(G,'assets.json')));R={v:k for k,v in A.items()}
WWW='/home/claude/neochi-app/www/'
def local(k):
    for d in ('img/cd/','img/cv/','scn/'):
        if os.path.exists(WWW+d+k+'.jpg'):return WWW+d+k+'.jpg'
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':430,'height':900},device_scale_factor=2)
    def blob(route):
        k=R.get(route.request.url.rsplit('/',1)[1]);p=k and local(k)
        route.fulfill(path=p,content_type='image/jpeg') if p else route.abort()
    pg.route('**/_blob/*',blob)
    seen={}
    for arg in sys.argv[1:]:
        name,_,st=arg.partition(':');n=seen.get(name,0);seen[name]=n+1
        html=f'/tmp/t29/{name}{"-%d"%n if n else ""}.html'
        r=subprocess.run(['node',os.path.join(G,'render.js'),os.path.join(P,name+'.dc.html'),html]+([st] if st else []),capture_output=True,text=True)
        if r.returncode:print(name,'ERR',r.stderr[-400:]);continue
        pg.goto('file://'+html);pg.wait_for_timeout(350)
        info=pg.evaluate('''()=>{const r=document.body.firstElementChild,h=r.offsetHeight,cs=getComputedStyle(r);
          const pb=parseFloat(cs.paddingBottom);let bottom=0;for(const e of r.children){const b=e.getBoundingClientRect();if(b.height)bottom=Math.max(bottom,b.bottom)}
          const top=r.getBoundingClientRect().top;const wide=[...r.querySelectorAll('*')].filter(e=>!e.closest('.hs')&&e.getBoundingClientRect().right>391&&e.getBoundingClientRect().width>0).length;
          const small=[...r.querySelectorAll('button')].filter(e=>{const b=e.getBoundingClientRect();return b.height&&b.height<44&&!e.closest('[data-ok]')}).map(e=>Math.round(e.getBoundingClientRect().height)+':'+e.textContent.trim().slice(0,8));
          return {h,need:Math.round(bottom-top+pb),wide,small:small.slice(0,8)}}''')
        png=html[:-5]+'.png';pg.locator('body > *').first.screenshot(path=png)
        print(name,st or '',info,png)
    b.close()
