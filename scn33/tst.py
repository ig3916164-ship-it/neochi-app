# 使い方： python3 tst.py glass cafe plane:A …（末尾に n=60 dt=0.033 dpr=2 など）
import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
A=[a for a in sys.argv[1:] if '=' not in a];K=dict(a.split('=') for a in sys.argv[1:] if '=' in a);n=int(K.get('n',40));dt=float(K.get('dt',1/30));dpr=float(K.get('dpr',2));shots=int(K.get('shots',1));gap=int(K.get('gap',10));t0=float(K.get('t',100))
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8771','/home/claude/work/scn33']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=dpr);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:er.append(m.text[:600]))
    pg.goto('http://127.0.0.1:8771/t.html');pg.wait_for_timeout(300)
    for a in A:
        i,_,v=a.partition(':');o=json.loads(K.get('o','{}'));r=pg.evaluate('([i,op,o,n,dt,d,t0])=>run(i,op,o,n,dt,d,t0)',[i,{i:v} if v else {},o,n,dt,dpr,t0]);print(a,r,flush=True)
        for k in range(shots):
            if k:pg.evaluate('([i,op,o,n,dt,d])=>run(i,op,o,n,dt,d,window.__t)',[i,{i:v} if v else {},o,gap,dt,dpr])
            pg.screenshot(path=f'out/{i}{v}{"_"+str(k) if shots>1 else ""}.png')
    print(er[:6]);br.close()
finally:s.terminate()
