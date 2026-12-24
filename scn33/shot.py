# いまのアプリのけしきシーンを1枚ずつ撮る（確認用）
import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
IDS=sys.argv[2].split(',') if len(sys.argv)>2 else ['fire','moon','rain','snow','plane','lunar','forest','cafe','drive','candle','storm','aurora','glass','puddle','kingyo','sunrise','tide','park','koi']
OUT=sys.argv[1] if len(sys.argv)>1 else 'now';WAIT=float(sys.argv[3]) if len(sys.argv)>3 else 4
a=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8761','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']);pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=2);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]));pg.on('console',lambda m:m.type=='error' and er.append('C:'+m.text[:160]));pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8761/index.html');pg.wait_for_timeout(3000)
    pg.evaluate("""()=>{document.querySelectorAll('.gd').forEach(x=>x.remove());const d=document.createElement('div');d.className='zen show';d.id='__t';d.style.cssText='position:fixed;inset:0;z-index:99999;background:#000;padding:0;margin:0;transform:none;opacity:1;display:block';const c=document.createElement('canvas');c.className='fsc';c.id='__c';c.style.cssText='position:absolute;inset:0;width:100%;height:100%;display:block';d.appendChild(c);document.body.appendChild(d)}""")
    for k in IDS:
        pg.evaluate("(k)=>{const c=document.getElementById('__c');c.dataset.sc=k;c._s=null;c._c=null;Z2.kick()}",k);pg.wait_for_timeout(int(WAIT*1000))
        pg.screenshot(path=f'{OUT}/{k}.png');print(k,flush=True)
    print(er[:8]);br.close()
finally:a.terminate()
