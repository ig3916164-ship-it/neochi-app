# けしきシーンの止め絵（一覧・背景）を、アプリの描画そのもので撮り直す → land/land_*.jpg。読みこんだ sc3 の素材も書き出す（アプリに入れる分を決めるため）
import subprocess,time,sys,os,io,base64,json,re
from playwright.sync_api import sync_playwright
from PIL import Image
W=sys.argv[1];O='land/';os.makedirs(O,exist_ok=True)
L=[('fire',v) for v in('R1','R2','R3','R4','R5','R6')]+[('plane','H1'),('plane','J3')]+[(k,'') for k in 'moon rain snow lunar forest cafe drive storm aurora glass puddle kingyo tide park koi meteor deep train hearth searoom riverfire engawa'.split()]
if len(sys.argv)>2:L=[x for x in L if x[0] in sys.argv[2].split(',')]
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8797',W],stderr=subprocess.DEVNULL);time.sleep(.8);U=set()
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844});er=[]
    pg.on('pageerror',lambda e:er.append(str(e)[:200]));pg.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and '404' not in m.text and er.append(m.text[:200]));pg.on('request',lambda q:'/sc3/' in q.url and U.add(q.url.split('/sc3/')[1].split('?')[0]))
    pg.goto('http://127.0.0.1:8797/index.html');pg.wait_for_timeout(2500)
    for k,v in L:
        n=pg.evaluate("""async([k,v])=>{if(v)SCN3.opt[k]=v;const c=document.createElement('canvas');c.className='fsc';c.dataset.sc=k;c.style.cssText='position:fixed;left:0;top:0;width:390px;height:844px;z-index:-1';document.body.appendChild(c);window._tc=c;let t=100000,ok=0;const w=ms=>new Promise(r=>setTimeout(r,ms)),px=()=>{const q=document.createElement('canvas');q.width=q.height=8;const y=q.getContext('2d');y.drawImage(c,0,0,8,8);const a=y.getImageData(0,0,8,8).data;let mn=999,mx=0;for(let i=0;i<a.length;i+=4){const l=a[i]+a[i+1]+a[i+2];mn=Math.min(mn,l);mx=Math.max(mx,l)}return mx-mn};
          for(let i=0;i<60;i++){Z2.draw(c,t);t+=50;if(px()>10&&++ok>4)break;await w(150)}
          await w(500);const T0=performance.now();let n=0;for(;n<90&&performance.now()-T0<14000;n++){Z2.draw(c,t);t+=50;if(n%6===0)await w(0)}return n}""",[k,v])
        d=pg.evaluate("_tc.toDataURL('image/jpeg',.93)");im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB')
        f=f"land_{k}"+(f'_{v}' if v and v not in('R1','H1') else '');im.resize((390,844),Image.LANCZOS).save(O+f+'.jpg',quality=84);print(f,v,n,im.size,flush=True);pg.evaluate("_tc.remove()")
    print('err',er[:6]);br.close()
finally:s.terminate()
if len(sys.argv)<3:json.dump(sorted(U),open('sc3_use.json','w'));print(len(U))
