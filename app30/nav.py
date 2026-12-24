import subprocess,time
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8753','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);pg=br.new_page(viewport={'width':393,'height':852},device_scale_factor=2)
    pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8753/index.html');pg.wait_for_timeout(3500);pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove())")
    for sb in (34,0):
        pg.evaluate(f"document.documentElement.style.setProperty('--safe-b','{sb}px')")
        if sb==34:pg.evaluate("vcPlay('vc_sheepE')")
        pg.wait_for_timeout(1800)
        print(sb,pg.evaluate("(()=>{const r=q=>{const b=document.querySelector(q).getBoundingClientRect();return {左:b.left,右:innerWidth-b.right,下:innerHeight-b.bottom,上:b.top}};return {nav:r('nav.tabs'),mix:r('#mix')}})()"))
        if sb==34:pg.screenshot(path='/tmp/t31/nav.png',clip=dict(x=0,y=640,width=393,height=212))
    br.close()
finally:a.terminate()
