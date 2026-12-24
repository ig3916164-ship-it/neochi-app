import subprocess,time
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8751','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);pg=br.new_page(viewport={'width':390,'height':844},has_touch=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8751/index.html');pg.wait_for_timeout(3500);pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove())")
    st=lambda:pg.evaluate("({vp:!!VP,run:VP&&VP.run,bgm:bgmId,bar:getComputedStyle(document.getElementById('mix')).display,r:(r=>[r.x,r.y,r.width,r.height].map(Math.round))(document.getElementById('mix').getBoundingClientRect())})")
    pg.evaluate("vcPlay('vc_sheepE')");pg.wait_for_timeout(5000);print('再生中',st())
    r=st()['r'];x=r[0]+r[2]*.6;y=r[1]+r[3]/2
    print('当たり',pg.evaluate(f"(e=>e&&(e.id+'|'+e.className+'|'+!!e.closest('#mix')))(document.elementFromPoint({x},{y}))"))
    pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x-60,y,steps=4);pg.mouse.move(x-170,y,steps=5);pg.mouse.up();pg.wait_for_timeout(2500);print('スワイプ後',st(),pg.evaluate("document.getElementById('mix').className"))
    # タイマーで止まったあと、羊が残るか
    pg.evaluate("vcPlay('vc_sheepE')");pg.wait_for_timeout(4000);pg.evaluate("setTimer(.05)");pg.wait_for_timeout(6000);print('タイマー終了後',st(),'音量',pg.evaluate("sleepGain.gain.value"))
    print(errs[:3]);br.close()
finally:a.terminate()
