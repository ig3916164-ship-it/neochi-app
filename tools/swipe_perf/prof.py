# スワイプ中の「計算（JS）・スタイル・レイアウト・描画」の時間の内訳を測る
import subprocess,time,json,sys,collections
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/tmp/t30/srv.py','8742','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True);pg=cx.new_page()
    pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8742/index.html');pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove());go('sound')");pg.wait_for_timeout(5000)
    cdp=cx.new_cdp_session(pg);cdp.send('Performance.enable');cdp.send('Profiler.enable');cdp.send('Profiler.setSamplingInterval',{'interval':500})
    def metrics():return {m['name']:m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
    def window(label,act):
        m0=metrics();cdp.send('Profiler.start');t0=time.time();act();pg.wait_for_timeout(1300);dt=time.time()-t0
        prof=cdp.send('Profiler.stop')['profile'];m1=metrics()
        d={k:round((m1[k]-m0[k])*1000) for k in ['ScriptDuration','RecalcStyleDuration','LayoutDuration','TaskDuration']}
        d['LayoutCount']=int(m1['LayoutCount']-m0['LayoutCount']);d['RecalcStyleCount']=int(m1['RecalcStyleCount']-m0['RecalcStyleCount'])
        nodes={n['id']:n for n in prof['nodes']};self_t=collections.Counter();dts=prof.get('timeDeltas',[])
        for sid,dd in zip(prof.get('samples',[]),dts):
            cf=nodes[sid]['callFrame'];self_t[(cf['functionName'] or '(anon)')+':'+str(cf['lineNumber'])]+=dd/1000
        top=[(k,round(v)) for k,v in self_t.most_common(9) if not k.startswith('(idle)')]
        print(f'{label}（{dt:.1f}秒）',d,'\n    ',top)
    def swipe(dist):
        x0=330 if dist<0 else 60;N=14
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':500}]})
        for i in range(1,N+1):
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+dist*i/N,'y':500}]});time.sleep(.016)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    window('何もしない（サウンド）',lambda:None)
    window('サウンド→ミュージック',lambda:swipe(-270));print('   mode',pg.evaluate('mode'))
    window('何もしない（ミュージック）',lambda:None)
    window('ミュージック→マイミックス',lambda:swipe(-270));print('   mode',pg.evaluate('mode'))
    window('何もしない（マイミックス）',lambda:None)
    pg.evaluate("document.querySelector('.modes button[data-mode=music]').click()");pg.wait_for_timeout(1500)
    window('タップでサウンドへ',lambda:pg.evaluate("document.querySelector('.modes button[data-mode=sound]').click()"));print('   mode',pg.evaluate('mode'))
    br.close()
finally:a.terminate()
