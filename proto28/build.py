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
<meta name="claude:search" content="ねおちレシピの公式レシピ画面の試作。扇のように並ぶカードと、ひらいてめくる絵本の2パターンを指で動かして確かめるページ。">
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
/* ---------- ② 絵本 ---------- */
.desk{position:relative;height:486px;margin-top:10px;perspective:1500px;perspective-origin:50% 42%;touch-action:pan-y;user-select:none;-webkit-user-select:none}
.book{position:absolute;left:50%;top:16px;width:300px;height:424px;margin-left:-150px;transition:transform .7s cubic-bezier(.3,.1,.2,1)}
.book.open{transform:translateX(-12px)}
.stack{position:absolute;inset:0;border-radius:4px 12px 12px 4px;background:#e9dfcc;box-shadow:2px 2px 0 #ded3bd,4px 4px 0 #d2c6ad,6px 6px 0 #c5b89d,9px 12px 0 #2a2f4a,0 30px 40px rgba(0,0,0,.5)}
.spine{position:absolute;left:-9px;top:-3px;bottom:-12px;width:14px;border-radius:7px 0 0 7px;background:linear-gradient(90deg,#1b2140,#2f3760)}
.sh{position:absolute;inset:0;transform-origin:0 50%;transform-style:preserve-3d;transition:transform .7s cubic-bezier(.3,.1,.2,1);will-change:transform}
.desk.drag .sh{transition:none}
.sh.quick{transition:none}
.fa,.ba{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden;overflow:hidden}
.fa{border-radius:4px 12px 12px 4px}
.ba{transform:rotateY(180deg);border-radius:12px 4px 4px 12px;background:linear-gradient(270deg,rgba(0,0,0,.16),rgba(0,0,0,0) 18%),var(--paper)}
.sha{position:absolute;inset:0;pointer-events:none;opacity:0;background:linear-gradient(90deg,rgba(0,0,0,.34),rgba(0,0,0,.05) 60%,rgba(0,0,0,.2))}
.cover{background:radial-gradient(120% 90% at 30% 10%,#3b467e,#232a52 60%,#1a2042);color:var(--gold)}
.cover::before{content:"";position:absolute;inset:14px;border:1.5px solid rgba(230,218,146,.7);border-radius:6px}
.cover::after{content:"";position:absolute;inset:19px;border:1px solid rgba(230,218,146,.35);border-radius:4px}
.cvin{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;text-align:center}
.cvin svg{width:66px;height:66px;fill:none;stroke:var(--gold);stroke-width:1.3;stroke-linecap:round;stroke-linejoin:round}
.cvin small{font:500 12px/1 ZM,sans-serif;letter-spacing:.3em}
.cvin b{font:700 26px/1.4 ZM,sans-serif;letter-spacing:.06em}
.cvin em{font-style:normal;font-size:11.5px;color:rgba(230,218,146,.75);margin-top:26px}
.endp{background:repeating-linear-gradient(45deg,#2a3160 0 10px,#252b56 10px 20px)}
.pg{background:linear-gradient(90deg,rgba(0,0,0,.13),rgba(0,0,0,0) 9%),var(--paper);color:var(--pink);padding:16px 18px 0 22px;display:flex;flex-direction:column}
.plate{width:100%;height:186px;border-radius:8px;object-fit:cover;pointer-events:none;box-shadow:0 0 0 1px rgba(58,49,40,.12)}
.pg h3{margin:12px 0 0;font:700 20px/1.35 ZM,sans-serif;word-break:keep-all;overflow-wrap:anywhere}
.pg .meta{margin-top:4px;font-size:11.5px;line-height:1.4;color:#7a6e60}
.pg p{margin:8px 0 0;font-size:12.5px;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere}
.pg ol{margin:9px 0 0;padding:8px 0 0;border-top:1px solid rgba(58,49,40,.16);list-style:none;display:flex;flex-wrap:wrap;gap:4px 10px;font-size:11.5px;line-height:1.5;color:#5d5246}
.pg ol li b{font:700 11px/1 ZM,sans-serif;margin-right:3px;color:#a0855a}
.pg .no{position:absolute;left:0;right:0;bottom:9px;text-align:center;font:500 11px/1 ZM,sans-serif;color:#9a8e7e;letter-spacing:.2em}
.pg .lock{position:absolute;right:26px;top:24px;padding:5px 10px;border-radius:999px;background:rgba(20,24,42,.78);color:#fff;font:700 10.5px/1.2 ZM,sans-serif}
.bkctl{position:absolute;left:0;right:0;top:452px;display:flex;align-items:center;justify-content:center;gap:10px}
.bkctl button.ar{width:44px;height:44px;display:grid;place-items:center;color:var(--gold)}
.bkctl button.ar svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.bkctl button.ar:disabled{opacity:.25}
.bkctl span{min-width:86px;text-align:center;font:700 13px/1 ZM,sans-serif;letter-spacing:.08em}
.under{display:flex;flex-direction:column;align-items:center;gap:6px;margin-top:22px;padding:0 20px}
.play{width:100%;max-width:330px;height:60px;border-radius:30px;background:var(--gold);color:var(--ink);font:700 17px/1 ZM,sans-serif;display:flex;align-items:center;justify-content:center;gap:8px;box-shadow:0 10px 22px rgba(0,0,0,.4)}
.play svg{width:18px;height:18px;fill:currentColor}
.play:disabled{background:rgba(255,255,255,.1);color:var(--mu);box-shadow:none}
.link{height:44px;padding:0 14px;font-size:12.5px;color:var(--mu);text-decoration:underline;text-underline-offset:3px}
.toast{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom) + 22px);transform:translate(-50%,20px);padding:11px 18px;border-radius:999px;background:rgba(31,36,51,.96);border:1px solid rgba(255,255,255,.14);font-size:12.5px;opacity:0;transition:opacity .3s,transform .3s;pointer-events:none;white-space:nowrap;z-index:900}
.toast.on{opacity:1;transform:translate(-50%,0)}
@media (prefers-reduced-motion:reduce){.sh,.book{transition-duration:.01s}}
</style>
</head>
<body>
<div class="app">
 <div class="top"><h1>公式レシピ</h1><small>見せ方の試作</small></div>
 <div class="seg" role="group" aria-label="見せ方をえらぶ"><button id="tab1" aria-pressed="true">① 扇のカード</button><button id="tab2" aria-pressed="false">② 絵本</button></div>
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
  <p class="lead" id="bLead">表紙をタップするか、左へスワイプすると本がひらきます。</p>
  <div class="desk" id="desk">
   <div class="book" id="book"><div class="stack"></div><div class="spine"></div></div>
   <div class="bkctl"><button class="ar" id="bPrev" aria-label="まえのページ"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><span id="bPos">表紙</span><button class="ar" id="bNext" aria-label="つぎのページ"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div>
  </div>
  <div class="under"><button class="play" id="bPlay" disabled><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg><span id="bPlayT">本をひらいてください</span></button><button class="link" id="bClose" hidden>表紙にもどる</button></div>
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
/* ---------- ② 絵本：0枚目が表紙、1〜10枚目がレシピ。t＝めくった枚数 ---------- */
(function(){const desk=$('#desk'),book=$('#book'),SP=230;let t=0,act=-1;
  const moon='<svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.5z"/><path d="M5 5.5l.6 1.4L7 7.500l-1.400.600L5 9.500l-.6-1.400L3 7.500l1.400-.600z"/></svg>';
  const sheets=[];for(let j=0;j<=N;j++){const s=document.createElement('div');s.className='sh';
    if(j===0)s.innerHTML=`<div class="fa cover"><div class="cvin">${moon}<small>ねおちレシピ</small><b>公式レシピ帳</b><em>タップしてひらく</em></div><i class="sha"></i></div><div class="ba endp"></div>`;
    else{const r=R[j-1];s.innerHTML=`<div class="fa pg"><img class="plate" alt="" src="img/oc${j-1}.jpg" draggable="false">${TIER[r.tier]?`<span class="lock">${TIER[r.tier]}</span>`:''}<h3>${r.name}</h3><div class="meta">約${r.mins}分・朝まで${r.base}</div><p>${r.desc}</p><ol>${r.steps.map((z,k)=>`<li><b>${k+1}</b>${z[0]}</li>`).join('')}</ol><div class="no">— ${j} —</div><i class="sha"></i></div><div class="ba"></div>`}
    book.appendChild(s);sheets.push(s)}
  function lay(){sheets.forEach((s,j)=>{const turned=j<t;if(j!==act)s.style.transform=turned?'rotateY(-180deg)':'rotateY(0deg)';s.style.zIndex=j===act?500:turned?j:200-j;s.style.visibility=(j<t-2||j>t+1)?'hidden':''});
    book.classList.toggle('open',t>0);$('#bPos').textContent=t?two(t)+' / '+two(N):'表紙';$('#bPrev').disabled=t<=0;$('#bNext').disabled=t>=N;$('#bClose').hidden=t<1;
    const r=t?R[t-1]:null;$('#bPlay').disabled=!r;$('#bPlayT').textContent=r?'このコースを流す':'本をひらいてください';$('#bLead').textContent=t?'左へスワイプでページをめくり、右へスワイプでもどります。':'表紙をタップするか、左へスワイプすると本がひらきます。'}
  const shade=(j,p)=>{const e=sheets[j]&&sheets[j].querySelector('.sha');if(e)e.style.opacity=p};
  function turn(dir){if(act>=0)return;if(dir>0&&t>=N)return;if(dir<0&&t<=0)return;const j=dir>0?t:t-1;act=j;lay();act=-1;sheets[j].style.zIndex=500;t+=dir;requestAnimationFrame(()=>{lay();sheets[j].style.zIndex=500;setTimeout(()=>{lay()},720)})}
  let dir=0,j=-1;dragX(desk,{start(){desk.classList.add('drag');dir=0;j=-1},
    move(dx){if(!dir){dir=dx<0?1:-1;if((dir>0&&t>=N)||(dir<0&&t<=0)){dir=0;return}j=dir>0?t:t-1;act=j;lay()}
      if(j<0)return;const p=Math.max(0,Math.min(1,(dir>0?-dx:dx)/SP));const ang=dir>0?-180*p:-180*(1-p);sheets[j].style.transform=`rotateY(${ang.toFixed(1)}deg)`;shade(j,(Math.sin(Math.PI*Math.min(p,1))*.9).toFixed(2))},
    end(dx,v){desk.classList.remove('drag');if(j<0){act=-1;return}const p=Math.max(0,Math.min(1,(dir>0?-dx:dx)/SP));const fl=dir>0?v<-.35:v>.35;const done=p>.3||fl;shade(j,0);const jj=j;act=-1;if(done)t+=dir;lay();sheets[jj].style.zIndex=500;setTimeout(lay,720);j=-1},
    tap(e){if(e.target.closest('.bkctl'))return;if(t===0)turn(1)}});
  $('#bNext').onclick=()=>turn(1);$('#bPrev').onclick=()=>turn(-1);
  $('#bClose').onclick=()=>{sheets.forEach((s,k)=>{if(k)s.classList.add('quick')});t=0;lay();requestAnimationFrame(()=>requestAnimationFrame(()=>sheets.forEach(s=>s.classList.remove('quick'))))};
  $('#bPlay').onclick=()=>{const r=R[t-1];if(r)toast(TIER[r.tier]?'「'+r.name+'」は'+TIER[r.tier]+'（試作なので音は出ません）':'「'+r.name+'」を流します（試作なので音は出ません）')};
  lay()})();
/* 見せ方の切りかえ */
[['#tab1','#v1'],['#tab2','#v2']].forEach(([b,v],k,all)=>{$(b).onclick=()=>all.forEach(([b2,v2])=>{$(b2).setAttribute('aria-pressed',String(b2===b));$(v2).classList.toggle('on',v2===v)})});
</script>
</body>
</html>
'''
open('site/index.html','w').write(HTML.replace('__DATA__',json.dumps(R,ensure_ascii=False)));print('ok',len(HTML))
