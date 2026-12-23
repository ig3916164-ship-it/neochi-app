# ②を「薄くて平らな茶色い絵本」に作りかえる：本・机・めくる紙はGeminiのコマ（flat/）。立つ絵は、同じ絵本から飛び出している紙の場面を1枚の切り抜き（site/pop/flat1.webp）にして、奥と手前の2段で立ち上げる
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
.pops{position:absolute;left:0;top:0;width:390px;height:292.5px;z-index:5;pointer-events:none}
.ly{position:absolute;left:64.3px;top:40.6px;width:261.4px;height:200.4px;transform-origin:50% 79.4%;opacity:0;will-change:transform;-webkit-user-drag:none}
#ly0{clip-path:inset(0 0 50% 0)}#ly1{clip-path:inset(50% 0 0 0)}
'''.replace('__W__',str(WCSS))
cut('/* ---------- ② 飛び出す絵本（ねかせた本を手前から見る） ---------- */','.sarr{',CSS)
s=s.replace('.sarr{position:absolute;top:64px;','.sarr{position:absolute;top:calc(120px*var(--k,1));')
NAMES=sys.argv[1].split(',')
HT=r'''<div class="scene" id="scene">
   <div class="stage">
    <div class="mv" id="mv">
     __IMGS__
     <div class="pops" id="pops">
      <img class="ly" id="ly0" src="pop/flat1.webp" alt="" draggable="false"><img class="ly" id="ly1" src="pop/flat1.webp" alt="" draggable="false">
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
  const LY=[{e:$('#ly0'),dl:0},{e:$('#ly1'),dl:.2}];
  function pop(a,rise){LY.forEach(l=>{const t=cl((a-l.dl)/(1-.2)),u=rise?back(t):t,sy=.04+.96*u;l.e.style.transform=`scaleY(${sy.toFixed(3)})`;l.e.style.opacity=cl(t*4).toFixed(2)})}
  function popSet(i){}   /* 立つ絵はまだ1つめのレシピの分だけ。ほかのレシピも同じ絵を出す */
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
