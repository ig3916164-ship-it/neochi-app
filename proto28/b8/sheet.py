# 16レシピぶんを1枚に並べて確認： python3 b8/sheet.py → /tmp/b8/all.png。めくりと表示のエラーも見る
import subprocess,time,os
from playwright.sync_api import sync_playwright
from PIL import Image
os.makedirs('/tmp/b8',exist_ok=True)
a=subprocess.Popen(['python3','-m','http.server','8776','-d','site8'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':800},device_scale_factor=2);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and er.append(m.text[:200]));pg.on('response',lambda r:r.status>=400 and er.append(str(r.status)+' '+r.url[-40:]))
    pg.goto('http://127.0.0.1:8776/index.html');pg.wait_for_timeout(2600)
    bb=pg.evaluate("(()=>{const r=document.querySelector('#scene').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()");I=[];N=pg.evaluate('R.length')
    for k in range(N):
        pg.evaluate(f"window.__go({k})");pg.wait_for_timeout(1500);pg.screenshot(path=f'/tmp/b8/a{k}.png',clip=dict(x=bb[0],y=bb[1],width=bb[2],height=bb[3]));I.append(Image.open(f'/tmp/b8/a{k}.png').convert('RGB'))
    pg.evaluate("window.__go(0)");names=[]
    for k in range(3):
        pg.click('#bNext');pg.wait_for_timeout(3400);names.append(pg.inner_text('#bPos')+' '+pg.inner_text('#bName'))
    pg.click('#bPrev');pg.wait_for_timeout(3400);names.append(pg.inner_text('#bPos')+' '+pg.inner_text('#bName'))
    print(names,er[:5],pg.evaluate('document.documentElement.scrollWidth'));b.close()
finally:a.terminate()
w,h=I[0].size;w2,h2=w//2,h//2;s=Image.new('RGB',(w2*4,h2*4))
for k,i in enumerate(I):s.paste(i.resize((w2,h2)),(k%4*w2,k//4*h2))
s.save('/tmp/b8/all.png');print(s.size)
