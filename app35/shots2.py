# 新しい画面を撮って確かめる： python3 shots2.py <www> <出す場所>
import subprocess,time,sys,os
from playwright.sync_api import sync_playwright
W,O=sys.argv[1],sys.argv[2];os.makedirs(O,exist_ok=True);PT='8794'
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py',PT,W],stderr=subprocess.DEVNULL);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True,locale='ja-JP');pg=cx.new_page();er=[]
    pg.on('pageerror',lambda e:er.append('E:'+str(e)[:300]));pg.on('console',lambda m:(m.type in('error','warning') and 'r2.dev' not in m.text and 'ERR_' not in m.text) and er.append(m.type+':'+m.text[:200]));nf=[];pg.on('response',lambda r:r.status>=400 and 'r2.dev' not in r.url and nf.append(r.url[-60:]))
    pg.add_init_script("try{const g=k=>localStorage.setItem('neochi.'+k,'true');['sceneGuide2','guide','guideDone'].forEach(g)}catch(e){}")
    pg.goto(f'http://127.0.0.1:{PT}/index.html');pg.wait_for_timeout(2500)
    if len(sys.argv)>3:pg.evaluate(sys.argv[3]);pg.wait_for_timeout(500)
    def ok():pg.evaluate("for(let i=0;i<4;i++)[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&/^(わかりました|とばす|スキップ|はじめる|とじる)$/.test(b.innerText.trim())).forEach(b=>b.click())")
    ok();pg.wait_for_timeout(700)
    def go(t,w=1800):pg.evaluate(f"document.querySelector('nav [data-tab=\"{t}\"]').click()");pg.wait_for_timeout(900);ok();pg.wait_for_timeout(w)
    def sh(n):pg.screenshot(path=f'{O}/{n}.png')
    sh('home');go('sound');sh('sound')
    for m in('music','mix','omix'):pg.evaluate(f"document.querySelector('.modes [data-mode=\"{m}\"]').click()");pg.wait_for_timeout(1300);sh('m_'+m)
    go('recipe',2600);sh('recipe');pg.evaluate("document.querySelector('#pb_bNext').click()");pg.wait_for_timeout(750);sh('recipe_t');pg.wait_for_timeout(3200);sh('recipe2')
    go('scene');sh('scene');pg.evaluate("document.querySelector('[data-sview=\"list\"]').click()");pg.wait_for_timeout(600);sh('scene_l');pg.evaluate("document.querySelector('[data-sview=\"grid\"]').click()")
    print('溢れ',pg.evaluate("[document.documentElement.scrollWidth,[...document.querySelectorAll('nav button,.modes button')].filter(b=>b.offsetParent&&b.scrollWidth>b.clientWidth+1).map(b=>b.innerText)]"))
    print('err',er[:12]);print('404',sorted(set(nf))[:20]);br.close()
finally:s.terminate()
from PIL import Image
f=[x for x in('home','sound','m_omix','m_mix','recipe','recipe_t','recipe2','scene','scene_l')]
T=Image.new('RGB',(390*5,844*2))
for i,x in enumerate(f):T.paste(Image.open(f'{O}/{x}.png').convert('RGB').resize((390,844)),(390*(i%5),844*(i//5)))
T.save(O+'/all.jpg',quality=86)
