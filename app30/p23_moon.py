# 12/24 19:46 採用「6 最初の背景・リアルな月」：いまの気分は？の丸い顔（p22）を、丘の上の月に入れかえる。元は proto30/build2.py
import re,shutil,json
from playwright.sync_api import sync_playwright
P='/home/claude/neochi-app/www/index.html';s=open(P,encoding='utf8').read();PR='/home/claude/work/proto30/'
with sync_playwright() as pw:
    b=pw.chromium.launch();g=b.new_page(viewport={'width':390,'height':844});g.goto('file://'+PR+'site/index.html');g.wait_for_timeout(500)
    html=g.evaluate("(()=>{const c=document.querySelector('.opt.w .sc').cloneNode(true);c.querySelector('h2').remove();c.querySelectorAll('[style*=translate]').forEach(e=>e.style.removeProperty('transform'));c.querySelectorAll('.cl').forEach(e=>e.removeAttribute('style'));return c.innerHTML})()");b.close()
html=re.sub(r'\n\s*','',html).replace('moon.webp','img/moon.webp').replace('var(--c)','var(--mc)').replace('class="mface','class="mface').replace('id="','id="mm-').replace('url(#','url(#mm-').replace('class="scn"','class="mmsv"').replace('class="cl"','class="mmcl"').replace('class="st"','class="mmst"')
shutil.copy(PR+'site/moon.webp','/home/claude/neochi-app/www/img/moon.webp')
b2=open(PR+'build2.py',encoding='utf8').read();MOON=re.search(r'const MOON2=(\{.*?\});\n',b2).group(1);V1=open(PR+'site_v1_4an.html',encoding='utf8').read()
M=re.search(r'const M=(\{.*?\});\n',V1).group(1);COL={k:v for k,v in re.findall(r"(\w+):\['[^']*','(#\w+)'",M)};assert len(COL)==10
i=s.index('<style>\n/* ===== いまの気分は？：見出しの隣のまるい顔');j=s.index('</script>',s.index('/* いまの気分は？の顔：',i))+len('</script>\n');old=s[i:j]
act=old[old.index('const ACT='):old.index("const f=document.createElement('button')")].strip()
kf='\n'.join(re.findall(r'@keyframes mf-(?!g\d)\w+\{.*\}',old));bod='\n'.join(re.findall(r'\.mface\[data-b=\w+\].*',old));eye='\n'.join(re.findall(r'\.mface\[data-eye=\w+\].*',old))
CSS='''<style>
/* ===== いまの気分は？：丘の上の月（12/24採用の6番） ===== */
#condBox{--mc:#f1dfae}
#condBox .mmrow{position:relative;display:block!important;height:124px;margin:0 -16px!important;padding:0!important;overflow:visible}
#condBox .mmrow .mmt{position:absolute;left:16px;bottom:36px;z-index:2;text-shadow:0 1px 8px rgba(20,24,42,.8)}
.mmsv{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none}
#condBox .condchips{position:relative;z-index:3}
.mface{position:absolute;left:calc(78.5% - 25px);top:33px;width:50px;height:50px;padding:0;border:0;background:none;cursor:pointer;transition:transform 1.6s cubic-bezier(.4,0,.2,1);-webkit-tap-highlight-color:transparent}
.mface .bd{position:absolute;inset:0;transform-origin:50% 62%}
.mface svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.mmrow [data-gl]{transition:transform 1.6s cubic-bezier(.4,0,.2,1)}
.mface .eyes{transition:transform .38s cubic-bezier(.3,.8,.3,1);--ey:#1d2444}.mface .eyes.lt{--ey:#fff3d2}
.mface .v{opacity:0;fill:var(--ey);transition:opacity .22s ease,transform .1s ease;transform-box:fill-box;transform-origin:center}
.mface .v.s{fill:none;stroke:var(--ey);stroke-width:5.5;stroke-linecap:round;stroke-linejoin:round}
.mface :is(.v-sleep,.v-happy,.v-line,.v-squint,.v-half,.v-narrow){scale:.6}
'''+eye+'''
.mface .eyes.blink :is(.v-open,.v-big,.v-half,.v-narrow,.v-wide){transform:scaleY(.08)}
'''+bod+'\n'+kf+'''
.mmcl{opacity:0;transition:opacity 1.2s}
.mmst{animation:mm-tw 4s ease-in-out infinite}@keyframes mm-tw{50%{opacity:.25}}
.mmsc.off *,html.tabsw .mmsc *{animation-play-state:paused!important}
#condBox .condchips button{transition:background .9s,border-color .9s,color .5s}
#condBox .condchips button[aria-pressed=true]{background:color-mix(in srgb,var(--mc) 30%,#1c2136);border-color:color-mix(in srgb,var(--mc) 75%,transparent);color:#fff}
#condBox .condrail{margin-top:10px!important;padding-top:20px!important;padding-bottom:22px!important;background:linear-gradient(180deg,transparent,color-mix(in srgb,var(--mc) 20%,transparent) 16%,color-mix(in srgb,var(--mc) 13%,transparent) 84%,transparent)}
html.light #condBox .mmrow{background:#14182a;color:#f2f1f4;border-radius:0 0 18px 18px;overflow:hidden;margin-bottom:12px!important}
@media (prefers-reduced-motion:reduce){.mmsc *{animation:none!important}}
</style>
'''
JS='''<script>
/* いまの気分は？の月：1つの景色を使い回し、欄が描き直されても動きがとぎれないようにする */
(()=>{const COL=__COL__;
/* y=沈みぐあい / f=光っている割合（1=満月） / cl=雲 */
const MOON=__MOON__;
__ACT__
const w=document.createElement('span');w.className='mmsc';w.innerHTML=`__HTML__`;
const $q=q=>w.querySelector(q),f=$q('.mface'),E=[...w.querySelectorAll('.eyes')];
let cur=null,T=[],vis=true;const later=(fn,ms)=>{T.push(setTimeout(fn,ms))},rnd=(a,b)=>a+Math.random()*(b-a),stop=()=>{T.forEach(clearTimeout);T=[]};
const look=(x,y)=>E.forEach(e=>e.style.transform=`translate(${x}px,${y}px)`),blink=()=>{E.forEach(e=>e.classList.add('blink'));setTimeout(()=>E.forEach(e=>e.classList.remove('blink')),120)};
/* 影は右がわ。影の中の目は明るい色で描く */
const sh=$q('[data-sh]'),dk=$q('[data-dk]'),lit=$q('[data-lit]');
const phase=v=>{const R=36,rx=Math.abs(1-2*v)*R,s=v<.5?1:0,full=v>.995;dk.setAttribute('d',full?'M0,0':`M36,0A36,36 0 0 1 36,72A${rx},36 0 0 ${s} 36,0Z`);sh.setAttribute('d',full?'M0,0':`M36,-9H81V81H36V72A${rx},36 0 0 ${s} 36,0Z`);lit.setAttribute('d',full?'M-9,-9H81V81H-9Z':`M36,0A36,36 0 0 0 36,72A${rx},36 0 0 ${s} 36,0Z`)};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));let now=hex(COL.none),ph=1,id=0;
const paint=()=>{const b=document.getElementById('condBox');if(b)b.style.setProperty('--mc',`rgb(${now.map(Math.round).join(',')})`)};
/* 色と欠けぐあいは、1.6秒かけてじんわり変える */
function fade(k){const c0=now.slice(),c1=hex(COL[k]||COL.none),m=MOON[k]||MOON.none,p0=ph,t0=performance.now(),me=++id;
  f.style.transform=`translateY(${m.y}px)`;$q('[data-gl]').style.transform=`translateY(${m.y-8}px)`;$q('.mmcl').style.opacity=m.cl||0;
  const step=n=>{if(me!==id)return;const t=Math.max(0,Math.min(1,(n-t0)/1600)),e=t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;now=c0.map((v,i)=>v+(c1[i]-v)*e);const p=p0+(m.f-p0)*e;if(p!==ph){ph=p;phase(ph)}paint();if(t<1)requestAnimationFrame(step)};requestAnimationFrame(step)}
function run(k){stop();const a=ACT[k]||ACT.none;
  if(a.seq){let i=0;const st=()=>{const q=a.seq[i%a.seq.length];f.dataset.eye=q[0];f.dataset.b=q[2];i++;later(st,q[1])};st()}else{f.dataset.eye=a.eye;f.dataset.b=a.b}
  if(a.fix)look(a.fix[0],a.fix[1]);
  if(a.gaze){const g=()=>{if(Math.random()<.25)look(0,0);else look(rnd(-a.gaze,a.gaze).toFixed(1),rnd(-a.gaze*.6,a.gaze*.6).toFixed(1));later(g,rnd(900,2600))};later(g,500)}
  if(a.path){let i=0;const g=()=>{const p=a.path[i++%a.path.length];look(p[0],p[1]);later(g,rnd(1300,2300))};later(g,400)}
  if(a.blink){const b=()=>{blink();if(Math.random()<.22)later(blink,260);later(b,rnd(a.blink[0],a.blink[1]))};later(b,rnd(700,a.blink[0]))}}
function set(k){if(k===cur)return;const first=cur===null;cur=k;fade(k);if(first)run(k);else{stop();look(-4,5);/* えらんだほうをちらっと見てから、表情を変える */later(()=>run(k),200)}}
f.onclick=()=>blink();phase(1);
const _rc=renderCond;renderCond=function(){const r=_rc.apply(this,arguments),b=document.getElementById('condBox'),h=b&&b.querySelector('.row-h');if(h){const t=document.createElement('span');t.className='mmt';t.textContent=h.textContent;h.textContent='';h.classList.add('mmrow');h.append(w,t);paint();set(condSel||'none')}return r};
/* 見えていない間（ほかのタブ・スクロールの外）は止める */
if('IntersectionObserver'in window)new IntersectionObserver(es=>{const v=es[es.length-1].isIntersecting;if(v===vis)return;vis=v;w.classList.toggle('off',!v);if(v&&cur!==null)run(cur);else stop()}).observe(f);
try{renderCond()}catch(_){}})();
</script>
'''.replace('__COL__',json.dumps(COL)).replace('__MOON__',MOON).replace('__ACT__',act).replace('__HTML__',html)
s=s[:i]+CSS+JS+s[j:];open(P,'w',encoding='utf8').write(s);print('ok',len(old),len(CSS+JS))
