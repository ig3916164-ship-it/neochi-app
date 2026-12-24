# 月の顔（A合格）：前の子の大きさ40px・目・動きを引き継ぐ。口・表面の模様なし。欠けぐあいは気分で変わる。2案＝無地／リアル
import re,json
S=open('/home/claude/neochi-app/www/index.html',encoding='utf8').read();i=S.index('/* いまの気分は？の顔：');J=S[i:S.index('</script>',i)]
eyes=re.search(r'<g class="eyes">(.*?)</g><g><path class="hb"',J,re.S).group(1);act=J[J.index('const ACT='):J.index("const f=document.createElement('button')")].strip()
k=S.index('.mface .bd{');css=S[k:S.index('</style>',k)]
kf='\n'.join(re.findall(r'@keyframes mf-(?!g\d)\w+\{.*\}',css));bod='\n'.join(re.findall(r'\.mface\[data-b=\w+\].*',css));eye='\n'.join(re.findall(r'\.mface\[data-eye=\w+\].*',css))
V1=open('site_v1_4an.html',encoding='utf8').read()
CSS=V1[V1.index('<style>')+7:V1.index('/* 目：種類ごと')]+'''
.grp{margin:34px 20px 0;padding-top:18px;border-top:1px solid rgba(255,255,255,.14);font:700 14px/1.4 ZM,sans-serif;color:#a8a9b1}.grp:first-child{margin-top:16px;border:0;padding:0}
.nw .mface{width:50px;height:50px;left:calc(78.5% - 25px);top:33px}.nw [data-gl]{transition:transform 1.6s cubic-bezier(.4,0,.2,1)}
.sc .scn{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.mface{position:absolute;left:calc(78.5% - 20px);top:44px;width:40px;height:40px;padding:0;border:0;background:none;transition:transform 1.6s cubic-bezier(.4,0,.2,1)}
.mface .bd{position:absolute;inset:0;transform-origin:50% 62%}
.mface svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.mface .eyes{transition:transform .38s cubic-bezier(.3,.8,.3,1);--ey:#1d2444}.mface .eyes.lt{--ey:#fff3d2}
.mface .v{opacity:0;fill:var(--ey);transition:opacity .22s ease,transform .1s ease;transform-box:fill-box;transform-origin:center}
.mface .v.s{fill:none;stroke:var(--ey);stroke-width:5.5;stroke-linecap:round;stroke-linejoin:round}
.mface :is(.v-sleep,.v-happy,.v-line,.v-squint,.v-half,.v-narrow){scale:.6}
'''+eye+'''
.mface .eyes.blink :is(.v-open,.v-big,.v-half,.v-narrow,.v-wide){transform:scaleY(.08)}
'''+bod+'\n'+kf+'''
.cl{opacity:0;transition:opacity 1.2s}.cl g{animation:dr 16s ease-in-out infinite alternate}@keyframes dr{from{transform:translateX(-9px)}to{transform:translateX(9px)}}
.rf{transition:opacity 1.6s,transform 1.6s cubic-bezier(.4,0,.2,1)}.wv{transform-box:fill-box;transform-origin:center;animation:wv 4.6s ease-in-out infinite}@keyframes wv{0%,100%{transform:translateX(-1.6px) scaleX(.9)}50%{transform:translateX(1.8px) scaleX(1.1)}}.w2{animation-name:w2}@keyframes w2{0%,100%{opacity:.9;transform:scaleX(1)}50%{opacity:.15;transform:scaleX(.6)}}
.st{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.25}}
.off *{animation-play-state:paused!important}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition-duration:.01s!important}}
'''
SC=V1[V1.index('let sd=7;'):V1.index('const defs=k=>')]
M=V1[V1.index('const M={'):V1.index('/* eye=目')]
JS='''/* 気分ごとの色は、今のアプリのボタンの色に合わせた落ちついたもの */
'''+M+'''
/* y=月の沈みぐあい（水平線は88）  / f=光っている割合（1=満月、.3=三日月） / cl=雲 */
const MOON2={none:{y:0,f:1},sleep:{y:23,f:.8},relax:{y:2,f:1},calm:{y:8,f:.86},stress:{y:4,f:.84},think:{y:-2,f:.84,cl:.9},lonely:{y:17,f:.78},wake:{y:-2,f:.88},nap:{y:17,f:1},focus:{y:-8,f:1}};
const MOON={none:{y:0,f:1},sleep:{y:14,f:.84},relax:{y:0,f:1},calm:{y:11,f:.28},stress:{y:11,f:.28},think:{y:2,f:.28,cl:.9},lonely:{y:14,f:.26},wake:{y:0,f:.62},nap:{y:12,f:1},focus:{y:-6,f:1}};
'''+act+'''
'''+SC+'''
const EYES=`'''+eyes+'''`;
const scene=k=>`<svg class="scn" viewBox="0 0 390 124" preserveAspectRatio="xMidYMax slice"><defs><radialGradient id="gl${k}"><stop offset="0" style="stop-color:var(--c);stop-opacity:.5"/><stop offset=".45" style="stop-color:var(--c);stop-opacity:.16"/><stop offset="1" style="stop-color:var(--c);stop-opacity:0"/></radialGradient></defs><circle data-gl cx="306" cy="66" r="88" fill="url(#gl${k})"/>${stars(26,86)}</svg>`;
const HZ=88,SR=(()=>{let q=41;return()=>(q=(q*16807)%2147483647)/2147483647})();
/* 水面の光：横長の波を何本も重ねる。上ほど幅広く、下ほど細く、ところどころ切れる */
const wave=(x,y,w,h)=>{const n=x-w/2,m=x+w/2,a=(SR()-.5)*h*.9;return `M${n.toFixed(1)},${(y+a*.4).toFixed(1)}Q${(n+w*.22).toFixed(1)},${(y-h*.75).toFixed(1)} ${(x+w*.04).toFixed(1)},${(y-h*.42+a*.3).toFixed(1)}T${m.toFixed(1)},${(y-a*.3).toFixed(1)}Q${(m-w*.24).toFixed(1)},${(y+h*.7).toFixed(1)} ${(x-w*.06).toFixed(1)},${(y+h*.4).toFixed(1)}T${n.toFixed(1)},${(y+a*.4).toFixed(1)}Z`};
const ROW=[[0,46,2.6],[2.7,54,2.2],[5.3,43,2.5],[8.1,60,2.2],[11,38,2.6],[14,48,2.2],[17.2,30,2.6],[20.4,36,2.1],[23.8,20,2.4],[27.4,25,2],[31.4,12,2]];
const refl=()=>ROW.map(([y,w,h],i)=>`<g class="wv" style="animation-delay:-${(i*1.37).toFixed(2)}s;animation-duration:${(4.2+i%4*.9).toFixed(1)}s"><path d="${wave(306+(SR()-.5)*5,HZ+1.6+y,w,h)}"/></g>`+(i%2?`<g class="wv w2" style="animation-delay:-${(i*2.1).toFixed(1)}s"><path d="${wave(306+(i%4>1?1:-1)*(w/2+9+SR()*7),HZ+2.6+y,7+SR()*8,1.6)}"/></g>`:'')).join('');
const front=(k,mt)=>mt==='o'?`<svg class="scn" viewBox="0 0 390 124" preserveAspectRatio="xMidYMax slice" style="pointer-events:none"><defs><linearGradient id="hf${k}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#12172a"/><stop offset=".55" stop-color="#14182a"/></linearGradient></defs><g class="cl"><path fill="#414a69" opacity=".95" d="M254,86a8,8 0 0 1 8,-8a11,11 0 0 1 21,-2a8.5,8.5 0 0 1 13.5,5a6,6 0 0 1 -.8,11h-35a7,7 0 0 1 -6.7,-6z"/></g>${hill().replace('url(#hf)',`url(#hf${k})`)}</svg>`:`<svg class="scn" viewBox="0 0 390 124" preserveAspectRatio="xMidYMax slice" style="pointer-events:none"><defs><linearGradient id="hf${k}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#12172a"/><stop offset=".55" stop-color="#14182a"/></linearGradient><linearGradient id="se${k}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="${HZ}" y2="126"><stop offset="0" style="stop-color:color-mix(in srgb,var(--c) 13%,#1b2442)"/><stop offset="1" stop-color="#14182a"/></linearGradient><clipPath id="sc${k}"><rect x="0" y="${HZ}" width="390" height="38"/></clipPath></defs>
<g class="cl"><path fill="#414a69" opacity=".95" d="M268,80a6,6 0 0 1 6,-6a8.500,8.500 0 0 1 16,-1.500a6.500,6.500 0 0 1 10.500,4a4.600,4.600 0 0 1 -.6,8.500h-27a5.200,5.200 0 0 1 -4.900,-5z"/></g>
<rect x="186" y="${HZ}" width="204" height="37" fill="url(#se${k})"/><path d="M186,${HZ}H390" style="stroke:color-mix(in srgb,var(--c) 45%,#2a3354)" stroke-width=".7" stroke-opacity=".6"/>
<g clip-path="url(#sc${k})"><g class="rf" data-rf fill="#f7ebcb">${refl()}</g></g>
<path fill="#20263d" d="M0,99Q62,80 130,83T250,102Q214,112 150,126H0Z"/>${[14,36,64,88,196].map((x,i)=>tree(x,[97,92,87,85,92][i],[7,9,6,10,6][i],'#20263d')).join('')}
${mt?`<path fill="#20263d" d="M292,101Q306,96 316,87T344,70Q360,63 374,69T390,74V106Q340,107 292,101Z"/>${tree(349,71,8,'#20263d')}${tree(377,73,6,'#20263d')}<path fill="#181e35" d="M322,104Q346,92 366,91T390,86V107Q356,109 322,104Z"/>${tree(371,93,7.5,'#12172a')}`:`<path fill="#20263d" d="M390,84Q374,88 366,94T350,99Q370,102 390,102Z"/>${tree(382,88,7,'#20263d')}`}
<path fill="url(#hf${k})" d="M0,113Q70,103 140,108T236,121Q240,126 214,128H0Z"/>${[24,50,118,138].map((x,i)=>tree(x,[110,108,107,108][i],[6,8,6,7.5][i],'#12172a')).join('')}</svg>`;
/* 月の本体：r=36の円（ボタン40pxの中の72目盛り） */
const moon=(k,real)=>`<button type="button" class="mface" aria-label="気分の月" data-eye="open" data-b="float"><span class="bd"><svg viewBox="0 0 72 72" aria-hidden="true"><defs><radialGradient id="mo${k}" cx=".42" cy=".36" r=".75"><stop offset="0" stop-color="#fffaf0"/><stop offset=".62" stop-color="#f6ebd0"/><stop offset="1" stop-color="#dfcda4"/></radialGradient><clipPath id="lit${k}"><path data-lit/></clipPath><clipPath id="dk${k}"><path data-dk/></clipPath><filter id="sf${k}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.1"/></filter><clipPath id="cc${k}"><circle cx="36" cy="36" r="36"/></clipPath></defs>
${real?'<image href="moon.webp" width="72" height="72"/>':`<circle cx="36" cy="36" r="36" fill="url(#mo${k})"/>`}<g clip-path="url(#cc${k})"><path data-sh fill="#1b2446" opacity=".87" filter="url(#sf${k})"/></g>
<g clip-path="url(#lit${k})"><g class="eyes">${EYES}</g></g><g clip-path="url(#dk${k})"><g class="eyes lt">${EYES}</g></g></svg></span></button>`;
const N=[['v','5　最初の背景・無地の月','背景は最初の案A。月は50px（前の60と40の中間）。影は一部だけ',0,'o','いちばん新しい案'],['w','6　最初の背景・リアルな月','5の月を、写真のような表面にしたもの',1,'o'],['r','1　山と海・無地の月','右の山を戻した案。三日月あり',0,1,'前の案（山と海）'],['s','2　山と海・リアルな月','1の月を、写真のような表面にしたもの',1,1],['p','3　海だけ・無地の月','ひとつ前の案',0,0,'前の案（海だけ）'],['q','4　海だけ・リアルな月','ひとつ前の案',1,0]];
const L=document.getElementById('L');
L.innerHTML=N.map(([k,t,d,re,mt,h])=>`${h?`<h3 class="grp">${h}</h3>`:''}<section class="opt ${k}${mt==='o'?' nw':''}"><div class="lab"><b>${t}</b><span>${d}</span></div><div class="sc">${scene(k)}${moon(k,re)}${front(k,mt)}<h2>いまの気分は？</h2></div><div class="chips">${Object.entries(M).slice(1).map(([m,v])=>`<button data-k="${m}" aria-pressed="false">${v[0]}</button>`).join('')}</div><div class="rail"><div class="card"><p><small></small><span></span></p></div></div></section>`).join('');
const O=[...L.querySelectorAll('.opt')],FS=[...L.querySelectorAll('.mface')],E=[...L.querySelectorAll('.eyes')];
/* 欠けぐあい：右がわが光る三日月。left=影の形、right=光っている形 */
const Q=(a,b)=>[...L.querySelectorAll(a)].filter(e=>!!e.closest('.nw')===b);
const phase=(f,nw)=>{const R=36,t=1-2*f,rx=Math.abs(t)*R,w=nw?1:0,s=(t>0?0:1)^w,full=f>.995;Q('[data-dk]',nw).forEach(p=>p.setAttribute('d',full?'M0,0':`M36,0A${R},${R} 0 0 ${w} 36,72A${rx},${R} 0 0 ${s} 36,0Z`));Q('[data-sh]',nw).forEach(p=>p.setAttribute('d',full?'M0,0':`M36,-9H${nw?81:-9}V81H36V72A${rx},${R} 0 0 ${s} 36,0Z`));Q('[data-lit]',nw).forEach(p=>p.setAttribute('d',full?'M-9,-9H81V81H-9Z':`M36,0A${R},${R} 0 0 ${1-w} 36,72A${rx},${R} 0 0 ${s} 36,0Z`))};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));let col=hex(M.none[1]),ph=1,ph2=1,id=0,cur=null,T=[];
const later=(g,ms)=>{T.push(setTimeout(g,ms))},rnd=(a,b)=>a+Math.random()*(b-a),stop=()=>{T.forEach(clearTimeout);T=[]};
const look=(x,y)=>E.forEach(e=>e.style.transform=`translate(${x}px,${y}px)`),blink=()=>{E.forEach(e=>e.classList.add('blink'));setTimeout(()=>E.forEach(e=>e.classList.remove('blink')),120)};
const face=(e,b)=>FS.forEach(f=>{f.dataset.eye=e;f.dataset.b=b});
function run(k){stop();const a=ACT[k]||ACT.none;
  if(a.seq){let i=0;const st=()=>{const q=a.seq[i%a.seq.length];face(q[0],q[2]);i++;later(st,q[1])};st()}else face(a.eye,a.b);
  if(a.fix)look(a.fix[0],a.fix[1]);
  if(a.gaze){const g=()=>{if(Math.random()<.25)look(0,0);else look(rnd(-a.gaze,a.gaze).toFixed(1),rnd(-a.gaze*.6,a.gaze*.6).toFixed(1));later(g,rnd(900,2600))};later(g,500)}
  if(a.path){let i=0;const g=()=>{const p=a.path[i++%a.path.length];look(p[0],p[1]);later(g,rnd(1300,2300))};later(g,400)}
  if(a.blink){const b=()=>{blink();if(Math.random()<.22)later(blink,260);later(b,rnd(a.blink[0],a.blink[1]))};later(b,rnd(700,a.blink[0]))}}
function set(k){const first=cur===null;cur=k;const m=MOON[k],m2=MOON2[k],q0=ph2,c0=col.slice(),c1=hex(M[k][1]),p0=ph,t0=performance.now(),me=++id;
  const st=n=>{if(me!==id)return;const t=Math.min(1,Math.max(0,(n-t0)/1600)),e=t<.5?2*t*t:1-(2-2*t)**2/2;col=c0.map((v,i)=>v+(c1[i]-v)*e);ph=p0+(m.f-p0)*e;phase(ph,false);ph2=q0+(m2.f-q0)*e;phase(ph2,true);document.documentElement.style.setProperty('--c',`rgb(${col.map(Math.round)})`);if(t<1)requestAnimationFrame(st)};requestAnimationFrame(st);
  FS.forEach(f=>f.style.transform=`translateY(${(f.closest('.nw')?m2:m).y}px)`);Q('[data-gl]',true).forEach(g=>g.style.transform=`translateY(${m2.y-8}px)`);L.querySelectorAll('.cl').forEach(c=>c.style.opacity=(c.closest('.nw')?m2:m).cl||0);L.querySelectorAll('[data-rf]').forEach(r=>{const z=Math.min(1,Math.max(0,m.y)/14);r.style.opacity=(.3+.5*z+.12*m.f).toFixed(2);r.style.transform=`translate(${(306*(1-(.62+.38*z))).toFixed(1)}px,0) scaleX(${(.62+.38*z).toFixed(2)})`});
  O.forEach(o=>{o.classList.toggle('on',k!=='none');o.querySelectorAll('[data-k]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===k));if(k!=='none'){o.querySelector('.card').style.backgroundImage=`url(img/${k}0.jpg)`;o.querySelector('.card small').textContent=M[k][0]+'のミックス';o.querySelector('.card span').textContent=M[k][2]}});
  if(first)run(k);else{stop();look(-4,5);later(()=>run(k),200)}}
L.addEventListener('click',e=>{const b=e.target.closest('[data-k]');if(b){const s=b.closest('.chips').scrollLeft;L.querySelectorAll('.chips').forEach(c=>c.scrollLeft=s);set(b.dataset.k===cur?'none':b.dataset.k)}else if(e.target.closest('.mface'))blink()});
if('IntersectionObserver'in window){const io=new IntersectionObserver(es=>es.forEach(e=>e.target.classList.toggle('off',!e.isIntersecting)));O.forEach(o=>io.observe(o))}
set('none');window.__set=set;
'''
# 最初の4案は、そのまま別の囲い（shadow DOM）に入れて残す
oc=V1[V1.index('<style>')+7:V1.index('</style>')];oc=re.sub(r'@font-face\{[^}]*\}','',oc).replace(':root{',':host{display:block;').replace('html,body{',':host{')
oj=V1[V1.index('<script>')+8:V1.index('</script>')].replace("document.getElementById('L')","ROOT").replace('document.documentElement.style','HOST.style').replace('window.__set=set;','')
assert oj.count('ROOT')==1 and 'document.' not in oj.replace('document.createElement',''),re.findall(r'document\.\w+',oj)
OLD='<script>(()=>{const HOST=document.getElementById("V1"),SH=HOST.attachShadow({mode:"open"});SH.innerHTML='+json.dumps('<style>'+oc+'</style><div id="L"></div>',ensure_ascii=False).replace('</','<\\/')+';const ROOT=SH.getElementById("L");\n'+oj+'})()</script>'
H=f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>いまの気分は？ 試作（月の顔）</title>
<meta name="claude:search" content="ねおちレシピの「いまの気分は？」の試作。丘の上の月が、えらんだ気分で表情・満ち欠け・高さを変える。無地とリアルの2案。">
<style>{CSS}</style></head><body><main class="app"><p class="lead">気分のボタンを押すと、1〜6がいっしょに変わります。もう一度押すと満月に戻ります。前の案は下に残しています。</p><div id="L"></div><h3 class="grp">最初の4案（A〜D）</h3><div id="V1"></div></main>
<script>{{
{JS}}}</script>
{OLD}</body></html>'''
open('site/index.html','w',encoding='utf8').write(H);print(len(H))
