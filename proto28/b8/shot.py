# python3 b8/shot.py 番号…（0=ヘッドスパ 1=雨 …）→ /tmp/b8/k番号.png（本の所だけ）
import subprocess,time,os,sys
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/b8',exist_ok=True)
a=subprocess.Popen(['python3','-m','http.server','8775','-d','site8'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':800},device_scale_factor=2);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and er.append(m.text[:200]));pg.on('response',lambda r:r.status>=400 and er.append(str(r.status)+' '+r.url[-40:]))
    pg.goto('http://127.0.0.1:8775/index.html');pg.wait_for_timeout(2600)
    bb=pg.evaluate("(()=>{const r=document.querySelector('#scene').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    for k in [a for a in sys.argv[1:] if a!='full']:
        pg.evaluate(f"window.__go({k})");pg.wait_for_timeout(900);pg.screenshot(path=f'/tmp/b8/k{k}.png',clip=dict(x=bb[0],y=bb[1],width=bb[2],height=bb[3]))
    if 'full' in sys.argv:pg.screenshot(path='/tmp/b8/full.png',full_page=True)
    print(er[:5],pg.evaluate('document.documentElement.scrollWidth'));b.close()
finally:a.terminate()
