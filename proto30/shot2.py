from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto('file:///home/claude/work/proto30/site/index.html');g.wait_for_timeout(900);ims=[]
    for k in ['none','sleep','relax','calm','stress','think','lonely','wake','focus']:
        g.evaluate(f"__set('{k}')");g.wait_for_timeout(2100);im=[]
        for c in 'rs':
            q=g.locator(f'.opt.{c} .sc').bounding_box();f=f'/tmp/t31/x_{c}.png';g.screenshot(path=f,clip=dict(x=210,y=q['y'],width=180,height=q['height']));im.append(Image.open(f).convert('RGB').copy())
        ims.append(im)
    print(er,g.evaluate('document.documentElement.scrollWidth'));g.evaluate("__set('lonely')");g.wait_for_timeout(2000);g.evaluate("[...document.getElementById('V1').shadowRoot.querySelectorAll('[data-k=sleep]')][0].click()");g.wait_for_timeout(1900);g.screenshot(path='/tmp/t31/page.png',full_page=True);b.close()
w,h=ims[0][0].size;s=Image.new('RGB',((w+8)*3,(2*h+20)*3),(90,0,90))
for n,im in enumerate(ims):
    for j,i in enumerate(im):s.paste(i,(n%3*(w+8),n//3*(2*h+20)+j*(h+4)))
s.save('/tmp/t31/x.png');print(s.size)
