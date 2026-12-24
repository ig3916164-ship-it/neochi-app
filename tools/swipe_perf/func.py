# 横スワイプの動作確認：切りかえ・しぼりこみの保持・お気に入り／マイミックスの変化がとなりのページに届くか・となりを描き直す回数
import subprocess,time,json
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/tmp/t30/srv.py','8747','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True);pg=cx.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8747/index.html');pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove());go('sound')");pg.wait_for_timeout(4000)
    cdp=cx.new_cdp_session(pg)
    # となりのページを描き直した回数を数える（一覧の中身が入れかわった回数）
    pg.evaluate("""()=>{window.__rr=[0,0,0];[...document.querySelectorAll('#hsPager .hsList')].forEach((l,k)=>new MutationObserver(ms=>{const a=ms.filter(m=>m.type==='childList'&&m.target===l&&m.addedNodes.length>0);if(a.length){window.__rr[k]++;(window.__rl=window.__rl||[]).push([k,Math.round(performance.now()),a.reduce((n,m)=>n+m.addedNodes.length,0),String((a[0].addedNodes[0]||{}).outerHTML||'').slice(0,90)])}}).observe(l,{childList:true}))}""")
    def swipe(dist):
        x0=330 if dist<0 else 90;N=14
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':520}]})
        for i in range(1,N+1):
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+dist*i/N,'y':520}]});time.sleep(.016)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    st=lambda:pg.evaluate("({mode,chip,rr:window.__rr.slice(),n:[...document.querySelectorAll('#hsPager .hsList')].map(l=>l.querySelectorAll('.tile,.mxg,[data-mx]').length),x:Math.round(document.getElementById('hsPager').scrollLeft),fx:window.__fxHold||0})")
    tap=lambda m:pg.evaluate(f"document.querySelector('.modes button[data-mode={m}]').click()")
    print('はじめ',st())
    swipe(-270);pg.wait_for_timeout(700);print('→ミュージック',st());print('  ',pg.evaluate("(window.__rl||[]).slice(0,8)"))
    swipe(-270);pg.wait_for_timeout(700);print('→マイミックス',st())
    tap('music');pg.wait_for_timeout(700);print('←ミュージック(タップ)',st())
    tap('sound');pg.wait_for_timeout(700);print('←サウンド(タップ)',st())
    swipe(-270);pg.wait_for_timeout(700);print('→ミュージック',st())
    tap('sound');pg.wait_for_timeout(700);print('←サウンド(タップ)',st())
    pg.wait_for_timeout(2500);print('2.5秒後',st())
    chips=pg.evaluate("[...document.querySelectorAll('#chips .chip')].map(c=>c.dataset.c)")
    pg.evaluate(f"document.querySelector('#chips .chip[data-c=\"{chips[3]}\"]').click()");pg.wait_for_timeout(1800)
    n1=pg.evaluate("document.querySelectorAll('#soundList .tile').length");r0=st()['rr'];swipe(-270);pg.wait_for_timeout(2500);tap('sound');pg.wait_for_timeout(1500)
    print('しぼりこみ',chips[3],'タイル',n1,'→ 行って戻ったあと',pg.evaluate("[mode,chip,document.querySelectorAll('#soundList .tile').length,document.querySelector('#chips .chip[aria-pressed=true]').dataset.c]"),r0,'→',st()['rr'])
    pg.evaluate("document.querySelector('#chips .chip[data-c=\"all\"]').click()");pg.wait_for_timeout(1800)
    pg.evaluate("mixes.push({name:'テスト用ミックス',items:[{sid:SOUNDS[0].id,vol:.5}],t:Date.now()});store.set('mixes',mixes)")
    r0=st()['rr'];swipe(-270);pg.wait_for_timeout(2500);swipe(-270);pg.wait_for_timeout(1500)
    print('マイミックス',pg.evaluate("[mode,document.querySelector('#soundList').innerText.includes('テスト用ミックス')]"),r0,'→',st()['rr'])
    # お気に入り：ミュージックで1曲つける → サウンドは描き直さない／ミュージックに戻ると印がある
    tap('music');pg.wait_for_timeout(1200);r0=st()['rr']
    pg.evaluate("(()=>{const id=MUSIC[0].id;favs.add(id);store.set('favs',[...favs]);renderSound()})()");pg.wait_for_timeout(2500)
    print('お気に入り（ミュージック）',r0,'→',st()['rr'],pg.evaluate("document.querySelectorAll('#soundList .badge.fav').length"))
    print('errs',errs[:4]);br.close()
finally:a.terminate()
