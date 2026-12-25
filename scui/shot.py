import subprocess,time
from playwright.sync_api import sync_playwright
from PIL import Image
a=subprocess.Popen(['python3','-m','http.server','8777','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('response',lambda r:r.status>=400 and er.append(str(r.status)+' '+r.url[-30:]))
    pg.goto('http://127.0.0.1:8777/index.html');pg.wait_for_timeout(900);fs=[]
    for k in 'ABCD':
        pg.click(f'[data-k={k}]');pg.wait_for_timeout(500);pg.screenshot(path=f'/tmp/sc{k}.png');fs.append(f'/tmp/sc{k}.png')
    pg.click('[data-f="3"]');pg.wait_for_timeout(300);pg.click('#hgo');pg.wait_for_timeout(300);pg.screenshot(path='/tmp/scF.png');fs.append('/tmp/scF.png')
    print(er,pg.evaluate('document.documentElement.scrollWidth'));b.close()
finally:a.terminate()
I=[Image.open(f).convert('RGB') for f in fs];s=Image.new('RGB',(390*5+40,844),(60,0,60))
for k,i in enumerate(I):s.paste(i,(k*400,0))
s.resize((s.width*2//3,844*2//3)).save('/tmp/scui.png')
