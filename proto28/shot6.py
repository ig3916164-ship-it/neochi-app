# ②（薄い茶色の絵本）の確認：開いた直後の飛び出し、できあがり、めくり、次の絵
import os
from playwright.sync_api import sync_playwright
from PIL import Image
out='/tmp/t29/p28c';os.makedirs(out,exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':780},device_scale_factor=2);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('console',lambda m:m.type=='error' and errs.append(m.text[:200]))
    pg.goto('file://'+os.getcwd()+'/site/index.html')
    S=lambda n:pg.screenshot(path=f'{out}/{n}.png')
    pg.wait_for_timeout(2600);pg.click('#tab2')
    for k,ms in enumerate([380,300,300,300,330,900]):pg.wait_for_timeout(ms);S(f'a{k}')
    print(pg.inner_text('#bPos'),'|',pg.inner_text('#bName'),'| tab2',pg.get_attribute('#tab2','aria-pressed'))
    pg.mouse.move(300,330);pg.mouse.down();pg.mouse.move(285,331,steps=3);pg.mouse.move(272,331,steps=2);pg.wait_for_timeout(120);S('m0');pg.mouse.move(195,333,steps=5);pg.wait_for_timeout(120);S('m1');pg.mouse.move(140,334,steps=4);pg.mouse.up();pg.wait_for_timeout(1100);S('m2');pg.wait_for_timeout(1900);S('m3');print(pg.inner_text('#bPos'),'|',pg.inner_text('#bName'))
    pg.click('#bPrev');pg.wait_for_timeout(3200);print(pg.inner_text('#bPos'),errs,pg.evaluate("[document.documentElement.scrollHeight,document.documentElement.scrollWidth]"));S('z');b.close()
def sheet(names,fn,crop=(0,200,780,860)):
    ims=[Image.open(f'{out}/{n}.png').convert('RGB').crop(crop) for n in names];s=Image.new('RGB',(sum(i.width for i in ims)+16*(len(ims)+1),ims[0].height+32),(233,231,226));x=16
    for i in ims:s.paste(i,(x,16));x+=i.width+16
    s=s.resize((s.width//2,s.height//2),Image.LANCZOS);s.save(fn);print(s.size)
sheet(['a0','a1','a2','a3'],f'{out}/s1.png');sheet(['a4','a5','m0','m2'],f'{out}/s2.png')
