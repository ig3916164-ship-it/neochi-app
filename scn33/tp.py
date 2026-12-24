# 使い方： python3 tp.py new rain moon:B … [n=20 dt=33 shots=1 gap=20]
import subprocess,time,sys
from playwright.sync_api import sync_playwright
ver=sys.argv[1];A=[a for a in sys.argv[2:] if '=' not in a];K=dict(a.split('=') for a in sys.argv[2:] if '=' in a);n=int(K.get('n',20));dt=float(K.get('dt',33.3));dpr=float(K.get('dpr',2));shots=int(K.get('shots',1));gap=int(K.get('gap',20));t0=float(K.get('t',100000));on=[x for x in K.get('on','').split(',') if x]
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8772','/home/claude/work/scn33/page']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=dpr);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:'GL Driver' not in m.text and 'deprecated' not in m.text and er.append(m.text[:700]))
    pg.goto('http://127.0.0.1:8772/t.html');pg.wait_for_timeout(600)
    for a in A:
        i,_,v=a.partition(':');print(a,pg.evaluate('([i,ver,o,n,dt,t0,on])=>run(i,ver,o,n,dt,t0,on)',[i,ver,{i:v} if v else {},n,dt,t0,on]),flush=True)
        for k in range(shots):
            if k:pg.evaluate('([v,n,dt])=>cont(v,n,dt)',[ver,gap,dt])
            pg.screenshot(path=f'out/{ver}_{i}{v}{"_"+str(k) if shots>1 else ""}.png')
    print(er[:5]);br.close()
finally:s.terminate()
