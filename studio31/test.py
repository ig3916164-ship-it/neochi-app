import subprocess,time
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','-m','http.server','8761','-d','pub'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);g=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1.5);er=[];g.on('pageerror',lambda e:er.append(str(e)))
    g.goto('http://127.0.0.1:8761/index.html');g.wait_for_timeout(700);g.screenshot(path='/tmp/t31/s1.png');print(g.inner_text('#sync'),g.locator('.li').count(),g.inner_text('#fl').replace('\n',' '))
    g.click('[data-o=r_o0]');g.wait_for_timeout(300);g.screenshot(path='/tmp/t31/s2.png');g.click('[data-fix]');g.wait_for_timeout(200);print('直し後',g.locator('.st.gn').count(),g.inner_text('#cnt'))
    g.click('[data-pp="0"]');g.click('[data-add]');g.fill('#pq','耳');g.wait_for_timeout(200);g.screenshot(path='/tmp/t31/s3.png');g.locator('[data-pick]').first.click();g.click('[data-dc=採用]');g.click('[data-it]');g.wait_for_timeout(1500);print('再生',g.inner_text('[data-it]'),g.inner_text('#cnt'));g.screenshot(path='/tmp/t31/s4.png');g.click('[data-x]')
    print(g.locator('.li').first.inner_text().replace('\n',' | '));g.click('[data-t=m]');g.wait_for_timeout(200);g.screenshot(path='/tmp/t31/s5.png');g.click('[data-g=いまの気分]');g.locator('[data-pid]').first.click();g.wait_for_timeout(1200);print('mix',g.locator('.pl.on').count());g.click('[data-o=c_sleep4]');g.wait_for_timeout(200);g.locator('[data-vo="0"]').fill('80');g.screenshot(path='/tmp/t31/s6.png');g.click('[data-x]')
    g.click('[data-t=l]');g.click('[data-g=新しい提案]');g.wait_for_timeout(200);g.screenshot(path='/tmp/t31/s7.png');g.click('#new');g.wait_for_timeout(200);g.fill('#fn','テスト');g.click('[data-x]');print('追加',g.locator('.li').count(),g.inner_text('#list').replace('\n',' '))
    g.reload();g.wait_for_timeout(600);print('読み直し後',g.locator('.li').first.inner_text().replace('\n',' | '),er,g.evaluate('document.documentElement.scrollWidth'));b.close()
finally:a.terminate()
from PIL import Image
I=[Image.open(f'/tmp/t31/s{i}.png').convert('RGB') for i in range(1,8)];w,h=I[0].size;s=Image.new('RGB',((w+10)*4,(h+10)*2),(90,0,90))
for i,m in enumerate(I):s.paste(m,(i%4*(w+10),i//4*(h+10)))
s.resize((s.width*2//3,s.height*2//3)).save('/tmp/t31/studio.png')
