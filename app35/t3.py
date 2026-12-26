import subprocess,time,sys
from playwright.sync_api import sync_playwright
from PIL import Image
W,O=sys.argv[1],sys.argv[2];sh=[]
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8799',W],stderr=subprocess.DEVNULL);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);cx=br.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);pg=cx.new_page();er=[]
    pg.on('pageerror',lambda e:er.append('E:'+str(e)[:300]));pg.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and '404' not in m.text and er.append(m.text[:200]))
    pg.add_init_script("localStorage.setItem('neochi.sceneGuide2','true')")
    pg.goto('http://127.0.0.1:8799/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelector('nav [data-tab=\"scene\"]').click()");pg.wait_for_timeout(1200)
    for k,v in(('fire','R5'),('plane','J3'),('engawa',''),('hearth',''),('sunrise',''),('deep',''),('moon',''),('lunar',''),('koi',''),('searoom','')):
        pg.evaluate("k=>openPager(SCENES.findIndex(s=>s.land===k))",k);pg.wait_for_timeout(1500)
        if v:pg.evaluate("sceneUI(true)");pg.evaluate("([k,v])=>document.querySelector(`[data-lv='${k}:${v}']`).click()",[k,v])
        pg.wait_for_timeout(4000);pg.screenshot(path=f'{O}/s_{k}.png');sh.append('s_'+k);pg.evaluate("closePager()");pg.wait_for_timeout(400)
    pg.wait_for_timeout(500);pg.screenshot(path=f'{O}/s_list.png');sh.append('s_list');pg.reload();pg.wait_for_timeout(2500);print('覚えている',pg.evaluate("[SCN3.opt.fire,SCN3.opt.plane,SCN3.has('sunrise'),document.documentElement.scrollWidth]"));print('err',er);br.close()
finally:s.terminate()
T=Image.new('RGB',(312*6,675*2))
for i,x in enumerate(sh):T.paste(Image.open(f'{O}/{x}.png').convert('RGB').resize((312,675)),(312*(i%6),675*(i//6)))
T.save(O+'/t3.jpg',quality=86)
