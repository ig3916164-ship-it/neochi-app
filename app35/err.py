import subprocess,time,sys
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8795',sys.argv[1]],stderr=subprocess.DEVNULL);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':390,'height':844});pg.on('pageerror',lambda e:print('E',str(e)[:200],(e.stack or '')[:400]));pg.on('console',lambda m:m.type!='log' and 'ERR_' not in m.text and print(m.type,m.text[:160]))
    pg.goto('http://127.0.0.1:8795/index.html');pg.wait_for_timeout(2500);br.close()
finally:s.terminate()
