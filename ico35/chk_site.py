import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8775','/home/claude/work/ico35/site']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':390,'height':780},device_scale_factor=1);er=[];pg.on('pageerror',lambda e:er.append('E:'+str(e)[:200]));pg.on('response',lambda r:r.status>=400 and er.append(str(r.status)+' '+r.url))
    pg.goto('http://127.0.0.1:8775/index.html');pg.wait_for_timeout(800);pg.screenshot(path='/tmp/site1.png')
    for k in ['now','B','C','A']:
        pg.click(f'#seg button[data-k="{k}"]');pg.wait_for_timeout(250);print(k,pg.evaluate("[document.getElementById('shot').getAttribute('src'),document.getElementById('shot').naturalWidth,document.getElementById('tg').disabled]"))
    pg.click('#tg');pg.wait_for_timeout(250);print('on',pg.evaluate("document.getElementById('shot').getAttribute('src')"));pg.click('#seg button[data-k="C"]');pg.wait_for_timeout(250);print(pg.evaluate("document.getElementById('shot').getAttribute('src')"))
    pg.screenshot(path='/tmp/site2.png');pg.evaluate("document.getElementById('grid').scrollIntoView()");pg.wait_for_timeout(500);pg.screenshot(path='/tmp/site3.png')
    print('幅',pg.evaluate('document.documentElement.scrollWidth'),'絵',pg.evaluate("[...document.querySelectorAll('#grid img')].filter(i=>i.naturalWidth>0).length"),er[:5]);br.close()
finally:s.terminate()
