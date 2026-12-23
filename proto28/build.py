# 公式レシピの見せ方の試作（指で動かせる）：①扇のカード ②絵本（ひらく・めくる）
import json
from PIL import Image
D=json.load(open('/home/claude/work/design27/gen/data.json'))['of'];R=[]
for i,r in enumerate(D):
    im=Image.open(f'site/img/oc{i}.jpg').convert('RGB');w,h=im.size;c=im.crop((0,0,w,max(2,h//40))).resize((1,1),Image.BOX).getpixel((0,0))
    R.append(dict(name=r['name'],desc=r['desc'],mins=r['mins'],base=r['base'].replace('（ライブラリー）','').replace('のパチパチ',''),tier=r['tier'],bg='#%02x%02x%02x'%c,steps=[[s['n'],s['min']] for s in r['steps']]))
HTML=r'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>公式レシピの見せ方 試作</title>
<meta name="claude:search" content="ねおちレシピの公式レシピ画面の試作。扇のように並ぶカードと、絵が立ち上がる飛び出す絵本の2パターンを指で動かして確かめるページ。">
<style>
@font-face{font-family:ZM;src:url(fonts/zenmaru-700.woff) format("woff");font-weight:700;font-display:swap}
@font-face{font-family:ZM;src:url(fonts/zenmaru-500.woff) format("woff");font-weight:500;font-display:swap}
@font-face{font-family:NS;src:url(fonts/noto-500.woff) format("woff");font-weight:500;font-display:swap}
:root{--bg:#14182a;--tx:#f2f1f4;--mu:#a8a9b1;--gold:#e6da92;--ink:#1c2230;--paper:#f6efe2;--pink:#3a3128}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;background:var(--bg);color:var(--tx);font-family:NS,"Noto Sans JP",system-ui,sans-serif;font-weight:500;overscroll-behavior:none}
button{font:inherit;color:inherit;border:0;background:none;padding:0;cursor:pointer}
.app{max-width:430px;margin:0 auto;min-height:100dvh;padding:calc(env(safe-area-inset-top) + 14px) 0 28px;overflow:hidden;background:radial-gradient(120% 50% at 55% -8%,rgba(230,224,160,.2),rgba(120,150,130,.07) 45%,transparent 72%) top/100% 100vh no-repeat}
.top{display:flex;align-items:baseline;gap:10px;padding:0 20px}
.top h1{margin:0;font:700 20px/1.4 ZM,sans-serif}
.top small{font-size:11px;padding:3px 9px;border-radius:999px;border:1px solid rgba(255,255,255,.22);color:var(--mu)}
.seg{display:flex;gap:6px;margin:12px 20px 0;padding:4px;border-radius:16px;background:rgba(255,255,255,.06)}
.seg button{flex:1;height:44px;border-radius:12px;font:700 13.5px/1 ZM,sans-serif;color:var(--mu);transition:background .25s,color .25s}
.seg button[aria-pressed=true]{background:var(--gold);color:var(--ink)}
.lead{margin:12px 20px 0;font-size:12.5px;line-height:1.7;color:var(--mu)}
.view{display:none}.view.on{display:block}
/* ---------- ① 扇のカード ---------- */
.fan{position:relative;height:486px;margin-top:10px;touch-action:pan-y;user-select:none;-webkit-user-select:none}
.fc{position:absolute;left:50%;top:14px;width:236px;height:372px;margin-left:-118px;border-radius:14px;overflow:hidden;box-shadow:0 18px 34px rgba(0,0,0,.42);will-change:transform;display:block;text-align:left}
.fc img{position:absolute;left:0;right:0;bottom:0;width:100%;height:236px;object-fit:cover;pointer-events:none}
.fct{position:absolute;left:16px;right:14px;top:14px;display:flex;flex-direction:column;gap:6px;color:#2b2438}
.fct small{font:700 11px/1 ZM,sans-serif;letter-spacing:.08em;opacity:.7}
.fct b{font:700 21px/1.32 ZM,sans-serif;word-break:keep-all;overflow-wrap:anywhere;text-wrap:balance}
.fct span{font-size:11.5px;line-height:1.4;opacity:.78}
.fc .tag{align-self:flex-start;margin-top:2px;padding:5px 10px;border-radius:999px;background:rgba(20,24,42,.78);color:#fff;font:700 10.5px/1.2 ZM,sans-serif;font-style:normal}
.cta{position:absolute;left:50%;top:352px;transform:translateX(-50%);width:252px;height:70px;border-radius:35px;background:var(--gold);color:var(--ink);box-shadow:0 12px 26px rgba(0,0,0,.45),0 0 0 4px var(--bg);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;z-index:300}
.cta b{font:700 19px/1 ZM,sans-serif;display:flex;align-items:center;gap:8px}
.cta span{font-size:11px;line-height:1;opacity:.75}
.cta svg{width:18px;height:18px;fill:currentColor}
.arr{position:absolute;top:365px;width:44px;height:44px;display:grid;place-items:center;z-index:300;color:var(--gold)}
.arr svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.arr.l{left:calc(50% - 178px)}.arr.r{left:calc(50% + 134px)}
.dots{position:absolute;left:0;right:0;top:446px;display:flex;justify-content:center;gap:6px}
.dots i{width:6px;height:6px;border-radius:3px;background:rgba(255,255,255,.26);transition:width .3s,background .3s}
.dots i.on{width:18px;background:var(--gold)}
/* ---------- ② 飛び出す絵本（断面：手前の小口がわから見る） ---------- */
.scene{position:relative;height:312px;margin-top:2px;touch-action:pan-y;user-select:none;-webkit-user-select:none}
.stage{position:absolute;left:50%;top:0;width:390px;height:312px;margin-left:-195px}
.stage svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.halo{position:absolute;left:35px;top:6px;width:320px;height:250px;border-radius:50%;background:radial-gradient(closest-side,color-mix(in srgb,var(--pc,#e6da92) 46%,transparent),transparent);opacity:0;pointer-events:none}
.pops{position:absolute;inset:0;pointer-events:none}
.ly{position:absolute;transform-origin:50% 100%;opacity:0;will-change:transform}
.arch{width:218px;height:172px;border-radius:109px 109px 5px 5px;background:radial-gradient(70% 60% at 50% 34%,color-mix(in srgb,var(--pc) 72%,#f6ead0),color-mix(in srgb,var(--pc) 82%,#b89a6a) 62%,color-mix(in srgb,var(--pc) 62%,#5a3c18));box-shadow:inset 0 0 0 3.5px rgba(246,234,208,.85),inset 0 0 0 4.5px rgba(60,40,10,.1),inset 0 -34px 34px -20px rgba(40,25,5,.42);overflow:hidden}
.arch::after{content:"";position:absolute;inset:0;background:url(tex/paper.jpg) 0 0/140px;mix-blend-mode:multiply;opacity:.75}
.arch svg{position:absolute;inset:0;width:100%;height:100%}
.arch circle{animation:tw 3.4s ease-in-out infinite}.arch circle:nth-child(2n){animation-delay:1.1s}.arch circle:nth-child(3n){animation-delay:2.1s}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.25}}
.hill{width:96px;height:58px;border-radius:60% 60% 4px 4px/90% 90% 4px 4px;background:url(tex/paper.jpg) 0 0/120px,linear-gradient(180deg,#f3e6c4,#d9c79c);background-blend-mode:multiply;box-shadow:inset 0 2px 0 rgba(255,255,255,.9),inset 0 -14px 14px -8px rgba(40,25,5,.25),0 3px 5px rgba(40,25,5,.3)}
.obj{width:200px;height:150px;display:flex;align-items:flex-end;justify-content:center}
.obj img{max-width:192px;max-height:146px;filter:drop-shadow(1.6px 0 0 #fffdf8) drop-shadow(-1.6px 0 0 #fffdf8) drop-shadow(0 1.6px 0 #fffdf8) drop-shadow(0 -1.6px 0 #fffdf8) drop-shadow(0 5px 4px rgba(40,25,5,.36))}
.fore{width:232px;height:30px}
.fore svg{width:100%;height:100%;overflow:visible;filter:drop-shadow(0 -1px 0 rgba(255,255,255,.75)) drop-shadow(0 3px 3px rgba(40,25,5,.3))}
.sarr{position:absolute;top:96px;width:44px;height:44px;display:grid;place-items:center;color:var(--gold);z-index:5}
.sarr svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.sarr.l{left:4px}.sarr.r{right:4px}.sarr[hidden]{display:none}
.binfo{margin:4px 20px 0;min-height:118px;text-align:center;transition:opacity .25s}
.binfo.sw{opacity:0}
.binfo .cnt{font:700 12px/1 ZM,sans-serif;letter-spacing:.14em;color:var(--gold)}
.binfo h3{margin:8px 0 0;font:700 22px/1.35 ZM,sans-serif}
.binfo p{margin:6px 0 0;font-size:12.5px;line-height:1.65;color:var(--mu);word-break:keep-all;overflow-wrap:anywhere}
.bst{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;margin:12px 0 0;padding:0 20px}
.bst::-webkit-scrollbar{display:none}
.bst span{flex:none;height:32px;padding:0 11px 0 6px;border-radius:16px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);display:flex;align-items:center;gap:6px;font:700 12px/1 ZM,sans-serif}
.bst span i{width:18px;height:18px;border-radius:50%;background:var(--sc);color:#1c2230;font:700 10.5px/18px ZM,sans-serif;font-style:normal;text-align:center}
.under{display:flex;flex-direction:column;align-items:center;gap:2px;margin-top:16px;padding:0 20px}
.play{width:100%;max-width:330px;height:60px;border-radius:30px;background:var(--gold);color:var(--ink);font:700 17px/1 ZM,sans-serif;display:flex;align-items:center;justify-content:center;gap:8px;box-shadow:0 10px 22px rgba(0,0,0,.4)}
.play svg{width:18px;height:18px;fill:currentColor}
.play:disabled{background:rgba(255,255,255,.1);color:var(--mu);box-shadow:none}
.link{height:44px;padding:0 14px;font-size:12.5px;color:var(--mu);text-decoration:underline;text-underline-offset:3px}
.toast{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom) + 22px);transform:translate(-50%,20px);padding:11px 18px;border-radius:999px;background:rgba(31,36,51,.96);border:1px solid rgba(255,255,255,.14);font-size:12.5px;opacity:0;transition:opacity .3s,transform .3s;pointer-events:none;white-space:nowrap;z-index:900}
.toast.on{opacity:1;transform:translate(-50%,0)}
</style>
</head>
<body>
<div class="app">
 <div class="top"><h1>公式レシピ</h1><small>見せ方の試作</small></div>
 <div class="seg" role="group" aria-label="見せ方をえらぶ"><button id="tab1" aria-pressed="true">① 扇のカード</button><button id="tab2" aria-pressed="false">② 飛び出す絵本</button></div>
 <section class="view on" id="v1">
  <p class="lead">左右にスワイプすると、カードが扇のように入れかわります。はしのカードをタップしても動きます。</p>
  <div class="fan" id="fan">
   <button class="arr l" id="fPrev" aria-label="まえのレシピ"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
   <button class="cta" id="fPlay"><b><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg>このコースを流す</b><span id="fSub"></span></button>
   <button class="arr r" id="fNext" aria-label="つぎのレシピ"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
   <div class="dots" id="fDots"></div>
  </div>
 </section>
 <section class="view" id="v2">
  <p class="lead" id="bLead">本をタップするとひらいて、絵が立ち上がります。</p>
  <div class="scene" id="scene">
   <div class="stage">
    <div class="halo" id="halo"></div>
    <svg id="svB" viewBox="0 0 390 312" aria-hidden="true"><defs>
      <radialGradient id="gTb" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
      <linearGradient id="gFar" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#2a1c08" stop-opacity="0"/><stop offset="1" stop-color="#2a1c08" stop-opacity=".22"/></linearGradient>
      <linearGradient id="gGut" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2a1c08" stop-opacity="0"/><stop offset=".5" stop-color="#2a1c08" stop-opacity=".34"/><stop offset="1" stop-color="#2a1c08" stop-opacity="0"/></linearGradient>
      <pattern id="pPaper" width="128" height="128" patternUnits="userSpaceOnUse"><image href="tex/paper.jpg" width="128" height="128"/></pattern><pattern id="pLea" width="96" height="96" patternUnits="userSpaceOnUse"><rect width="96" height="96" fill="#6a2f22"/><image href="tex/leather.jpg" width="96" height="96" style="mix-blend-mode:multiply"/></pattern><pattern id="pWood" width="256" height="256" patternUnits="userSpaceOnUse"><rect width="256" height="256" fill="#4a3324"/><image href="tex/wood.jpg" width="256" height="256" style="mix-blend-mode:multiply"/></pattern>
      <linearGradient id="gDesk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14182a" stop-opacity="1"/><stop offset=".3" stop-color="#14182a" stop-opacity=".25"/><stop offset=".75" stop-color="#14182a" stop-opacity=".45"/><stop offset="1" stop-color="#14182a" stop-opacity="1"/></linearGradient>
      <linearGradient id="gRib" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6e211d"/><stop offset=".5" stop-color="#a23a33"/><stop offset="1" stop-color="#6a1f1b"/></linearGradient>
     </defs>
     <rect x="-20" y="196" width="430" height="112" fill="url(#pWood)"/><rect x="-20" y="196" width="430" height="112" fill="url(#gDesk)"/><ellipse cx="195" cy="262" rx="190" ry="20" fill="url(#gTb)"/>
     <g id="gSurf"></g><ellipse id="pShadow" cx="195" cy="196" rx="112" ry="13" fill="#2a1c08" opacity="0"/>
    </svg>
    <div class="pops" id="pops">
     <div class="ly arch" id="ly0"><svg viewBox="0 0 218 172"><g fill="#fffdf6"><circle cx="46" cy="56" r="1.800"/><circle cx="72" cy="30" r="1.300"/><circle cx="104" cy="20" r="1.600"/><circle cx="150" cy="34" r="1.200"/><circle cx="184" cy="74" r="1.500"/><circle cx="30" cy="92" r="1.100"/><circle cx="128" cy="48" r="1"/></g><path d="M176 40a13 13 0 1 1-13.500-15.500a10.500 10.500 0 0 0 13.500 15.500z" fill="#f3e7a6"/></svg></div>
     <div class="ly hill" id="ly1"></div><div class="ly hill" id="ly2"></div>
     <div class="ly obj" id="ly3"><img id="popI" alt="" draggable="false"></div>
     <div class="ly fore" id="ly4"><svg viewBox="0 0 232 30" preserveAspectRatio="none"><path id="foreP" d="M0 30V14q14.500-16 29-2q14.500-16 29-2q14.500-16 29-2q14.500-16 29-2q14.500-16 29-2q14.500-16 29-2q14.500-16 29-2q14.500-16 29 2V30z"/></svg></div>
    </div>
    <svg id="svF" viewBox="0 0 390 312" aria-hidden="true"><g id="gSheet"></g><g id="gFront"></g>
     <g id="rib"><path d="M188 252h14v38l-7-6.500l-7 6.500z" fill="url(#gRib)" stroke="#4a1512" stroke-width=".6"/><text id="ribT" x="195" y="274" text-anchor="middle" font-family="ZM,sans-serif" font-weight="700" font-size="9.500" fill="#f0dfa0">01</text></g>
    </svg>
   </div>
   <button class="sarr l" id="bPrev" aria-label="まえのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
   <button class="sarr r" id="bNext" aria-label="つぎのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
  </div>
  <div class="binfo" id="bInfo"><div class="cnt" id="bPos">表紙</div><h3 id="bName">公式レシピ帳</h3><p id="bDesc">10のコースが入っています。</p></div>
  <div class="bst" id="bSt"></div>
  <div class="under"><button class="play" id="bPlay" disabled><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg><span id="bPlayT">本をひらいてください</span></button><button class="link" id="bClose" hidden>本をとじる</button></div>
 </section>
</div>
<div class="toast" id="toast" role="status"></div>
<script>
const R=__DATA__;const N=R.length,$=s=>document.querySelector(s),two=v=>(v<10?'0':'')+v;
const TIER={ad:'広告で開く',paid:'プレミアム'};
let tT=0;function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('on');clearTimeout(tT);tT=setTimeout(()=>e.classList.remove('on'),1900)}
const sub=r=>'約'+r.mins+'分・'+r.steps.length+'つの音・朝まで'+r.base;
/* 横に引いたかどうかを見分ける共通の道具 */
function dragX(el,{start,move,end,tap}){let on=false,lock=0,x0=0,y0=0,t0=0,lx=0,lt=0,v=0,id=null;
  el.addEventListener('pointerdown',e=>{if(e.button)return;on=true;lock=0;x0=lx=e.clientX;y0=e.clientY;t0=lt=performance.now();v=0;id=e.pointerId});
  el.addEventListener('pointermove',e=>{if(!on||e.pointerId!==id)return;const dx=e.clientX-x0,dy=e.clientY-y0;
    if(!lock){if(Math.abs(dx)>8&&Math.abs(dx)>Math.abs(dy)){lock=1;try{el.setPointerCapture(id)}catch(_){}start&&start()}else if(Math.abs(dy)>10){on=false;return}else return}
    const now=performance.now();if(now>lt){v=.7*v+.3*(e.clientX-lx)/(now-lt);lx=e.clientX;lt=now}move(dx);e.preventDefault()});
  const up=e=>{if(!on||e.pointerId!==id)return;on=false;if(lock)end(e.clientX-x0,v);else if(e.type==='pointerup'&&performance.now()-t0<400)tap&&tap(e)};
  el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up)}
/* ---------- ① 扇のカード ---------- */
(function(){const fan=$('#fan'),STEP=250;let pos=0,raf=0;
  const cards=R.map((r,i)=>{const b=document.createElement('div');b.className='fc';b.style.background=r.bg;b.dataset.i=i;
    b.innerHTML=`<div class="fct"><small>№${two(i+1)}</small><b>${r.name}</b><span>約${r.mins}分・${r.steps.length}つの音</span>${TIER[r.tier]?`<em class="tag">${TIER[r.tier]}</em>`:''}</div><img alt="" src="img/oc${i}.jpg" draggable="false">`;fan.prepend(b);return b});
  $('#fDots').innerHTML=R.map(()=>'<i></i>').join('');const dots=[...$('#fDots').children];
  const wrap=d=>((d%N)+N+N/2)%N-N/2;const cur=()=>((Math.round(pos)%N)+N)%N;
  function draw(){cards.forEach((c,i)=>{const d=wrap(i-pos),a=Math.abs(d),s=Math.sign(d);
      const x=d*STEP,y=Math.min(a,2)*22,rot=Math.max(-2,Math.min(2,d))*3.4,sc=1-Math.min(a,1)*.07;
      c.style.transform=`translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(3)})`;c.style.zIndex=200-Math.round(a*20);c.style.visibility=a>2.4?'hidden':''});
    const k=cur();dots.forEach((d,i)=>d.classList.toggle('on',i===k));$('#fSub').textContent=sub(R[k])}
  function go(to,ms=420){cancelAnimationFrame(raf);const from=pos,t0=performance.now();const f=now=>{const t=Math.min(1,(now-t0)/ms),e=1-Math.pow(1-t,3);pos=from+(to-from)*e;draw();if(t<1)raf=requestAnimationFrame(f);else{pos=to;draw()}};raf=requestAnimationFrame(f)}
  let p0=0;dragX(fan,{start(){cancelAnimationFrame(raf);p0=pos},move(dx){pos=p0-dx/STEP;draw()},end(dx,v){let to=Math.round(pos-v*.55);to=Math.max(Math.round(p0)-2,Math.min(Math.round(p0)+2,to));go(to)},
    tap(e){const c=e.target.closest('.fc');if(!c)return;const d=wrap(+c.dataset.i-Math.round(pos));if(d)go(Math.round(pos)+d)}});
  $('#fPrev').onclick=()=>go(Math.round(pos)-1);$('#fNext').onclick=()=>go(Math.round(pos)+1);
  $('#fPlay').onclick=()=>{const r=R[cur()];toast(TIER[r.tier]?'「'+r.name+'」は'+TIER[r.tier]+'（試作なので音は出ません）':'「'+r.name+'」を流します（試作なので音は出ません）')};
  draw()})();
/* ---------- ② 飛び出す絵本（断面） ----------
   本を手前の小口がわから、ほんの少し上から見る。x＝左右、z＝高さ、d＝奥行き。紙は12本の細い帯でできていて、帯ごとの角度でしなりを作る */
(function(){const sc=$('#scene'),NS='http://www.w3.org/2000/svg';
  const NN=12,W=12.5,D=190,SE=.25,PS=.15,CX=195,Y0=246,PHI=[50,26,10,2,-1,-2,-2,-2,-2,-2,-1.5,-1.5];
  const rad=a=>a*Math.PI/180,cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),io=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,out=t=>1-Math.pow(1-t,3),back=t=>{const c=1.9;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
  const pj=(x,z,d)=>{const k=1-PS*d/D;return [CX+x*k,Y0-z*k-d*SE]},f1=v=>v.toFixed(1);
  const el=(tag,par,at)=>{const e=document.createElementNS(NS,tag);for(const k in at)e.setAttribute(k,at[k]);par.appendChild(e);return e};
  function tween(ms,fn,done){const t0=performance.now();const f=now=>{const t=Math.min(1,(now-t0)/ms);fn(t);if(t<1)requestAnimationFrame(f);else done&&done()};requestAnimationFrame(f)}
  /* 帯の角度（度：0＝右へねている、90＝立っている、180＝左へねている）から、断面の点をつくる */
  function curve(ang,x0,z0){const p=[[x0,z0]];let x=x0,z=z0;for(const a of ang){x+=W*Math.cos(rad(a));z+=W*Math.sin(rad(a));p.push([x,z])}return p}
  /* 紙の明るさ：左上からの光。立っている面ほど暗く、光のほうを向いた面ほど明るい */
  function shade(a){const s=Math.sin(rad(a)),c=Math.cos(rad(a));let dot=c>=0?(.45*s+.89*c):(-.45*s-.89*c);const b=.68+.32*Math.max(0,dot);return `rgb(${Math.round(240*b)},${Math.round(226*b)},${Math.round(194*b)})`}
  /* 面（手前のふちから奥のふちまでの帯）をまとめて持つ */
  function Band(par){const q=[];for(let k=0;k<NN;k++)q.push(el('path',par,{'stroke-width':'.7','stroke-linejoin':'round'}));const tex=el('path',par,{fill:'url(#pPaper)',opacity:'.5',style:'mix-blend-mode:multiply'}),far=el('path',par,{fill:'url(#gFar)'});
    return {set(pts,ang){let fp='';for(let k=0;k<NN;k++){const a=pj(pts[k][0],pts[k][1],0),b=pj(pts[k+1][0],pts[k+1][1],0),c=pj(pts[k+1][0],pts[k+1][1],D),d=pj(pts[k][0],pts[k][1],D),col=shade(ang[k]);
        q[k].setAttribute('d',`M${f1(a[0])} ${f1(a[1])}L${f1(b[0])} ${f1(b[1])}L${f1(c[0])} ${f1(c[1])}L${f1(d[0])} ${f1(d[1])}Z`);q[k].setAttribute('fill',col);q[k].setAttribute('stroke',col)}
      const n=pts.map(p=>pj(p[0],p[1],0)),fr=pts.map(p=>pj(p[0],p[1],D));const dd='M'+n.map(p=>f1(p[0])+' '+f1(p[1])).join('L')+'L'+fr.reverse().map(p=>f1(p[0])+' '+f1(p[1])).join('L')+'Z';far.setAttribute('d',dd);tex.setAttribute('d',dd)},
     show(v){q.forEach(e=>e.style.display=v?'':'none');far.style.display=tex.style.display=v?'':'none'}}}
  const gSurf=$('#gSurf'),gSheet=$('#gSheet'),gFront=$('#gFront');
  const bR=Band(gSurf),bL=Band(gSurf),gut=el('path',gSurf,{fill:'url(#gGut)',opacity:0,d:(()=>{const a=pj(-13,15,0),b=pj(13,15,0),c=pj(13,15,D),d=pj(-13,15,D);return `M${f1(a[0])} ${f1(a[1])}L${f1(b[0])} ${f1(b[1])}L${f1(c[0])} ${f1(c[1])}L${f1(d[0])} ${f1(d[1])}Z`})()}),shR=el('path',gSurf,{fill:'#2a1c08',opacity:0}),shL=el('path',gSurf,{fill:'#2a1c08',opacity:0}),bS=Band(gSheet);
  const sEdgeF=el('path',gSheet,{fill:'none',stroke:'#e9dfca','stroke-width':'1'}),sEdge=el('path',gSheet,{fill:'none',stroke:'#b9aa88','stroke-width':'1.5','stroke-linecap':'round','stroke-linejoin':'round'});
  /* 手前の断面：紙のたば（線で1枚ずつを見せる）、表紙、背 */
  const FR=[.1,.19,.3,.38,.5,.57,.69,.78,.9];const spine=el('path',gFront,{fill:'url(#pLea)',stroke:'#2a120b','stroke-width':'.8'}),spG=el('path',gFront,{fill:'none',stroke:'#c9a85a','stroke-width':'.9',opacity:'.8'});
  const stk=[0,1].map(()=>({body:el('path',gFront,{fill:'#dccba2'}),tx:el('path',gFront,{fill:'url(#pPaper)',opacity:'.6',style:'mix-blend-mode:multiply'}),lines:FR.map((f,j)=>el('path',gFront,{fill:'none',stroke:'#7d6a45','stroke-width':j%3?'.5':'.8',opacity:j%2?'.45':'.7'})),top:el('path',gFront,{fill:'none',stroke:'#f3e7c6','stroke-width':'1','stroke-linecap':'round'}),
    cov:el('path',gFront,{fill:'none',stroke:'url(#pLea)','stroke-width':'6.500','stroke-linecap':'round'}),gold:el('path',gFront,{fill:'none',stroke:'#c9a85a','stroke-width':'.8','stroke-linecap':'round',opacity:'.8'})}));
  const P=(x,z)=>{const p=pj(x,z,0);return f1(p[0])+' '+f1(p[1])};
  /* rho＝本のひらきぐあい（度：0＝ひらききった、80＝ほぼとじて立っている） */
  let RHO=72;const GAP=7;
  function half(side,rho){const fl=1-.86*Math.min(1,rho/72),ang=PHI.map(a=>a*fl+rho),g0=.6+3.6*fl,g=[-g0*Math.sin(rad(rho)),g0*Math.cos(rad(rho))];const GX=GAP*Math.cos(rad(rho))+1;let top=curve(ang,g[0]+GX,g[1]);const L=top[NN][0]*Math.cos(rad(rho))+top[NN][1]*Math.sin(rad(rho));
    let bot=[];for(let k=0;k<=NN;k++){const r=(L-2.5)*k/NN;bot.push([GX+r*Math.cos(rad(rho)),r*Math.sin(rad(rho))])}
    if(side<0){top=top.map(p=>[-p[0],p[1]]);bot=bot.map(p=>[-p[0],p[1]])}
    return {top,bot,ang:side<0?ang.map(a=>180-a):ang}}
  function book(rho){RHO=rho;[1,-1].forEach((side,i)=>{const h=half(side,rho),S=stk[i];(side>0?bR:bL).set(h.top,h.ang);
      S.body.setAttribute('d','M'+h.top.map(p=>P(p[0],p[1])).join('L')+'L'+h.bot.slice().reverse().map(p=>P(p[0],p[1])).join('L')+'Z');
      S.tx.setAttribute('d',S.body.getAttribute('d'));S.lines.forEach((ln,j)=>{const f=FR[j];ln.setAttribute('d','M'+h.top.map((p,k)=>P(h.bot[k][0]+(p[0]-h.bot[k][0])*f,h.bot[k][1]+(p[1]-h.bot[k][1])*f)).join('L'))});
      S.top.setAttribute('d','M'+h.top.map(p=>P(p[0],p[1])).join('L'));
      const nx=side*Math.sin(rad(rho)),nz=-Math.cos(rad(rho)),e=h.bot[NN],ex=e[0]+side*7*Math.cos(rad(rho)),ez=e[1]+7*Math.sin(rad(rho));
      const sx=side*(GAP+1);S.cov.setAttribute('d',`M${P(sx+nx*3.4,nz*3.4)}L${P(ex+nx*3.4,ez+nz*3.4)}`);S.gold.setAttribute('d',`M${P(sx+nx*3.4+side*8*Math.cos(rad(rho)),nz*3.4+8*Math.sin(rad(rho)))}L${P(ex+nx*3.4-side*4*Math.cos(rad(rho)),ez+nz*3.4-4*Math.sin(rad(rho)))}`);
      const sh=side>0?shR:shL;sh.setAttribute('d','M'+h.top.map(p=>P(p[0],p[1])).join('L')+'L'+h.top.slice().reverse().map(p=>{const q=pj(p[0],p[1],D);return f1(q[0])+' '+f1(q[1])}).join('L')+'Z')});
    {const w=GAP+5,a=P(-w,1.5),b=P(w,1.5);spine.setAttribute('d',`M${a}L${b}Q${P(w+3,-5)} ${P(w-3,-9)}Q${P(0,-12.5)} ${P(-w+3,-9)}Q${P(-w-3,-5)} ${a}Z`);spG.setAttribute('d',`M${P(-w+1,-3)}Q${P(0,-6)} ${P(w-1,-3)}M${P(-w+3,-6.500)}Q${P(0,-9.500)} ${P(w-3,-6.500)}`)}gut.setAttribute('opacity',(1-Math.min(1,rho/40)).toFixed(2))}
  /* めくる紙：e＝0（右にねている）〜1（左にねている）。先のほうが先に進み、根もとがおくれて、しなる */
  function sheet(e){if(e==null){bS.show(false);sEdge.style.display=sEdgeF.style.display='none';shR.setAttribute('opacity',0);shL.setAttribute('opacity',0);return}
    bS.show(true);sEdge.style.display=sEdgeF.style.display='';const C=62*Math.sin(Math.PI*e);
    const ang=PHI.map((a,k)=>{const g=Math.pow((k+.5)/NN,1.25);return cl(a+(180-2*a)*e+C*(g-.42),-3,183)});
    const pts=curve(ang,(GAP+1)*(1-2*e),4.8);bS.set(pts,ang);sEdge.setAttribute('d','M'+pts.map(p=>P(p[0],p[1])).join('L'));sEdgeF.setAttribute('d','M'+pts.map(p=>{const q=pj(p[0],p[1],D);return f1(q[0])+' '+f1(q[1])}).join('L'));
    const m=ang.reduce((x,y)=>x+y,0)/NN;shR.setAttribute('opacity',(Math.max(0,Math.cos(rad(m)))*Math.sin(Math.PI*cl(e*1.6))*.2).toFixed(3));shL.setAttribute('opacity',(Math.max(0,-Math.cos(rad(m)))*Math.sin(Math.PI*cl((1-e)*1.6))*.2).toFixed(3))}
  /* 立ち上がる絵：奥から、台紙・左右の丘・絵・手前のふち。奥のものから順に立つ */
  const LY=[{e:$('#ly0'),x:0,d:132,dl:0},{e:$('#ly1'),x:-78,d:108,dl:.1},{e:$('#ly2'),x:80,d:100,dl:.16},{e:$('#ly3'),x:0,d:72,dl:.22},{e:$('#ly4'),x:0,d:40,dl:.34}];
  LY.forEach(l=>{const k=1-PS*l.d/D,p=pj(l.x,20,l.d);l.k=k;l.e.style.left=p[0]+'px';l.e.style.top=p[1]+'px'});
  const halo=$('#halo'),pSh=$('#pShadow'),popI=$('#popI'),pops=$('#pops');
  function pop(a,rise){LY.forEach(l=>{const t=cl((a-l.dl)/(1-.34)),u=rise?back(t):t,sy=.16+.84*u;l.e.style.transform=`translate(-50%,-100%) scale(${l.k.toFixed(3)}) scaleY(${sy.toFixed(3)})`;l.e.style.opacity=cl(t*5)});halo.style.opacity=cl(a)*.9;pSh.setAttribute('opacity',(cl(a)*.3).toFixed(2))}
  function popSet(i){const c=R[i].bg;pops.style.setProperty('--pc',c);halo.style.setProperty('--pc',c);popI.src='pop/p'+i+'.png';$('#foreP').setAttribute('fill',`color-mix(in srgb,${c} 62%,#4a3618)`);$('#ribT').textContent=two(i+1)}
  /* 下の説明 */
  const info=$('#bInfo');let cur=0,open=false,busy=false;
  function show(){const r=R[cur];$('#bPos').textContent=open?two(cur+1)+' / '+two(N)+(TIER[r.tier]?'　・　'+TIER[r.tier]:''):'表紙';$('#bName').textContent=open?r.name:'公式レシピ帳';$('#bDesc').textContent=open?r.desc:N+'のコースが入っています。';
    $('#bSt').innerHTML=open?r.steps.map((z,k)=>`<span style="--sc:color-mix(in srgb,${r.bg} ${88-k%3*14}%,#fff)"><i>${k+1}</i>${z[0]}</span>`).join(''):'';$('#bSt').scrollLeft=0;
    $('#bPlay').disabled=!open;$('#bPlayT').textContent=open?'このコースを流す':'本をひらいてください';$('#bClose').hidden=!open;$('#bPrev').hidden=$('#bNext').hidden=!open;$('#rib').style.opacity=open?1:0;
    $('#bLead').textContent=open?'左右にスワイプすると、絵がたたまれ、紙がしなってめくれて、次の絵が立ち上がります。':'本をタップするとひらいて、絵が立ち上がります。'}
  function swapInfo(){info.classList.add('sw');setTimeout(()=>{show();info.classList.remove('sw')},200)}
  function prog(dir,p){pop(1-cl(p/.2),false);const e=io(cl((p-.12)/.88));sheet(dir>0?e:1-e)}
  function finish(n){cur=n;sheet(null);popSet(cur);swapInfo();tween(820,t=>pop(t,true),()=>{pop(1,true);busy=false})}
  function turn(dir){if(!open||busy)return;busy=true;const n=(cur+dir+N)%N;tween(1050,p=>prog(dir,p),()=>finish(n))}
  function openBook(){if(open||busy)return;busy=true;popSet(cur);tween(1150,t=>{book(72*(1-out(cl(t/.7))));pop(cl((t-.38)/.62),true)},()=>{book(0);pop(1,true);open=true;swapInfo();busy=false})}
  function closeBook(){if(!open||busy)return;busy=true;open=false;swapInfo();tween(900,t=>{pop(1-cl(t/.3),false);book(72*io(cl((t-.2)/.8)))},()=>{book(72);pop(0,false);busy=false})}
  let dd=0,dn=0,dp=0;
  dragX(sc,{start(){dd=0},
    move(dx){if(!open)return;if(!dd){if(busy)return;dd=dx<0?1:-1;busy=true;dn=(cur+dd+N)%N}dp=cl((dd>0?-dx:dx)/230);prog(dd,dp)},
    end(dx,v){if(!dd){if(!open&&Math.abs(dx)>30)openBook();return}const d=dd,n=dn,p0=dp;dd=0;const go=p0>.3||(d>0?v<-.35:v>.35);
      if(go)tween(Math.max(260,(1-p0)*820),t=>prog(d,p0+(1-p0)*t),()=>finish(n));
      else tween(Math.max(180,p0*520),t=>prog(d,p0*(1-t)),()=>{sheet(null);pop(1,true);busy=false})},
    tap(e){if(e.target.closest('.sarr'))return;if(!open)openBook()}});
  $('#bNext').onclick=()=>turn(1);$('#bPrev').onclick=()=>turn(-1);$('#bClose').onclick=closeBook;
  $('#bPlay').onclick=()=>{const r=R[cur];toast(TIER[r.tier]?'「'+r.name+'」は'+TIER[r.tier]+'（試作なので音は出ません）':'「'+r.name+'」を流します（試作なので音は出ません）')};
  book(72);sheet(null);popSet(cur);pop(0,false);show()})();
/* 見せ方の切りかえ */
[['#tab1','#v1'],['#tab2','#v2']].forEach(([b,v],k,all)=>{$(b).onclick=()=>all.forEach(([b2,v2])=>{$(b2).setAttribute('aria-pressed',String(b2===b));$(v2).classList.toggle('on',v2===v)})});
</script>
</body>
</html>
'''
open('site/index.html','w').write(HTML.replace('__DATA__',json.dumps(R,ensure_ascii=False)));print('ok',len(HTML))
