# ②を「飛び出す絵本」に作りかえる（build.py の②の部分を入れかえる）
s=open('build_v1.py').read()
def cut(a,b,new,keep_b=True):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
CSS=r'''/* ---------- ② 飛び出す絵本（ねかせた本を手前から見る） ---------- */
.scene{position:relative;height:292px;margin-top:6px;perspective:1100px;perspective-origin:50% 30%;touch-action:pan-y;user-select:none;-webkit-user-select:none}
.glow{position:absolute;left:50%;top:150px;width:360px;height:150px;margin-left:-180px;border-radius:50%;background:radial-gradient(closest-side,rgba(230,218,146,.2),rgba(230,218,146,0));pointer-events:none}
.bk{position:absolute;left:50%;top:186px;width:0;height:0;transform-style:preserve-3d;-webkit-transform-style:preserve-3d}
.bk>*{position:absolute;pointer-events:none}
.board{top:-116px;width:156px;height:232px;background:linear-gradient(180deg,#2b3360,#1c2244);transform:translateZ(-11px)}
.board.br{left:0;border-radius:3px 10px 10px 3px}
.edge{top:110px;height:11px;transform-origin:50% 0;transform:rotateX(-90deg);background:repeating-linear-gradient(180deg,#efe6d4 0 1.2px,#cbbfa6 1.2px 2.4px)}
.edge.er{left:0;width:150px;border-radius:0 0 4px 0}.edge.el{left:-150px;width:150px;border-radius:0 0 0 4px}
.side{left:150px;top:-110px;width:11px;height:220px;transform-origin:0 50%;transform:rotateY(90deg);background:repeating-linear-gradient(90deg,#e6dcc8 0 1.2px,#c2b69c 1.2px 2.4px)}
.pgb,.sf,.sb{background:#f6efe2;color:#3a3128;overflow:hidden}
.pgb{top:-110px;width:150px;height:220px}
.pl{left:-150px;border-radius:8px 0 0 8px;transform:translateZ(2px)}
.pr{left:0;border-radius:0 8px 8px 0}
.pgi{position:absolute;inset:0}
.pgi.l{background:linear-gradient(90deg,rgba(0,0,0,.02),rgba(0,0,0,0) 62%,rgba(60,40,10,.2))}
.pgi.r{background:linear-gradient(270deg,rgba(0,0,0,.02),rgba(0,0,0,0) 62%,rgba(60,40,10,.2))}
.pgi b{position:absolute;bottom:14px;font:700 30px/1 ZM,sans-serif;color:#a0855a;letter-spacing:.02em;transform:scaleY(1.35);transform-origin:50% 100%}
.pgi.l b{left:16px}.pgi.r b{right:16px;font-size:22px;color:#5d5246}
.pgi small{position:absolute;bottom:60px;font:500 10.5px/1.3 ZM,sans-serif;color:#8a7d6c;transform:scaleY(1.35);transform-origin:50% 100%;letter-spacing:.06em}
.pgi.l small{left:17px}.pgi.r small{right:17px;text-align:right}
.pgi i{position:absolute;top:16px;left:18px;right:18px;height:74px;background:repeating-linear-gradient(180deg,rgba(58,49,40,.13) 0 1.5px,transparent 1.5px 12px);opacity:.7}
.pgi em{position:absolute;top:12px;right:10px;padding:5px 9px;border-radius:999px;background:rgba(20,24,42,.8);color:#fff;font:700 10px/1.1 ZM,sans-serif;font-style:normal;transform:scaleY(1.3)}
.sheet{left:0;top:-110px;width:150px;height:220px;transform-origin:0 50%;transform-style:preserve-3d;-webkit-transform-style:preserve-3d;display:none}
.sf,.sb,.cf,.cb{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden}
.sf{border-radius:0 8px 8px 0}.sb{border-radius:8px 0 0 8px;transform:rotateY(180deg)}
.shd{position:absolute;inset:0;background:#000;opacity:0;pointer-events:none}
.cover{left:0;top:-116px;width:156px;height:232px;transform-origin:0 50%;transform-style:preserve-3d;-webkit-transform-style:preserve-3d}
.cf{border-radius:3px 10px 10px 3px;background:radial-gradient(120% 90% at 30% 10%,#3b467e,#232a52 60%,#1a2042);color:var(--gold)}
.cf::before{content:"";position:absolute;inset:9px;border:1.5px solid rgba(230,218,146,.7);border-radius:5px}
.cf div{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:9px;text-align:center;transform:scaleY(1.25)}
.cf svg{width:36px;height:36px;fill:none;stroke:var(--gold);stroke-width:1.4;stroke-linecap:round;stroke-linejoin:round}
.cf small{font:500 8.5px/1 ZM,sans-serif;letter-spacing:.3em}.cf b{font:700 17px/1.3 ZM,sans-serif;letter-spacing:.06em}
.cb{border-radius:10px 3px 3px 10px;transform:rotateY(180deg);background:repeating-linear-gradient(45deg,#2a3160 0 8px,#252b56 8px 16px)}
.psh{left:-95px;top:-22px;width:190px;height:56px;border-radius:50%;background:radial-gradient(closest-side,rgba(40,25,5,.5),rgba(40,25,5,0));transform:translateZ(3px);opacity:0}
.pop{left:0;top:0;transform-origin:50% 100%;opacity:0;will-change:transform}
.pop.back{width:206px;height:152px;border-radius:103px 103px 8px 8px;background:radial-gradient(60% 50% at 50% 40%,color-mix(in srgb,var(--pc) 78%,#fff),var(--pc) 70%,color-mix(in srgb,var(--pc) 84%,#000));box-shadow:inset 0 0 0 3px rgba(255,255,255,.6),0 0 0 1px rgba(0,0,0,.08)}
.pop.back::before{content:"";position:absolute;inset:0;border-radius:inherit;background:radial-gradient(circle at 22% 30%,#fff 0 1.6px,transparent 2px),radial-gradient(circle at 78% 24%,#fff 0 1.3px,transparent 1.800px),radial-gradient(circle at 64% 12%,#fff 0 1px,transparent 1.500px),radial-gradient(circle at 34% 14%,#fff 0 1.2px,transparent 1.700px),radial-gradient(circle at 88% 46%,#fff 0 1px,transparent 1.500px),radial-gradient(circle at 11% 50%,#fff 0 1px,transparent 1.500px);opacity:.75}
.pop.front{width:190px;height:136px;display:flex;align-items:flex-end;justify-content:center}
.pop.front img{max-width:182px;max-height:132px;filter:drop-shadow(0 3px 3px rgba(40,25,5,.3))}
.sarr{position:absolute;top:64px;width:44px;height:44px;display:grid;place-items:center;color:var(--gold);z-index:5}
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
'''
cut('/* ---------- ② 絵本 ---------- */','.toast{',CSS)
s=s.replace('@media (prefers-reduced-motion:reduce){.sh,.book{transition-duration:.01s}}\n','')
HT=r'''<section class="view" id="v2">
  <p class="lead" id="bLead">本をタップするとひらいて、絵が立ち上がります。</p>
  <div class="scene" id="scene">
   <div class="glow"></div>
   <div class="bk" id="bk">
    <div class="board br"></div><div class="edge er"></div><div class="edge el" id="edgeL"></div><div class="side"></div>
    <div class="pgb pl" id="pl"></div><div class="pgb pr" id="pr"></div>
    <div class="sheet" id="sheet"><div class="sf" id="sf"></div><div class="sb" id="sb"></div></div>
    <div class="cover" id="cover"><div class="cf"><div><svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.5z"/></svg><small>ねおちレシピ</small><b>公式レシピ帳</b></div></div><div class="cb"></div></div>
    <div class="psh" id="psh"></div>
    <div class="pop back" id="popB"></div>
    <div class="pop front" id="popF"><img id="popI" alt="" draggable="false"></div>
   </div>
   <button class="sarr l" id="bPrev" aria-label="まえのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
   <button class="sarr r" id="bNext" aria-label="つぎのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
  </div>
  <div class="binfo" id="bInfo"><div class="cnt" id="bPos">表紙</div><h3 id="bName">公式レシピ帳</h3><p id="bDesc">10のコースが入っています。</p></div>
  <div class="bst" id="bSt"></div>
  <div class="under"><button class="play" id="bPlay" disabled><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg><span id="bPlayT">本をひらいてください</span></button><button class="link" id="bClose" hidden>本をとじる</button></div>
 </section>
'''
cut('<section class="view" id="v2">','</div>\n<div class="toast"',HT)
JS=r'''/* ---------- ② 飛び出す絵本 ---------- */
(function(){const sc=$('#scene'),bk=$('#bk'),pl=$('#pl'),pr=$('#pr'),sheet=$('#sheet'),sf=$('#sf'),sb=$('#sb'),cover=$('#cover'),popB=$('#popB'),popF=$('#popF'),popI=$('#popI'),psh=$('#psh'),edgeL=$('#edgeL'),info=$('#bInfo');
  const PW=150,TILT=58;let cur=0,open=false,busy=false;
  const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),io=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,out=t=>1-Math.pow(1-t,3),back=t=>{const c=2.1;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
  function tween(ms,fn,done){const t0=performance.now();const f=now=>{const t=Math.min(1,(now-t0)/ms);fn(t);if(t<1)requestAnimationFrame(f);else done&&done()};requestAnimationFrame(f)}
  const Lh=i=>`<div class="pgi l"><i></i><small>公式レシピ</small><b>№${two(i+1)}</b></div><span class="shd"></span>`;
  const Rh=i=>`<div class="pgi r"><i></i><small>朝まで${R[i].base}</small><b>約${R[i].mins}分</b></div><span class="shd"></span>`;
  /* 絵の立ち上がり：a＝0（ねている）〜1（立っている）。うしろの台紙が先、手前の絵が少しおくれて立つ */
  function pop(a){const b=cl(a,0,1.12),f=cl((a-.2)/.8,0,1.12);
    popB.style.transform=`translate3d(-50%,calc(-100% - 8px),4px) rotateX(${(-86*b).toFixed(1)}deg)`;popF.style.transform=`translate3d(-50%,calc(-100% + 24px),7px) rotateX(${(-89*f).toFixed(1)}deg)`;
    popB.style.opacity=cl(a*6);popF.style.opacity=cl((a-.16)*6);psh.style.opacity=cl(a)*.6}
  function popSet(i){popB.style.setProperty('--pc',R[i].bg);popI.src='pop/p'+i+'.png'}
  function bases(l,r){pl.innerHTML=Lh(l);pr.innerHTML=Rh(r)}
  function ang(a,sh){sheet.style.transform=`translateZ(3px) rotateY(${a.toFixed(1)}deg)`;sheet.querySelectorAll('.shd').forEach(e=>e.style.opacity=(sh*.22).toFixed(3))}
  function show(){const r=R[cur];$('#bPos').textContent=open?two(cur+1)+' / '+two(N)+(TIER[r.tier]?'　・　'+TIER[r.tier]:''):'表紙';$('#bName').textContent=open?r.name:'公式レシピ帳';$('#bDesc').textContent=open?r.desc:N+'のコースが入っています。';
    $('#bSt').innerHTML=open?r.steps.map((z,k)=>`<span style="--sc:color-mix(in srgb,${r.bg} ${88-k%3*14}%,#fff)"><i>${k+1}</i>${z[0]}</span>`).join(''):'';$('#bSt').scrollLeft=0;
    $('#bPlay').disabled=!open;$('#bPlayT').textContent=open?'このコースを流す':'本をひらいてください';$('#bClose').hidden=!open;$('#bPrev').hidden=$('#bNext').hidden=!open;
    $('#bLead').textContent=open?'左右にスワイプすると、絵がたたまれてページがめくれ、次の絵が立ち上がります。':'本をタップするとひらいて、絵が立ち上がります。'}
  function swapInfo(){info.classList.add('sw');setTimeout(()=>{show();info.classList.remove('sw')},200)}
  function setCover(e){cover.style.transform=`translateZ(${(1.2-12.2*e).toFixed(2)}px) rotateY(${(-180*e).toFixed(1)}deg)`;bk.style.transform=`translateX(${(-PW/2*1.08*(1-e)).toFixed(1)}px) rotateX(${TILT}deg) scale(1.08)`;const o=cl((e-.82)/.18);pl.style.opacity=o;edgeL.style.opacity=o}
  /* めくる：p＝0〜1。はじめに絵をたたみ、つづけて紙を1枚めくる */
  function prep(dir){const n=(cur+dir+N)%N;sheet.style.display='block';if(dir>0){sf.innerHTML=Rh(cur);sb.innerHTML=Lh(n);pr.innerHTML=Rh(n);ang(0,0)}else{sf.innerHTML=Rh(n);sb.innerHTML=Lh(cur);pl.innerHTML=Lh(n);ang(-180,0)}return n}
  function prog(dir,p){pop(1-cl(p/.22));const e=io(cl((p-.14)/.86));ang(dir>0?-180*e:-180*(1-e),Math.sin(Math.PI*e))}
  function finish(n){cur=n;bases(cur,cur);sheet.style.display='none';popSet(cur);swapInfo();tween(640,t=>pop(back(t)),()=>{pop(1);busy=false})}
  function turn(dir){if(!open||busy)return;busy=true;const n=prep(dir);tween(820,p=>prog(dir,p),()=>finish(n))}
  function openBook(){if(open||busy)return;busy=true;popSet(cur);bases(cur,cur);tween(820,t=>setCover(io(t)),()=>{setCover(1);open=true;swapInfo();tween(700,t=>pop(back(t)),()=>{pop(1);busy=false})})}
  function closeBook(){if(!open||busy)return;busy=true;tween(260,t=>pop(1-out(t)),()=>{pop(0);open=false;swapInfo();tween(760,t=>setCover(1-io(t)),()=>{setCover(0);busy=false})})}
  let dd=0,dn=0,dp=0;
  dragX(sc,{start(){dd=0},
    move(dx){if(!open)return;if(!dd){if(busy)return;dd=dx<0?1:-1;busy=true;dn=prep(dd)}dp=cl((dd>0?-dx:dx)/210);prog(dd,dp)},
    end(dx,v){if(!dd){if(!open&&dx<-30)openBook();return}const d=dd,n=dn,p0=dp;dd=0;const go=p0>.28||(d>0?v<-.35:v>.35);
      if(go)tween(Math.max(200,(1-p0)*720),t=>prog(d,p0+(1-p0)*t),()=>finish(n));
      else tween(Math.max(160,p0*420),t=>prog(d,p0*(1-t)),()=>{bases(cur,cur);sheet.style.display='none';pop(1);busy=false})},
    tap(e){if(e.target.closest('.sarr'))return;if(!open)openBook()}});
  $('#bNext').onclick=()=>turn(1);$('#bPrev').onclick=()=>turn(-1);$('#bClose').onclick=closeBook;
  $('#bPlay').onclick=()=>{const r=R[cur];toast(TIER[r.tier]?'「'+r.name+'」は'+TIER[r.tier]+'（試作なので音は出ません）':'「'+r.name+'」を流します（試作なので音は出ません）')};
  bases(cur,cur);popSet(cur);pop(0);setCover(0);show()})();
'''
cut('/* ---------- ② 絵本：','/* 見せ方の切りかえ */',JS)
s=s.replace('② 絵本</button>','② 飛び出す絵本</button>').replace('扇のように並ぶカードと、ひらいてめくる絵本の2パターン','扇のように並ぶカードと、絵が立ち上がる飛び出す絵本の2パターン')
open('build.py','w').write(s);print('ok')
