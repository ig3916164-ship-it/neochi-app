import subprocess,time
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8758','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':393,'height':852});er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]));pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8758/index.html');pg.wait_for_timeout(3500);pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove())")
    J="""(to)=>new Promise(res=>{const B=t=>document.querySelector(`nav.tabs button[data-tab=${t}]`),old=document.querySelector('nav.tabs button[aria-current=page]'),g=document.querySelector('.navglow'),st=()=>({oldCol:getComputedStyle(old).color,oldSvg:getComputedStyle(old.querySelector('svg')).stroke,glowOp:getComputedStyle(g).opacity,glowX:Math.round(g.getBoundingClientRect().left),cur:curTab});
      const o=[['前',st()]];B(to).click();o.push(['直後',st()]);requestAnimationFrame(()=>{o.push(['1コマ目',st()]);requestAnimationFrame(()=>requestAnimationFrame(()=>{o.push(['3コマ目',st()]);setTimeout(()=>{o.push(['0.6秒後',st()]);res(o)},600)}))})})"""
    for to in('sound','me','recipe','home'):
        r=pg.evaluate(J,to);print('→',to);[print('  ',k,v) for k,v in r]
    print(pg.evaluate("[curTab,document.querySelector('nav.tabs button[aria-current=page]').dataset.tab]"),er);br.close()
finally:a.terminate()
