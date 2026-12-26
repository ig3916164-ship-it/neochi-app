# アプリのサウンド一覧（いちばん上）を、iPhoneの大きさで撮る。上に見えているタイルの名前・アイコン名も出す
import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8774','/home/claude/neochi-app/www']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=2);er=[];pg.on('pageerror',lambda e:er.append('E:'+str(e)[:200]))
    pg.goto('http://127.0.0.1:8774/index.html');pg.wait_for_timeout(2500)
    print(pg.evaluate("[...document.querySelectorAll('nav [data-tab]')].map(b=>b.dataset.tab+':'+b.innerText.trim())"))
    pg.evaluate("document.querySelector('nav [data-tab=\"sound\"]')&&document.querySelector('nav [data-tab=\"sound\"]').click()");pg.wait_for_timeout(1500)
    pg.evaluate("[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='わかりました').forEach(b=>b.click())");pg.wait_for_timeout(900)
    pg.screenshot(path='app_sound.png')
    print('nav',pg.evaluate("(()=>{const r=document.querySelector('nav').getBoundingClientRect();return [r.top,r.bottom]})()"))
    open('tile0.html','w').write(pg.evaluate("document.querySelector('.tile').outerHTML"))
    info=pg.evaluate("""()=>{const o=[];document.querySelectorAll('.tile,[data-sid]').forEach(b=>{const r=b.getBoundingClientRect();if(r.width>0&&r.top<844&&r.bottom>0&&r.left>=0&&r.left<390)o.push({sid:b.dataset.sid||b.dataset.s||'',cls:b.className.slice(0,40),t:(b.innerText||'').trim().replace(/\\n/g,' ').slice(0,24),x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)})});return o}""")
    for i in info:print(i)
    print(er[:5]);br.close()
finally:s.terminate()
