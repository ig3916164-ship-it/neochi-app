# けしきシーン（下のタブ「おすすめ」→「シーン」）の見せ方の試作：4パターンを切りかえて比べる
import json,re,shutil,os
L=json.load(open('list.json'));H=open('/home/claude/neochi-app/www/index.html',encoding='utf8').read()
i=H.index('const LANDS=[');DESC={m.group(1):m.group(3) for m in re.finditer(r"\['(\w+)','([^']+)','([^']+)',\[",H[i:i+9000])}
TH={'rain':'雨','glass':'雨','cafe':'雨','puddle':'雨','drive':'雨','storm':'雨','fire':'火','hearth':'火','riverfire':'火','moon':'空と星','lunar':'空と星','meteor':'空と星','aurora':'空と星','plane':'空と星','deep':'水辺','tide':'水辺','sunrise':'水辺','searoom':'水辺','kingyo':'水辺','koi':'水辺'}
FREE={'fire','moon','rain','snow','plane','lunar','glass','cafe','puddle'}
S=[dict(id=a,n=b,d=DESC.get(a,''),t=TH.get(a,'そのほか'),p=0 if a in FREE else 1) for a,b,_ in L]
os.makedirs('site/th',exist_ok=True)
for s in S:shutil.copy(f'th/{s["id"]}.jpg',f'site/th/{s["id"]}.jpg')
HTML=r'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>けしきシーンの見せ方 試作</title>
<style>
:root{--bg:#14182a;--bg2:#1b2038;--tx:#f1ecdf;--mu:#a9adbf;--gold:#ecd592;--ln:rgba(255,255,255,.1)}
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}html,body{background:#0d1020;color:var(--tx);font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP",sans-serif}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
.wrap{max-width:430px;margin:0 auto;min-height:100vh;background:var(--bg);position:relative;padding-bottom:86px}
.pick{position:sticky;top:0;z-index:20;background:rgba(13,16,32,.92);backdrop-filter:blur(10px);padding:10px 12px 10px;border-bottom:1px solid var(--ln)}
.pick small{display:block;font-size:11px;color:var(--mu);margin-bottom:7px}
.pick div{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}.pick div::-webkit-scrollbar{display:none}
.pick button{flex:none;height:36px;padding:0 13px;border-radius:18px;border:1px solid var(--ln);font-size:13px;color:var(--mu);white-space:nowrap}
.pick button[aria-pressed=true]{background:var(--gold);color:#2a2413;border-color:var(--gold);font-weight:700}
.hd{padding:22px 20px 12px}.hd h1{font-size:22px;letter-spacing:.02em;text-wrap:balance}.hd p{font-size:13px;color:var(--mu);margin-top:6px;line-height:1.6}
.pm{position:absolute;right:8px;top:8px;font-size:10px;font-weight:700;color:#2a2413;background:var(--gold);border-radius:9px;padding:3px 7px;letter-spacing:.04em}
.im{background-size:cover;background-position:center}
/* A：大きな1枚ずつ */
.A{padding:0 14px;display:flex;flex-direction:column;gap:14px}
.A .c{position:relative;height:min(66vh,520px);border-radius:22px;overflow:hidden;display:block;width:100%;text-align:left}
.A .c::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 45%,rgba(10,12,26,.88) 100%)}
.A .t{position:absolute;left:18px;right:74px;bottom:18px;z-index:2}.A .t b{display:block;font-size:22px}.A .t span{display:block;font-size:13px;color:#d9d6cc;margin-top:6px;line-height:1.5}
.A .pl{position:absolute;right:16px;bottom:18px;z-index:2;width:48px;height:48px;border-radius:50%;background:rgba(241,236,223,.94);display:grid;place-items:center}.pl svg{width:20px;height:20px;fill:#1b2038;margin-left:2px}
.A .no{position:absolute;left:18px;top:16px;z-index:2;font-size:11px;letter-spacing:.14em;color:rgba(241,236,223,.8)}
/* B：2列のタイル */
.B{padding:0 14px;display:grid;grid-template-columns:1fr 1fr;gap:10px}
.B .c{position:relative;aspect-ratio:3/4;border-radius:16px;overflow:hidden;text-align:left}
.B .c::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 52%,rgba(10,12,26,.86) 100%)}
.B .t{position:absolute;left:12px;right:10px;bottom:11px;z-index:2}.B .t b{font-size:15px;display:block}.B .t span{font-size:11px;color:#cfccc2;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden;margin-top:3px}
/* C：テーマごとの棚 */
.C h2{font-size:15px;padding:16px 20px 9px;display:flex;align-items:baseline;gap:8px}.C h2 small{font-size:11px;color:var(--mu);font-weight:400}
.C .row{display:flex;gap:10px;overflow-x:auto;padding:0 20px 4px;scroll-snap-type:x proximity;scrollbar-width:none}.C .row::-webkit-scrollbar{display:none}
.C .c{position:relative;flex:none;width:132px;scroll-snap-align:start;text-align:left}.C .c .im{height:176px;border-radius:14px;position:relative;overflow:hidden}
.C .c b{display:block;font-size:13px;margin-top:8px}.C .c span{display:block;font-size:11px;color:var(--mu);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* D：主役＋下のフィルム */
.D .hero{position:relative;margin:0 14px;height:min(58vh,470px);border-radius:22px;overflow:hidden;transition:background-image .35s}
.D .hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 50%,rgba(10,12,26,.9) 100%)}
.D .hero .t{position:absolute;left:18px;right:18px;bottom:74px;z-index:2}.D .hero .t b{font-size:22px;display:block}.D .hero .t span{font-size:13px;color:#d9d6cc;display:block;margin-top:6px}
.D .go{position:absolute;left:18px;right:18px;bottom:16px;z-index:2;height:46px;border-radius:23px;background:rgba(241,236,223,.95);color:#1b2038;font-weight:700;font-size:15px;display:flex;align-items:center;justify-content:center;gap:8px}.D .go svg{width:16px;height:16px;fill:#1b2038}
.D .film{display:flex;gap:8px;overflow-x:auto;padding:14px 14px 4px;scrollbar-width:none}.D .film::-webkit-scrollbar{display:none}
.D .film button{flex:none;width:62px;text-align:center}.D .film .im{height:84px;border-radius:12px;border:2px solid transparent;opacity:.6;transition:.2s}
.D .film button[aria-pressed=true] .im{border-color:var(--gold);opacity:1}.D .film small{display:block;font-size:10px;color:var(--mu);margin-top:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.D .film button[aria-pressed=true] small{color:var(--tx)}
/* 下のタブ（見本） */
.tab{position:fixed;left:50%;transform:translateX(-50%);bottom:0;width:100%;max-width:430px;z-index:30;display:flex;background:rgba(20,24,42,.96);backdrop-filter:blur(12px);border-top:1px solid var(--ln);padding:8px 6px calc(10px + env(safe-area-inset-bottom))}
.tab span{flex:1;text-align:center;font-size:10px;color:var(--mu)}.tab svg{display:block;width:22px;height:22px;margin:0 auto 3px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}.tab .on{color:var(--gold)}
/* ひらいたとき（見本） */
.full{position:fixed;inset:0;z-index:50;display:none;background-size:cover;background-position:center}.full.on{display:block}
.full::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,.25) 0,rgba(10,12,26,0) 30%,rgba(10,12,26,0) 60%,rgba(10,12,26,.8) 100%)}
.full .x{position:absolute;left:14px;top:calc(14px + env(safe-area-inset-top));z-index:2;width:44px;height:44px;border-radius:50%;background:rgba(10,12,26,.45);display:grid;place-items:center}.full .x svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:2;stroke-linecap:round}
.full .t{position:absolute;left:22px;right:22px;bottom:calc(40px + env(safe-area-inset-bottom));z-index:2}.full .t b{font-size:24px;display:block}.full .t span{font-size:13px;color:#d9d6cc;display:block;margin-top:8px}.full .t small{display:block;margin-top:14px;font-size:11px;color:var(--mu)}
.v{display:none}.v.on{display:block}.note{font-size:12px;color:var(--mu);padding:14px 20px 0;line-height:1.7}
</style></head><body><div class="wrap">
<div class="pick"><small>見せ方をえらんで、くらべてください（試作。絵は止まっています）</small><div id="pk"></div></div>
<div class="hd"><h1>今夜は、どこで眠る？</h1><p>えらんだ景色の音が、そのまま流れます</p></div>
<div id="vs"></div>
<p class="note" id="nt"></p>
<nav class="tab" aria-label="下のタブ（見本）">__TAB__</nav>
<div class="full" id="full"><button class="x" id="fx" aria-label="とじる"><svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></button><div class="t"><b id="fn"></b><span id="fd"></span><small>（試作なので、動きと音は出ません）</small></div></div>
</div>
<script>
const S=__S__,$=s=>document.querySelector(s),PL='<svg viewBox="0 0 24 24"><path d="M8 5.5v13L19 12z"/></svg>',im=s=>`background-image:url(th/${s.id}.jpg)`,pm=s=>s.p?'<i class="pm">プレミアム</i>':'';
const P=[['A','A 大きな1枚ずつ','1つの景色を大きく見せます。上下にスクロールして、気に入った絵をタップ。絵の良さがいちばん伝わりますが、全部を見るには長くスクロールします。'],
 ['B','B 2列のタイル','一度にたくさん見わたせます。目当ての景色をすぐ探せますが、1枚ずつは小さくなります。'],
 ['C','C テーマごとの棚','「雨」「火」「空と星」「水辺」などに分けて、横にめくって選びます。数が増えても探しやすい形です。'],
 ['D','D 主役＋下の小さな絵','上に大きく1枚、下の小さな絵をタップすると入れかわります。スクロールせずに全部を見比べられます。']];
const V={
 A:()=>`<div class="A">${S.map((s,i)=>`<button class="c im" data-i="${i}" style="${im(s)}"><span class="no">${String(i+1).padStart(2,'0')} / ${S.length}</span>${pm(s)}<span class="t"><b>${s.n}</b><span>${s.d}</span></span><span class="pl">${PL}</span></button>`).join('')}</div>`,
 B:()=>`<div class="B">${S.map((s,i)=>`<button class="c im" data-i="${i}" style="${im(s)}">${pm(s)}<span class="t"><b>${s.n}</b><span>${s.d}</span></span></button>`).join('')}</div>`,
 C:()=>{const T=[...new Set(S.map(s=>s.t))];return `<div class="C">${T.map(t=>{const L=S.map((s,i)=>[s,i]).filter(x=>x[0].t===t);return `<h2>${t}<small>${L.length}つ</small></h2><div class="row">${L.map(([s,i])=>`<button class="c" data-i="${i}"><span class="im" style="display:block;${im(s)}">${pm(s)}</span><b>${s.n}</b><span>${s.d}</span></button>`).join('')}</div>`}).join('')}</div>`},
 D:()=>`<div class="D"><div class="hero im" id="hero"><div class="t"><b id="hn"></b><span id="hd"></span></div><button class="go" id="hgo">${PL}このけしきで眠る</button></div><div class="film" id="film">${S.map((s,i)=>`<button data-f="${i}" aria-pressed="${i===0}"><span class="im" style="display:block;${im(s)}"></span><small>${s.n}</small></button>`).join('')}</div></div>`};
let cur='A',hi=0;
function open(i){const s=S[i];$('#full').style.backgroundImage=`url(th/${s.id}.jpg)`;$('#fn').textContent=s.n;$('#fd').textContent=s.d;$('#full').classList.add('on')}
function hero(i){hi=i;const s=S[i],h=$('#hero');h.style.backgroundImage=`url(th/${s.id}.jpg)`;$('#hn').textContent=s.n;$('#hd').textContent=s.d;document.querySelectorAll('[data-f]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.f===i)))}
function show(k){cur=k;try{localStorage.setItem('scui',k)}catch(e){}$('#pk').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.k===k)));$('#vs').innerHTML=V[k]();$('#nt').textContent=P.find(p=>p[0]===k)[2];
  document.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>open(+b.dataset.i));if(k==='D'){hero(0);document.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>hero(+b.dataset.f));$('#hgo').onclick=()=>open(hi)}window.scrollTo(0,0)}
$('#pk').innerHTML=P.map(p=>`<button data-k="${p[0]}" aria-pressed="false">${p[1]}</button>`).join('');$('#pk').querySelectorAll('button').forEach(b=>b.onclick=()=>show(b.dataset.k));
$('#fx').onclick=()=>$('#full').classList.remove('on');let k0='A';try{k0=localStorage.getItem('scui')||'A'}catch(e){}show(V[k0]?k0:'A');
</script></body></html>'''
TABS=[['ホーム','<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>'],['サウンド','<path d="M4 10v4M8 6v12M12 3v18M16 7v10M20 10v4"/>'],['レシピ','<path d="M7 3h10a2 2 0 0 1 2 2v16l-4-2-3 2-3-2-4 2V5a2 2 0 0 1 2-2zM9 8h6M9 12h6"/>'],['シーン','<path d="M3 17l5-6 4 4 3-3 6 7H3z"/><circle cx="16.500" cy="7" r="2"/>'],['マイページ','<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>']]
tab=''.join(f'<span class="{"on" if n=="シーン" else ""}"><svg viewBox="0 0 24 24">{p}</svg>{n}</span>' for n,p in TABS)
open('site/index.html','w',encoding='utf8').write(HTML.replace('__S__',json.dumps(S,ensure_ascii=False)).replace('__TAB__',tab));print('ok',len(S))
