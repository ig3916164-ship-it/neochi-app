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
/* ---------- ② 飛び出す絵本（写真の本） ---------- */
.scene{position:relative;height:calc(288px*var(--k,1));margin-top:2px;touch-action:pan-y;user-select:none;-webkit-user-select:none;overflow:hidden}
.stage{position:absolute;left:50%;top:0;width:390px;height:292.5px;margin-left:-195px;transform:scale(var(--k,1));transform-origin:50% 0}
.mv{position:absolute;left:0;top:0;width:473.6px;height:292.5px;will-change:transform}
.mv>img{position:absolute;left:0;top:0;width:473.6px;height:292.5px;opacity:0;visibility:hidden;pointer-events:none;-webkit-user-drag:none}
.fade{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(20,24,42,0) 84%,#14182a 100%),linear-gradient(90deg,#14182a 0,rgba(20,24,42,0) 5%,rgba(20,24,42,0) 95%,#14182a 100%)}
.pops{position:absolute;left:0;top:0;width:390px;height:292.5px;z-index:5;pointer-events:none;filter:saturate(.86) brightness(.97)}
.psh{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgba(28,16,4,.9),rgba(28,16,4,0));opacity:0}
.ly{position:absolute;transform-origin:50% 100%;opacity:0;will-change:transform}
.arch{width:218px;height:172px;border-radius:109px 109px 4px 4px;background:radial-gradient(70% 60% at 50% 30%,color-mix(in srgb,var(--pc) 66%,#f1e6cb),color-mix(in srgb,var(--pc) 78%,#b89a6a) 62%,color-mix(in srgb,var(--pc) 58%,#4e3414));box-shadow:inset 0 0 0 3.5px rgba(238,228,204,.9),inset 0 0 0 4.5px rgba(60,40,10,.14),inset 0 -40px 36px -20px rgba(34,20,4,.5),0 1px 0 rgba(255,250,235,.5);overflow:hidden}
.arch::after{content:"";position:absolute;inset:0;background:url(tex/paper.jpg) 0 0/140px;mix-blend-mode:multiply;opacity:.8}
.arch svg{position:absolute;inset:0;width:100%;height:100%}
.hill{width:96px;height:58px;border-radius:60% 60% 3px 3px/90% 90% 3px 3px;background:url(tex/paper.jpg) 0 0/120px,linear-gradient(180deg,#ece0c2,#c9b78e);background-blend-mode:multiply;box-shadow:inset 0 1.5px 0 rgba(255,250,235,.85),inset 0 -16px 14px -8px rgba(34,20,4,.32),0 2px 4px rgba(34,20,4,.35)}
.obj{width:200px;height:150px;display:flex;align-items:flex-end;justify-content:center}
.obj img{max-width:192px;max-height:146px;filter:drop-shadow(1.5px 0 0 #efe5cc) drop-shadow(-1.5px 0 0 #efe5cc) drop-shadow(0 1.5px 0 #efe5cc) drop-shadow(0 -1.5px 0 #efe5cc) drop-shadow(0 4px 4px rgba(34,20,4,.4))}
.fore{width:232px;height:30px;filter:drop-shadow(0 -1px 0 rgba(255,248,230,.55)) drop-shadow(0 2px 2px rgba(34,20,4,.4))}
.fore i{display:block;width:232px;height:30px;background:url(tex/paper.jpg) 0 0/120px,linear-gradient(180deg,color-mix(in srgb,var(--pc) 60%,#cdb98c),color-mix(in srgb,var(--pc) 50%,#3e2c12));background-blend-mode:multiply;clip-path:path('M0 30V14q14.5-16 29-2q14.5-16 29-2q14.5-16 29-2q14.5-16 29-2q14.5-16 29-2q14.5-16 29-2q14.5-16 29-2q14.5-16 29 2V30z')}
.sarr{position:absolute;top:calc(120px*var(--k,1));width:44px;height:44px;display:grid;place-items:center;color:var(--gold);z-index:5}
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
.rcnav{display:flex;align-items:center;justify-content:center;gap:18px;margin:0 0 8px}
.rnb{flex:none;width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.18);box-sizing:border-box;display:grid;place-items:center;color:var(--tx)}
.rnb svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.rnb[hidden]{display:grid;visibility:hidden}
#bPos{min-width:72px;text-align:center;font:700 14px/1 ZM,sans-serif;letter-spacing:.1em;color:var(--gold)}
.binfo{margin:0 20px;min-height:262px;text-align:center;transition:opacity .25s}
.binfo h3{margin:0;font:700 22px/1.35 ZM,sans-serif}
.binfo p{margin:6px 12px 0;min-height:41px;font-size:12.5px;line-height:1.65;color:#c9ccd6;word-break:keep-all;overflow-wrap:anywhere;text-wrap:balance}
.rchips{display:flex;justify-content:center;gap:6px;margin:10px 0 14px;min-height:19px}
.rchips span{flex:none;font-size:10.5px;line-height:1;color:#c9ccd6;background:rgba(255,255,255,.09);border-radius:999px;padding:4px 8px}
.rbar{display:flex;gap:2px;height:4px}.rbar i{border-radius:2px}
.rgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:14px;margin:8px 0 6px;text-align:left}
.rgrid div{display:flex;align-items:center;gap:7px;height:32px;min-width:0}
.rgrid i{flex:none;width:18px;height:18px;border-radius:50%;color:#1c2230;font:700 10.5px/18px ZM,sans-serif;font-style:normal;text-align:center}
.rgrid b{flex:1;min-width:0;font:500 12.5px/1.2 NS,"Noto Sans JP",sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rgrid small{flex:none;font-size:11.5px;color:var(--mu)}
.rafter{display:flex;align-items:center;gap:7px;font-size:12px;line-height:1.5;color:var(--gold);text-align:left}
.rafter svg{flex:none;width:14px;height:14px;fill:currentColor}
.under{margin-top:12px}.links{display:flex;justify-content:center;gap:2px}.link[hidden]{display:none}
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
    <div class="mv" id="mv">
     <img id="ph_closed" src="ph/closed.jpg" alt="" draggable="false">
     <img id="ph_half" src="ph/half.jpg" alt="" draggable="false">
     <img id="ph_open" src="ph/open.jpg" alt="" draggable="false">
     <img id="ph_t1" src="ph/t1.jpg" alt="" draggable="false">
     <img id="ph_t15" src="ph/t15.jpg" alt="" draggable="false">
     <img id="ph_t2" src="ph/t2.jpg" alt="" draggable="false">
     <img id="ph_t25" src="ph/t25.jpg" alt="" draggable="false">
     <img id="ph_t3" src="ph/t3.jpg" alt="" draggable="false">
     <div class="pops" id="pops">
      <div class="psh" id="sh1" style="left:92px;top:182px;width:206px;height:26px;filter:blur(5px)"></div>
      <div class="ly arch" id="ly0"><svg viewBox="0 0 218 172"><g fill="#f6efdc"><circle cx="46" cy="56" r="1.800"/><circle cx="72" cy="30" r="1.300"/><circle cx="104" cy="20" r="1.600"/><circle cx="150" cy="34" r="1.200"/><circle cx="184" cy="74" r="1.500"/><circle cx="30" cy="92" r="1.100"/><circle cx="128" cy="48" r="1"/></g><path d="M176 40a13 13 0 1 1-13.500-15.500a10.500 10.500 0 0 0 13.500 15.500z" fill="#eadf9e"/></svg></div>
      <div class="ly hill" id="ly1"></div><div class="ly hill" id="ly2"></div>
      <div class="ly obj" id="ly3"><img id="popI" alt="" draggable="false"></div>
      <div class="psh" id="sh2" style="left:86px;top:199px;width:218px;height:15px;filter:blur(3px)"></div>
      <div class="ly fore" id="ly4"><i></i></div>
     </div>
    </div>
    <div class="fade"></div>
   </div>
  </div>
  <div class="rcnav"><button class="rnb" id="bPrev" aria-label="まえのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><span id="bPos">表紙</span><button class="rnb" id="bNext" aria-label="つぎのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div>
  <div class="binfo" id="bInfo"><h3 id="bName">公式レシピ帳</h3><p id="bDesc">10のコースが入っています。</p>
   <div class="rchips" id="bChips"></div><span class="rbar" id="bBar"></span><div class="rgrid" id="bSt"></div><div class="rafter" id="bAfter"></div></div>
  <div class="under"><button class="play" id="bPlay" disabled><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg><span id="bPlayT">本をひらいてください</span></button><div class="links"><button class="link" id="bCopy" hidden>自分用にコピーして編集</button><button class="link" id="bClose" hidden>本をとじる</button></div></div>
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
/* ---------- ② 飛び出す絵本（写真の本） ----------
   本・机・めくる紙は、同じ場所から写した写真のコマ。コマとコマのあいだをなめらかにつないで動かす。立つ絵だけ、紙の切り絵を重ねる */
(function(){const sc=$('#scene'),mv=$('#mv'),PADX=83.6;
  const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),io=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,out=t=>1-Math.pow(1-t,3),back=t=>{const c=1.7;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
  function tween(ms,fn,done){const t0=performance.now();const f=now=>{const t=Math.min(1,(now-t0)/ms);fn(t);if(t<1)requestAnimationFrame(f);else done&&done()};requestAnimationFrame(f)}
  const fit=()=>sc.style.setProperty('--k',(Math.min(520,sc.clientWidth||390)/390).toFixed(4));fit();addEventListener('resize',fit);
  const IM={};["closed", "half", "open", "t1", "t15", "t2", "t25", "t3"].forEach(n=>IM[n]=$('#ph_'+n));
  /* 見せるコマを決める：m＝{名前:[こさ,重ねる順]} */
  function set(m){for(const n in IM){const v=m[n],e=IM[n];if(v&&v[0]>0){e.style.opacity=v[0];e.style.zIndex=v[1];e.style.visibility='visible'}else{e.style.opacity=0;e.style.visibility='hidden'}}}
  /* めくる紙：e＝0（右にねている）〜1（左にねている）。コマを順につなぐ */
  const SEQ=["open", "t1", "t15", "t2", "t25", "t3", "open"];
  function sheet(e){if(e==null||e<=0||e>=1){set({open:[1,1]});return}
    const x=e*(SEQ.length-1),i=Math.min(SEQ.length-2,Math.floor(x)),f=x-i,m={};m[SEQ[i]]=[1,1];const g=io(cl((f-.22)/.56));if(g>.001)m[SEQ[i+1]]=[g,2];set(m)}
  /* 本のひらきぐあい：t＝0（とじている）〜1（ひらいている）。とじた本はまんなかに見えるよう、少し横へ送る */
  function cover(t){const m={};if(t<=0)m.closed=[1,1];else if(t<.5){m.closed=[1,1];m.half=[io(t/.5),2]}else if(t<1){m.half=[1,1];m.open=[io((t-.5)/.5),2]}else m.open=[1,1];
    set(m);mv.style.transform=`translateX(${(-PADX*(1-io(cl(t)))).toFixed(1)}px)`}
  /* 立ち上がる絵：奥から、台紙・左右の丘・絵・手前のふち。奥のものから順に立つ */
  const LY=[{e:$('#ly0'),x:0,y:188,k:.84,dl:0},{e:$('#ly1'),x:-68,y:193,k:.88,dl:.1},{e:$('#ly2'),x:70,y:194,k:.88,dl:.16},{e:$('#ly3'),x:0,y:200,k:.9,dl:.22},{e:$('#ly4'),x:0,y:207,k:.92,dl:.34}];
  LY.forEach(l=>{l.e.style.left=(195+l.x)+'px';l.e.style.top=l.y+'px'});
  const sh1=$('#sh1'),sh2=$('#sh2'),popI=$('#popI'),pops=$('#pops');
  function pop(a,rise){LY.forEach(l=>{const t=cl((a-l.dl)/(1-.34)),u=rise?back(t):t,sy=.1+.9*u;l.e.style.transform=`translate(-50%,-100%) scale(${l.k}) scaleY(${sy.toFixed(3)})`;l.e.style.opacity=cl(t*5)});sh1.style.opacity=(cl(a)*.5).toFixed(2);sh2.style.opacity=(cl((a-.34)/.5)*.55).toFixed(2)}
  function popSet(i){const c=R[i].bg;pops.style.setProperty('--pc',c);popI.src='pop/p'+i+'.png'}
  /* 下の説明 */
  const info=$('#bInfo');let cur=0,open=false,busy=false;
  const MOON='<svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.500z"/></svg>';
  function show(){const r=R[cur],tone=k=>`color-mix(in srgb,${r.bg} ${[90,72,56][k%3]}%,#fff)`;
    $('#bPos').textContent=open?two(cur+1)+' / '+two(N):'表紙';$('#bName').textContent=open?r.name:'公式レシピ帳';$('#bDesc').textContent=open?r.desc:N+'のコースが入っています。';
    $('#bChips').innerHTML=open?[r.steps.length+'つの音','約'+r.mins+'分','朝まで'].concat(TIER[r.tier]?[TIER[r.tier]]:[]).map(t=>`<span>${t}</span>`).join(''):'';
    $('#bBar').innerHTML=open?r.steps.map((z,k)=>`<i style="flex:${z[1]} 1 0;background:${tone(k)}"></i>`).join(''):'';
    $('#bSt').innerHTML=open?r.steps.map((z,k)=>`<div><i style="background:${tone(k)}">${k+1}</i><b>${z[0]}</b><small>${z[1]}分</small></div>`).join(''):'';
    $('#bAfter').innerHTML=open?MOON+`<span>おわったあとは、${r.base}が朝まで</span>`:'';
    $('#bPlay').disabled=!open;$('#bPlayT').textContent=open?'このコースを流す':'本をひらいてください';$('#bClose').hidden=$('#bCopy').hidden=!open;$('#bPrev').hidden=$('#bNext').hidden=!open;
    $('#bLead').textContent=open?'左右にスワイプすると、絵がたたまれ、紙がめくれて、次の絵が立ち上がります。':'本をタップするとひらいて、絵が立ち上がります。'}
  function swapInfo(){info.classList.add('sw');setTimeout(()=>{show();info.classList.remove('sw')},200)}
  function prog(dir,p){pop(1-cl(p/.16),false);const e=cl((p-.1)/.9);sheet(dir>0?e:1-e)}
  function finish(n){cur=n;sheet(null);popSet(cur);swapInfo();tween(820,t=>pop(t,true),()=>{pop(1,true);busy=false})}
  function turn(dir){if(!open||busy)return;busy=true;const n=(cur+dir+N)%N;tween(1150,p=>prog(dir,io(p)),()=>finish(n))}
  function openBook(){if(open||busy)return;busy=true;popSet(cur);tween(1700,t=>{cover(cl(t/.66));pop(cl((t-.6)/.4),true)},()=>{cover(1);pop(1,true);open=true;swapInfo();busy=false})}
  function closeBook(){if(!open||busy)return;busy=true;open=false;swapInfo();tween(1300,t=>{pop(1-cl(t/.22),false);cover(1-cl((t-.18)/.82))},()=>{cover(0);pop(0,false);busy=false})}
  let dd=0,dn=0,dp=0;
  dragX(sc,{start(){dd=0},
    move(dx){if(!open)return;if(!dd){if(busy)return;dd=dx<0?1:-1;busy=true;dn=(cur+dd+N)%N}dp=cl((dd>0?-dx:dx)/230);prog(dd,dp)},
    end(dx,v){if(!dd){if(!open&&Math.abs(dx)>30)openBook();return}const d=dd,n=dn,p0=dp;dd=0;const go=p0>.3||(d>0?v<-.35:v>.35);
      if(go)tween(Math.max(280,(1-p0)*900),t=>prog(d,p0+(1-p0)*t),()=>finish(n));
      else tween(Math.max(180,p0*560),t=>prog(d,p0*(1-t)),()=>{sheet(null);pop(1,true);busy=false})},
    tap(e){if(!open)openBook()}});
  $('#bNext').onclick=()=>turn(1);$('#bPrev').onclick=()=>turn(-1);$('#bClose').onclick=closeBook;
  $('#bCopy').onclick=()=>toast('マイレシピにコピーします（試作なので動きません）');$('#bPlay').onclick=()=>{const r=R[cur];toast(TIER[r.tier]?'「'+r.name+'」は'+TIER[r.tier]+'（試作なので音は出ません）':'「'+r.name+'」を流します（試作なので音は出ません）')};
  cover(0);popSet(cur);pop(0,false);show()})();
/* 見せ方の切りかえ */
[['#tab1','#v1'],['#tab2','#v2']].forEach(([b,v],k,all)=>{$(b).onclick=()=>all.forEach(([b2,v2])=>{$(b2).setAttribute('aria-pressed',String(b2===b));$(v2).classList.toggle('on',v2===v)})});
</script>
</body>
</html>
'''
open('site/index.html','w').write(HTML.replace('__DATA__',json.dumps(R,ensure_ascii=False)));print('ok',len(HTML))
