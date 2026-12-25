# 鯉の泳ぎを10分ぶん計算して、速さ・画面の外に出ている割合・止まっている割合を測る
import subprocess,time,json
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8775','/home/claude/work/scn33']);time.sleep(.8)
H='<canvas id=c width=390 height=844></canvas><script src="page/three.min.js"></script><script src="aqua3d_new.js"></script>'
open('tk.html','w').write(H)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844});er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]))
    pg.goto('http://127.0.0.1:8775/tk.html');pg.wait_for_timeout(1500)
    r=pg.evaluate("""async()=>{window.SC3_BASE='sc3/';const k=AQUA3D.make('koi');const x=document.getElementById('c').getContext('2d');let ok=false;for(let i=0;i<80&&!ok;i++){ok=k.draw(x,390,844,1,i/30,1/30);await new Promise(r=>setTimeout(r,60))}
      const b=k.bounds(),F=k.fish,dt=1/20;let out=0,n=0,sp=0,still=0,turn=0,ex=0,maxOut=0;const tr=[],dbg=[];
      for(let i=0;i<12000;i++){k.sim(dt,1,i*dt);let o=0;for(const f of F){n++;sp+=f.v/f.L;if(f.v/f.L<.05)still++;turn+=Math.abs(f.w);if(f.x<b.x0||f.x>b.x1||f.z<b.z0||f.z>b.z1){out++;o++;if(f.ex>0)ex++;else if(i%400==0)dbg.push([Math.round(f.x),Math.round(f.z),Math.round(f.hx),Math.round(f.hz),+(f.v/f.L).toFixed(2),+f.w.toFixed(2),+f.h.toFixed(1),Math.round(f.tx),Math.round(f.tz),Math.round(f.tt),i])}}maxOut=Math.max(maxOut,o);if(i%100==0)tr.push([F[0].x,F[0].z].map(v=>Math.round(v)))}
      k.draw(x,390,844,1,700,1/30);return {ok,b,n:F.length,out:out/n,speed:sp/n,still:still/n,turn:turn/n,maxOut,exfrac:ex/n,dbg:dbg.slice(0,14)}}""")
    print(json.dumps(r)[:1500],er[:3]);pg.wait_for_timeout(300);pg.screenshot(path='out/koi_new.png');br.close()
finally:s.terminate()
