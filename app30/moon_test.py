import subprocess,time
from playwright.sync_api import sync_playwright
from PIL import Image
a=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8752','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=2);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8752/index.html');pg.wait_for_timeout(3500);pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove())")
    ims=[]
    def shot(n):
        pg.evaluate("(()=>{const b=document.getElementById('condBox');scrollTo(0,b.getBoundingClientRect().top+scrollY-190)})()");pg.wait_for_timeout(400);pg.screenshot(path=f'/tmp/t31/m{n}.png',clip=dict(x=0,y=60,width=390,height=430));ims.append(f'/tmp/t31/m{n}.png')
    shot(0)
    for i,k in enumerate(['sleep','stress','lonely','think','focus']):
        pg.evaluate(f"document.querySelector('[data-cd={k}]').click()");pg.wait_for_timeout(2300);shot(i+1);print(k,pg.evaluate("[document.querySelector('.mface').dataset.eye,document.querySelectorAll('.mface').length]"))
    pg.evaluate("document.querySelector('[data-cd=focus]').click()");pg.wait_for_timeout(2500);print('とじた',pg.evaluate("[condSel,document.querySelector('.mface').dataset.eye,!!document.querySelector('.condrail')]"))
    pg.evaluate("go('sound')");pg.wait_for_timeout(800);print('ほかのタブ off',pg.evaluate("document.querySelector('.mface').closest('.mmsc').classList.contains('off')"));pg.evaluate("go('home')")
    print(errs[:4]);br.close()
finally:a.terminate()
s=Image.new('RGB',(3*400,2*440))
for i,p in enumerate(ims):s.paste(Image.open(p).convert('RGB').resize((390,430)),(i%3*400,i//3*440))
s.save('/tmp/t31/mood2.png')
