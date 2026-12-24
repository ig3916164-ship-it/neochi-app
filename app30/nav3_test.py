import subprocess,time
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8759','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':393,'height':852});er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]));pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8759/index.html');pg.wait_for_timeout(3500);pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove())")
    pg.click('nav.tabs button[data-tab=recipe]');pg.wait_for_timeout(900)
    r=pg.evaluate("""()=>new Promise(res=>{const ic=document.querySelector('nav.tabs button.center .ic'),s=()=>getComputedStyle(ic).boxShadow.slice(-60);const o=[s()];document.querySelector('nav.tabs button[data-tab=scene]').click();o.push(s());requestAnimationFrame(()=>{o.push(s());setTimeout(()=>{o.push(s(),curTab);res(o)},700)})})""")
    for x in r:print(' ',x)
    # すばやく2回タップ
    pg.evaluate("document.querySelector('nav.tabs button[data-tab=home]').click();document.querySelector('nav.tabs button[data-tab=me]').click()");pg.wait_for_timeout(900)
    print(pg.evaluate("[curTab,document.querySelector('nav.tabs button[aria-current=page]').dataset.tab,document.querySelectorAll('nav.tabs button[aria-current=page]').length,document.querySelector('.view.on').id,Math.round(document.querySelector('.navglow').getBoundingClientRect().left)]"),er)
    pg.screenshot(path='/tmp/nav3.png',clip={'x':0,'y':740,'width':393,'height':112});br.close()
finally:a.terminate()
