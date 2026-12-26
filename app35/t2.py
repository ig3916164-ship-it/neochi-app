# 動きの確認：シーンの全画面・見た目えらび・ホーム、レシピの再生・鍵・コピー、横スワイプ
import subprocess,time,sys,os
from playwright.sync_api import sync_playwright
W,O=sys.argv[1],sys.argv[2];os.makedirs(O,exist_ok=True);PT='8798'
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py',PT,W],stderr=subprocess.DEVNULL);time.sleep(.8);sh=[]
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']);cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True);pg=cx.new_page();er=[]
    pg.on('pageerror',lambda e:er.append('E:'+str(e)[:300]+(e.stack or '')[:200]));pg.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and '404' not in m.text and er.append(m.text[:200]))
    pg.goto(f'http://127.0.0.1:{PT}/index.html');pg.wait_for_timeout(2500);cdp=cx.new_cdp_session(pg)
    ok=lambda:pg.evaluate("for(let i=0;i<4;i++)[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&/^(わかりました|とばす|スキップ|はじめる|とじる)$/.test(b.innerText.trim())).forEach(b=>b.click())")
    def S(n):pg.screenshot(path=f'{O}/{n}.png');sh.append(n)
    def swipe(x0,x1,y,ms=260,hold=0):
        n=12;cdp.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=x0,y=y)]))
        for i in range(1,n+1):cdp.send('Input.dispatchTouchEvent',dict(type='touchMove',touchPoints=[dict(x=x0+(x1-x0)*i/n,y=y)]));pg.wait_for_timeout(ms//n)
        cdp.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    def tab(t,w=1500):pg.evaluate(f"document.querySelector('nav [data-tab=\"{t}\"]').click()");pg.wait_for_timeout(700);ok();pg.wait_for_timeout(w)
    st=lambda:pg.evaluate("({m:mode,on:[...document.querySelectorAll('.modes [data-mode]')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.mode),mix:document.querySelector('#v-sound .sticky').classList.contains('mixm'),y:scrollY,x:document.querySelector('#hsPager').scrollLeft,top:Math.round(document.querySelector('#hsPager').getBoundingClientRect().top),n:document.querySelector('#soundList').children.length})")
    ok();tab('sound')
    # 横スクロール
    for k in range(4):
        pg.evaluate("i=>document.querySelector('#hsPager').scrollTo({left:i*390,behavior:'smooth'})",k);pg.wait_for_timeout(1300);print('sw',k,st())
    for k in (2,3,2,1,0):
        pg.evaluate("i=>document.querySelector('#hsPager').scrollTo({left:i*390,behavior:'smooth'})",k);pg.wait_for_timeout(1300);print('sw',k,st())
    pg.evaluate("document.querySelector('.modes [data-mode=\"omix\"]').click()");pg.wait_for_timeout(700);print('tap',st())
    pg.evaluate("document.querySelector('.hsList [data-om=\"library\"]').click()");pg.wait_for_timeout(1200);S('omx');pg.evaluate("document.querySelector('.omx-x').click()");pg.wait_for_timeout(700);S('omix_on');print('on',pg.evaluate("[...document.querySelectorAll('.hsList [data-om].on')].map(c=>c.dataset.om)"))
    pg.evaluate("stopAll(true)");pg.wait_for_timeout(1200);print('off',pg.evaluate("[...document.querySelectorAll('.hsList [data-om].on')].map(c=>c.dataset.om)"))
    # レシピ
    tab('recipe',2600);print('pos',pg.evaluate("document.querySelector('#pb_bPos').innerText+' '+rmode"))
    swipe(300,90,220);pg.wait_for_timeout(3000);print('L→',pg.evaluate("document.querySelector('#pb_bPos').innerText+' '+rmode"))
    swipe(90,300,220);pg.wait_for_timeout(3000);print('R→',pg.evaluate("document.querySelector('#pb_bPos').innerText+' '+rmode"))
    swipe(300,90,600);pg.wait_for_timeout(1200);print('下をスワイプ',pg.evaluate("rmode"));pg.evaluate("setRMode('official')")
    pg.evaluate("BK.go(6)");pg.wait_for_timeout(500);S('rlock');pg.evaluate("document.querySelector('#pb_bPlay').click()");pg.wait_for_timeout(900);S('paywall');pg.evaluate("closeSheet()");pg.wait_for_timeout(600)
    pg.evaluate("BK.go(1)");pg.wait_for_timeout(400);pg.evaluate("document.querySelector('#pb_bCopy').click()");pg.wait_for_timeout(900);S('copy');pg.evaluate("closeSheet()");pg.wait_for_timeout(600)
    pg.evaluate("document.querySelector('#pb_bPlay').click()");pg.wait_for_timeout(1800);S('npf');print('再生',pg.evaluate("rp?rp.recipe.name:'なし'"));pg.evaluate("npfClose();stopAll(true)");pg.wait_for_timeout(700)
    # けしき
    for k,v in(('fire','R5'),('plane','J3'),('engawa',''),('hearth',''),('sunrise','')):
        tab('scene',600);pg.evaluate("k=>openPager(SCENES.findIndex(s=>s.land===k))",k);pg.wait_for_timeout(1500)
        if v:pg.evaluate("sceneUI(true)");pg.evaluate("([k,v])=>document.querySelector(`[data-lv='${k}:${v}']`).click()",[k,v])
        pg.wait_for_timeout(3500);S('sc_'+k);pg.evaluate("closePager()");pg.wait_for_timeout(300)
    S('list_v')
    for k in('engawa','train','riverfire','deep'):
        tab('home',300);pg.evaluate("k=>{homePick=SCENES.findIndex(s=>s.land===k);renderHome()}",k);pg.wait_for_timeout(3000);S('h_'+k)
    print('err',er[:12]);br.close()
finally:s.terminate()
from PIL import Image
T=Image.new('RGB',(312*6,675*((len(sh)+5)//6)))
for i,x in enumerate(sh):T.paste(Image.open(f'{O}/{x}.png').convert('RGB').resize((312,675)),(312*(i%6),675*(i//6)))
T.save(O+'/t2.jpg',quality=86);print(sh)
