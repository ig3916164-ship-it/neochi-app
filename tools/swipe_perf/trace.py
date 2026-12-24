# スワイプ1回の中で、時間のかかった処理を時刻順に並べる
import subprocess,time,json,sys
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/tmp/t30/srv.py','8745','/home/claude/neochi-app/www']);time.sleep(1)
def run(pg,cx,cdp,label,act,wait=1400):
    ev=[];done=[]
    cdp.on('Tracing.dataCollected',lambda p:ev.extend(p['value']));cdp.on('Tracing.tracingComplete',lambda p:done.append(1))
    pg.evaluate("window.__sc=[];window.__t0=performance.now()")
    cdp.send('Tracing.start',{'traceConfig':{'includedCategories':['devtools.timeline','blink.user_timing']},'transferMode':'ReportEvents'})
    act();pg.wait_for_timeout(wait);cdp.send('Tracing.end')
    t=time.time()
    while not done and time.time()-t<20:pg.wait_for_timeout(100)
    sc=pg.evaluate("window.__sc")
    X=[e for e in ev if e.get('ph')=='X' and e.get('dur',0)>=3000 and e['name'] in('UpdateLayoutTree','Layout','EventDispatch','FunctionCall','TimerFire','FireAnimationFrame','Paint','PrePaint','Layerize','Commit','ParseHTML','RunTask','MinorGC','MajorGC','HitTest','ScheduleStyleRecalculation','EvaluateScript','RunMicrotasks','UpdateLayer','CompositeLayers','PaintImage','RasterTask')]
    X=[e for e in X if e['name']!='RunTask'];X.sort(key=lambda e:e['ts'])
    if not X:print(label,'（3ms以上の処理なし）');return
    # スクロールの最初と最後の時刻（ページ内時計）を trace 時計に合わせるのはむずかしいので、最初の EventDispatch(touchstart) を0にする
    ts0=min(e['ts'] for e in ev if e.get('ph')=='X' and e['name']=='EventDispatch' and e.get('args',{}).get('data',{}).get('type','').startswith('touch')) if any(e['name']=='EventDispatch' and e.get('args',{}).get('data',{}).get('type','').startswith('touch') for e in ev if e.get('ph')=='X') else X[0]['ts']
    print('==',label,'  スクロールは',(sc[0][0] if sc else '-'),'〜',(sc[-1][0] if sc else '-'),'ms（',len(sc),'回）')
    for e in X:
        d=e.get('args',{});info=''
        if e['name']=='UpdateLayoutTree':info='要素 %s'%d.get('elementCount')
        if e['name']=='EventDispatch':info=d.get('data',{}).get('type','')
        if e['name']=='FunctionCall':info=(d.get('data',{}).get('functionName','') or '')+':'+str(d.get('data',{}).get('lineNumber',''))
        if e['name']=='Layout':info='objs %s'%(d.get('beginData',{}).get('dirtyObjects'))
        if e['name']=='TimerFire':info='timer'
        print('  %6.0fms  %-18s %5.1fms  %s'%((e['ts']-ts0)/1000,e['name'],e['dur']/1000,info))
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True);pg=cx.new_page()
    pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8745/index.html');pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove());go('sound')");pg.wait_for_timeout(5000)
    pg.evaluate("(()=>{const P=document.getElementById('hsPager');P.addEventListener('scroll',()=>window.__sc.push([Math.round(performance.now()-window.__t0),Math.round(P.scrollLeft)]),{passive:true})})()")
    cdp=cx.new_cdp_session(pg)
    def swipe(dist):
        x0=330 if dist<0 else 60;N=14
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':500}]})
        for i in range(1,N+1):
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+dist*i/N,'y':500}]});time.sleep(.016)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    # 1回目は音の準備（初回だけ）が入るので捨てる
    swipe(-270);pg.wait_for_timeout(2500);pg.evaluate("document.querySelector('.modes button[data-mode=sound]').click()");pg.wait_for_timeout(2500)
    run(pg,cx,cdp,'サウンド→ミュージック（スワイプ）',lambda:swipe(-270));print('   mode',pg.evaluate('mode'))
    pg.wait_for_timeout(1500)
    run(pg,cx,cdp,'ミュージック→マイミックス（スワイプ）',lambda:swipe(-270));print('   mode',pg.evaluate('mode'))
    pg.wait_for_timeout(1500)
    run(pg,cx,cdp,'マイミックス→ミュージック（タップ）',lambda:pg.evaluate("document.querySelector('.modes button[data-mode=music]').click()"));print('   mode',pg.evaluate('mode'))
    br.close()
finally:a.terminate()
