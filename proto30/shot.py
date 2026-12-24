from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1.5);er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto('file:///home/claude/work/proto30/site/index.html');g.wait_for_timeout(700);ims=[]
    for k in ['none','sleep','stress','lonely','think','focus']:
        g.evaluate(f"__set('{k}')");g.wait_for_timeout(1900);im=[]
        for c in 'abcd':
            f=f'/tmp/t31/x_{c}.png';g.locator(f'.opt.{c} .sc').screenshot(path=f);im.append(Image.open(f).convert('RGB').copy())
        ims.append(im)
    print(er,g.evaluate('document.documentElement.scrollWidth'));g.evaluate("__set('sleep')");g.wait_for_timeout(1800);g.screenshot(path='/tmp/t31/page.png',full_page=True);b.close()
W=ims[0][0].width;H=sum(i.height for i in ims[0])+40;s=Image.new('RGB',((W+12)*3,(H+10)*2),(60,0,60))
for n,im in enumerate(ims):
    y=n//3*(H+10)
    for i in im:s.paste(i,(n%3*(W+12),y));y+=i.height+10
s.save('/tmp/t31/x.png')
