import subprocess,time,sys
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8795',sys.argv[1]],stderr=subprocess.DEVNULL);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);pg=cx.new_page();pg.on('pageerror',lambda e:print('E',lab,str(e)[:100],(e.stack or '')[:500]))
    lab='load';pg.goto('http://127.0.0.1:8795/index.html');pg.wait_for_timeout(2500)
    for t in('scene','home','sound','recipe','me','scene'):
        lab=t;pg.evaluate(f"document.querySelector('nav [data-tab=\"{t}\"]').click()");pg.wait_for_timeout(1500)
    lab='pager';pg.evaluate("openPager(LAND_ORD[0])");pg.wait_for_timeout(2500);pg.evaluate("closePager()");pg.wait_for_timeout(1500)
    lab='reload';pg.reload();pg.wait_for_timeout(3500);br.close()
finally:s.terminate()
