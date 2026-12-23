import os
from playwright.sync_api import sync_playwright
from PIL import Image
out='/tmp/t29/p28';os.makedirs(out,exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':780},device_scale_factor=2);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('console',lambda m:m.type=='error' and errs.append(m.text[:200]))
    pg.goto('file://'+os.getcwd()+'/site/index.html');pg.wait_for_timeout(900)
    S=lambda n:pg.screenshot(path=f'{out}/{n}.png')
    S('a1')
    pg.mouse.move(300,400);pg.mouse.down();pg.mouse.move(280,402,steps=3);pg.mouse.move(180,404,steps=6);pg.wait_for_timeout(120);S('a2');pg.mouse.up();pg.wait_for_timeout(700);S('a3')
    print('fan sub',pg.inner_text('#fSub'))
    pg.click('#fNext');pg.wait_for_timeout(600);pg.click('#fNext');pg.wait_for_timeout(600);print('fan sub',pg.inner_text('#fSub'));S('a4')
    # はしのカードをタップ
    pg.mouse.click(30,330);pg.wait_for_timeout(600);print('after side tap',pg.inner_text('#fSub'))
    pg.click('#tab2');pg.wait_for_timeout(400);S('b1')
    pg.mouse.click(200,400);pg.wait_for_timeout(350);S('b2');pg.wait_for_timeout(700);S('b3');print('pos',pg.inner_text('#bPos'))
    pg.mouse.move(320,420);pg.mouse.down();pg.mouse.move(300,421,steps=3);pg.mouse.move(210,423,steps=6);pg.wait_for_timeout(150);S('b4');pg.mouse.move(120,424,steps=4);pg.mouse.up();pg.wait_for_timeout(900);S('b5');print('pos',pg.inner_text('#bPos'))
    # 右へスワイプでもどる
    pg.mouse.move(120,420);pg.mouse.down();pg.mouse.move(140,421,steps=3);pg.mouse.move(300,423,steps=8);pg.mouse.up();pg.wait_for_timeout(900);print('pos back',pg.inner_text('#bPos'))
    for _ in range(9):pg.click('#bNext');pg.wait_for_timeout(760)
    print('pos end',pg.inner_text('#bPos'),pg.is_disabled('#bNext'));S('b6')
    pg.click('#bClose');pg.wait_for_timeout(900);print('pos closed',pg.inner_text('#bPos'));S('b7')
    print('h',pg.evaluate("[document.documentElement.scrollHeight,document.documentElement.scrollWidth]"),errs);b.close()
def sheet(names,fn):
    ims=[Image.open(f'{out}/{n}.png').convert('RGB') for n in names];s=Image.new('RGB',(sum(i.width for i in ims)+24*(len(ims)+1),ims[0].height+48),(233,231,226));x=24
    for i in ims:s.paste(i,(x,24));x+=i.width+24
    s=s.resize((s.width//2,s.height//2),Image.LANCZOS);s.save(fn);print(s.size)
sheet(['a1','a2','a4'],'/tmp/t29/p28/fan.png');sheet(['b1','b2','b3','b4'],'/tmp/t29/p28/book.png')
