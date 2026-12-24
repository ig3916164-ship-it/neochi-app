import subprocess,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8774','/home/claude/work/scn33/page']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=1);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]))
    pg.goto('http://127.0.0.1:8774/t.html');pg.wait_for_timeout(500);pg.evaluate("run('lunar','new',{},5,33.3,100000,[])")
    # 流れ星が出るまで進めて、渡りはじめ・途中・終わりを撮る
    r=pg.evaluate("""async()=>{for(let i=0;i<900&&!cv._s.m;i++){ENG_NEW(cv,window.__t);window.__t+=33.3}return JSON.stringify(cv._s.m)}""");print(r)
    for k,n in enumerate([9,14,16,22]):
        pg.evaluate("n=>cont('new',n,33.3)",n);pg.screenshot(path=f'out/mt{k}.png');print(pg.evaluate("cv._s.m&&(cv._s.m.l/cv._s.m.L).toFixed(2)"))
    pg.evaluate("run('drive','new',{drive:'A'},90,33.3,100000,['雨（本降り）'])");pg.screenshot(path='out/dh.png')
    pg.evaluate("run('kingyo','new',{},20,33.3,100000,[])");pg.screenshot(path='out/kg.png')
    pg.evaluate("run('glass','new',{},60,33.3,100000,['雨（本降り）'])");pg.screenshot(path='out/gh.png');print(er);br.close()
finally:s.terminate()
