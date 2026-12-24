import subprocess,time,json,collections
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/tmp/t30/srv.py','8744','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True);pg=cx.new_page()
    pg.route('**/*r2.dev/**',lambda r:r.abort())
    pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
    pg.goto('http://127.0.0.1:8744/index.html');pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelectorAll('.gd').forEach(x=>x.remove());go('sound')");pg.wait_for_timeout(5000)
    cdp=cx.new_cdp_session(pg);cdp.send('Profiler.enable');cdp.send('Profiler.setSamplingInterval',{'interval':200})
    # スタイルを毎コマ書きかえているものを見つける：属性・style の変化を数える
    pg.evaluate("""()=>{window.__mu={};new MutationObserver(l=>l.forEach(m=>{const t=m.target;const k=m.type+':'+(m.attributeName||'')+' '+(t.id?'#'+t.id:t.nodeName+'.'+String(t.className&&t.className.baseVal!==undefined?t.className.baseVal:t.className).slice(0,24));window.__mu[k]=(window.__mu[k]||0)+1})).observe(document.documentElement,{attributes:true,childList:true,subtree:true,characterData:true})}""")
    cdp.send('Profiler.start');pg.wait_for_timeout(2000);prof=cdp.send('Profiler.stop')['profile']
    print('2秒間の書きかえ:',sorted(pg.evaluate("window.__mu").items(),key=lambda x:-x[1])[:15])
    nodes={n['id']:n for n in prof['nodes']};par={}
    for n in prof['nodes']:
        for c in n.get('children',[]):par[c]=n['id']
    inc=collections.Counter()
    for sid,dd in zip(prof['samples'],prof['timeDeltas']):
        seen=set();x=sid
        while x in nodes:
            cf=nodes[x]['callFrame'];k=(cf['functionName'] or '(anon)')+':'+str(cf['lineNumber'])
            if k not in seen:inc[k]+=dd/1000;seen.add(k)
            x=par.get(x)
    print([(k,round(v)) for k,v in inc.most_common(16)])
    br.close()
finally:a.terminate()
