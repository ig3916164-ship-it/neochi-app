import subprocess,time,re
from playwright.sync_api import sync_playwright
from PIL import Image
M=re.search(r'M="""(.*?)"""',open('testdb.py').read(),re.S).group(1)
a=subprocess.Popen(['python3','-m','http.server','8763','-d','pub'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);g=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1.5);er=[];g.on('pageerror',lambda e:er.append(str(e)));g.add_init_script(M);g.goto('http://127.0.0.1:8763/');g.wait_for_timeout(800);n=[0]
    def sh():n[0]+=1;g.screenshot(path=f'/tmp/t31/v{n[0]}.png')
    sh();c=g.locator('[data-card=r_o0]');print(c.locator('.al button').all_inner_texts());c.locator('.al button').nth(1).click();g.wait_for_timeout(200);sh();c.locator('.pl').click();g.wait_for_timeout(1200);print('再生',c.locator('.pl.on').count(),c.locator('.ic.on').count());c.locator('[data-use]').click();g.wait_for_timeout(1200)
    print(c.locator('.al button').all_inner_texts(),g.evaluate('W'),c.locator('.tg').inner_text());c.locator('.ic').nth(1).click();g.wait_for_timeout(900);print('1音',c.locator('.ic.on').count());c.locator('[data-o]').click();g.wait_for_timeout(300);sh();g.locator('#abx').scroll_into_view_if_needed();g.wait_for_timeout(200);sh();g.locator('[data-us]').first.click();g.wait_for_timeout(900);g.click('[data-x]')
    g.click('[data-t=m]');g.wait_for_timeout(200);sh();g.click('[data-t=l]');g.wait_for_timeout(200);sh();g.click('[data-g=新しい提案]');g.wait_for_timeout(200);sh();g.click('[data-t=r]');g.click('[data-g=新しい提案]');g.wait_for_timeout(200);sh()
    print(er,g.evaluate('document.documentElement.scrollWidth'));g.set_viewport_size({'width':1100,'height':800});g.wait_for_timeout(200);g.screenshot(path='/tmp/t31/vw.png');b.close()
finally:a.terminate()
I=[Image.open(f'/tmp/t31/v{i}.png').convert('RGB') for i in range(1,9)];w,h=I[0].size;s=Image.new('RGB',((w+10)*4,(h+10)*2),(90,0,90))
for i,m in enumerate(I):s.paste(m,(i%4*(w+10),i//4*(h+10)))
s.resize((s.width*7//10,s.height*7//10)).save('/tmp/t31/studio.png')
