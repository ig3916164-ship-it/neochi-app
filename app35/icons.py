# 全部の音のアイコンを、アプリの見た目（.tile .tag .dot svg）のまま同じ大きさで並べて撮り、色のついた広さを測る： python3 icons.py <www> <出力の頭> [しきい値]
import subprocess,time,sys,json
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
W,O=sys.argv[1],sys.argv[2];TH=float(sys.argv[3]) if len(sys.argv)>3 else .05;PT='8792'
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py',PT,W],stderr=subprocess.DEVNULL);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':430,'height':900},device_scale_factor=2)
    pg.goto(f'http://127.0.0.1:{PT}/index.html');pg.wait_for_timeout(2500)
    L=pg.evaluate("""()=>{const L=bySec(SOUNDS.filter(s=>!s.bgm));const d=document.createElement('div');d.id='ICS';d.style.cssText='position:fixed;inset:0;z-index:99999;background:#14182a;overflow:auto;display:grid;grid-template-columns:repeat(14,1fr);gap:4px;padding:6px;align-content:start';
      const st=document.createElement('style');st.textContent='#ICS .dot svg{width:44px!important;height:44px!important;filter:none!important}#ICS .tag{width:auto!important;height:50px!important;border:0!important;background:none!important;display:block!important;opacity:1!important;filter:none!important}#ICS .dot{display:block!important;position:static!important;transform:none!important;margin:0 auto!important;width:44px!important;height:44px!important;background:none!important}#ICS .tag::before,#ICS .tag::after{display:none!important}';document.head.appendChild(st);
      d.innerHTML=L.map((s,i)=>`<div style="text-align:center;font-size:9px;color:#fff;line-height:1.1;overflow:hidden;height:72px"><span class="tile" style="display:block;width:auto"><span class="tag${ICON_FILL[s.icon]?'':' nofill'}" style="--ic2:${iconCol(s)}"><span class="dot">${svg(s.icon)}</span></span></span>${i} ${s.n.slice(0,9)}</div>`).join('');document.body.appendChild(d);
      return L.map((s,i)=>({i,id:s.id,n:s.n,icon:s.icon,fill:ICON_FILL[s.icon],col:iconCol(s),svg:I[s.icon]}))}""")
    n=len(L);pg.set_viewport_size({'width':1000,'height':int((n+13)//14*76+20)});pg.wait_for_timeout(700)
    R=pg.evaluate("[...document.querySelectorAll('#ICS>div .dot svg')].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.width,r.height]})")
    pg.screenshot(path=O+'.png');im=np.asarray(Image.open(O+'.png').convert('RGB')).astype(int)
    for q,(x,y,w,h) in zip(L,R):
        a=im[int(y*2):int((y+h)*2),int(x*2):int((x+w)*2)].reshape(-1,3);sat=a.max(1)-a.min(1)
        q['c']=round(float((sat>60).mean()),3)
    json.dump(L,open(O+'.json','w'),ensure_ascii=False,indent=0);br.close()
finally:s.terminate()
F=[q for q in L if q['c']<TH];print(n,len(F));print(' / '.join(f"{q['i']} {q['n']}[{q['icon']}] {q['c']}" for q in sorted(F,key=lambda q:q['i'])))
