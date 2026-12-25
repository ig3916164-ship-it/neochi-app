# 使い方： python3 tst5.py plane:X3@160 plane:X3@175 deep:W@40 … [n=2 dpr=2]  → out/<id><種類>_<時刻>.png （時刻を直接指定。早い）
import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
A=[a for a in sys.argv[1:] if '=' not in a];K=dict(a.split('=') for a in sys.argv[1:] if '=' in a);n=int(K.get('n',2));dt=float(K.get('dt',1/30));dpr=float(K.get('dpr',2))
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8771','/home/claude/work/scn33']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=dpr);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:('GPU stall' in m.text) or er.append(m.text[:600]))
    pg.goto('http://127.0.0.1:8771/t.html');pg.wait_for_timeout(300)
    for a in A:
        iv,_,t0=a.partition('@');i,_,v=iv.partition(':');r=pg.evaluate('([i,op,o,n,dt,d,t0])=>run(i,op,o,n,dt,d,t0)',[i,{i:v} if v else {},json.loads(K.get('o','{}')),n,dt,dpr,float(t0 or 100)]);print(a,r,flush=True)
        pg.screenshot(path=f'out/{i}{v}_{t0}.png')
    print(er[:6]);br.close()
finally:s.terminate()
