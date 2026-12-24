# 12/24「いまの気分は？」に、決まった顔（B・見出しのすぐ隣・下は色の帯。ヘッドホンは1「前のまま」を仮に）を入れる。試作 proto29 から移植
import re
P='/home/claude/neochi-app/www/index.html';s=open(P,encoding='utf8').read();B=open('/home/claude/work/proto29/build.py',encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
col=re.search(r"COL=(\{.*?\})\nM=",B,re.S).group(1)
i=B.index('<ellipse class="v v-open"');g0=B.rindex('<g transform="translate(24.5 37)">',0,i);g1=B.index('</g>\n      <g class="hp hp1">')
eyes=re.sub(r'<g class="v v-big">.*?</g>','<circle class="v v-big" r="6.2"/>',B[g0:g1]);eyes=re.sub(r'\n\s*','',eyes)
hp=re.search(r'<g class="hp hp1">(.*?)</g>\n',B,re.S).group(1)
act=B[B.index('const ACT='):B.index("let cur='none',T=[]")].strip()
KF='\n'.join(re.findall(r'@keyframes (?:float|breathe|sway|nod|tilt|pulse|shake|puff|droop|g1|g2|g3)\{.*\}',B))
KF=re.sub(r'@keyframes (\w+)',r'@keyframes mf-\1',KF)
CSS='''<style>
/* ===== いまの気分は？：見出しの隣のまるい顔 ＋ 下の色の帯 ===== */
#condBox{--c1:#d2f5e6;--c2:#62dfd4;--c3:#a6ea7c;--c4:#2f8f93}
#condBox .mfrow{display:flex!important;align-items:center;justify-content:flex-start;gap:14px;min-height:44px}
.mface{position:relative;flex:none;width:40px;height:40px;padding:0;border:0;background:none;cursor:pointer;-webkit-tap-highlight-color:transparent}
.mface .bd{position:absolute;inset:0;transform-origin:50% 62%}
.mface .orb{position:absolute;inset:0;border-radius:50%;overflow:hidden;background:var(--c2);filter:saturate(1.3) contrast(1.1);-webkit-mask-image:radial-gradient(#000 0 100%);mask-image:radial-gradient(#000 0 100%)}
.mface .orb i{position:absolute;border-radius:50%;filter:blur(5px);background:var(--c3)}
.mface .g1{left:52%;top:-16%;width:58%;height:58%;animation:mf-g1 13s ease-in-out infinite}
.mface .g2{left:-18%;top:30%;width:50%;height:50%;opacity:.95;animation:mf-g2 17s ease-in-out infinite}
.mface .g3{left:24%;top:66%;width:60%;height:54%;opacity:.95;animation:mf-g3 15s ease-in-out infinite}
.mface .g4{left:70%;top:44%;width:40%;height:40%;opacity:.85;animation:mf-g2 19s ease-in-out infinite reverse}
.mface .orb .g5{left:58%;top:60%;width:46%;height:46%;background:var(--c4);opacity:.55;animation:mf-g1 21s ease-in-out infinite reverse}
.mface svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.mface .eyes{transition:transform .38s cubic-bezier(.3,.8,.3,1)}
.mface .v{opacity:0;fill:#1d2444;transition:opacity .22s ease,transform .1s ease;transform-box:fill-box;transform-origin:center}
.mface .v.s{fill:none;stroke:#1d2444;stroke-width:5.5;stroke-linecap:round;stroke-linejoin:round}
.mface :is(.v-sleep,.v-happy,.v-line,.v-squint,.v-half,.v-narrow){scale:.6}
'''+'\n'.join(f'.mface[data-eye={e}] .v-{e}'+('{opacity:1}') for e in 'open big sleep happy half line narrow squint wide'.split())+'''
.mface .eyes.blink :is(.v-open,.v-big,.v-half,.v-narrow,.v-wide){transform:scaleY(.08)}
.mface .hb{fill:none;stroke:#f4f0e6;stroke-width:4.6;stroke-linecap:round}.mface .hc{fill:#f4f0e6}.mface .hi{fill:#cfc8b8}
'''+'\n'.join(f'.mface[data-b={b}] .bd{{animation:mf-{b} {t} infinite}}' for b,t in [('float','4.2s ease-in-out'),('breathe','4.8s ease-in-out'),('sway','3.6s ease-in-out'),('nod','2.8s ease-in-out'),('tilt','5s ease-in-out'),('pulse','2.4s ease-in-out'),('shake','.22s linear'),('puff','2.3s ease-in-out'),('droop','3s ease-in-out')])+'\n'+KF+'''
.mface.off *,html.tabsw .mface *{animation-play-state:paused!important}
#condBox .condchips button[aria-pressed=true]{background:var(--c2);border-color:var(--c2);color:#1c2230}
#condBox .condrail{margin-top:10px!important;padding-top:20px!important;padding-bottom:22px!important;background:linear-gradient(180deg,transparent,color-mix(in srgb,var(--c2) 24%,transparent) 16%,color-mix(in srgb,var(--c4) 22%,transparent) 84%,transparent)}
@media (prefers-reduced-motion:reduce){.mface *{animation:none!important}}
</style>
'''
JS='''<script>
/* いまの気分は？の顔：1つの顔を使い回し、欄が描き直されても動きがとぎれないようにする */
(()=>{const COL=__COL__;
__ACT__
const f=document.createElement('button');f.type='button';f.className='mface';f.setAttribute('aria-label','気分の顔');
f.innerHTML=`<span class="bd"><span class="orb"><i class="g1"></i><i class="g2"></i><i class="g3"></i><i class="g4"></i><i class="g5"></i></span><svg viewBox="0 0 72 72" aria-hidden="true"><g class="eyes">__EYES__</g><g>__HP__</g></svg></span>`;
const eyes=f.querySelector('.eyes');let cur=null,want='none',T=[],vis=true;const later=(fn,ms)=>{T.push(setTimeout(fn,ms))},rnd=(a,b)=>a+Math.random()*(b-a),stop=()=>{T.forEach(clearTimeout);T=[]};
const look=(x,y)=>{eyes.style.transform=`translate(${x}px,${y}px)`},blink=()=>{eyes.classList.add('blink');setTimeout(()=>eyes.classList.remove('blink'),120)};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));let now=COL.none.map(hex),id=0;
const paint=()=>{const b=document.getElementById('condBox');if(b)now.forEach((c,i)=>b.style.setProperty('--c'+(i+1),`rgb(${c.map(Math.round).join(',')})`))};
/* 色はパッと変えず、1.4秒かけてじんわり変える */
function fade(to){const from=now.map(c=>c.slice()),tg=to.map(hex),t0=performance.now(),me=++id;const step=n=>{if(me!==id)return;const t=Math.max(0,Math.min(1,(n-t0)/1400)),e=t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;now=from.map((c,i)=>c.map((v,j)=>v+(tg[i][j]-v)*e));paint();if(t<1)requestAnimationFrame(step)};requestAnimationFrame(step)}
function run(k){stop();const a=ACT[k]||ACT.none;
  if(a.seq){let i=0;const st=()=>{const q=a.seq[i%a.seq.length];f.dataset.eye=q[0];f.dataset.b=q[2];i++;later(st,q[1])};st()}else{f.dataset.eye=a.eye;f.dataset.b=a.b}
  if(a.fix)look(a.fix[0],a.fix[1]);
  if(a.gaze){const g=()=>{if(Math.random()<.25)look(0,0);else look(rnd(-a.gaze,a.gaze).toFixed(1),rnd(-a.gaze*.6,a.gaze*.6).toFixed(1));later(g,rnd(900,2600))};later(g,500)}
  if(a.path){let i=0;const g=()=>{const p=a.path[i++%a.path.length];look(p[0],p[1]);later(g,rnd(1300,2300))};later(g,400)}
  if(a.blink){const b=()=>{blink();if(Math.random()<.22)later(blink,260);later(b,rnd(a.blink[0],a.blink[1]))};later(b,rnd(700,a.blink[0]))}}
function set(k){if(k===cur)return;const first=cur===null;cur=k;fade(COL[k]||COL.none);if(first)run(k);else{stop();look(3,5);/* えらんだほうをちらっと見てから、表情を変える */later(()=>run(k),200)}}
f.onclick=()=>blink();
const _rc=renderCond;renderCond=function(){const r=_rc.apply(this,arguments),b=document.getElementById('condBox'),h=b&&b.querySelector('.row-h');if(h){h.classList.add('mfrow');h.append(f);paint();set(condSel||'none')}return r};
/* 見えていない間（ほかのタブ・スクロールの外）は止める */
if('IntersectionObserver'in window)new IntersectionObserver(es=>{const v=es[es.length-1].isIntersecting;if(v===vis)return;vis=v;f.classList.toggle('off',!v);if(v&&cur!==null)run(cur);else stop()}).observe(f);
try{renderCond()}catch(_){}})();
</script>
'''.replace('__COL__',col).replace('__ACT__',act).replace('__EYES__',eyes).replace('__HP__',hp)
k=s.rindex('</body>');s=s[:k]+CSS+JS+s[k:]
# 閉じるとき：たたむ動きといっしょに顔も元に戻す
open(P,'w',encoding='utf8').write(s);print('ok',len(CSS+JS))
