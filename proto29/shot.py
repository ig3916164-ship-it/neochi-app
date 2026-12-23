import os
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
out='/tmp/t29/p29';os.makedirs(out,exist_ok=True)
K=[('none','えらぶ前'),('sleep','早く眠る'),('relax','リラックス'),('calm','不安をほどく'),('stress','ストレス解消'),('think','考えごとが止まらない'),('lonely','さみしい夜'),('wake','夜中に目がさめた'),('nap','ちょっとお昼寝'),('focus','集中')]
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':700},device_scale_factor=3);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('console',lambda m:m.type=='error' and errs.append(m.text[:200]))
    pg.goto('file://'+os.getcwd()+'/site/index.html');pg.wait_for_timeout(1500)
    pg.screenshot(path=f'{out}/full_none.png')
    clip={'x':8,'y':0,'width':100,'height':100}
    def orb(n):
        r=pg.evaluate("(()=>{const b=document.querySelector('#orbw').getBoundingClientRect();return [b.left,b.top]})()");pg.screenshot(path=f'{out}/o_{n}.png',clip={'x':r[0]-14,'y':r[1]-16,'width':100,'height':104})
    orb('none')
    for k,_ in K[1:]:
        pg.click(f'#chips button[data-k="{k}"]',force=True);pg.wait_for_timeout(1500);orb(k)
        if k in('sleep','relax'):pg.screenshot(path=f'{out}/full_{k}.png')
        if k=='stress':pg.wait_for_timeout(900);orb('stress2')
        if k=='wake':pg.wait_for_timeout(1300);orb('wake2')
    print(pg.evaluate("({m:document.querySelector('#orbw').dataset.m,on:document.querySelector('#pw').classList.contains('on'),cards:document.querySelectorAll('.cd').length,w:document.documentElement.scrollWidth,c2:getComputedStyle(document.querySelector('#mood')).getPropertyValue('--c2')})"))
    pg.click('#chips button[data-k="focus"]',force=True);pg.wait_for_timeout(900);print('off',pg.evaluate("[document.querySelector('#orbw').dataset.m,document.querySelector('#pw').classList.contains('on')]"),errs);b.close()
f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',30)
names=[('none','えらぶ前'),('sleep','早く眠る'),('relax','リラックス'),('calm','不安をほどく'),('stress','ストレス解消①'),('stress2','ストレス解消②'),('think','考えごと'),('lonely','さみしい夜'),('wake','目がさめた①'),('wake2','目がさめた②'),('nap','お昼寝'),('focus','集中')]
W=300;s=Image.new('RGB',(6*W+7*16,2*(312+56)+16),(20,24,42));d=ImageDraw.Draw(s)
for i,(k,l) in enumerate(names):
    im=Image.open(f'{out}/o_{k}.png').convert('RGB');x=16+(i%6)*(W+16);y=16+(i//6)*(312+56);s.paste(im,(x,y));d.text((x+8,y+314),l,font=f,fill=(230,222,160))
s=s.resize((s.width//2,s.height//2),Image.LANCZOS);s.save(f'{out}/faces.png');print(s.size)
ims=[Image.open(f'{out}/full_{k}.png').convert('RGB').crop((0,0,1170,1500)) for k in ('none','sleep','relax')];t=Image.new('RGB',(3*1170+4*30,1560),(233,231,226))
for i,im in enumerate(ims):t.paste(im,(30+i*1200,30))
t=t.resize((t.width//3,t.height//3),Image.LANCZOS);t.save(f'{out}/full.png');print(t.size)
