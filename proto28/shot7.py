import subprocess,time,os
from playwright.sync_api import sync_playwright
from PIL import Image
a=subprocess.Popen(['python3','-m','http.server','8771','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':800},device_scale_factor=2);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and er.append(m.text[:200]))
    pg.goto('http://127.0.0.1:8771/index.html');pg.wait_for_timeout(3200);pg.screenshot(path='/tmp/t31/bk0.png')
    # めくりの途中を、決まった位置で止めて撮る
    fr=[]
    for q in (.06,.14,.24,.36,.48,.6,.72,.84,.93):
        pg.evaluate(f"window.__tq({q},1)");pg.wait_for_timeout(60);f=f'/tmp/t31/q{int(q*100)}.png';pg.screenshot(path=f,clip=dict(x=0,y=150,width=390,height=250));fr.append(f)
    for q in (.2,.5,.8):
        pg.evaluate(f"window.__tq({q},-1)");pg.wait_for_timeout(60);f=f'/tmp/t31/r{int(q*100)}.png';pg.screenshot(path=f,clip=dict(x=0,y=150,width=390,height=250));fr.append(f)
    pg.evaluate("window.__tq(null,1)");t0=time.time();pg.click('#bNext');pg.wait_for_timeout(3400);print(pg.inner_text('#bPos'),pg.inner_text('#bName'));pg.screenshot(path='/tmp/t31/bk1.png')
    n=pg.evaluate("new Promise(r=>{let n=0,t0=performance.now();document.querySelector('#bNext').click();const f=()=>{n++;performance.now()-t0<1500?requestAnimationFrame(f):r(n)};requestAnimationFrame(f)})");print('1.5秒のコマ数',n)
    pg.wait_for_timeout(2500);pg.click('[data-cm=c0]');pg.wait_for_timeout(300);pg.screenshot(path='/tmp/t31/bk2.png');pg.click('[data-cm=t0]');pg.click('#bPrev');pg.wait_for_timeout(600);pg.screenshot(path='/tmp/t31/bk3.png');pg.wait_for_timeout(2600);print(er,pg.evaluate('document.documentElement.scrollWidth'));b.close()
finally:a.terminate()
I=[Image.open(f).convert('RGB') for f in fr];w,h=I[0].size;s=Image.new('RGB',((w+8)*3,(h+8)*4),(90,0,90))
for k,i in enumerate(I):s.paste(i,(k%3*(w+8),k//3*(h+8)))
s.resize((s.width*2//3,s.height*2//3)).save('/tmp/t31/turn.png')
J=[Image.open(f'/tmp/t31/bk{k}.png').convert('RGB') for k in(0,1,2)];s=Image.new('RGB',(780*3+20,1600));[s.paste(j,(k*790,0)) for k,j in enumerate(J)];s.resize((s.width//2,800)).save('/tmp/t31/bk.png')
