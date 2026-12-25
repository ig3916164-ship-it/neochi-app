# 動きの確認：Eでまん中をタップ→ひらく→流す、Fではらう、Hを横に送る、Gを縦に送る
import subprocess,time
from playwright.sync_api import sync_playwright
from PIL import Image
a=subprocess.Popen(['python3','-m','http.server','8777','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and er.append(m.text[:200]))
    pg.goto('http://127.0.0.1:8777/index.html');pg.wait_for_timeout(900);fs=[]
    def shot(n):pg.screenshot(path=f'/tmp/sx{n}.png');fs.append(f'/tmp/sx{n}.png')
    pg.click('[data-k=E]');pg.wait_for_timeout(400);pg.evaluate("document.querySelector('#car').scrollTo({left:590})");pg.wait_for_timeout(700);shot('E1')
    pg.evaluate("(()=>{const c=[...document.querySelectorAll('#car .c')];const W=document.querySelector('#wrap').clientWidth;const m=c.find(z=>{const r=z.getBoundingClientRect();return r.left<W/2&&r.right>W/2});m.click()})()");pg.wait_for_timeout(250);shot('E2');pg.wait_for_timeout(600);shot('E3')
    print('det',pg.evaluate("[document.querySelector('#det').className,document.querySelector('#dn').textContent,document.querySelector('#dm').children.length]"))
    pg.click('#dgo');pg.wait_for_timeout(300);shot('E4');pg.click('#fx');pg.wait_for_timeout(200)
    pg.click('#thm [data-t=雨]');pg.wait_for_timeout(400);print('雨',pg.evaluate("document.querySelectorAll('#car .c').length"),pg.inner_text('#cnt'))
    pg.click('[data-k=F]');pg.wait_for_timeout(400);pg.mouse.move(195,300);pg.mouse.down();pg.mouse.move(120,300,steps=5);pg.wait_for_timeout(100);shot('F1');pg.mouse.move(60,300,steps=3);pg.mouse.up();pg.wait_for_timeout(700);shot('F2');print('F',pg.inner_text('#fn2'),pg.inner_text('#fc2'))
    pg.click('#fPrev');pg.wait_for_timeout(600);print('F prev',pg.inner_text('#fn2'));pg.click('#fNext');pg.wait_for_timeout(600);pg.click('#fNext');pg.wait_for_timeout(600);print('F next2',pg.inner_text('#fn2'))
    pg.click('[data-k=H]');pg.wait_for_timeout(400);pg.evaluate("document.querySelector('#car').scrollTo({left:560})");pg.wait_for_timeout(700);shot('H1');print('H',pg.inner_text('#hn2'),pg.inner_text('#cnt'))
    pg.click('[data-k=G]');pg.wait_for_timeout(400);pg.evaluate("document.querySelector('#vp').scrollTo({top:document.querySelector('#vp').clientHeight*2})");pg.wait_for_timeout(700);shot('G1')
    pg.click('[data-k=I]');pg.wait_for_timeout(400);shot('I1');pg.click('[data-d="1"]');pg.wait_for_timeout(800);shot('I2');pg.click('#db');pg.wait_for_timeout(600)
    pg.click('[data-k=L]');pg.wait_for_timeout(400);shot('L1')
    print(er[:6],pg.evaluate('document.documentElement.scrollWidth'));b.close()
finally:a.terminate()
I=[Image.open(f).convert('RGB') for f in fs];n=len(I);cols=6;rows=(n+cols-1)//cols;s=Image.new('RGB',(400*cols,854*rows),(60,0,60))
for k,i in enumerate(I):s.paste(i,(k%cols*400,k//cols*854))
s.resize((s.width*11//20,s.height*11//20)).save('/tmp/scui2.png');print(s.size,[f[-6:-4] for f in fs])
