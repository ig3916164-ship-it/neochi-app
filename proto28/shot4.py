import os,sys
from playwright.sync_api import sync_playwright
from PIL import Image
out='/tmp/t29/p28b';os.makedirs(out,exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':780},device_scale_factor=2);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('console',lambda m:m.type=='error' and errs.append(m.text[:200]))
    pg.goto('file://'+os.getcwd()+'/site/index.html');pg.wait_for_timeout(1200);pg.click('#tab2');pg.wait_for_timeout(600)
    S=lambda n:pg.screenshot(path=f'{out}/{n}.png')
    S('c1');pg.mouse.click(200,330);pg.wait_for_timeout(420);S("c2");pg.wait_for_timeout(420);S("c2b");pg.wait_for_timeout(2200);S("c3");print(pg.inner_text('#bPos'),'|',pg.inner_text('#bName'))
    pg.mouse.move(300,330);pg.mouse.down();pg.mouse.move(285,331,steps=3);pg.mouse.move(250,332,steps=3);pg.wait_for_timeout(150);S('c4');pg.mouse.move(195,333,steps=5);pg.wait_for_timeout(150);S('c5');pg.mouse.move(140,334,steps=4);pg.wait_for_timeout(100);S('c6');pg.mouse.up();pg.wait_for_timeout(1900);S('c7');print(pg.inner_text('#bPos'),'|',pg.inner_text('#bName'))
    pg.click('#bNext');pg.wait_for_timeout(2500);print(pg.inner_text('#bPos'));pg.click('#bPrev');pg.wait_for_timeout(600);S('c8');pg.wait_for_timeout(2200);print(pg.inner_text('#bPos'))
    pg.mouse.move(100,330);pg.mouse.down();pg.mouse.move(120,331,steps=3);pg.mouse.move(300,333,steps=8);pg.mouse.up();pg.wait_for_timeout(2500);print('back',pg.inner_text('#bPos'))
    pg.mouse.move(300,330);pg.mouse.down();pg.mouse.move(280,331,steps=3);pg.mouse.move(270,331,steps=3);pg.wait_for_timeout(300);pg.mouse.up();pg.wait_for_timeout(1000);print('cancel',pg.inner_text('#bPos'))
    S('c9');pg.click('#bClose');pg.wait_for_timeout(700);S('c9b');pg.wait_for_timeout(1500);S('c10');print('closed',pg.inner_text('#bPos'),errs,pg.evaluate("[document.documentElement.scrollHeight,document.documentElement.scrollWidth]"));b.close()
def sheet(names,fn,crop=(0,150,780,1000)):
    ims=[Image.open(f'{out}/{n}.png').convert('RGB').crop(crop) for n in names];s=Image.new('RGB',(sum(i.width for i in ims)+16*(len(ims)+1),ims[0].height+32),(233,231,226));x=16
    for i in ims:s.paste(i,(x,16));x+=i.width+16
    s=s.resize((s.width//2,s.height//2),Image.LANCZOS);s.save(fn);print(s.size)
sheet(['c1','c2','c2b','c3'],f'{out}/pb1.png');sheet(['c4','c5','c6','c7'],f'{out}/pb2.png')
