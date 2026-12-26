# アプリの各画面を撮る： python3 shots.py <wwwのフォルダ> <出す場所> [画面…]
import subprocess,time,sys,os
from playwright.sync_api import sync_playwright
W,O=sys.argv[1],sys.argv[2];os.makedirs(O,exist_ok=True);PT='8791'
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py',PT,W]);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=1);er=[];pg.on('pageerror',lambda e:er.append('E:'+str(e)[:300]));pg.on('console',lambda m:m.type=='error' and er.append('C:'+m.text[:200]))
    pg.goto(f'http://127.0.0.1:{PT}/index.html');pg.wait_for_timeout(2500)
    def ok():pg.evaluate("[...document.querySelectorAll('button')].filter(b=>/^(わかりました|とばす|スキップ|はじめる)$/.test(b.innerText.trim())).forEach(b=>b.click())")
    ok();pg.wait_for_timeout(500);pg.screenshot(path=O+'/home.png')
    for t in ('sound','recipe','scene','me'):
        pg.evaluate(f"document.querySelector('nav [data-tab=\"{t}\"]').click()");pg.wait_for_timeout(1500);ok();pg.wait_for_timeout(700);pg.screenshot(path=f'{O}/{t}.png')
    print('err',er[:10]);br.close()
finally:s.terminate()
