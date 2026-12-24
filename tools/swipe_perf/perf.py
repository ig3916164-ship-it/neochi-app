# サウンドの横スワイプ中に、メインの処理がどこで詰まるかを測る（CPUを4倍おそくして、指のスワイプをまねる）
import subprocess,time,json,sys
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/tmp/t30/srv.py','8741','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True);pg=cx.new_page()
    pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8741/index.html');pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove());go('sound')");pg.wait_for_timeout(5000)
    cdp=cx.new_cdp_session(pg);cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
    pg.evaluate("""()=>{window.__fr=[];window.__lt=[];let last=performance.now();const f=t=>{window.__fr.push(+(t-last).toFixed(1));last=t;requestAnimationFrame(f)};requestAnimationFrame(f);
      try{new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__lt.push([Math.round(e.startTime),Math.round(e.duration)]))).observe({entryTypes:['longtask']})}catch(e){}
      const P=document.getElementById('hsPager');window.__sc=[];P.addEventListener('scroll',()=>window.__sc.push([Math.round(performance.now()),Math.round(P.scrollLeft)]),{passive:true})}""")
    def swipe(dist,label):
        pg.evaluate("window.__fr.length=0;window.__lt.length=0;window.__sc.length=0;window.__t0=performance.now()")
        x0=330 if dist<0 else 60;N=14
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':500}]})
        for i in range(1,N+1):
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+dist*i/N,'y':500}]});time.sleep(.016)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        pg.wait_for_timeout(1500)
        r=pg.evaluate("({fr:window.__fr.slice(),lt:window.__lt.map(x=>[x[0]-Math.round(window.__t0),x[1]]),n:window.__sc.length,mode:mode,t:Math.round(performance.now()-window.__t0)})")
        fr=r['fr'];bad=[x for x in fr if x>25]
        print(label,'mode→',r['mode'],'frames',len(fr),'遅いコマ(>25ms)',len(bad),[x for x in fr if x>25],'長い処理',r['lt'],'scroll events',r['n'])
    swipe(-270,'サウンド→ミュージック');swipe(-270,'ミュージック→マイミックス');swipe(270,'マイミックス→ミュージック');swipe(270,'ミュージック→サウンド');swipe(-270,'サウンド→ミュージック(2回目)')
    br.close()
finally:a.terminate()
