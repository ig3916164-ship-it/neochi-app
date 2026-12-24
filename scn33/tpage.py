import subprocess,time,sys
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8773','/home/claude/work/scn33/page']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':780},device_scale_factor=1);er=[];pg.on('pageerror',lambda e:er.append('E:'+str(e)[:300]));pg.on('console',lambda m:'GL Driver' not in m.text and 'deprecated' not in m.text and er.append(m.text[:500]));pg.on('response',lambda r:r.status>=400 and er.append(str(r.status)+' '+r.url))
    pg.goto('http://127.0.0.1:8773/index.html');ids=pg.evaluate("[...Array(18)].map((_,i)=>i)")
    for id_,v in [x.split(':') for x in sys.argv[1:]]:
        pg.evaluate('([a,b])=>__go(a,b)',[id_,v]);pg.wait_for_timeout(5200);pg.screenshot(path=f'out/p_{id_}_{v}.png');print(id_,v,pg.evaluate("document.getElementById('wait').className"),flush=True)
    pg.click('#ng');pg.fill('#mm','テスト');pg.click('#ls');pg.wait_for_timeout(300);pg.screenshot(path='out/p_list.png');print(pg.evaluate('document.documentElement.scrollWidth'),er[:8]);br.close()
finally:s.terminate()
