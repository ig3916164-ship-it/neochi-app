import subprocess,time,json
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/tmp/t30/srv.py','8743','/home/claude/neochi-app/www']);time.sleep(1)
JS="""()=>{const m={};document.getAnimations().forEach(an=>{const e=an.effect,t=e&&e.target;if(!t||an.playState!=='running')return;const kf=e.getKeyframes?e.getKeyframes():[];const props=[...new Set(kf.flatMap(k=>Object.keys(k)).filter(k=>!['offset','easing','composite','computedOffset'].includes(k)))].join(',');
  const pe=e.pseudoElement||'';const page=t.closest&&t.closest('.hsPage');const where=page?('page'+[...page.parentNode.children].indexOf(page)):(t.closest&&t.closest('nav')?'nav':t.closest&&t.closest('.sticky')?'sticky':(t.closest&&t.closest('.view')||{}).id||'other');
  const k=(an.animationName||'(transition)')+' | '+props+' | '+where+' | '+(t.className&&t.className.baseVal!==undefined?'svg:'+t.className.baseVal:String(t.className).slice(0,30))+pe+' | iter='+e.getComputedTiming().iterations;m[k]=(m[k]||0)+1});return Object.entries(m).sort((a,b)=>b[1]-a[1])}"""
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True);pg=cx.new_page()
    pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8743/index.html');pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove());go('sound')");pg.wait_for_timeout(5000)
    print('--- サウンド');[print('  ',n,k) for k,n in pg.evaluate(JS)]
    pg.evaluate("document.querySelector('.modes button[data-mode=music]').click()");pg.wait_for_timeout(2500)
    print('--- ミュージック');[print('  ',n,k) for k,n in pg.evaluate(JS)]
    pg.evaluate("document.querySelector('.modes button[data-mode=mix]').click()");pg.wait_for_timeout(2500)
    print('--- マイミックス');[print('  ',n,k) for k,n in pg.evaluate(JS)]
    br.close()
finally:a.terminate()
