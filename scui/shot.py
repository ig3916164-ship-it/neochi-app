# 見せ方ごとに1枚ずつ撮って並べる： python3 shot.py [パターン…]
import subprocess,time,sys
from playwright.sync_api import sync_playwright
from PIL import Image
K=sys.argv[1:] or list('EFGHIJKL')
a=subprocess.Popen(['python3','-m','http.server','8777','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and er.append(m.text[:200]));pg.on('response',lambda r:r.status>=400 and er.append(str(r.status)+' '+r.url[-30:]))
    pg.goto('http://127.0.0.1:8777/index.html');pg.wait_for_timeout(900);fs=[]
    for k in K:
        pg.click(f'[data-k={k}]');pg.wait_for_timeout(600);pg.screenshot(path=f'/tmp/sc{k}.png');fs.append(f'/tmp/sc{k}.png')
    print(er[:6],pg.evaluate('document.documentElement.scrollWidth'));b.close()
finally:a.terminate()
I=[Image.open(f).convert('RGB') for f in fs];n=len(I);cols=min(4,n);rows=(n+cols-1)//cols;s=Image.new('RGB',(400*cols,854*rows),(60,0,60))
for k,i in enumerate(I):s.paste(i,(k%cols*400,k//cols*854))
s.resize((s.width*3//5,s.height*3//5)).save('/tmp/scui.png');print(s.size)
