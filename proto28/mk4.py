# ②を「写真の本」に作りかえる：本・机・めくる紙はすべて写真（Geminiで作った素材）。立つ絵だけを紙の切り絵として重ねる
import sys
s=open('build_v2.py').read()
PAD=247;F=390/1152;PADX=round(PAD*F,1);WCSS=round((1152+PAD)*F,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
CSS=r'''/* ---------- ② 飛び出す絵本（写真の本） ---------- */
.scene{position:relative;height:calc(288px*var(--k,1));margin-top:2px;touch-action:pan-y;user-select:none;-webkit-user-select:none;overflow:hidden}
.stage{position:absolute;left:50%;top:0;width:390px;height:292.5px;margin-left:-195px;transform:scale(var(--k,1));transform-origin:50% 0}
.mv{position:absolute;left:0;top:0;width:__W__px;height:292.5px;will-change:transform}
.mv>img{position:absolute;left:0;top:0;width:__W__px;height:292.5px;opacity:0;visibility:hidden;pointer-events:none;-webkit-user-drag:none}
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
'''.replace('__W__',str(WCSS))
cut('/* ---------- ② 飛び出す絵本（ねかせた本を手前から見る） ---------- */','.sarr{',CSS)
s=s.replace('.sarr{position:absolute;top:64px;','.sarr{position:absolute;top:calc(120px*var(--k,1));')
NAMES=sys.argv[1].split(',')
HT=r'''<div class="scene" id="scene">
   <div class="stage">
    <div class="mv" id="mv">
     __IMGS__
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
  '''.replace('__IMGS__','\n     '.join(f'<img id="ph_{n}" src="ph/{n}.jpg" alt="" draggable="false">' for n in NAMES))
cut('<div class="scene" id="scene">','<div class="binfo"',HT)
LOW=r'''<div class="rcnav"><button class="rnb" id="bPrev" aria-label="まえのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><span id="bPos">表紙</span><button class="rnb" id="bNext" aria-label="つぎのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div>
  <div class="binfo" id="bInfo"><h3 id="bName">公式レシピ帳</h3><p id="bDesc">10のコースが入っています。</p>
   <div class="rchips" id="bChips"></div><span class="rbar" id="bBar"></span><div class="rgrid" id="bSt"></div><div class="rafter" id="bAfter"></div></div>
  <div class="under"><button class="play" id="bPlay" disabled><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg><span id="bPlayT">本をひらいてください</span></button><div class="links"><button class="link" id="bCopy" hidden>自分用にコピーして編集</button><button class="link" id="bClose" hidden>本をとじる</button></div></div>
 </section>
</div>
'''
LCSS=r'''.rcnav{display:flex;align-items:center;justify-content:center;gap:18px;margin:0 0 8px}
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
'''
JS=r'''/* ---------- ② 飛び出す絵本（写真の本） ----------
   本・机・めくる紙は、同じ場所から写した写真のコマ。コマとコマのあいだをなめらかにつないで動かす。立つ絵だけ、紙の切り絵を重ねる */
(function(){const sc=$('#scene'),mv=$('#mv'),PADX=__PADX__;
  const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),io=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,out=t=>1-Math.pow(1-t,3),back=t=>{const c=1.7;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
  function tween(ms,fn,done){const t0=performance.now();const f=now=>{const t=Math.min(1,(now-t0)/ms);fn(t);if(t<1)requestAnimationFrame(f);else done&&done()};requestAnimationFrame(f)}
  const fit=()=>sc.style.setProperty('--k',(Math.min(520,sc.clientWidth||390)/390).toFixed(4));fit();addEventListener('resize',fit);
  const IM={};__NAMES__.forEach(n=>IM[n]=$('#ph_'+n));
  /* 見せるコマを決める：m＝{名前:[こさ,重ねる順]} */
  function set(m){for(const n in IM){const v=m[n],e=IM[n];if(v&&v[0]>0){e.style.opacity=v[0];e.style.zIndex=v[1];e.style.visibility='visible'}else{e.style.opacity=0;e.style.visibility='hidden'}}}
  /* めくる紙：e＝0（右にねている）〜1（左にねている）。コマを順につなぐ */
  const SEQ=__SEQ__;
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
'''
import json
SEQ=['open']+[n for n in NAMES if n.startswith('t')]+['open']
JS=JS.replace('__PADX__',str(PADX)).replace('__NAMES__',json.dumps(NAMES)).replace('__SEQ__',json.dumps(SEQ))
cut('/* ---------- ② 飛び出す絵本 ---------- */','/* 見せ方の切りかえ */',JS)
cut('<div class="binfo" id="bInfo">','<div class="toast"',LOW)
s=s.replace('.toast{position:fixed',LCSS+'.toast{position:fixed',1)
open('build.py','w').write(s);print('ok',SEQ)
