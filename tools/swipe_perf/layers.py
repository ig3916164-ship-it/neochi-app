import subprocess,time,json,collections
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/tmp/t30/srv.py','8746','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True);pg=cx.new_page()
    pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8746/index.html');pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove());go('sound')");pg.wait_for_timeout(5000)
    cdp=cx.new_cdp_session(pg);got=[]
    cdp.on('LayerTree.layerTreeDidChange',lambda p:got.append(p.get('layers') or []))
    cdp.send('DOM.enable');cdp.send('LayerTree.enable');pg.wait_for_timeout(1500)
    L=got[-1] if got else [];print('layers',len(L))
    big=sorted(L,key=lambda l:-(l['width']*l['height']))
    tot=sum(l['width']*l['height'] for l in L if l.get('drawsContent'))
    print('描く面積の合計 %.1f 画面ぶん（3倍の解像度では %.0f MB）'%(tot/(390*844),tot*9*4/1e6))
    for l in big:
        r=cdp.send('LayerTree.compositingReasons',{'layerId':l['layerId']})
        nm=''
        if l.get('backendNodeId'):
            try:
                d=cdp.send('DOM.describeNode',{'backendNodeId':l['backendNodeId']})['node'];at=d.get('attributes',[]);A=dict(zip(at[::2],at[1::2]));nm=d['nodeName']+('#'+A['id'] if A.get('id') else '')+('.'+A.get('class','').replace(' ','.')[:40] if A.get('class') else '')
            except Exception as e:nm='?'
        print('  %5dx%-6d draws=%s %s | %s'%(l['width'],l['height'],l.get('drawsContent'),nm,','.join(r.get('compositingReasonIds',r.get('compositingReasons',[])))[:90]))
    c=collections.Counter()
    for l in L:c[(l['width'],l['height'])]+=1
    print('同じ大きさの層:',c.most_common(8))
    br.close()
finally:a.terminate()
