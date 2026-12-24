<script>/* ===== ととのえる v2：呼吸法・集中タイマー・仮眠・瞑想 =====
   共通：横スクロールの時間ピッカー／音えらび（すべて・おすすめ・お気に入り）／記録（今週・累計・音別・用途別） */
(function(){
const Z={};window.Z2=Z;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const okName=n=>byName[n]?n:null;
const REC={
  focus:['森林','図書館（ライブラリー）','川のせせらぎ','優しい雨','喫茶店','焚き火のパチパチ','ブラウンノイズ','ホワイトノイズ','葉ずれ','時計の針','集中 20Hz'],
  breath:['小雨（静か）','波打ち際','森林','川のせせらぎ','風','葉ずれ','焚き火のパチパチ','リラクゼーション 10Hz','優しい雨','湖','虫の声'],
  nap:['ブラウンノイズ','優しい雨','小雨（静か）','ピンクノイズ','波打ち際','毛布をかぶる','睡眠前 8Hz','暖炉','寝息','屋根に落ちる雨','心音'],
  med:['森林','川のせせらぎ','風','鳥の声','焚き火のパチパチ','小雨（静か）','深い瞑想 5Hz','低音（ドローン）','渓流','風鈴','湖']};
const KIND_N={focus:'集中',breath:'呼吸法',nap:'仮眠',med:'瞑想'};

/* ---------- 記録 ---------- */
const LOGK='zenLog';
const logGet=()=>{try{return store.get(LOGK,[])||[]}catch(_){return []}};
function logAdd(e){const L=logGet();L.push(Object.assign({t:Date.now()},e));while(L.length>2000)L.shift();store.set(LOGK,L)}
const hm=m=>{m=Math.round(m);return m>=60?`${Math.floor(m/60)}時間${m%60?m%60+'分':''}`:`${m}分`};
const hrs=m=>(m/60).toFixed(m>=600?0:1);
const TAGC={'勉強':'#f2c86b','仕事':'#ef8f6a','読書':'#e58fb2','運動':'#7fcf9a','家事':'#86b6f0','その他':'#a9a3c9',
  '4-7-8呼吸法':'#9fb6ff','4-4-8呼吸法':'#c6a8ff','4拍呼吸法':'#7fd6cf','ボックス呼吸':'#f2c86b','等間隔呼吸':'#8fd6b0','安眠呼吸':'#8fa6ee','ストレスをほどく呼吸':'#f0b27a','体をゆるめる呼吸':'#b9d98a','心をほぐす呼吸':'#f0a8c4','エネルギー呼吸':'#f5d98a','仮眠':'#b7b0ea','瞑想':'#7fcf9a'};
const PHR={focus:'小さな集中が<br>今日を、少しずつ積み上げる',breath:'ひと呼吸ごとに<br>こころが、ほどけていく',nap:'少しのうたた寝が<br>午後を、かるくする',med:'静かな時間が<br>少しずつ、積み重なる'};
const lbl=e=>e.k==='focus'?(e.tag||'集中'):e.k==='breath'?(e.m||'呼吸法'):e.k==='nap'?'仮眠':'瞑想';
const sod=t=>{const d=new Date(t);return new Date(d.getFullYear(),d.getMonth(),d.getDate()).getTime()};
const p2=n=>String(n).padStart(2,'0');
const WD='日月火水木金土';
const ST={k:'focus',cm:0,sd:0};
function calHTML(L){const now=new Date(),today=sod(now),m0=new Date(now.getFullYear(),now.getMonth()-ST.cm,1),Y=m0.getFullYear(),M=m0.getMonth(),n=new Date(Y,M+1,0).getDate(),lead=(m0.getDay()+6)%7;
  const dm={};L.forEach(e=>{const d=sod(e.t);(dm[d]=dm[d]||[]).push(e)});
  const mt=L.filter(e=>{const d=new Date(e.t);return d.getFullYear()===Y&&d.getMonth()===M}),mtot=mt.reduce((a,e)=>a+e.min,0),days=new Set(mt.map(e=>sod(e.t))).size;
  let cells='';for(let i=0;i<lead;i++)cells+='<span class="zd out"></span>';
  for(let d=1;d<=n;d++){const t=new Date(Y,M,d).getTime(),es=dm[t]||[],mn=es.reduce((a,e)=>a+e.min,0),lv=!mn?0:mn<15?1:mn<45?2:mn<90?3:4,fut=t>today;
    cells+=`<button class="zd lv${lv}${t===today?' today':''}${t===ST.sd?' sel':''}${fut?' fut':''}" data-d="${t}" ${fut?'disabled':''}><span>${d}</span>${es.length?`<i>${es.length>1?es.length:''}</i>`:''}</button>`}
  const sel=ST.sd&&dm[ST.sd]?dm[ST.sd].sort((a,b)=>a.t-b.t):[],sd=new Date(ST.sd||today),stot=sel.reduce((a,e)=>a+e.min,0);
  return `<div class="zst-card zcal"><div class="zcal-h"><button data-cm="1" aria-label="前の月"><svg viewBox="0 0 24 24"><path d="M15 6l-6 6 6 6"/></svg></button><div><b>${Y}年 ${M+1}月</b><span>${days?`${days}日・${hm(mtot)}`:'まだ記録がありません'}</span></div><button data-cm="-1" ${ST.cm?'':'disabled'} aria-label="次の月"><svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg></button></div>
    <div class="zcal-w">${'月火水木金土日'.split('').map((w,i)=>`<span class="${i===5?'sa':i===6?'su':''}">${w}</span>`).join('')}</div><div class="zcal-g">${cells}</div>
    <div class="zcal-lg"><span>少ない</span><i class="lv1"></i><i class="lv2"></i><i class="lv3"></i><i class="lv4"></i><span>多い</span></div></div>
   <div class="zst-card zday"><div class="zday-h"><b>${sd.getMonth()+1}月${sd.getDate()}日<small>（${WD[sd.getDay()]}）</small></b>${sel.length?`<span>${hm(stot)}・${sel.length}回</span>`:''}</div>
    ${sel.length?`<div class="zday-l">${sel.map(e=>{const a=new Date(e.t-e.min*60000),b=new Date(e.t),s=e.snd&&byName[e.snd];return `<div class="zday-r"><div class="zday-t"><b>${p2(a.getHours())}:${p2(a.getMinutes())}</b><small>${p2(b.getHours())}:${p2(b.getMinutes())}</small></div><i class="zday-bar" style="--c:${TAGC[lbl(e)]||'#cfd6ee'}"></i><div class="zday-c"><b>${esc(lbl(e))}</b><small>${s?esc(dispName(s)):'音なし'}</small></div><em>${Math.round(e.min)}<small>分</small></em></div>`}).join('')}</div>`:`<p class="zday-e">この日の記録はありません</p>`}</div>`}
function statsHTML(){const kind=ST.k,L=logGet().filter(e=>e.k===kind).sort((a,b)=>b.t-a.t);
  const tot=L.reduce((a,e)=>a+e.min,0);
  const sm={};L.forEach(e=>{if(!e.snd||!byName[e.snd])return;sm[e.snd]=(sm[e.snd]||0)+1});const top=Object.entries(sm).sort((a,b)=>b[1]-a[1]).slice(0,3);
  const tops=top.length?`<h4>よく使う音</h4><div class="zt-top">${top.map(([n,c],i)=>{const s=byName[n];return `<div class="zt-i r${i}" style="--ic2:${iconCol(s)}"><b>${c}<small>回</small></b><span class="zt-art">${icoMini(s)}</span><em>${esc(dispName(s))}</em></div>`}).join('')}</div>`:'';
  const tm={};if(kind==='focus'||kind==='breath')L.forEach(e=>{const k=lbl(e);tm[k]=(tm[k]||0)+1});
  const tg=Object.entries(tm).sort((a,b)=>b[1]-a[1]).slice(0,5),tmx=tg.length?tg[0][1]:1;
  const POS=[[30,34],[73,27],[52,74],[86,74],[14,80]];
  const bub=tg.length?`<h4>${kind==='focus'?'よく使うタグ':'よく使う呼吸法'}</h4><div class="zb-wrap">${tg.map(([k,c],i)=>{const sz=(64+66*Math.sqrt(c/tmx)*(i?0.82:1)).toFixed(0)+'px';return `<div class="zb" style="--c:${TAGC[k]||'#cfd6ee'};--s:${sz};left:${POS[i][0]}%;top:${POS[i][1]}%"><b>${esc(k)}</b><small>${c}回</small></div>`}).join('')}</div>`:'';
  let memo='';if(L.length){const st=e=>e.t-e.min*60000,tod=t=>{const d=new Date(t);return d.getHours()*60+d.getMinutes()};
    const early=L.reduce((a,e)=>tod(st(e))<tod(st(a))?e:a),late=L.reduce((a,e)=>tod(st(e))>tod(st(a))?e:a),long=L.reduce((a,e)=>e.min>a.min?e:a);
    const tm2=e=>{const d=new Date(st(e));return `${p2(d.getHours())}<small>:${p2(d.getMinutes())}</small>`},dt=e=>{const d=new Date(e.t);return `${d.getFullYear()}.${p2(d.getMonth()+1)}.${p2(d.getDate())}`};
    memo=`<h4>ととのいメモ</h4><div class="zm-g"><div class="zm"><span>いちばん早い時刻</span><em>${dt(early)}</em><b>${tm2(early)}</b></div><div class="zm"><span>いちばん遅い時刻</span><em>${dt(late)}</em><b>${tm2(late)}</b></div><div class="zm wide"><span>いちばん長く続いた日</span><em>${dt(long)}・${esc(lbl(long))}</em><b>${Math.round(long.min)}<small>分</small></b></div></div>`}
  return `<div class="zst"><p class="zst-phr">${PHR[kind]}</p>
   <div class="zst-card zst-sum"><div><span>累計</span><b>${hrs(tot)}<small>時間</small></b></div><div><span>回数</span><b>${L.length}<small>回</small></b></div></div>
   ${calHTML(L)}${tops}${bub}${memo}</div>`}
function drawStats(){const S=$('#sheetBody');if(!S)return;const sc=$('#sheet').scrollTop;S.innerHTML=`<h2 class="zst-t">${KIND_N[ST.k]}の記録</h2>${statsHTML()}`;$('#sheet').scrollTop=sc;
  S.querySelectorAll('[data-cm]').forEach(b=>b.onclick=()=>{ST.cm=Math.max(0,ST.cm+ +b.dataset.cm);drawStats()});
  S.querySelectorAll('.zd[data-d]').forEach(b=>b.onclick=()=>{ST.sd=+b.dataset.d;buzz(8);drawStats()})}
Z.stats=kind=>{ST.k=kind;ST.cm=0;ST.sd=sod(Date.now());openSheet('','stats');$('#sheet').classList.add('zst-sheet');drawStats()};
/* ---------- 目盛りで選ぶ時間ピッカー ---------- */
const TW=12;
function picker(id,vals,cur,o={}){const i0=Math.max(0,vals.indexOf(cur)),mj=o.major||(v=>v%5===0);
  return `<div class="rp" id="${id}">${o.num?`<div class="rp-num"><b>${vals[i0]}</b><span>${o.unit||'分'}</span></div>`:''}<div class="rp-sc"><div class="rp-in">${vals.map((v,i)=>`<i class="${mj(v,i)?'mj':''}${i===i0?' on':''}" data-v="${v}"></i>`).join('')}</div></div><span class="rp-mk"></span></div>`}
function bindPicker(id,cb){const el=$('#'+id);if(!el)return;const sc=el.querySelector('.rp-sc'),ti=[...el.querySelectorAll('.rp-in i')],num=el.querySelector('.rp-num b');
  const vals=ti.map(t=>+t.dataset.v);let cur=-1,t=0;
  const set=(i,live)=>{i=Math.max(0,Math.min(vals.length-1,i));if(i!==cur){cur=i;ti.forEach((x,j)=>x.classList.toggle('on',j===i));if(num)num.textContent=vals[i];cb(vals[i],true);if(live)try{navigator.vibrate&&navigator.vibrate(3)}catch(_){}}};
  const v0=num?+num.textContent:null;
  requestAnimationFrame(()=>{const i0=Math.max(0,num?vals.indexOf(v0):ti.findIndex(x=>x.classList.contains('on')));sc.scrollLeft=i0*TW;cur=i0;ti.forEach((x,j)=>x.classList.toggle('on',j===i0))});
  sc.addEventListener('scroll',()=>{set(Math.round(sc.scrollLeft/TW),true);clearTimeout(t);t=setTimeout(()=>cb(vals[cur],false),140)},{passive:true})}
window.picker=picker;window.bindPicker=bindPicker;
function markPicker(id,v){const el=$('#'+id);if(!el)return;el.querySelectorAll('.rp-in i').forEach(x=>x.classList.toggle('on',+x.dataset.v===v))}

/* ---------- 音えらび（厳選：音／BGM） ---------- */
const NONE_T=on=>`<button class="tile znone${on?' sel':''}" data-zn="1" aria-pressed="false"><span class="tag nofill" style="--ic2:#9aa3c2"><span class="dot"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9.5h3.2L12 5.5v13l-4.8-4H4z"/><path d="M15.5 9.5l5 5M20.5 9.5l-5 5"/></svg></span></span><span class="label">なし</span></button>`;
const bgmName=id=>{const s=byId[id];return s?(MUSIC_JA[id]||s.n):''};
const sndLabel=o=>[o.snd&&byName[o.snd]?dispName(byName[o.snd]):'',o.bgm&&byId[o.bgm]?bgmName(o.bgm):''].filter(Boolean).join(' ＋ ')||'なし';
/* 試聴 */
const PV={s:null,b:null,on:false};
function pvPlay(o){pvStop();PV.on=true;const s=o.snd&&byName[o.snd];if(s&&!isLocked(s)&&!isManualOn(s.id)){toggleSound(s.id);PV.s=s.id}const b=o.bgm&&byId[o.bgm];if(b&&!isLocked(b)&&bgmId!==b.id){toggleBgm(b.id,true);PV.b=b.id}}
function pvStop(){if(PV.s&&isManualOn(PV.s))toggleSound(PV.s);if(PV.b&&bgmId===PV.b)toggleBgm(PV.b);PV.s=PV.b=null;PV.on=false}
Z.pvStop=pvStop;
const IC_PLAY='<svg viewBox="0 0 24 24"><path d="M8.5 5.8v12.4c0 .8.9 1.3 1.6.8l9-6.2c.6-.4.6-1.2 0-1.6l-9-6.2c-.7-.5-1.6 0-1.6.8z"/></svg>',IC_STOPS='<svg viewBox="0 0 24 24"><rect x="7" y="7" width="10" height="10" rx="2"/></svg>';
function sndPick(kind,o,done){const w={snd:o.snd||'',bgm:o.bgm||''};let tab='snd';
  const use=kind==='focus'?'作業用':'睡眠用';
  const draw=()=>{const snds=REC[kind].map(okName).filter(Boolean).map(n=>byName[n]);
    const bg=[...MUSIC].sort((a,b)=>(b.use===use)-(a.use===use));const sc=$('#sheet').classList.contains('show')?$('#sheet').scrollTop:0,same=Z._pk===tab;
    openSheet(`<div class="zsp-h"><h2>音をえらぶ</h2><span class="zsp-b">厳選</span></div>
      <div class="zseg"><button data-tb="snd" class="${tab==='snd'?'on':''}">音${w.snd?'<i></i>':''}</button><button data-tb="bgm" class="${tab==='bgm'?'on':''}">BGM${w.bgm?'<i></i>':''}</button></div>
      ${tab==='snd'?`<div class="picker"><div class="grid zsp-g">${NONE_T(!w.snd)}${snds.map(s=>tileHTML(s,{picker:true})).join('')}</div></div>`
      :`<div class="zbl"><button class="zbr${!w.bgm?' on':''}" data-bg=""><span class="zbr-n"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><path d="M4 4l16 16"/></svg></span><span><b>BGMなし</b></span><i class="ck"></i></button>${bg.map(s=>`<button class="zbr${w.bgm===s.id?' on':''}" data-bg="${s.id}">${icoMini(s)}<span><b>${esc(bgmName(s.id))}</b><small>${s.use}・${s.sec}</small></span>${isLocked(s)?`<span class="zbr-lk">${ICON_LOCK}</span>`:''}<i class="ck"></i></button>`).join('')}</div>`}
      <div class="zsp-foot"><button class="zsp-pv${PV.on?' on':''}" id="zspPv" ${!w.snd&&!w.bgm?'disabled':''}>${PV.on?IC_STOPS:IC_PLAY}<span>${PV.on?'とめる':'試聴'}</span></button><button class="btn zsp-ok" id="zspOk">これにする</button></div>`,'pick');
    Z._pk=tab;if(same)$('#sheet').scrollTop=sc;
    const S=$('#sheetBody'),re=()=>{if(PV.on){if(w.snd||w.bgm)pvPlay(w);else pvStop()}draw()};
    S.querySelectorAll('[data-tb]').forEach(b=>b.onclick=()=>{tab=b.dataset.tb;draw()});
    const z=S.querySelector('[data-zn]');if(z)z.onclick=()=>{w.snd='';re()};
    S.querySelectorAll('.tile[data-sid]').forEach(b=>{const s=byId[b.dataset.sid];b.setAttribute('aria-pressed','false');b.classList.toggle('sel',s.n===w.snd);b.onclick=()=>{if(isLocked(s)){paywall(undefined,s);return}w.snd=w.snd===s.n?'':s.n;re()}});
    S.querySelectorAll('[data-bg]').forEach(b=>b.onclick=()=>{const id=b.dataset.bg,s=byId[id];if(s&&isLocked(s)){paywall(undefined,s);return}w.bgm=w.bgm===id?'':id;re()});
    $('#zspPv').onclick=()=>{if(PV.on)pvStop();else pvPlay(w);draw()};
    $('#zspOk').onclick=()=>{pvStop();o.snd=w.snd;o.bgm=w.bgm;closeSheet();done()}};
  Z._pk=null;draw()}
/* ---------- 音を鳴らす／止める ---------- */
let ownSnd=null,ownBgm=null;
function sndOn(n){sndOff();const s=n&&byName[n];if(!s||isLocked(s))return;if(!isManualOn(s.id)){toggleSound(s.id);ownSnd=s.id}}
function sndOff(){if(ownSnd&&isManualOn(ownSnd))toggleSound(ownSnd);ownSnd=null}
function bgmOn(id){bgmOff();const s=id&&byId[id];if(!s||isLocked(s))return;if(bgmId!==id){toggleBgm(id,true);ownBgm=id}}
function bgmOff(){if(ownBgm&&bgmId===ownBgm)toggleBgm(ownBgm);ownBgm=null}
const playSet=o=>{sndOn(o.snd);bgmOn(o.bgm)},stopSet=()=>{sndOff();bgmOff()};
let actx=null;function chime(f=660,d=1.2,v=.18){try{actx=actx||new (window.AudioContext||window.webkitAudioContext)();const o=actx.createOscillator(),g=actx.createGain(),t=actx.currentTime;o.type='sine';o.frequency.value=f;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.02);g.gain.exponentialRampToValueAtTime(.0001,t+d);o.connect(g).connect(actx.destination);o.start(t);o.stop(t+d+.05);const o2=actx.createOscillator(),g2=actx.createGain();o2.type='sine';o2.frequency.value=f*2.01;g2.gain.setValueAtTime(0,t);g2.gain.linearRampToValueAtTime(v*.3,t+.02);g2.gain.exponentialRampToValueAtTime(.0001,t+d*.7);o2.connect(g2).connect(actx.destination);o2.start(t);o2.stop(t+d)}catch(_){}}
const buzz=p=>{try{navigator.vibrate&&navigator.vibrate(p)}catch(_){}};
const mmss=s=>{s=Math.max(0,Math.round(s));const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return h?`${h}:${String(m).padStart(2,'0')}:${String(x).padStart(2,'0')}`:`${m}:${String(x).padStart(2,'0')}`};
const selRow=(id,label,val,ico)=>`<button class="zsel" id="${id}"><span class="zsel-l">${label}</span><span class="zsel-v">${ico||''}${esc(val)}</span><svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg></button>`;
const head=(kind,title)=>`<div class="zhead"><h2 class="sh-t">${title}</h2><button class="zrec" data-zrec="${kind}"><svg viewBox="0 0 24 24"><path d="M5 19V11M12 19V5M19 19v-6"/></svg>記録</button></div>`;
const bindHead=()=>document.querySelectorAll('[data-zrec]').forEach(b=>b.onclick=()=>Z.stats(b.dataset.zrec));
function opts(title,items,cur,cb){openSheet(`<h2>${title}</h2><div class="zopt">${items.map(([k,n,d])=>`<button data-zo="${k}" class="${k===cur?'on':''}"><b>${n}</b>${d?`<small>${d}</small>`:''}</button>`).join('')}</div>`);document.querySelectorAll('[data-zo]').forEach(b=>b.onclick=()=>{cb(b.dataset.zo);closeSheet()})}

/* ---------- 水滴のように揺れる輪郭 ---------- */
let blobN=0;
function blobSVG(){const id='wg'+(++blobN);return `<svg class="wob" viewBox="-120 -120 240 240" data-seed="${(Math.random()*9).toFixed(2)}"><defs><radialGradient id="${id}" cx="50%" cy="46%" r="52%"><stop offset="0" stop-color="#dfe8ff" stop-opacity=".16"/><stop offset=".62" stop-color="#b9c8ff" stop-opacity=".07"/><stop offset=".9" stop-color="#cfdcff" stop-opacity=".16"/><stop offset="1" stop-color="#e6eeff" stop-opacity=".22"/></radialGradient></defs><path fill="url(#${id})"/></svg>`}
function blobD(t,sd){const N=10,P=[];for(let i=0;i<N;i++){const a=i/N*Math.PI*2,r=100*(1+.032*Math.sin(t*.8+i*1.7+sd)+.02*Math.sin(t*1.5+i*2.9+sd*2)+.01*Math.sin(t*2.3+i*4.1));P.push([Math.cos(a)*r,Math.sin(a)*r])}
  let d=`M${P[0][0].toFixed(1)},${P[0][1].toFixed(1)}`;for(let i=0;i<N;i++){const p0=P[(i-1+N)%N],p1=P[i],p2=P[(i+1)%N],p3=P[(i+2)%N];
    d+=`C${(p1[0]+(p2[0]-p0[0])/6).toFixed(1)},${(p1[1]+(p2[1]-p0[1])/6).toFixed(1)} ${(p2[0]-(p3[0]-p1[0])/6).toFixed(1)},${(p2[1]-(p3[1]-p1[1])/6).toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`}return d+'Z'}

/* ---------- 集中タイマーのシチュエーション ---------- */
const FSC=[['fire','焚き火'],['moon','月と雲'],['rain','雨のしずく'],['snow','雪の夜'],['plane','夜間飛行'],['lunar','月から見た宇宙'],['meteor','流れ星'],['forest','夜の森']];
const FSV={};/* 実写ループ動画があるシーン：id→ファイル */
const vidTag=id=>FSV[id]?`<video class="fsv" src="${FSV[id]}" muted loop playsinline autoplay preload="auto"></video>`:'';
const fscN=id=>(FSC.find(x=>x[0]===id)||FSC[0])[1];
function mkR(seed){return()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
let SPR=null;function sprite(){if(SPR)return SPR;const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.2,'rgba(255,255,255,.7)');g.addColorStop(.5,'rgba(255,255,255,.16)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,64,64);return SPR=c}
const TINT={};function tint(col){if(TINT[col])return TINT[col];sprite();const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d');x.drawImage(SPR,0,0);x.globalCompositeOperation='source-in';x.fillStyle=col;x.fillRect(0,0,64,64);return TINT[col]=c}
function lg(x,y0,y1,stops){const g=x.createLinearGradient(0,y0,0,y1);stops.forEach(([o,c])=>g.addColorStop(o,c));return g}
function rg(x,cx,cy,r,stops){const g=x.createRadialGradient(cx,cy,0,cx,cy,r);stops.forEach(([o,c])=>g.addColorStop(o,c));return g}
/* 共通：奥行きのある絵づくり */
function treeRow(y,W,H,base,c0,c1,sc,seed,dens=1){const r=mkR(seed),g=y.createLinearGradient(0,H*base-90*sc,0,H*base+20);g.addColorStop(0,c0);g.addColorStop(1,c1);y.fillStyle=g;y.beginPath();let px=-12;
  while(px<W+20){const tw=(12+r()*16)*sc,th=(36+r()*58)*sc,bx=px+tw/2,by=H*base+r()*5*sc,tiers=3+(r()*2|0);
    for(let k=0;k<tiers;k++){const ty=by-th*k/tiers*.9,hw=tw*(1-k/tiers*.7)*.62,tip=ty-th*.42;y.moveTo(bx-hw,ty);y.quadraticCurveTo(bx-hw*.35,ty-th*.12,bx,tip);y.quadraticCurveTo(bx+hw*.35,ty-th*.12,bx+hw,ty);y.closePath()}
    y.rect(bx-1.2*sc,by-2,2.4*sc,H);px+=tw*(.55+r()*.6)/dens}y.fill();y.fillRect(0,H*base+3*sc,W,H)}
function fogBand(y,W,H,cy,hh,col){const g=y.createLinearGradient(0,cy-hh,0,cy+hh);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.5,col);g.addColorStop(1,'rgba(0,0,0,0)');y.fillStyle=g;y.fillRect(0,cy-hh,W,hh*2)}
function ridge(y,W,H,base,amp,c0,c1,seed,n=9){const r=mkR(seed);const g=y.createLinearGradient(0,H*(base-amp),0,H*(base+.25));g.addColorStop(0,c0);g.addColorStop(1,c1);y.fillStyle=g;y.beginPath();y.moveTo(0,H);let pts=[];for(let i=0;i<=n;i++)pts.push([W*i/n,H*(base-r()*amp)]);y.lineTo(pts[0][0],pts[0][1]);for(let i=1;i<pts.length;i++){const p=pts[i-1],q=pts[i];y.quadraticCurveTo(p[0]+(q[0]-p[0])*.5,Math.min(p[1],q[1])-H*amp*.15,q[0],q[1])}y.lineTo(W,H);y.fill()}
let GRN=null;function grain(){if(GRN)return GRN;const c=document.createElement('canvas');c.width=c.height=180;const x=c.getContext('2d'),d=x.createImageData(180,180);for(let i=0;i<d.data.length;i+=4){const v=Math.random()*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);return GRN=c}
function post(x,w,h,cv,warm){x.globalCompositeOperation='source-over';
  const vg=x.createRadialGradient(w*.5,h*.48,Math.min(w,h)*.25,w*.5,h*.5,Math.max(w,h)*.78);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,warm?'rgba(10,4,2,.55)':'rgba(2,4,12,.55)');x.fillStyle=vg;x.fillRect(0,0,w,h);
  x.globalCompositeOperation='overlay';x.globalAlpha=.07;const p=cv._gp||(cv._gp=x.createPattern(grain(),'repeat'));x.fillStyle=p;x.fillRect(0,0,w,h);x.globalAlpha=1;x.globalCompositeOperation='source-over'}
/* ---- 描画の部品 ---- */
function firTree(y,cx,base,h,w,seed){const r=mkR(seed),n=9+(r()*5|0),L=[],Rr=[];
  for(let i=1;i<=n;i++){const k=i/n,yy=base-h+h*k*.92,wl=w*Math.pow(k,.85)*(.7+.45*r()),wr=w*Math.pow(k,.85)*(.7+.45*r()),dr=h/n*(.15+r()*.25);
    L.push([cx-wl,yy+dr],[cx-wl*(.35+r()*.2),yy-h/n*.25]);Rr.push([cx+wr,yy+dr],[cx+wr*(.35+r()*.2),yy-h/n*.25])}
  y.beginPath();y.moveTo(cx,base-h-h*.03);for(const p of L)y.lineTo(p[0],p[1]);y.lineTo(cx-w*.08,base);y.lineTo(cx+w*.08,base);for(const p of Rr.reverse())y.lineTo(p[0],p[1]);y.closePath();y.fill()}
function firRow(y,W,H,base,col,hmin,hmax,seed,gap=.55){const r=mkR(seed);y.fillStyle=col;let px=-20;while(px<W+30){const h=hmin+r()*(hmax-hmin);firTree(y,px,H*base+r()*6,h,h*(.22+r()*.1),seed*97+px|0);px+=h*(.18+r()*.2)*gap*2}y.fillRect(0,H*base+2,W,H)}
function logDraw(y,x1,y1,x2,y2,th,endAt,seed){const r=mkR(seed),dx=x2-x1,dy=y2-y1,L=Math.hypot(dx,dy),a=Math.atan2(dy,dx);y.save();y.translate(x1,y1);y.rotate(a);
  const g=y.createLinearGradient(0,-th/2,0,th/2);g.addColorStop(0,'#7a4a30');g.addColorStop(.18,'#5a3220');g.addColorStop(.55,'#3a1e12');g.addColorStop(1,'#140806');y.fillStyle=g;y.beginPath();y.roundRect(0,-th/2,L,th,th*.35);y.fill();
  y.strokeStyle='rgba(15,6,3,.55)';y.lineWidth=Math.max(.8,th*.05);for(let k=0;k<7;k++){const yy=-th*.4+th*.8*r(),x0=L*r()*.5;y.beginPath();y.moveTo(x0,yy);y.bezierCurveTo(x0+L*.2,yy+th*.05,x0+L*.3,yy-th*.05,x0+L*(.3+r()*.4),yy+th*.03);y.stroke()}
  y.strokeStyle='rgba(160,100,70,.35)';y.lineWidth=Math.max(.6,th*.03);for(let k=0;k<4;k++){const yy=-th*.38+th*.25*r();y.beginPath();y.moveTo(L*r()*.4,yy);y.lineTo(L*(.5+r()*.45),yy+th*.02);y.stroke()}
  for(let k=0;k<2;k++){const kx=L*(.25+r()*.5),ky=(r()-.5)*th*.5;y.fillStyle='rgba(20,8,4,.6)';y.beginPath();y.ellipse(kx,ky,th*.12,th*.08,0,0,7);y.fill()}
  const ex=endAt?L:0;y.fillStyle='#24100a';y.beginPath();y.ellipse(ex,0,th*.24,th*.5,0,0,7);y.fill();
  const eg=y.createRadialGradient(ex,0,0,ex,0,th*.45);eg.addColorStop(0,'#d9a06a');eg.addColorStop(.6,'#b87a4a');eg.addColorStop(1,'#7a4a2c');y.fillStyle=eg;y.beginPath();y.ellipse(ex+(endAt?th*.02:-th*.02),0,th*.2,th*.42,0,0,7);y.fill();
  y.strokeStyle='rgba(110,60,30,.55)';y.lineWidth=.7;for(let k=1;k<4;k++){y.beginPath();y.ellipse(ex,0,th*.2*k/4,th*.42*k/4,0,0,7);y.stroke()}
  y.strokeStyle='rgba(60,25,10,.5)';y.beginPath();y.moveTo(ex,-th*.3);y.lineTo(ex+th*.03,th*.1);y.stroke();y.restore()}
function cloudShape(wd,seed,lit){const r=mkR(seed),c=document.createElement('canvas'),hh=wd*.45;c.width=wd;c.height=hh;const y=c.getContext('2d'),base=hh*.82,n=7+(r()*5|0);
  const puffs=[];for(let i=0;i<n;i++){const u=i/(n-1),cx=wd*(.12+.76*u)+(r()-.5)*wd*.05,rad=wd*(.07+.11*Math.sin(Math.PI*u)*(.7+r()*.6));puffs.push([cx,base-rad*(.55+r()*.4),rad])}
  y.save();y.beginPath();y.rect(0,0,wd,base);y.clip();
  for(const [cx,cy,rad] of puffs){const g=y.createRadialGradient(cx,cy,0,cx,cy,rad);g.addColorStop(0,'rgba(58,66,86,1)');g.addColorStop(.8,'rgba(46,53,72,1)');g.addColorStop(1,'rgba(46,53,72,0)');y.fillStyle=g;y.beginPath();y.arc(cx,cy,rad,0,7);y.fill()}
  y.globalCompositeOperation='source-atop';const lg2=y.createLinearGradient(lit<0?0:wd,0,lit<0?wd:0,hh);lg2.addColorStop(0,`rgba(200,210,235,${.18+.3*Math.abs(lit)})`);lg2.addColorStop(.45,'rgba(120,130,160,.06)');lg2.addColorStop(1,'rgba(0,0,0,0)');y.fillStyle=lg2;y.fillRect(0,0,wd,hh);
  const bg2=y.createLinearGradient(0,0,0,base);bg2.addColorStop(0,'rgba(0,0,0,0)');bg2.addColorStop(1,'rgba(5,7,12,.45)');y.fillStyle=bg2;y.fillRect(0,0,wd,hh);y.restore();
  const fe=y.createLinearGradient(0,base-hh*.08,0,base);fe.addColorStop(0,'rgba(0,0,0,0)');fe.addColorStop(1,'rgba(0,0,0,1)');y.globalCompositeOperation='destination-out';y.fillStyle=fe;y.fillRect(0,base-hh*.08,wd,hh);return c}
function animeCloud(wd,seed){const r=mkR(seed),hh=Math.round(wd*.3),c=document.createElement('canvas');c.width=wd;c.height=hh;const y=c.getContext('2d');
  const strands=3+(r()*3|0);for(let s=0;s<strands;s++){const sy=hh*(.35+s*.14+r()*.06),x0=wd*(r()*.25),x1=wd*(.6+r()*.4),thick=hh*(.12+r()*.1);
    for(let i=0;i<26;i++){const u=i/25,cx=x0+(x1-x0)*u,taper=Math.sin(Math.PI*u),rad=thick*(.5+taper*.9)*(.7+r()*.5),cy=sy-rad*.35+(r()-.5)*thick*.3;
      const g=y.createRadialGradient(cx,cy-rad*.25,0,cx,cy,rad);g.addColorStop(0,'rgba(48,58,84,.55)');g.addColorStop(.6,'rgba(40,50,74,.45)');g.addColorStop(1,'rgba(40,50,74,0)');y.fillStyle=g;y.beginPath();y.ellipse(cx,cy,rad*1.5,rad,0,0,7);y.fill()}}
  y.globalCompositeOperation='source-atop';const tg=y.createLinearGradient(0,0,0,hh);tg.addColorStop(0,'rgba(140,155,195,.5)');tg.addColorStop(.4,'rgba(80,95,130,.15)');tg.addColorStop(1,'rgba(8,12,22,.55)');y.fillStyle=tg;y.fillRect(0,0,wd,hh);
  return c}
const IMGC={};function fimg(src){let im=IMGC[src];if(!im){im=IMGC[src]=new Image();im.src=src;im.onload=()=>{document.querySelectorAll('canvas.fsc').forEach(c=>c._c=null);Z.kick&&Z.kick()}}return im.complete&&im.naturalWidth?im:null}
function moonTex(y,mx,my,mr){const r=mkR(4);y.save();y.beginPath();y.arc(mx,my,mr,0,7);y.clip();
      y.fillStyle=rg(y,mx-mr*.2,my-mr*.2,mr*1.25,[[0,'#f8f7f0'],[.7,'#e8e6dc'],[1,'#c9c8c0']]);y.fillRect(mx-mr,my-mr,mr*2,mr*2);
      const mare=(u,v,a,b,rot,al)=>{for(let k=0;k<5;k++){const ox=(r()-.5)*a*.6,oy=(r()-.5)*b*.6,s=.6+r()*.5;y.fillStyle=`rgba(135,137,142,${al*(.16+r()*.12)})`;y.beginPath();y.ellipse(mx+(u+ox)*mr,my+(v+oy)*mr,a*mr*s,b*mr*s,rot+r()*.6,0,7);y.fill()}};
      mare(-.35,-.38,.32,.24,.3,.55);mare(.12,-.42,.2,.18,0,.5);mare(.32,-.08,.22,.26,.2,.55);mare(.12,.12,.18,.14,.4,.45);mare(-.55,.0,.22,.4,-.2,.45);mare(-.2,.2,.16,.12,0,.35);mare(.5,.22,.12,.1,0,.35);mare(-.1,-.1,.12,.12,0,.3);
      for(let i=0;i<40;i++){const a=r()*7,d=Math.sqrt(r())*mr*.95,cx=mx+Math.cos(a)*d,cy=my+Math.sin(a)*d,s=mr*(.015+r()*.05);y.fillStyle='rgba(110,110,110,.25)';y.beginPath();y.arc(cx,cy,s,0,7);y.fill();y.fillStyle='rgba(255,255,255,.35)';y.beginPath();y.arc(cx+s*.25,cy+s*.25,s*.55,0,7);y.fill()}
      const tx=mx-mr*.15,ty=my+mr*.62;y.strokeStyle='rgba(255,255,255,.12)';y.lineWidth=1;for(let i=0;i<10;i++){const a=r()*7;y.beginPath();y.moveTo(tx,ty);y.lineTo(tx+Math.cos(a)*mr*(.3+r()*.4),ty+Math.sin(a)*mr*(.3+r()*.4));y.stroke()}y.fillStyle='rgba(255,255,255,.7)';y.beginPath();y.arc(tx,ty,mr*.035,0,7);y.fill();
      y.fillStyle=rg(y,mx,my,mr,[[0,'rgba(0,0,0,0)'],[.75,'rgba(0,0,0,0)'],[1,'rgba(60,60,70,.35)']]);y.fillRect(mx-mr,my-mr,mr*2,mr*2);y.restore()}
const FIRE_COL=['rgb(255,200,110)','rgb(255,170,70)','rgb(250,120,40)','rgb(220,70,20)','rgb(140,30,10)'];
function cache(cv,key,fn){cv._c=cv._c||{};if(!cv._c[key]){const c=document.createElement('canvas');c.width=cv.width;c.height=cv.height;const y=c.getContext('2d');const d=cv.width/cv.clientWidth;y.setTransform(d,0,0,d,0,0);fn(y,cv.clientWidth,cv.clientHeight);cv._c[key]=c}return cv._c[key]}

/* =====================================================================
   GLFX：WebGLで「窓につく雨粒（屈折）」と「水面の波紋」を描く
   - rain  : 雨粒の中に、後ろの景色が逆さに小さく映る。大きい粒は流れ落ち、跡に小さな粒を残す
   - water : 水面の高さを計算して、景色をゆらし、月や街灯の光をきらめかせる
   WebGLが使えない端末では何もしない（従来の表現のまま）
   ===================================================================== */
/* 桜の花びらの絵（1枚の花びら・花）。ぼかしの強さごとに一度だけ作る */
const PETAL=(()=>{const spr={};
  function path(y,s){y.beginPath();y.moveTo(0,0);y.bezierCurveTo(-s*.42,-s*.18,-s*.48,-s*.78,-s*.16,-s*.98);y.quadraticCurveTo(-s*.06,-s*.90,0,-s*.84);y.quadraticCurveTo(s*.06,-s*.90,s*.16,-s*.98);y.bezierCurveTo(s*.48,-s*.78,s*.42,-s*.18,0,0);y.closePath()}
  function make(kind,blur){const S=72,c=document.createElement('canvas');c.width=c.height=S*2;const y=c.getContext('2d');y.translate(S,S);if(blur)y.filter=`blur(${blur}px)`;
    const one=(rot,len,dx,dy)=>{y.save();y.translate(dx||0,dy||0);y.rotate(rot);
      y.save();y.translate(len*.06,len*.10);path(y,len);y.fillStyle='rgba(0,0,0,.30)';y.fill();y.restore();
      path(y,len);const g=y.createLinearGradient(0,0,0,-len);g.addColorStop(0,'rgb(165,62,92)');g.addColorStop(.28,'rgb(206,150,170)');g.addColorStop(1,'rgb(228,212,222)');y.fillStyle=g;y.fill();
      y.strokeStyle='rgba(170,95,125,.22)';y.lineWidth=.8;y.beginPath();y.moveTo(0,-len*.06);y.lineTo(0,-len*.74);y.stroke();y.restore()};
    if(kind===0)one(0,S*.82,0,S*.38);
    else{for(let i=0;i<5;i++)one(i/5*Math.PI*2+.3,S*.56);y.fillStyle='rgb(160,38,66)';y.beginPath();y.arc(0,0,S*.09,0,7);y.fill();
      for(let i=0;i<15;i++){const a=i/15*Math.PI*2+.2,r=S*(.15+.05*((i*37)%7)/7);y.strokeStyle='rgba(210,110,140,.9)';y.lineWidth=1.1;y.beginPath();y.moveTo(0,0);y.lineTo(Math.cos(a)*r,Math.sin(a)*r);y.stroke();y.fillStyle='rgb(235,205,140)';y.beginPath();y.arc(Math.cos(a)*r,Math.sin(a)*r,1.7,0,7);y.fill()}}
    return c}
  return {get:(k,b)=>spr[k+'_'+b]||(spr[k+'_'+b]=make(k,b))}})();
const GLFX=(()=>{
  let cv=null,gl=null,ok=null,pR=null,pW=null,qb=null;const TX=new WeakMap();
  const VS='attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
  const FR='precision mediump float;varying vec2 v;uniform sampler2D uImg,uDrop;uniform vec4 uMap;uniform float uRef,uBr;uniform vec3 uTint;'+
    'void main(){vec2 rv=vec2(v.x,1.-v.y);vec4 d=texture2D(uDrop,rv);float a=d.a;if(a<.03){gl_FragColor=vec4(0.);return;}'+
    'vec2 n=d.rg*2.-1.;float th=d.b;vec2 iuv=uMap.xy+rv*uMap.zw;'+
    'vec2 ruv=iuv-n*uRef*(.35+th*.65);vec3 c=texture2D(uImg,clamp(ruv,.001,.999)).rgb*uBr;'+
    'float rim=1.-th;c*=1.-rim*rim*.62;c=mix(c,c*uTint,.25);'+
    'vec3 N=normalize(vec3(n*1.4,th+.15));float sp=pow(max(0.,dot(N,normalize(vec3(-.35,-.55,.75)))),26.);c+=sp*.55;'+
    'float lo=pow(max(0.,dot(N,normalize(vec3(.3,.7,.6)))),6.);c+=lo*.06*uTint;'+
    'gl_FragColor=vec4(c*a,a);}';
  const FW='precision highp float;varying vec2 v;uniform sampler2D uImg,uH;uniform vec4 uMap;uniform vec2 uTx;uniform float uAmp,uSp,uMono,uPw,uPe,uGl,uT,uWv;uniform vec3 uL,uSc,uMc;uniform vec4 uMn;'+
    'float h(vec2 q){return texture2D(uH,q).r-.5;}'+
    'void main(){vec2 rv=vec2(v.x,1.-v.y);float gy=pow(rv.y,uPe);vec2 q=vec2(rv.x,gy);'+
    'vec2 g=vec2(h(q+vec2(uTx.x,0.))-h(q-vec2(uTx.x,0.)),h(q+vec2(0.,uTx.y))-h(q-vec2(0.,uTx.y)));'+
    'float k=uPe>.99?1.:.35+.65*rv.y;vec2 iuv=uMap.xy+rv*uMap.zw-vec2(g.x,g.y*.55)*uAmp*k;'+
    /* 風の細かいさざ波（横にのびた波の山）。暗いところではほとんど見えず、明るい月の映りこみだけを横長の帯に割る */
    'float sy=0.,sx=0.,p2=0.;if(uWv>0.||uMn.z>0.){float y=rv.y,x=rv.x;float p1=y*300.+uT*1.5+2.4*sin(x*7.+uT*.25)+1.3*sin(x*38.-uT*.65);'+
    'p2=y*520.-uT*1.9+1.8*sin(x*12.-uT*.36+1.7)+1.1*sin(x*55.+uT*.8);float p3=y*170.+uT*.95+1.3*sin(x*5.+2.1+uT*.15);'+
    'sy=.5*cos(p1)+.28*cos(p2)+.38*cos(p3);sx=.6*sin(p1*.5+x*48.-uT*.4)+.4*sin(p2*.35-x*31.);iuv+=vec2(sx*.3,sy)*uWv;}'+
    'vec3 c=texture2D(uImg,clamp(iuv,.001,.999)).rgb;'+
    /* 水に映る月：波の傾きで映る位置がずれ、横長のかけらに割れる。雨の波紋でもゆがむ */
    'if(uMn.z>0.){vec2 mp=rv+vec2(sx*uMn.z*.42,sy*uMn.w*1.15)-vec2(g.x,g.y*.55)*uAmp*k*2.2;vec2 dd=(mp-uMn.xy)/uMn.zw;float rr=length(dd);'+
    'float m=1.-smoothstep(.78,1.,rr);float hl=exp(-rr*rr*.6)*.13;c+=uMc*((1.-.16*smoothstep(.2,1.,rr))*(.86+.14*cos(p2))*m*.92+hl);}'+
    'vec3 N=normalize(vec3(-g.x*9.*k,-g.y*9.*k,1.));float s=pow(max(0.,dot(N,normalize(uL))),uPw)*uSp;'+
    'c+=s*uSc+(abs(g.x)+abs(g.y))*uGl*k*uSc*uSp;if(uMono>.5){float l=dot(c,vec3(.299,.587,.114));c=vec3(l);}gl_FragColor=vec4(c,1.);}';
  function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){console.warn(gl.getShaderInfoLog(o));return null}return o}
  function prog(fs){const p=gl.createProgram(),a=sh(gl.VERTEX_SHADER,VS),b=sh(gl.FRAGMENT_SHADER,fs);if(!a||!b)return null;gl.attachShader(p,a);gl.attachShader(p,b);gl.bindAttribLocation(p,0,'p');gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))return null;p.u={};const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const nm=gl.getActiveUniform(p,i).name;p.u[nm]=gl.getUniformLocation(p,nm)}return p}
  function init(){if(ok!==null)return ok;try{cv=document.createElement('canvas');cv.width=cv.height=4;
      gl=cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true});
      if(!gl){ok=false;return ok}qb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,qb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
      pR=prog(FR);pW=prog(FW);ok=!!(pR&&pW)}catch(e){ok=false}return ok}
  function tex(src,dyn){let t=TX.get(src);const sz=(src.naturalWidth||src.width)+'x'+(src.naturalHeight||src.height);
    if(t&&!dyn&&t.sz===sz)return t.t;if(!t){t={t:gl.createTexture(),sz:''};TX.set(src,t)}
    gl.bindTexture(gl.TEXTURE_2D,t.t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);t.sz=sz;return t.t}
  function size(W,H){W=Math.max(2,Math.round(W));H=Math.max(2,Math.round(H));if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}gl.viewport(0,0,W,H)}
  function draw(p){gl.useProgram(p);gl.bindBuffer(gl.ARRAY_BUFFER,qb);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
  /* 雨粒1つ分の「向き」の絵（赤緑＝面の向き、青＝厚み、透明度＝輪郭） */
  let SP=null;function sprite(){if(SP)return SP;const n=64,c=document.createElement('canvas');c.width=c.height=n;const y=c.getContext('2d'),d=y.createImageData(n,n);
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){const dx=(i-31.5)/31.5,dy=(j-31.5)/31.5;let ex=dx,ey=dy<0?dy*1.08:dy*.94;const r2=ex*ex+ey*ey,o=(j*n+i)*4;if(r2>=1){d.data[o+3]=0;continue}
      const z=Math.sqrt(1-r2),rr=Math.sqrt(r2);d.data[o]=(ex*.5+.5)*255;d.data[o+1]=(ey*.5+.5)*255;d.data[o+2]=z*255;d.data[o+3]=Math.min(1,(1-rr)*7)*255}
    y.putImageData(d,0,0);SP=c;return c}
  /* ---------------- 窓の雨粒 ---------------- */
  function rain(x,host,key,img,M,r,f,dt,t,dpr){if(!img||!init())return false;
    const S=host['_gr'+key]||(host['_gr'+key]={d:[],c:null,st:null,acc:0,acc2:0,pre:0});
    const W=Math.max(8,Math.round(r[2])),H=Math.max(8,Math.round(r[3]));
    if(!S.c||S.c.width!==W||S.c.height!==H){S.c=document.createElement('canvas');S.c.width=W;S.c.height=H;S.x=S.c.getContext('2d');S.st=document.createElement('canvas');S.st.width=W;S.st.height=H;S.sx=S.st.getContext('2d');S.d=[];S.pre=0}
    const sp=sprite(),R=Math.random,k=W/330,hv=f.hv?1.8:1,sz=(f.sz||1)*k;
    /* 小さな粒（窓に貼りついたまま） */
    S.acc+=dt*(f.small||90)*hv;while(S.acc>1){S.acc--;const rr=(.8+R()*R()*3.4)*sz;S.sx.drawImage(sp,R()*W-rr,R()*H-rr,rr*2,rr*2)}
    if(f.dry!==0){S.sx.save();S.sx.globalCompositeOperation='destination-out';S.sx.globalAlpha=Math.min(1,dt*(f.dry||.015));S.sx.fillRect(0,0,W,H);S.sx.restore()}
    /* 大きな粒 */
    S.acc2+=dt*(f.rate||3.2)*hv;while(S.acc2>1&&S.d.length<(f.n||70)){S.acc2--;S.d.push({x:R()*W,y:R()*H*.9,r:(3.5+R()*R()*10)*sz,vy:0,m:R(),sh:0,tl:0,ph:R()*9})}
    if(S.acc2>1)S.acc2=1;
    const D=S.d;
    for(const d of D){const big=d.r>6*sz;
      if(big&&d.vy===0&&R()<dt*(.02+d.r/(sz*150)))d.vy=.001;
      if(d.vy>0){d.m+=dt*(1.2+R());const st=Math.sin(d.m*4+d.ph)>.55?.25:1;d.vy=Math.min(H*.45,d.vy+dt*H*.06*(d.r/(6*sz))*st);if(R()<dt*.4)d.vy*=.3;
        const oy=d.y;d.y+=d.vy*dt;d.x+=Math.sin(d.y*.05+d.ph)*.15*k+(f.wx||0)*d.vy*dt;
        S.sx.save();S.sx.globalCompositeOperation='destination-out';S.sx.fillStyle='#000';S.sx.beginPath();S.sx.ellipse(d.x,(oy+d.y)/2,d.r*.85,Math.abs(d.y-oy)/2+d.r*.85,0,0,7);S.sx.fill();S.sx.restore();
        d.tl+=d.y-oy;if(d.tl>d.r*1.6){d.tl=0;if(R()<.8){const tr=d.r*(.22+R()*.18);S.sx.drawImage(sp,d.x+(R()-.5)*d.r*.4-tr,d.y-d.r*1.6-tr,tr*2,tr*2.1);d.r*=.985}}}
    }
    /* くっついたら1つにまとめる */
    D.sort((a,b)=>a.y-b.y);for(let i=0;i<D.length;i++){const a=D[i];if(a.dead)continue;for(let j=i+1;j<D.length&&D[j].y-a.y<a.r*2.4;j++){const b=D[j];if(b.dead)continue;if(Math.hypot(a.x-b.x,a.y-b.y)<(a.r+b.r)*.72){const big=b.r>=a.r?b:a,sm=big===a?b:a;big.r=Math.cbrt(big.r**3+sm.r**3*.9);big.vy=Math.max(big.vy,sm.vy,big.r>5*sz?.001:0);sm.dead=1}}}
    S.d=D.filter(d=>!d.dead&&d.y-d.r<H+4&&d.r>.6);
    /* 水滴マップを合成 */
    const y=S.x;y.globalCompositeOperation='source-over';y.clearRect(0,0,W,H);y.drawImage(S.st,0,0);for(const d of S.d)y.drawImage(sp,d.x-d.r,d.y-d.r*1.05,d.r*2,d.r*2.1);
    /* 描画 */
    const PR=Math.min(dpr,1.5);size(W*PR,H*PR);gl.useProgram(pR);
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex(img));gl.uniform1i(pR.u.uImg,0);
    gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,tex(S.c,true));gl.uniform1i(pR.u.uDrop,1);
    gl.uniform4f(pR.u.uMap,(r[0]-M.ox)/M.dw,(r[1]-M.oy)/M.dh,r[2]/M.dw,r[3]/M.dh);gl.uniform1f(pR.u.uRef,f.ref||.05);gl.uniform1f(pR.u.uBr,f.br||1.15);
    const tc=(f.tint||'215,230,235').split(',').map(v=>+v/255);gl.uniform3f(pR.u.uTint,tc[0],tc[1],tc[2]);
    draw(pR);x.drawImage(cv,r[0],r[1],r[2],r[3]);return true}
  /* ---------------- 水面の波紋 ---------------- */
  function water(x,host,key,img,map,r,f,dt,t,dpr,drops){if(!img||!init())return false;
    const GW=f.gw||110,GH=f.gh||480;const S=host['_gw'+key]||(host['_gw'+key]={a:new Float32Array(GW*GH),b:new Float32Array(GW*GH),u8:new Uint8Array(GW*GH*4),c:null,acc:0,ht:null});
    const R=Math.random,hv=f.hv?2.2:1;
    const poke=(u,v,amp)=>{const gx=Math.round(u*(GW-1)),gy=Math.round(Math.pow(Math.max(0,Math.min(1,v)),f.pe||.74)*(GH-1)),rad=Math.max(1,Math.round((f.rad||2)*(f.far?.25+v*1.3:.5+v)));
      for(let j=-rad*3;j<=rad*3;j++)for(let i=-rad;i<=rad;i++){const X=gx+i,Y=gy+j;if(X<1||Y<1||X>=GW-1||Y>=GH-1)continue;const d=(i*i)/(rad*rad)+(j*j)/((f.ry||4)*rad*rad);if(d<1)S.a[Y*GW+X]-=amp*(1-d)}};
    const far=v=>f.far?Math.max(0,(v-.1)/.9)**1.6:1;
    S.acc+=dt*(f.rate||25)*hv;while(S.acc>1){S.acc--;const v=f.far?.1+.9*Math.sqrt(R()):R();const k=far(v);if(k>.02)poke(R(),v,(f.amp||1.6)*(.6+R()*.8)*k)}
    if(drops)drops.forEach(p=>{const k=far(p[1]);if(k>.02)poke(p[0],p[1],(f.amp||1.6)*1.3*k)});
    /* 2回ずつ進める（なめらかに広がるように） */
    const damp=f.damp||.985;for(let it=0;it<2;it++){const A=S.a,B=S.b;for(let j=1;j<GH-1;j++){const o=j*GW;for(let i=1;i<GW-1;i++){const q=o+i;B[q]=((A[q-1]+A[q+1]+A[q-GW]+A[q+GW])*.5-B[q])*damp}}S.a=B;S.b=A}
    {const A=S.a,sm=f.sm??.12;if(sm)for(let j=1;j<GH-1;j++){const o=j*GW;for(let i=1;i<GW-1;i++){const q=o+i;A[q]=A[q]*(1-sm)+(A[q-1]+A[q+1]+A[q-GW]+A[q+GW])*.25*sm}}}
    const A=S.a,U=S.u8;for(let i=0;i<A.length;i++){const v=Math.max(0,Math.min(255,128+A[i]*40));U[i*4]=U[i*4+1]=U[i*4+2]=v;U[i*4+3]=255}
    if(!S.ht){S.ht=gl.createTexture()}gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,S.ht);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,GW,GH,0,gl.RGBA,gl.UNSIGNED_BYTE,U);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    const PR=Math.min(dpr,1.5);size(r[2]*PR,r[3]*PR);gl.useProgram(pW);
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex(img,!!f.dyn));gl.uniform1i(pW.u.uImg,0);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,S.ht);gl.uniform1i(pW.u.uH,1);
    gl.uniform4f(pW.u.uMap,map[0],map[1],map[2],map[3]);gl.uniform2f(pW.u.uTx,1/GW,1/GH);gl.uniform1f(pW.u.uAmp,f.disp||.02);gl.uniform1f(pW.u.uSp,f.spec||.6);if(pW.u.uT)gl.uniform1f(pW.u.uT,t%3600);if(pW.u.uWv)gl.uniform1f(pW.u.uWv,f.wv||0);if(pW.u.uMn){const M=f.moon;gl.uniform4f(pW.u.uMn,M?M[0]:0,M?M[1]:0,M?M[2]:0,M?M[3]:1);if(pW.u.uMc)gl.uniform3f(pW.u.uMc,1,.93,.80)}gl.uniform1f(pW.u.uMono,f.mono?1:0);gl.uniform1f(pW.u.uPw,f.pw||40);gl.uniform1f(pW.u.uPe,f.pe||.74);gl.uniform1f(pW.u.uGl,f.gl??1.2);
    const L=f.light||[-.2,-.75,.6];gl.uniform3f(pW.u.uL,L[0],L[1],L[2]);const sc=(f.sc||'200,215,235').split(',').map(v=>+v/255);gl.uniform3f(pW.u.uSc,sc[0],sc[1],sc[2]);
    draw(pW);x.drawImage(cv,r[0],r[1],r[2],r[3]);return true}
  return {rain,water,ok:()=>init()}})();

/* =====================================================================
   RAINGLASS：雨の窓ガラス（自前実装）
   - 窓の外の景色をぼかし、雨粒の中だけ景色がくっきり・ゆがんで見える
   - 流れ落ちる粒（止まっては滑る）＋通った跡の筋と小さな粒＋貼りついた細かい粒
   - 雨の量（0〜1）で、粒の数・くもり具合が変わる
   ===================================================================== */
const RAINGLASS=(()=>{
  let cv=null,gl=null,pg=null,ok=null,U={},tx=null,txSrc=null;
  const FS=`#version 300 es
precision highp float;
uniform sampler2D uTex;uniform vec2 uRes,uTexSz;uniform float uT,uRain;uniform vec4 uMap;out vec4 oc;
vec3 hash3(vec2 p){vec3 q=vec3(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)),dot(p,vec2(419.2,371.9)));return fract(sin(q)*43758.5453);}
float hash1(float n){return fract(sin(n*91.3458)*47453.5453);}
float env(float peak,float x){return smoothstep(0.,peak,x)*smoothstep(1.,peak,x);}
/* 窓に貼りつく細かい粒：現れては乾いて消える */
float specks(vec2 p,float t){
  p*=52.;vec2 c=floor(p),f=fract(p)-.5;vec3 r=hash3(c+3.17);
  vec2 o=(r.xy-.5)*.7;float life=env(.03,fract(t*.5+r.z));
  float sz=.18+.16*fract(r.z*17.);
  return smoothstep(sz,0.,length(f-o))*step(1.-(.18+uRain*.40),fract(r.z*7.3))*life;
}
/* 流れる粒の層：x=粒の高さ, y=跡（くもりが取れたところ） */
vec2 runners(vec2 p,float t,float seed){float gate=clamp(uRain*.55,0.,1.);
  vec2 P=p;const float A=2.4;            /* マスの縦横比（縦長） */
  vec2 g=vec2(13.,13./A);                 /* 横13マス */
  p.y+=t*.8;                              /* 層ごとゆっくり下へ */
  float col=floor(p.x*g.x);
  p.y+=hash1(col+seed*13.1);              /* 列ごとにずらす */
  vec2 cell=floor(p*g);vec3 r=hash3(cell+seed*7.7);
  vec2 st=fract(p*g)-vec2(.5,0.);
  /* 通り道：ガラスに対して固定された、ゆるいうねり */
  float Y=P.y*18.;float bend=sin(Y+sin(Y*.6+r.y*6.))*(r.z-.5);
  float x=(r.x-.5)*.62;x+=bend*(.5-abs(x))*.9;x*=.72;
  /* 止まっては滑る：ゆっくり持ち上がり（=止まって見える）、最後に一気に落ちる */
  float life=fract(t+r.z);
  float lift=smoothstep(0.,.84,life)*(1.-smoothstep(.84,1.,life));
  float y=.06+.86*lift;
  vec2 d=st-vec2(x,y);d.y*=A;d.y*=d.y>0.?.78:1.18;   /* 下がふくらんだ涙形 */
  float head=smoothstep(.38,.0,length(d));
  /* 跡 */
  float above=smoothstep(-.02,.03,st.y-y);
  float fadeUp=sqrt(smoothstep(1.,y,st.y));
  float dx=abs(st.x-x);
  float trail=smoothstep(.22*fadeUp,.13*fadeUp*fadeUp,dx)*above*fadeUp*fadeUp;
  /* 跡に残る小さな粒 */
  float k=fract(P.y*11.+r.y)-.5;
  float bead=smoothstep(.2,0.,length(vec2(st.x-x,k*9./11.)));
  bead*=above*fadeUp*step(.15,hash1(floor(P.y*11.+r.y)+cell.x*3.1));
  float on=step(hash1(cell.x*7.13+cell.y*3.71+seed*11.3),gate);
  return vec2(head+bead*fadeUp*.9,trail)*on;
}
vec2 field(vec2 p,float t,float l0,float l1,float l2){
  float s=specks(p,t)*l0;vec2 a=runners(p,t,1.)*l1,b=runners(p*1.8+vec2(.31,.17),t,2.)*l2,c=runners(p*1.8+vec2(.61,.43),t*1.1,3.)*.82*step(.55,uRain)*clamp((uRain-.55)*3.,0.,1.);
  float h=smoothstep(.3,1.,max(max(s,a.x),max(b.x,c.x)));return vec2(h,max(max(a.y*l0,b.y*l1),c.y));
}
vec3 tex(vec2 q,float lod){vec2 u=uMap.xy+vec2(q.x,1.-q.y)*uMap.zw;
  /* ミップのカクつきを消すため、ずらして4回とって平均 */
  vec2 o=exp2(lod)*.5/uTexSz;
  return .25*(textureLod(uTex,u+vec2(o.x,o.y),lod).rgb+textureLod(uTex,u+vec2(-o.x,o.y),lod).rgb+textureLod(uTex,u+vec2(o.x,-o.y),lod).rgb+textureLod(uTex,u+vec2(-o.x,-o.y),lod).rgb);}
void main(){
  vec2 fc=gl_FragCoord.xy,UV=fc/uRes;vec2 p=(fc-.5*uRes)/uRes.y;
  float T=uT,t=T*.2,R=uRain;
  float l0=1.06,l1=.33,l2=.82;
  float fogMax=3.,fogMin=2.;
  p*=1.55;
  vec2 c=field(p,t,l0,l1,l2);
  float e=.0009;
  vec2 n=vec2(field(p+vec2(e,0.),t,l0,l1,l2).x-c.x,field(p+vec2(0.,e),t,l0,l1,l2).x-c.x);
  float lod=mix(fogMax-c.y,fogMin,smoothstep(.1,.22,c.x));
  vec3 col=tex(UV+n,lod);
  /* ほんの少しの色ゆらぎと周辺減光 */
  float cs=sin((T+3.)*.1)*.5+.5;col*=mix(vec3(1.),vec3(.86,.93,1.18),cs*.6);
  vec2 v=UV-.5;col*=1.-dot(v,v)*.9;
  oc=vec4(col,1.);
}`;
  function init(){if(ok!==null)return ok;try{cv=document.createElement('canvas');gl=cv.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});if(!gl){ok=false;return ok}
    const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){console.warn(gl.getShaderInfoLog(o));return null}return o};
    const a=sh(gl.VERTEX_SHADER,'#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'),b=sh(gl.FRAGMENT_SHADER,FS);if(!a||!b){ok=false;return ok}
    pg=gl.createProgram();gl.attachShader(pg,a);gl.attachShader(pg,b);gl.bindAttribLocation(pg,0,'p');gl.linkProgram(pg);if(!gl.getProgramParameter(pg,gl.LINK_STATUS)){ok=false;return ok}
    gl.useProgram(pg);['uTex','uRes','uTexSz','uT','uRain','uMap'].forEach(k=>U[k]=gl.getUniformLocation(pg,k));
    const bf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,bf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
    tx=gl.createTexture();ok=true}catch(e){ok=false}return ok}
  function draw(x,img,w,h,dpr,T,rain){if(!img||!img.naturalWidth||!init())return false;
    if(txSrc!==img){gl.bindTexture(gl.TEXTURE_2D,tx);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);txSrc=img}
    const W=Math.round(w*dpr),H=Math.round(h*dpr);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}gl.viewport(0,0,W,H);gl.useProgram(pg);
    const iw=img.naturalWidth,ih=img.naturalHeight,s=Math.max(W/iw,H/ih),mw=W/(iw*s),mh=H/(ih*s);
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tx);gl.uniform1i(U.uTex,0);
    gl.uniform4f(U.uMap,(1-mw)/2,(1-mh)/2,mw,mh);gl.uniform2f(U.uRes,W,H);gl.uniform2f(U.uTexSz,iw,ih);gl.uniform1f(U.uT,T);gl.uniform1f(U.uRain,rain);
    gl.drawArrays(gl.TRIANGLE_STRIP,0,4);x.drawImage(cv,0,0,w,h);return true}
  return {draw,ok:()=>init()}})();
/* 雨の窓ガラス：雨の量は、いま鳴っている雨の音で決める（小雨なら少し、本降りなら多め） */
const RAIN_LV={'小雨':.35,'小雨（静か）':.28,'優しい雨':.35,'雨の路地（小雨）':.35,'窓に当たる雨':.6,'都市の雨':.55,'雨の路地':.6,'傘に当たる雨':.55,'屋根に落ちる雨':.6,'木に当たる雨':.6,'田舎の雨':.85,'トタン屋根の雨':.85,'遠くの雷と夜の雨':.8,'雨（本降り）':1,'窓に当たる本降りの雨':1};
let GLASS_R=null;
function rainFromSounds(){let m=0;try{active.forEach((a,k)=>{const s=byId[k];if(!s)return;const lv=RAIN_LV[s.n];if(lv!=null)m=Math.max(m,lv*(.55+.45*Math.min(1,a.vol==null?1:a.vol)))})}catch(e){}return m}
let RAIN_AMT=(()=>{try{const v=localStorage.getItem('rainAmt');return v==null?.7:+v}catch(e){return .7}})();

/* =====================================================================
   POOLGL：夜のプールを真上から見た水面（自前実装）
   - 水面の高さをGPUで計算（雨粒が落ちると輪が広がる）
   - 底のタイルを水面のゆがみで屈折させ、光の集まり（コースティクス）を描く
   - 月と夜空の映りこみ、波紋のきらめき
   - rain：雨粒の数 / ripple：波紋の強さ・広がり・残りやすさ
   ===================================================================== */
const POOLGL=(()=>{
  let gl=null,cv=null,ok=null,P={},S=[],cur=0,fb=[],simW=0,simH=0,acc=0,racc=0,vb=null,last=0;
  const VS='#version 300 es\nin vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
  const SIM=`#version 300 es
precision highp float;uniform sampler2D S;uniform vec2 px;uniform float damp;uniform vec4 D[8];uniform int nD;uniform float asp;in vec2 v;out vec4 o;
void main(){vec4 c=texture(S,v);
  float a=(texture(S,v+vec2(px.x,0.)).r+texture(S,v-vec2(px.x,0.)).r+texture(S,v+vec2(0.,px.y)).r+texture(S,v-vec2(0.,px.y)).r)*.25;
  c.g+=(a-c.r)*2.;c.g*=damp;c.r+=c.g;c.r*=.998;
  for(int i=0;i<8;i++){if(i>=nD)break;vec4 d=D[i];float r=length((v-d.xy)*vec2(asp,1.))/d.z;if(r<1.){float b=cos(r*3.14159)*.5+.5;c.r-=b*d.w;}}
  o=c;}`;
  const REN=`#version 300 es
precision highp float;uniform sampler2D H;uniform vec2 px,res;uniform float T,asp;in vec2 v;out vec4 o;
float hs(vec2 p){return fract(sin(dot(p,vec2(41.37,289.13)))*15731.743);}
float h(vec2 q){return texture(H,q).r;}
vec3 floorCol(vec2 q){
  vec2 p=vec2(q.x*asp,q.y);vec2 g=p*24.;vec2 f=fract(g),id=floor(g);
  float e=min(min(f.x,1.-f.x),min(f.y,1.-f.y));float tile=smoothstep(.015,.05,e);
  float n=hs(id);vec3 tc=mix(vec3(.10,.42,.52),vec3(.14,.50,.60),n)*(.92+.12*hs(id+7.));
  vec3 c=mix(vec3(.05,.16,.20),tc,tile);
  /* 縁取りの濃い帯（プールのレーン） */
  float lane=smoothstep(.022,.018,abs(p.x-asp*.62));c=mix(c,vec3(.02,.06,.11),lane*.9);
  /* 水中ライトの明かり（画面の上の外にある） */
  float L1=exp(-length(p-vec2(asp*.2,1.08))*2.6),L2=exp(-length(p-vec2(asp*.9,-.1))*3.2);
  return c*(.07+1.35*L1+.8*L2);}
void main(){
  vec2 q=v;float c0=h(q);
  float hx=h(q+vec2(px.x,0.))-h(q-vec2(px.x,0.)),hy=h(q+vec2(0.,px.y))-h(q-vec2(0.,px.y));
  vec3 n=normalize(vec3(-hx*28.,-hy*28.,1.));
  /* 底の屈折 */
  vec2 fq=q+n.xy*vec2(1./asp,1.)*.06;
  float lap=h(fq+vec2(px.x,0.))+h(fq-vec2(px.x,0.))+h(fq+vec2(0.,px.y))+h(fq-vec2(0.,px.y))-4.*h(fq);
  float lap2=h(fq+vec2(px.x,0.)*2.)+h(fq-vec2(px.x,0.)*2.)+h(fq+vec2(0.,px.y)*2.)+h(fq-vec2(0.,px.y)*2.)-4.*h(fq);
  float cau=clamp(-(lap*.6+lap2*.4)*260.,-.4,2.2);
  vec3 fl=floorCol(fq);vec3 col=fl*(1.+cau*.9);
  /* 水の色と深さ */
  col=mix(col,vec3(.01,.05,.08),.25);
  /* 映りこみ：少しだけ斜めから見ている前提 */
  vec2 sp=vec2((q.x-.5)*asp,q.y-.5);vec3 vd=normalize(vec3(sp*.8,-1.));vec3 r=reflect(vd,n);
  vec3 sky=mix(vec3(.010,.016,.035),vec3(.03,.05,.09),clamp(r.y*.5+.5,0.,1.));
  float fres=.04+.96*pow(1.-max(0.,dot(-vd,n)),5.);
  vec3 md=normalize(vec3(.1,.19,1.));float mm=dot(r,md);
  float moon=smoothstep(.99988,.99993,mm);float halo=pow(max(0.,mm),9000.)*.25+pow(max(0.,mm),900.)*.03;
  col+=sky*fres*3.+vec3(1.,.97,.9)*(moon*1.3+halo);
  /* 波紋のきらめき */
  vec3 hv=normalize(md-vd);col+=vec3(.85,.9,1.)*(pow(max(0.,dot(n,hv)),7000.)*1.5+pow(max(0.,dot(n,hv)),600.)*.06);
  vec2 vv=q-.5;col*=1.-dot(vv,vv)*.55;
  o=vec4(pow(col,vec3(.95)),1.);}`;
  function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){console.warn(gl.getShaderInfoLog(o));return null}return o}
  function prog(fs){const p=gl.createProgram(),a=sh(gl.VERTEX_SHADER,VS),b=sh(gl.FRAGMENT_SHADER,fs);if(!a||!b)return null;gl.attachShader(p,a);gl.attachShader(p,b);gl.bindAttribLocation(p,0,'p');gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))return null;
    p.u={};const n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const nm=gl.getActiveUniform(p,i).name;p.u[nm.replace('[0]','')]=gl.getUniformLocation(p,nm)}return p}
  function init(){if(ok!==null)return ok;try{cv=document.createElement('canvas');gl=cv.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true});
      if(!gl||!(gl.getExtension('EXT_color_buffer_float')||gl.getExtension('EXT_color_buffer_half_float'))){ok=false;return ok}
      P.sim=prog(SIM);P.ren=prog(REN);if(!P.sim||!P.ren){ok=false;return ok}
      vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);ok=true}catch(e){ok=false}return ok}
  function mk(W,H){S.forEach(t=>gl.deleteTexture(t));fb.forEach(f=>gl.deleteFramebuffer(f));S=[];fb=[];
    for(let i=0;i<2;i++){const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,W,H,0,gl.RGBA,gl.HALF_FLOAT,null);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);S.push(t);fb.push(f)}
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE){ok=false}simW=W;simH=H;cur=0}
  function quad(){gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
  const pend=[];
  function drop(x,y,r,s){pend.push([x,y,r,s])}
  function draw(x,w,h,dpr,t,dt,rain,ripple){if(!init())return false;
    const asp=w/h,SH=440,SW=Math.max(64,Math.round(SH*asp));if(SW!==simW||SH!==simH){mk(SW,SH);if(!ok)return false}
    /* 雨粒：rainで数、rippleで強さと大きさ */
    const R=Math.random;racc+=dt*(rain*rain*55+rain*6);
    while(racc>1){racc--;const big=R()<.12;drop(R(),R(),(.006+R()*.006+(big?.008:0))*(.7+ripple*.9),(.010+R()*.012)*(.25+ripple*1.6)*(big?1.6:1))}
    const damp=.982+ripple*.0135;
    acc+=Math.min(dt,.1);let steps=0;
    while(acc>1/90&&steps<4){acc-=1/90;steps++;
      gl.useProgram(P.sim);gl.bindFramebuffer(gl.FRAMEBUFFER,fb[1-cur]);gl.viewport(0,0,simW,simH);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,S[cur]);
      gl.uniform1i(P.sim.u.S,0);gl.uniform2f(P.sim.u.px,1/simW,1/simH);gl.uniform1f(P.sim.u.damp,damp);gl.uniform1f(P.sim.u.asp,asp);
      const ds=pend.splice(0,8),arr=new Float32Array(32);ds.forEach((d,i)=>arr.set(d,i*4));gl.uniform4fv(P.sim.u.D,arr);gl.uniform1i(P.sim.u.nD,ds.length);
      quad();cur=1-cur}
    if(pend.length>40)pend.length=40;
    const W=Math.round(w*dpr),H=Math.round(h*dpr);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,W,H);gl.useProgram(P.ren);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,S[cur]);
    gl.uniform1i(P.ren.u.H,0);gl.uniform2f(P.ren.u.px,1/simW,1/simH);gl.uniform2f(P.ren.u.res,W,H);gl.uniform1f(P.ren.u.T,t);gl.uniform1f(P.ren.u.asp,asp);quad();
    x.drawImage(cv,0,0,w,h);return true}
  return {draw,drop,ok:()=>init()}})();

/* =====================================================================
   SFX：コードだけで描くけしき（自前のシェーダー集）
   焚き火・ろうそく・暖炉・霧の森・月夜の雲・雷の夜・オーロラ・雪の街灯・夜の海
   各けしきは 調整バーの値（a, b：0〜1）で強さが変わる
   ===================================================================== */
const SFX=(()=>{
  let gl=null,cv=null,ok=null,vb=null;const PR={};
  const HEAD=`#version 300 es
precision highp float;uniform vec2 uRes;uniform float uT,uA,uB;out vec4 o;
float h11(float p){return fract(sin(p*127.1)*43758.5453);}
float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
vec2 h22(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<5;i++){s+=a*vn(p);p=m*p;a*=.5;}return s;}
float fbm3(vec2 p){float s=0.,a=.5;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<3;i++){s+=a*vn(p);p=m*p;a*=.5;}return s;}
vec3 stars(vec2 p,float d){vec2 g=p*d;vec2 i=floor(g),f=fract(g);float r=h21(i);vec2 c=h22(i)*.8+.1;float s=smoothstep(.06,0.,length(f-c))*step(.86,r);return vec3(s*(.5+.5*sin(uT*(1.+r*3.)+r*40.)));}
`;
  /* 炎の明るさ（共通）：q=炎の根元からの位置, h=高さ, w=幅 */
  const FIRE=`
float flame(vec2 q,float h,float w,float sp,float seed){
  float y=q.y/h,x=q.x/w;
  float n=fbm(vec2(q.x*5.+seed,q.y*3.2-uT*sp)),n2=fbm(vec2(q.x*12.-seed,q.y*8.-uT*sp*1.7));float N=n*.62+n2*.38;
  float xs=x+(N-.5)*1.4*max(y,0.);
  float shape=(1.-y*.85)-abs(xs)*(.85+max(y,0.)*.9);
  shape*=smoothstep(-.18,.04,y);
  float I=shape*1.7-N*1.05+.22;
  return clamp(I,0.,1.5);}
vec3 fireCol(float I){return vec3(1.4,.32,.05)*smoothstep(.02,.45,I)+vec3(.6,.5,.15)*smoothstep(.35,.85,I)+vec3(.55,.55,.45)*smoothstep(.8,1.25,I);}
float embers(vec2 q,float sp,float amt){float e=0.;for(int k=0;k<3;k++){float fk=float(k);vec2 g=vec2(q.x*(9.+fk*5.)+fk*3.1,q.y*(4.+fk*2.)-uT*(sp*(.6+fk*.25)));
  vec2 i=floor(g),f=fract(g);float r=h21(i+fk*17.);vec2 c=vec2(.5+.35*sin(uT*1.7+r*30.),h21(i+3.1));
  float life=1.-fract(c.y+uT*.13*(1.+r));e+=smoothstep(.09,0.,length(f-c))*step(1.-amt*.35,r)*life*smoothstep(1.3,.0,q.y);}return e;}
`;
  const S={};
  /* ---------- 焚き火 ---------- */
  S.sfire=FIRE+`void main(){vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;float A=.35+uA*.75;
  vec2 q=p-vec2(0.,-.2);float fl=0.;
  fl+=flame(q,.42*A,.13,1.7,0.);fl+=flame(q-vec2(-.07,-.01),.3*A,.08,2.1,5.)*.8;fl+=flame(q-vec2(.075,-.015),.33*A,.08,1.9,9.)*.8;
  float fk=.85+.15*vn(vec2(uT*6.,1.))+.08*sin(uT*17.);
  vec3 col=vec3(.006,.005,.008);
  /* 地面 */
  float gnd=smoothstep(-.215,-.24,p.y);float L=exp(-length((p-vec2(0.,-.15))*vec2(1.,2.2))*3.2)*A*fk;
  col+=vec3(.08,.045,.03)*gnd*(.25+fbm(p*vec2(18.,40.))*.9)*L*2.2;
  col+=vec3(.25,.07,.02)*exp(-length(p-vec2(0.,-.05))*3.5)*A*fk*.55;
  /* 薪 */
  vec2 l1=p-vec2(0.,-.24);float a1=.35,a2=-.32;
  float lg=0.;for(int i=0;i<3;i++){float an=i==0?a1:i==1?a2:0.05;vec2 r=mat2(cos(an),-sin(an),sin(an),cos(an))*l1;float d=length(vec2(max(abs(r.x)-.16,0.),r.y))-.028;lg=max(lg,smoothstep(.004,-.004,d)*(1.-float(i)*.0));}
  float glowLog=fbm(p*45.+vec2(0.,uT*.3));
  vec3 logc=vec3(.05,.03,.02)*(.5+fbm(p*vec2(60.,8.)))+vec3(.35,.12,.04)*L*1.5+vec3(1.,.28,.04)*pow(glowLog,2.5)*2.*A*smoothstep(-.3,-.2,p.y);
  col=mix(col,logc,lg);
  col+=fireCol(fl*fk);col+=vec3(1.,.45,.1)*embers(q,1.,A)*1.2;
  vec2 v=gl_FragCoord.xy/uRes-.5;col*=1.-dot(v,v)*.8;o=vec4(col,1.);}`;
  /* ---------- ろうそく ---------- */
  S.candle=`void main(){vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;float A=.2+uA*1.3;
  float sw=(vn(vec2(uT*1.3,2.))-.5)*.02*A+sin(uT*7.)*.002*A;float fk=.9+.1*vn(vec2(uT*9.,4.))*A;
  vec2 c=vec2(sw*.3,.02);
  vec3 col=vec3(.012,.009,.008)+vec3(.30,.16,.07)*exp(-length((p-c)*vec2(1.,.8))*2.6)*fk;
  col+=vec3(.04,.025,.015)*smoothstep(-.6,.2,p.y);
  /* 机 */
  if(p.y<-.33){float t=fbm(vec2(p.x*3.,p.y*40.))*.6;col=vec3(.05,.03,.02)*(.5+t)+vec3(.35,.18,.07)*exp(-length((p-vec2(0.,-.33))*vec2(1.,3.))*3.)*fk;}
  /* ろう */
  vec2 b=p-vec2(0.,-.18);float cy=smoothstep(.048,.0445,abs(b.x))*smoothstep(.15,.145,abs(b.y));
  float top=smoothstep(.004,0.,abs(b.y-.15+b.x*b.x*2.6))*smoothstep(.048,.038,abs(b.x));
  vec3 wax=vec3(.85,.78,.65)*(.18+.55*exp(-max(0.,.15-b.y)*7.))*fk*(1.-.35*pow(abs(b.x)/.048,3.));
  wax+=vec3(1.,.6,.25)*exp(-length(b-vec2(0.,.15))*22.)*.6*fk;
  col=mix(col,wax,cy);col+=vec3(1.,.8,.5)*top*.25*fk;
  /* 芯 */
  vec2 w=p-vec2(sw*.15,-.012);col=mix(col,vec3(.02),smoothstep(.003,.0015,abs(w.x+w.y*.15))*step(-.02,w.y)*step(w.y,.0));
  /* 炎 */
  vec2 f=p-vec2(0.,.0);f.x-=sw*(f.y+.02)*12.;f.x+=sin(uT*11.+f.y*40.)*.0015*A*smoothstep(0.,.08,f.y);
  float ys=f.y-.045;vec2 e=vec2(f.x*(1.+max(0.,ys)*14.),ys*(ys>0.?.42:.95));float d=length(e);
  float fl=smoothstep(.03,.012,d);float core=smoothstep(.016,.004,length(vec2(f.x*1.3,(f.y-.035)*.6)));
  float blue=smoothstep(.025,.0,length(vec2(f.x*1.1,(f.y-.012)*1.4)))*(1.-core);
  col+=vec3(1.,.55,.15)*fl*1.1+vec3(.55,.5,.4)*core*1.6+vec3(.1,.18,.6)*blue*.8;
  col+=vec3(1.,.6,.25)*exp(-length((p-vec2(0.,.05))*vec2(1.2,.8))*9.)*.35*fk;
  vec2 v=gl_FragCoord.xy/uRes-.5;col*=1.-dot(v,v)*.9;o=vec4(col,1.);}`;
  /* ---------- 雷の夜 ---------- */
  S.storm=`float bolt(vec2 p,float seed,float x0){float y=p.y;float x=x0+(fbm(vec2(y*5.,seed))-.5)*.35+(vn(vec2(y*30.,seed*3.))-.5)*.04;float d=abs(p.x-x);
  float br=0.;for(int i=0;i<3;i++){float fi=float(i);float by=.25-fi*.18-h11(seed+fi)*.1;float dir=h11(seed*3.+fi)>.5?1.:-1.;
    float xb=x0+(fbm(vec2(by*5.,seed))-.5)*.35+dir*(by-y)*.6+(vn(vec2(y*25.,seed+fi*9.))-.5)*.05;br=max(br,smoothstep(.004,0.,abs(p.x-xb))*step(y,by)*step(by-.25,y)*smoothstep(by-.25,by,y));}
  return max(smoothstep(.006,0.,d)+exp(-d*55.)*.35,br);}
  /* 窓の外：ぼやけたビル（横に並んだやわらかい箱） */
  float bmask(vec2 q,float sc,float seed,float base,float amp,float bl){float x=q.x*sc+seed;float i0=floor(x);float m=0.;
    for(int k=-1;k<=1;k++){float id=i0+float(k);float top=base+amp*h11(id*1.7+seed);float xl=id+.04+.16*h11(id*3.1+seed),xr=id+.96-.16*h11(id*5.3+seed);
      m=max(m,smoothstep(xl-bl,xl+bl,x)*smoothstep(xr+bl,xr-bl,x)*smoothstep(top+bl/sc,top-bl/sc,q.y));}return m;}
  /* 街あかりの丸いぼけ（オレンジ・黄・白・水色・赤） */
  vec3 bokeh(vec2 q){vec3 acc=vec3(0.);vec2 cs=vec2(.07,.058);vec2 i0=floor(q/cs);
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 id=i0+vec2(float(i),float(j));float hh=h21(id+7.3);float yc=(id.y+.5)*cs.y;
      if(hh<.46||yc>.01||yc<-.6)continue;vec2 c=(id+.2+.6*h22(id+3.1))*cs;c.x+=sin(uT*.05+hh*30.)*.004;
      float r=.012+.027*pow(h21(id+11.),1.4);float d=length(q-c);if(d>r*1.8)continue;
      float k=h21(id+19.);vec3 cc=k<.36?vec3(1.,.52,.18):k<.58?vec3(1.,.80,.42):k<.76?vec3(1.,.94,.86):k<.92?vec3(.32,.78,.95):vec3(1.,.28,.2);
      float tw=.8+.2*sin(uT*(.25+hh*.5)+hh*40.);float br=(.2+.5*pow(h21(id+23.),1.4))*tw*smoothstep(.01,-.08,yc);
      acc+=cc*br*(smoothstep(r,r*.7,d)*(.72+.42*smoothstep(r*.3,r*.92,d))+exp(-d*d/(r*r)*1.6)*.22);}
    return acc;}
  /* 窓の外の景色（雲・稲妻・ビル・街あかり）。ガラスの水滴はこれを屈折して映す */
  vec3 scene(vec2 q,float fl,float bm,float sd,float x0){
    vec3 col=mix(vec3(.085,.10,.145),vec3(.032,.04,.065),smoothstep(-.05,.5,q.y));
    float c=fbm(q*vec2(2.2,3.)+vec2(uT*.015,0.)),c2=fbm3(q*vec2(5.,7.)-vec2(uT*.02,0.));
    float cl=smoothstep(.3,.65,c*.75+c2*.35)*smoothstep(-.15,.25,q.y);float near=exp(-abs(q.x-x0)*2.5);
    col=mix(col,vec3(.085,.10,.14)*(.5+c2)+vec3(.13,.09,.07)*smoothstep(.25,-.05,q.y)*c2+vec3(.6,.65,.8)*fl*(.25+near)*(.4+c2),cl);
    col+=vec3(.42,.47,.62)*fl*.24*smoothstep(-.4,.3,q.y);
    col+=vec3(.75,.8,1.)*bolt(q,sd,x0)*bm*2.6*smoothstep(-.1,0.,q.y);
    col+=vec3(.20,.12,.07)*smoothstep(.12,-.2,q.y)*.32;
    vec2 wg=q*vec2(46.,64.);wg.y+=floor(wg.x)*.37;vec2 wi=floor(wg);float wl=smoothstep(.5,.08,length((fract(wg)-.5)*vec2(1.,1.25)))*step(.74,h21(wi+5.))*(.5+.5*h21(wi+9.));
    float fb=bmask(q,13.,3.,-.04,.17,.24);col=mix(col,vec3(.05,.062,.092)+vec3(.35,.38,.5)*fl*.12+vec3(1.,.75,.45)*wl*.03,fb*.9);
    float nb=bmask(q,7.,11.,-.15,.2,.18);col=mix(col,vec3(.022,.026,.04)+vec3(.3,.32,.42)*fl*.07+vec3(1.,.72,.42)*wl*.045,nb);
    col+=bokeh(q);col+=vec3(.32,.18,.08)*exp(-(q.y+.5)*7.)*.22;
    return col;}
  void main(){vec2 uv=gl_FragCoord.xy/uRes;vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;float F=uA;float px=1./uRes.y;
  float per=mix(14.,3.5,F);float k=floor(uT/per);float lt=uT-k*per-h11(k)*(per*.5);float sd=h11(k*7.1)*10.;float x0=(h11(k*3.3)-.5)*.32;
  float fl=lt>0.?exp(-lt*6.)*(1.+.8*step(.12,lt)*exp(-(lt-.12)*12.)):0.;fl*=step(.15,h11(k*5.))+.3;
  float bm=smoothstep(-.02,.0,lt)*exp(-max(0.,lt)*5.)*step(.15,h11(k*5.));
  vec3 base=scene(p,fl,bm,sd,x0);vec3 col=base;
  /* 窓ガラスの水滴：小さい粒と中くらいの粒。いちばん大きい粒を使う */
  vec2 dn=vec2(0.);float dr=0.;vec2 dc=vec2(0.);
  for(int L=0;L<2;L++){float g=L==0?.017:.043;float pr=-1.;/* 丸い粒はなし */vec2 i0=floor(p/g);
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 id=i0+vec2(float(i),float(j));if(h21(id+float(L)*31.7)>pr)continue;
      vec2 c=(id+.5+(h22(id+float(L)*7.)-.5)*.62)*g;float r=g*(L==0?.10+.27*h21(id+3.):.13+.21*h21(id+5.));
      vec2 d=(p-c)/vec2(r,r*1.07);if(dot(d,d)<1.&&r>dr){dn=d;dr=r;dc=c;}}}
  /* 縦に流れる水のすじ：上から下までつながり、ふくらみが下へ流れていく */
  float rin=0.,rs=0.,rw=0.;float sp=.036;float ri=floor(p.x/sp);
  for(int k2=-1;k2<=1;k2++){float id=ri+float(k2);float hh=h11(id*3.7+1.);if(hh<.22)continue;
    float top=.52-1.05*h11(id*5.1+2.)*(.35+.65*hh);if(p.y>top+.01)continue;float y=p.y;
    float xc=(id+.5+(h11(id*7.3)-.5)*.5)*sp+.006*sin(y*11.+id*3.)+.0035*sin(y*29.+id*7.)+.003*(vn(vec2(y*55.,id))-.5);
    float bead=pow(.5+.5*sin((y+uT*(.04+.05*h11(id*9.)))*72.+id*13.),8.);
    float w=(.0019+.0016*h11(id*11.))*(1.+1.*bead)*smoothstep(top+.003,top-.012,y)+.0042*exp(-pow((y-top+.005)/.006,2.));
    float dx=p.x-xc;if(abs(dx)<w&&w>rw){rin=1.;rs=dx/w;rw=w;}}
  if(rin>.5){vec3 sc=scene(p+vec2(-rs*rw*7.,rw*2.5),fl,bm,sd,x0)*1.1;float rim=smoothstep(.5,1.,abs(rs));sc*=mix(1.,.32,rim);
    sc+=vec3(.85,.9,1.)*smoothstep(.34,.0,abs(rs+.38))*(.12+fl*1.15)+vec3(.62,.68,.85)*fl*rim*.42;float aa=smoothstep(1.,1.-1.3*px/rw,abs(rs));col=mix(base,sc,aa);}
  else if(dr>0.){float l=length(dn);vec3 sc=scene(dc-dn*dr*5.5+vec2(0.,dr*1.3),fl,bm,sd,x0)*1.12;float rim=smoothstep(.5,1.,l);sc*=mix(1.,.36,rim);
    sc+=vec3(.9,.95,1.)*smoothstep(.4,.0,length(dn-vec2(-.32,.42)))*(.14+fl*2.0)+vec3(.62,.68,.88)*fl*rim*.45+vec3(1.,.8,.6)*smoothstep(.45,.0,length(dn-vec2(.1,-.6)))*.05;
    float aa=smoothstep(1.,1.-1.3*px/dr,l);col=mix(base,sc,aa);}
  col+=vec3(.5,.55,.7)*fl*.035;vec2 v=uv-.5;col*=1.-dot(v,v)*.6;o=vec4(col,1.);}`;
  /* ---------- オーロラ ---------- */
  S.aurora=`vec3 aur(vec2 p,float I){vec3 c=vec3(0.);for(int i=0;i<6;i++){float fi=float(i);float base=.05+fi*.05+.12*sin(p.x*1.3+fi*1.7+uT*.05)+.06*fbm(vec2(p.x*2.+fi,uT*.04));
    float y=p.y-base;float curtain=smoothstep(-.02,.09,y)*exp(-max(y,0.)*(4.+fi*.6));
    float stri=pow(fbm(vec2(p.x*18.+fi*3.+uT*.12,fi)),2.)*2.;float a=curtain*stri*(1.-fi*.1);
    c+=mix(vec3(.15,1.,.55),vec3(.55,.25,.9),smoothstep(.0,.35,y)+fi*.08)*a;}return c*I*.38;}
  void main(){vec2 uv=gl_FragCoord.xy/uRes;vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;float I=.3+uA*1.1;
  float hz=-.12;vec2 q=p;bool refl=p.y<-.25;if(refl){q.y=-.25-(p.y+.25);q.x+=(vn(vec2(p.x*20.,p.y*80.+uT*.6))-.5)*.012;}
  vec3 sky=mix(vec3(.005,.012,.03),vec3(.01,.03,.06),smoothstep(-.3,.6,q.y));sky+=stars(q+2.,110.)*.8;sky+=aur(q,I);
  float mt=hz+.12*fbm(vec2(q.x*2.5,1.))+.06*vn(vec2(q.x*9.,2.));vec3 col=sky;
  if(q.y<mt){col=vec3(.012,.018,.03)+aur(vec2(q.x,mt+.02),I)*.08;float sn=smoothstep(mt-.05,mt,q.y)*smoothstep(.0,.4,fbm(q*30.));col+=vec3(.12,.16,.2)*sn*.5;}
  if(q.y<-.25){col=vec3(.01,.015,.02);}
  if(refl){col*=.7;}
  vec2 v=uv-.5;col*=1.-dot(v,v)*.7;o=vec4(col,1.);}`;
  /* ---------- 雪の夜に重ねる雪（透明）：手前ほど大きくぼける ---------- */
  S.snowfx=`void main(){vec2 uv=gl_FragCoord.xy/uRes;vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;float N=uA;
  float a=0.;for(int L=0;L<6;L++){float fl=float(L);float sz=.5+fl*.55;float k=24.-fl*3.2;
    vec2 q=p*k+vec2(sin(uT*.3+fl)*1.2+uT*.18*(1.+fl*.2),uT*(.8+fl*.4));q.x+=sin(q.y*.35+fl)*.6;
    vec2 i=floor(q),f=fract(q)-.5;float r=h21(i+fl*31.);vec2 c=(h22(i+fl)-.5)*.3;float dd=length(f-c);
    float blur=.03+fl*.045;a+=smoothstep(min(.07*sz+blur,.34),.07*sz*.3,dd)*step(1.-N*(.5+fl*.06),r)*(.95-fl*.1);}
  a=clamp(a,0.,1.)*.72;vec3 col=vec3(.86,.9,1.);o=vec4(col*a,a);}`;
  /* ---------- 夜の森に重ねる霧（透明） ---------- */
  S.fogfx=`void main(){vec2 uv=gl_FragCoord.xy/uRes;float D=uA;
  vec2 mo=vec2(.72,.87);float a=0.;vec3 col=vec3(0.);
  for(int L=0;L<3;L++){float fl=float(L);vec2 q=vec2(uv.x*uRes.x/uRes.y,uv.y)*(1.6+fl*.9)+vec2(uT*.018*(1.+fl*.5)+fl*7.,fl*3.);
    float f=fbm(q+vec2(fbm(q*.7+uT*.01),0.));float hmask=smoothstep(.72,.12+fl*.06,uv.y);
    float d=smoothstep(.38,.85,f)*hmask*(.55+fl*.2);a=a+d*(1.-a);}
  a=clamp(a*D*1.2+D*.12*smoothstep(.6,.05,uv.y),0.,.8);
  float lit=exp(-length((uv-mo)*vec2(1.,1.4))*2.2);col=mix(vec3(.30,.38,.36),vec3(.62,.70,.66),lit);
  o=vec4(col*a,a);}`;
  /* ---------- 雨のしずく：月の海（地平線から下だけ描く） ---------- */
  S.rainsea=`float wav(vec2 x,float A){float h=0.;float a=.5,f=1.;for(int i=0;i<6;i++){float fi=float(i);vec2 dd=normalize(vec2(cos(fi*1.7),sin(fi*1.7)*.6+.4));h+=a*sin(dot(dd,x)*f+uT*sqrt(f)*1.1+fi);a*=.55;f*=1.8;}return h*A;}
  void main(){vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;float asp=uRes.x/uRes.y;float A=.12+uA*.8;float hz=0.;
  if(p.y>hz){o=vec4(0.);return;}
  vec2 mo=vec2(.12*asp,.37);
  float dz=1./(hz-p.y+.004);vec2 w=vec2(p.x*dz*1.6,dz*2.);float e=.02*dz;
  float h0=wav(w,A),hx=wav(w+vec2(e,0.),A),hy=wav(w+vec2(0.,e),A);vec3 n=normalize(vec3(-(hx-h0)/e*.12,1.,-(hy-h0)/e*.12));
  vec3 vd=normalize(vec3(p.x,p.y-hz,1.));vec3 r=reflect(vd,n);vec3 sun=normalize(vec3(mo.x,mo.y-hz,1.));
  float sp=pow(max(0.,dot(r,sun)),2200.)*2.2+pow(max(0.,dot(r,sun)),260.)*.12;
  float fres=.02+.98*pow(1.-max(0.,dot(-vd,n)),5.);
  vec3 rc=mix(vec3(.025,.035,.05),vec3(.07,.09,.12),clamp(r.y*3.,0.,1.));
  vec3 col=mix(vec3(.004,.01,.016),rc,fres)+vec3(.9,.95,1.)*sp;
  col=mix(col,vec3(.05,.07,.09),smoothstep(.035,.0,hz-p.y)*.7);
  o=vec4(col,1.);}`;
  /* ---------- 夜明けの海 ---------- */
  S.dawn=`vec3 sky(vec3 d,vec3 sd){float y=max(d.y,0.);
  vec3 top=vec3(.06,.09,.22),mid=vec3(.42,.34,.48),low=vec3(.95,.55,.34);
  vec3 c=mix(low,mid,smoothstep(0.,.12,y));c=mix(c,top,smoothstep(.1,.55,y));
  float s=max(dot(d,sd),0.);c+=vec3(1.,.55,.3)*pow(s,10.)*.35+vec3(1.,.8,.55)*pow(s,900.)*1.2;
  float cl=fbm(vec2(d.x/(d.y+.08)*1.2+uT*.004,1./(d.y+.08)*.5));c=mix(c,mix(vec3(.95,.6,.5),vec3(.35,.3,.45),smoothstep(.1,.4,y)),smoothstep(.55,.85,cl)*smoothstep(.01,.08,y)*.55);
  return c;}
float wav(vec2 x){float h=0.,a=1.,f=.16;for(int i=0;i<10;i++){float fi=float(i);float an=fi*2.39996+.3;vec2 d=vec2(cos(an),sin(an)*.8+.2);float ph=dot(normalize(d),x)*f+uT*sqrt(f*9.8)*.5+fi*1.7;float s=sin(ph)*.5+.5;h+=a*pow(s,2.2);a*=.6;f*=1.55;x=mat2(.8,.6,-.6,.8)*x+vec2(3.1,1.7);}return h*(.12+uA*.5);}
void main(){vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;
  vec3 ro=vec3(0.,2.2,0.),rd=normalize(vec3(p.x,p.y-.08,1.2));vec3 sd=normalize(vec3(.05,.022,1.));
  vec3 col;
  if(rd.y>-.0005){col=sky(rd,sd);col+=vec3(1.,.9,.7)*smoothstep(.99955,.9997,dot(rd,sd))*2.5;}
  else{float t=-ro.y/rd.y;vec3 pos=ro+rd*t;vec2 x=pos.xz;float e=.03+t*.002;
    float h=wav(x),hx=wav(x+vec2(e,0.)),hz=wav(x+vec2(0.,e));vec3 n=normalize(vec3(-(hx-h)/e,1.,-(hz-h)/e));
    n=normalize(mix(n,vec3(0,1,0),smoothstep(10.,120.,t)));
    vec3 r=reflect(rd,n);r.y=abs(r.y);float fr=.02+.98*pow(1.-max(dot(-rd,n),0.),5.);
    vec3 deep=vec3(.015,.035,.06),sss=vec3(.10,.25,.28)*pow(max(h/(.12+uA*.5)*.5,0.),2.)*.6;
    col=mix(deep+sss,sky(r,sd),fr);col+=vec3(1.,.8,.55)*pow(max(dot(r,sd),0.),1500.)*3.+vec3(1.,.6,.35)*pow(max(dot(r,sd),0.),60.)*.12;
    col=mix(col,sky(vec3(rd.x,.0,rd.z),sd),smoothstep(30.,160.,t));}
  vec2 v=gl_FragCoord.xy/uRes-.5;col*=1.-dot(v,v)*.5;col=col/(1.+col*.2);o=vec4(pow(col,vec3(.95)),1.);}`;
  const VS='#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  function init(){if(ok!==null)return ok;try{cv=document.createElement('canvas');gl=cv.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true});if(!gl){ok=false;return ok}
    vb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);ok=true}catch(e){ok=false}return ok}
  function prog(id){if(PR[id]!==undefined)return PR[id];const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS)){console.warn(id,gl.getShaderInfoLog(o));return null}return o};
    const a=sh(gl.VERTEX_SHADER,VS),b=sh(gl.FRAGMENT_SHADER,HEAD+S[id]);if(!a||!b)return PR[id]=null;const p=gl.createProgram();gl.attachShader(p,a);gl.attachShader(p,b);gl.bindAttribLocation(p,0,'p');gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))return PR[id]=null;p.u={};['uRes','uT','uA','uB'].forEach(k=>p.u[k]=gl.getUniformLocation(p,k));return PR[id]=p}
  const SC={sfire:1,candle:1,dawn:.75,storm:.75,aurora:.85,snowfx:.85,fogfx:.5,rainsea:.85};
  function draw(x,id,w,h,dpr,t,a,b){if(!S[id]||!init())return false;const p=prog(id);if(!p)return false;
    const k=Math.min(dpr,2)*(SC[id]||1),W=Math.round(w*k),H=Math.round(h*k);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
    gl.viewport(0,0,W,H);gl.useProgram(p);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
    gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform2f(p.u.uRes,W,H);gl.uniform1f(p.u.uT,t%3600);gl.uniform1f(p.u.uA,a);gl.uniform1f(p.u.uB,b==null?.5:b);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
    x.drawImage(cv,0,0,w,h);return true}
  return {draw,has:id=>!!S[id]&&!/fx$|^rainsea$/.test(id),canvas:()=>cv}})();

/* けしきごとの調整バー（雨の量・波紋の量など） */
const SCTL={fire:[['a','火の強さ',.55]],candle:[['a','炎のゆらぎ',.4]],storm:[['a','雷の多さ',.45]],aurora:[['a','オーロラの強さ',.55]],snow:[['a','雪の量',0]],forest:[['a','霧の濃さ',.3]],rain:[['a','波の高さ',.3]]};
const CTLV=(k,c)=>{try{const v=localStorage.getItem('ctl_'+k+'_'+c);if(v!=null)return +v;if(k==='glass'&&c==='rain'){const o=localStorage.getItem('rainAmt');if(o!=null)return +o}}catch(e){}const d=(SCTL[k]||[]).find(x=>x[0]===c);return d?d[2]:.5};
const CTLC={};const ctlGet=(k,c)=>{const id=k+'_'+c;if(!(id in CTLC))CTLC[id]=CTLV(k,c);return CTLC[id]};
const ctlSet=(k,c,v)=>{CTLC[k+'_'+c]=v;try{localStorage.setItem('ctl_'+k+'_'+c,v)}catch(e){}};window.SCTL=SCTL;window.SFX=SFX;window.ctlGet=ctlGet;window.ctlSet=ctlSet;

const PH={
 deep:{fx:[{t:'rays',u:.5,v:.06,n:6,a0:-.45,a1:.45,len:.9,wd:.05,al:.10,c:'170,210,255'},{t:'caustic',b:[.15,0,.85,.22],n:10,al:.10,c:'190,225,255'},{t:'bubbles',b:[0,.15,1,1],n:26},{t:'dust',b:[0,.2,1,.95],n:40,al:.5,c:'170,210,255'}]},
 aqua:{img:'scn/lp_aqua_d.webp?v=1',fx:[{t:'rays',u:.31,v:.07,n:4,a0:-.12,a1:.18,len:.75,wd:.06,al:.07,c:'150,230,220'},{t:'dust',b:[.15,.12,.62,.7],n:46,al:.55,c:'190,240,230'},{t:'caustic',b:[0,.74,1,1],n:16,al:.12,c:'170,240,230'},{t:'sil3d',fb:{t:'fish3',max:4,rate:.1,v0:.28,v1:.66,s:.17,bt:[.32,.1,.1],bb:[.37,.24,.75]}},{t:'bubbles',b:[.2,.3,.6,.62],n:8}]},
 train:{sway:1.1,warm:1,mask:1,fx:[{t:'scroll',m:1,b:[.17,.24,.86,.52],layers:[{src:'scn/lp_train_far.webp',y:.235,h:.3,sp:.025}]},{t:'glow',u:.07,v:.0,r:.28,al:.10,c:'255,210,150',fl:0},{t:'glow',u:.92,v:.0,r:.28,al:.10,c:'255,210,150',fl:0}]},
 bedrain:{mask:1,fx:[{t:'bolt',m:1,b:[.13,.03,.88,.42],end:.8,gap:[25,38],fl:.28},{t:'streaks',m:1,b:[.13,.03,.88,.43],n:60,al:.07,c:'190,230,225'},{t:'drops',m:1,b:[[.13,.03,.88,.43]],n:520,run:.3,c:'185,225,220',sz:.17}]},
 hearth:{warm:1,fx:[{t:'flame',u:.5,v:.7,s:.3,wd:.95,rate:650,al:.3,emb:3,gl:1.6},{t:'glow',u:.5,v:.62,r:.7,al:.12,c:'255,140,60',fl:1}]},
 cafe:{warm:1,mask:1,fx:[{t:'bokeh',m:1,al:.22,pts:[[.2,.33,.03,'255,190,110'],[.39,.29,.025,'255,200,130'],[.6,.42,.03,'230,170,255'],[.75,.2,.02,'255,210,150'],[.52,.47,.025,'255,170,100']]},{t:'drops',m:1,b:[[.08,.03,.83,.68]],n:520,run:.3,c:'230,200,170',sz:.18},{t:'glow',u:.74,v:.645,r:.12,al:.30,c:'255,190,110',fl:1},{t:'steam',u:.83,v:.645,rate:2.5,L:3.5,al:.10,c:'255,240,225',s:.025,hh:.07}]},
 searoom:{warm:1,fx:[{t:'glints',b:[.46,.42,.95,.6],cu:.72,w0:.03,w1:.2,n:130,al:.75,c:'255,235,190'},{t:'glow',u:.25,v:.31,r:.22,al:.22,c:'255,190,110',fl:1},{t:'glow',u:.205,v:.675,r:.18,al:.25,c:'255,180,100',fl:1},{t:'steam',u:.55,v:.7,rate:2,L:3.5,al:.08,c:'255,240,225',s:.02,hh:.06}]},
 fogwin:{fx:[{t:'bokeh',al:.28,pts:[[.17,.39,.05,'255,170,90'],[.28,.44,.04,'255,150,80'],[.25,.52,.035,'255,160,90'],[.83,.46,.05,'170,210,255']]},{t:'fogwin',b:[.06,.02,.94,1.04],n:7,rate:.2}]},
 drive:{mask:1,img:'scn/lp_drive.webp?v=4',fx:[{t:'pulse',gap:[4,9],dur:2.2,u:.45,v:.0,du:-.2,r:.9,al:.16,c:'255,195,130'},{t:'wiper2',on:'rain',mask:'ws',p:[1.32,.593],sy:.8,r0:.25,r1:.6,a0:Math.PI+.05,a1:Math.PI*1.74,durL:2.0,gapL:3.5,durH:1.2,gapH:.25,b:[.47,.09,1,.6],nL:160,nH:420},{t:'drops',m:1,on:'light',b:[[0,.13,.5,.66]],n:340,run:.35,c:'235,230,240',sz:.3,wx:-1.1},{t:'drops',m:1,on:'heavy',b:[[0,.13,.5,.66]],n:1000,run:.65,c:'235,230,240',sz:.45,wx:-1.8}]},
 riverfire:{warm:1,fx:[{t:'flame',u:.357,v:.345,s:.24,wd:.8,rate:520,al:.3,emb:4,gl:1.4},{t:'smoke',u:.357,v:.24,rate:1.2,L:5,al:.05,c:'200,200,200',s:.045,hh:.22},{t:'glow',u:.729,v:.215,r:.17,al:.25,c:'255,190,110',fl:1},{t:'glints',b:[.07,.6,.64,.86],cu:.36,w0:.1,w1:.4,n:90,al:.6,c:'255,150,70'},{t:'dust',b:[0,.4,1,.98],n:30,al:.35,c:'190,220,200'}]}};
function sceneDraw(cv,now){const dpr=Math.min(2,window.devicePixelRatio||1),w=cv.clientWidth,h=cv.clientHeight;if(!w||!h)return;
  if(cv.width!==Math.round(w*dpr)||cv.height!==Math.round(h*dpr)){cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);cv._c=null;cv._gp=null}
  const x=cv.getContext('2d');x.setTransform(dpr,0,0,dpr,0,0);const id=cv.dataset.sc,R=Math.random;
  let S=cv._s;if(!S||S.id!==id){S=cv._s={id,last:now,p:[],q:[],e:[],m:null};cv._c=null;
    if(id==='rain')for(let i=0;i<34;i++)S.p.push({x:R()*1.1,y:R(),l:.03+R()*.05,v:.9+R()*.6,g:R(),a:.1+R()*.25});
    if(id==='snow'){for(let i=0;i<150;i++){const z=R();S.p.push({x:R(),y:R(),z,v:.02+z*.06,ph:R()*9})}for(let i=0;i<24;i++)S.q.push({x:R(),y:.68+R()*.32,ph:R()*9,f:.5+R()*2})}
    if(id==='moon'){for(let i=0;i<170;i++)S.p.push({x:R(),y:R(),s:.3+R()*1.1,ph:R()*9,f:.4+R()*1.6});const ys=[.6,.8,.12];for(let i=0;i<3;i++)S.q.push({x:[.15,.75,.9][i],y:ys[i],sc:.55+R()*.25,v:.008+R()*.008,seed:i*13+5})}
    if(id==='meteor'||id==='plane'||id==='lunar')for(let i=0;i<(id==='meteor'?200:240);i++)S.p.push({x:R(),y:R()*(id==='lunar'?.66:id==='meteor'?.78:1),s:.3+R()*1.2,ph:R()*9,f:.4+R()*1.8,z:.2+R()*.8});
    if(id==='forest'){for(let i=0;i<50;i++)S.p.push({x:R(),y:R()*.32,s:.4+R()*.9,ph:R()*9})}if(id==='forest')for(let i=0;i<16;i++)S.q.push({x:R(),y:.55+R()*.4,ph:R()*9,vx:(R()-.5)*.01,vy:(R()-.5)*.006,f:.6+R()*.8});
    if(id==='stream'){for(let i=0;i<120;i++)S.p.push({u:R(),v:R(),l:.3+R()*.7,sp:.05+R()*.05,a:.3+R()*.6,ph:R()*9});for(let i=0;i<10;i++)S.q.push({x:R(),y:.45+R()*.4,ph:R()*9})}}
  const dt=Math.min(.05,(now-S.last)/1000),t=now/1000;S.last=now;
  x.globalCompositeOperation='source-over';x.globalAlpha=1;let warm=false;

  if(id==='fire'){warm=true;const im=fimg('scn/firebase.webp');let M={X:u=>w*u,Y:v=>h*v,s:1,dw:w};
    if(im){const s=Math.max(w/im.naturalWidth,h/im.naturalHeight),dw=im.naturalWidth*s,dh=im.naturalHeight*s;let ox=w/2-.5*dw,oy=h*.62-.62*dh;oy=Math.min(0,Math.max(h-dh,oy));x.drawImage(im,ox,oy,dw,dh);M={X:u=>ox+u*dw,Y:v=>oy+v*dh,s,dw}}else{x.fillStyle='#050305';x.fillRect(0,0,w,h)}
    const cx=M.X(.5),by=M.Y(.675),FK=Math.min(1.35,.3+ctlGet('fire','a')/.55*.7),sc=Math.min(w*.9,h*.55)*.98*(.45+.55*FK),fl=(.93+.07*Math.sin(t*2.3)*Math.sin(t*1.4+1))*Math.min(1.5,.5+.5*FK);
    x.globalCompositeOperation='lighter';
    x.save();x.translate(cx,by+sc*.12);x.scale(1,.28);x.fillStyle=rg(x,0,0,sc*1.4,[[0,`rgba(255,90,30,${.22*fl})`],[.5,`rgba(180,50,15,${.1*fl})`],[1,'rgba(0,0,0,0)']]);x.beginPath();x.arc(0,0,sc*1.4,0,7);x.fill();x.restore();
    x.fillStyle=rg(x,cx,by-sc*.1,sc*1.1*fl,[[0,'rgba(255,130,50,.24)'],[.4,'rgba(170,60,20,.1)'],[1,'rgba(0,0,0,0)']]);x.fillRect(0,0,w,h);
    const n=Math.round(dt*460*FK);for(let i=0;i<n;i++){const u=(R()+R()+R())/3-.5;S.p.push({x:cx+u*sc*.46,y:by+sc*.02,vx:-u*sc*.17+(R()-.5)*sc*.02,vy:-(sc*(.5+R()*.45))*(.75+.25*FK),l:0,L:(.95+R()*.7)*(.55+.45*FK),s:sc*(.08+R()*.08)})}
    S.p=S.p.filter(p=>p.l<p.L);S.p.forEach(p=>{p.l+=dt;const k=p.l/p.L;p.vx+=(cx-p.x)*dt*.8+Math.sin(t*1.6+p.y*.02)*sc*.004;p.x+=p.vx*dt;p.y+=p.vy*dt*(1-k*.3);const ci=Math.min(4,Math.floor(k*5)),s=p.s*(.75+.5*Math.min(1,k*4))*(1-k*.75);x.globalAlpha=Math.min(1,k*4)*(1-k)*.25;x.drawImage(tint(FIRE_COL[ci]),p.x-s,p.y-s,s*2,s*2)});x.globalAlpha=1;
    x.fillStyle=rg(x,cx,by-sc*.02,sc*.4,[[0,`rgba(255,170,80,${.28*fl})`],[1,'rgba(0,0,0,0)']]);x.fillRect(0,0,w,h);
    if(R()<dt*5*FK)S.e.push({x:cx+(R()-.5)*sc*.3,y:by-sc*.35,vx:(R()-.5)*sc*.06,vy:-sc*(.12+R()*.15),l:0,L:3+R()*3,ph:R()*9});
    S.e=S.e.filter(p=>p.l<p.L);S.e.forEach(p=>{p.l+=dt;p.x+=(p.vx+Math.sin(t*.7+p.ph)*sc*.05)*dt;p.y+=p.vy*dt;x.globalAlpha=Math.max(0,1-p.l/p.L)*(.6+.4*Math.sin(t*2+p.ph));x.drawImage(tint('rgb(255,170,80)'),p.x-2,p.y-2,4,4)});x.globalAlpha=1;x.globalCompositeOperation='source-over'}
  else if(id==='moon'){const mx=w*.5,my=h*.3,mr=Math.min(w,h)*.11;
    x.fillStyle=lg(x,0,h,[[0,'#04060c'],[.6,'#070b16'],[1,'#0b1120']]);x.fillRect(0,0,w,h);
    x.globalCompositeOperation='lighter';S.p.forEach(p=>{const d=Math.hypot(p.x*w-mx,p.y*h-my);if(d<mr*2.5)return;x.globalAlpha=(.2+.5*Math.abs(Math.sin(t*p.f+p.ph)))*Math.min(1,d/(mr*6));x.fillStyle='#fff';x.beginPath();x.arc(p.x*w,p.y*h,p.s*.55,0,7);x.fill()});x.globalAlpha=1;
    const pul=.96+.04*Math.sin(t*.4);x.fillStyle=rg(x,mx,my,mr*9,[[0,`rgba(200,210,235,${.2*pul})`],[.12,'rgba(150,165,205,.09)'],[.4,'rgba(60,70,100,.035)'],[1,'rgba(0,0,0,0)']]);x.fillRect(0,0,w,h);
    x.fillStyle=rg(x,mx,my,mr*1.7,[[0,'rgba(255,255,245,.3)'],[1,'rgba(0,0,0,0)']]);x.fillRect(0,0,w,h);x.globalCompositeOperation='source-over';
    const mn=cache(cv,'moon3',(y,W,H)=>moonTex(y,mx,my,mr));
    x.drawImage(mn,0,0,w,h);
    const PCS=[600,380,620];
    S.q.forEach((c,ci)=>{c.x+=c.v*dt*.5;const CI=fimg('scn/cloud'+(ci%3)+'.webp'),pw=PCS[ci%3];const cw=Math.round(w*c.sc*1.25*(pw/560)),ch=CI?cw*CI.naturalHeight/pw:0;if(c.x*w-cw/2>w)c.x=-(cw/2)/w-.02;
      const px=c.x*w-cw/2,py=c.y*h-ch*.6;const ov=Math.max(0,1-Math.abs(c.y*h-my)/(mr*2.2))*Math.max(0,1-Math.abs(c.x*w-mx)/(cw*.5));
      if(CI){x.globalAlpha=.75-ov*.45;x.drawImage(CI,px,py,cw,ch)}});x.globalAlpha=1}
  else if(id==='rain'){const mx=w*.62,my=h*.13,mr=Math.min(w,h)*.045,gy=h*.5;
    const bg=cache(cv,'rbg4',(y,W,H)=>{y.fillStyle=lg(y,0,H,[[0,'#020307'],[.45,'#060a12'],[.5,'#0b1118'],[1,'#03070a']]);y.fillRect(0,0,W,H);
      y.fillStyle=rg(y,mx,my,H*.35,[[0,'rgba(170,185,220,.14)'],[.3,'rgba(110,125,170,.04)'],[1,'rgba(0,0,0,0)']]);y.fillRect(0,0,W,H);
      moonTex(y,mx,my,mr);
      y.fillStyle=lg(y,gy,H,[[0,'#0d1a1e'],[.3,'#08121a'],[1,'#03080c']]);y.fillRect(0,gy,W,H-gy);
      const r=mkR(21);for(let i=0;i<900;i++){const k=Math.pow(r(),1.6),yy=gy+k*(H-gy),ww=(4+k*60)*(.4+r()),xx=r()*W;y.fillStyle=r()<.5?`rgba(0,0,0,${.15+r()*.2})`:`rgba(120,160,170,${.03+r()*.04})`;y.beginPath();y.ellipse(xx,yy,ww,.5+k*1.8,0,0,7);y.fill()}
      fogBand(y,W,H,gy,H*.02,'rgba(120,150,170,.12)')});
    x.drawImage(bg,0,0,w,h);const SEA=SFX.draw(x,'rainsea',w,h,dpr,t,ctlGet('rain','a'));
    {const dr=S._wd||[];S._wd=[];GLFX.water(x,S,'w',SEA?SFX.canvas():bg,[0,gy/h,1,(h-gy)/h],[0,gy,w,h-gy],{rate:16,amp:2.2,disp:.05,spec:.55,pw:14,light:[0,-.75,.66],sc:'150,175,200',rad:1.6,damp:.984,dyn:SEA?1:0,far:1},dt,t,dpr,dr)}
    if(!SEA){    if(!S.gl){S.gl=[];for(let i=0;i<520;i++){const k=Math.pow(Math.random(),.8);let g=0;for(let j=0;j<3;j++)g+=Math.random()-.5;S.gl.push({k,g:g/1.5,ph:Math.random()*9,f:1.5+Math.random()*4,s:.5+Math.random()})}}
    x.globalCompositeOperation='lighter';
    x.save();x.translate(mx,gy+(h-gy)*.4);x.scale(1,(h-gy)*.6/(mr*4));x.fillStyle=rg(x,0,0,mr*4,[[0,'rgba(140,190,200,.06)'],[1,'rgba(0,0,0,0)']]);x.beginPath();x.arc(0,0,mr*4,0,7);x.fill();x.restore();
    S.gl.forEach(p=>{const yy=gy+2+p.k*p.k*(h-gy),spread=mr*(.8+p.k*7),xx=mx+p.g*spread+Math.sin(t*.7+p.ph)*p.k*3,tw=Math.max(0,Math.sin(t*p.f+p.ph)),a=tw*tw*(.95-p.k*.35);if(a<.04)return;
      const sz=(.5+p.k*1.5)*p.s;x.fillStyle=`rgba(${215+p.k*20|0},245,250,${a})`;x.beginPath();x.ellipse(xx,yy,sz*1.8,sz*.55,0,0,7);x.fill();if(a>.7&&p.k>.4){x.globalAlpha=a*.5;x.drawImage(sprite(),xx-sz*3,yy-sz*3,sz*6,sz*6);x.globalAlpha=1}});
}
    x.globalCompositeOperation='source-over';x.lineCap='round';
    S.p.forEach(p=>{p.y+=p.v*dt;const yy=p.y*h,tgt=gy+Math.pow(p.g,1.3)*(h-gy);
      if(yy>=tgt){if(R()<.7)S.q.push({x:p.x*w-p.l*h*.08,y:tgt,r:0,a:.7});if(S._wd&&R()<.5)S._wd.push([(p.x*w-p.l*h*.08)/w,(tgt-gy)/(h-gy)]);p.y=-R()*.3;p.x=R()*1.1;p.g=R();return}
      x.strokeStyle=`rgba(190,205,235,${p.a*.55})`;x.lineWidth=.7;x.beginPath();x.moveTo(p.x*w,yy);x.lineTo(p.x*w-p.l*h*.08,yy+p.l*h*.8);x.stroke()});
    S.q=S.q.filter(q=>q.a>0);S.q.forEach(q=>{q.r+=dt*16;q.a-=dt*.6;const k=(q.y-gy)/(h-gy),rr=q.r*(.15+k*1.4);if(k<.12)return;x.strokeStyle=`rgba(190,215,225,${Math.max(0,q.a)*.25*Math.min(1,(k-.12)*2)})`;x.lineWidth=.7;x.beginPath();x.ellipse(q.x,q.y,rr,rr*.2,0,0,7);x.stroke()})}
  else if(id==='snow'){const bg=cache(cv,'sbg3',(y,W,H)=>{y.fillStyle=lg(y,0,H,[[0,'#020308'],[.45,'#060a14'],[.6,'#0d1424'],[1,'#0a0f1c']]);y.fillRect(0,0,W,H);
      const hz=H*.6,r=mkR(13);y.fillStyle=rg(y,W*.5,hz,W*.8,[[0,'rgba(140,155,190,.12)'],[1,'rgba(0,0,0,0)']]);y.fillRect(0,0,W,H);
      const pts=[];for(let i=0;i<=8;i++)pts.push([W*i/8,hz+H*(r()*.02-(i%4===1?.012:0))]);
      const g=y.createLinearGradient(0,hz-H*.03,0,H);g.addColorStop(0,'#8492b0');g.addColorStop(.25,'#9aa7c4');g.addColorStop(.7,'#7c8aab');g.addColorStop(1,'#5f6c8c');y.fillStyle=g;y.beginPath();y.moveTo(0,H);y.lineTo(pts[0][0],pts[0][1]);for(let i=1;i<pts.length;i++){const p=pts[i-1],q=pts[i];y.quadraticCurveTo(p[0],p[1],(p[0]+q[0])/2,(p[1]+q[1])/2)}y.lineTo(W,pts[8][1]);y.lineTo(W,H);y.fill();
      y.save();y.clip();
      for(let i=0;i<150;i++){const k=Math.pow(r(),1.4),yy=hz+H*.01+k*(H-hz),s=(14+k*110)*(.5+r()),xx=r()*W;
        y.fillStyle=rg(y,xx+s*.25,yy+s*.12,s,[[0,'rgba(40,52,85,.22)'],[1,'rgba(40,52,85,0)']]);y.beginPath();y.ellipse(xx+s*.25,yy+s*.06,s,s*.14,0,0,7);y.fill();
        y.fillStyle=rg(y,xx-s*.2,yy-s*.08,s*.9,[[0,'rgba(200,212,235,.18)'],[1,'rgba(200,212,235,0)']]);y.beginPath();y.ellipse(xx-s*.2,yy-s*.04,s*.9,s*.12,0,0,7);y.fill()}
      for(let i=0;i<900;i++){y.fillStyle=`rgba(230,238,255,${r()*.09})`;y.fillRect(r()*W,hz+r()*(H-hz),1,1)}y.restore();
      y.fillStyle=lg(y,hz-H*.05,hz+H*.02,[[0,'rgba(0,0,0,0)'],[1,'rgba(120,135,170,.15)']]);y.fillRect(0,hz-H*.05,W,H*.07)});
    x.drawImage(bg,0,0,w,h);x.globalCompositeOperation='lighter';
    S.q.forEach(q=>{const a=Math.max(0,Math.sin(t*q.f+q.ph))**10;if(a<.02)return;x.globalAlpha=a*.6;x.drawImage(sprite(),q.x*w-1.5,q.y*h-1.5,3,3)});
    const sp=sprite(),SA=ctlGet('snow','a');while(S.p.length<600){const z=R();S.p.push({x:R(),y:R(),z,v:.02+z*.06,ph:R()*9})}const SN=150+Math.round(SA*450);S.p.forEach((p,pi)=>{if(pi>=SN)return;p.y+=p.v*dt;p.x+=(Math.sin(t*.5+p.ph)*.015+.004)*dt*(.4+p.z);if(p.y>1.03){p.y=-.03;p.x=R()}if(p.x>1.02)p.x=-.02;const s=1.1+p.z*p.z*3.6;x.globalAlpha=.25+p.z*.5;x.drawImage(sp,p.x*w-s/2,p.y*h-s/2,s,s)});x.globalAlpha=1;x.globalCompositeOperation='source-over'}

  else if(id==='stream'){const mx=w*.68,my=h*.12,vy=h*.48;
    const bg=cache(cv,'stbg3',(y,W,H)=>{y.fillStyle=lg(y,0,H,[[0,'#03070a'],[.4,'#071216'],[.5,'#08151a'],[1,'#020507']]);y.fillRect(0,0,W,H);
      y.fillStyle=rg(y,mx,my,H*.5,[[0,'rgba(170,200,230,.32)'],[.25,'rgba(80,120,160,.12)'],[1,'rgba(0,0,0,0)']]);y.fillRect(0,0,W,H);
      y.save();y.globalCompositeOperation='lighter';const sh=y.createLinearGradient(mx,my,mx-W*.1,vy);sh.addColorStop(0,'rgba(170,200,230,.16)');sh.addColorStop(1,'rgba(170,200,230,0)');y.fillStyle=sh;y.beginPath();y.moveTo(mx-W*.03,my);y.lineTo(mx+W*.03,my);y.lineTo(mx+W*.02,vy);y.lineTo(mx-W*.2,vy);y.fill();y.restore();
      y.fillStyle='rgba(250,250,240,.95)';y.beginPath();y.arc(mx,my,Math.min(W,H)*.035,0,7);y.fill();
      firRow(y,W,H,vy/H,'#0b1a16',H*.18,H*.32,61,.8);
      y.fillStyle='#040a09';[[-1],[1]].forEach(([d])=>{for(let i=0;i<3;i++){const tx=W*(.5+d*(.32+i*.1)),th=H*(.55+i*.15);y.fillRect(tx-3-i*2,0,6+i*4,th)}
        y.beginPath();y.moveTo(d<0?0:W,0);for(let k=0;k<=10;k++){const xx=W*(.5+d*(.5-k*.04)),yy=H*(.05+k*.03+Math.sin(k*2.3)*.02);y.lineTo(xx,yy)}y.lineTo(d<0?0:W,H*.4);y.fill()});
      const water=()=>{y.beginPath();y.moveTo(W*.45,vy);y.lineTo(W*.56,vy);y.bezierCurveTo(W*.7,H*.62,W*.95,H*.8,W*1.1,H);y.lineTo(-W*.1,H);y.bezierCurveTo(W*.05,H*.8,W*.3,H*.62,W*.45,vy);y.closePath()};
      y.fillStyle=lg(y,vy,H,[[0,'#1a3040'],[.25,'#0d1c28'],[1,'#050c12']]);water();y.fill();
      const r=mkR(31);[[-1],[1]].forEach(([d])=>{const g=y.createLinearGradient(0,vy,0,H);g.addColorStop(0,'#0f2418');g.addColorStop(1,'#030806');y.fillStyle=g;y.beginPath();y.moveTo(W*(.5+d*.07),vy);y.bezierCurveTo(W*(.5+d*.22),H*.6,W*(.5+d*.45),H*.78,W*(.5+d*.62),H);y.lineTo(d<0?0:W,H);y.lineTo(d<0?0:W,vy-H*.02);y.fill();
        for(let i=0;i<140;i++){const k=r(),bx=W*(.5+d*(.1+.42*k*k+r()*.2)),by=vy+(H-vy)*k*.95,gh=(8+k*55)*(.5+r());y.strokeStyle=`rgba(${60+r()*60|0},${110+r()*70|0},${60+r()*40|0},${.25+r()*.35})`;y.lineWidth=.8+k*1.2;y.beginPath();y.moveTo(bx,by);y.quadraticCurveTo(bx+d*gh*.2,by-gh*.6,bx+d*gh*(.3+r()*.4),by-gh);y.stroke()}});
      for(let i=0;i<9;i++){const k=.2+r()*.75,side=r()<.5?-1:1,cx2=W*(.5+side*(.04+.32*k*k)*r()),cy2=vy+(H-vy)*k,s=W*(.008+.035*k);y.fillStyle=rg(y,cx2-s*.3,cy2-s*.4,s*1.3,[[0,'#2a3438'],[1,'#05090b']]);y.beginPath();y.ellipse(cx2,cy2,s,s*.5,0,0,7);y.fill();y.fillStyle='rgba(200,220,240,.18)';y.beginPath();y.ellipse(cx2-s*.2,cy2-s*.28,s*.4,s*.08,0,0,7);y.fill()}
      fogBand(y,W,H,vy,H*.04,'rgba(150,180,200,.14)')});
    x.drawImage(bg,0,0,w,h);x.globalCompositeOperation='lighter';
    S.p.forEach(p=>{p.v+=p.sp*dt*(.4+p.v*1.2);if(p.v>1){p.v=0;p.u=R()}const k=p.v,yy=vy+(h-vy)*k,half=w*(.06+.5*k*k),pathX=w*(.6-.12*k),xx=pathX+(p.u-.5)*half*(.5+.5*Math.abs(Math.sin(p.ph)))*1.6,near=Math.max(0,1-Math.abs(xx-pathX)/(half*.9)),ww=(2+k*k*26)*p.l;
      const a=p.a*(.25+near*.75)*Math.min(1,(1-k)*5)*(.55+.45*Math.sin(t*3+p.ph));if(a<.02)return;x.fillStyle=`rgba(225,235,245,${a})`;x.beginPath();x.ellipse(xx+Math.sin(t*2+p.ph)*k*4,yy,ww/2,.6+k*1.4,0,0,7);x.fill()});
    S.q.forEach(q=>{x.globalAlpha=Math.max(0,Math.sin(t*1.1+q.ph*3))*.5;x.drawImage(tint('rgb(210,255,170)'),q.x*w-3,q.y*h-3,6,6)});x.globalAlpha=1}

  else if(id==='plane'){x.fillStyle='#050506';x.fillRect(0,0,w,h);
    const m=Math.min(w,h)*.05,wx=m,wy=m*1.4,ww=w-m*2,wh=h-m*2.8,rr=Math.min(ww,wh)*.42;
    x.save();x.beginPath();x.roundRect(wx,wy,ww,wh,rr);x.clip();x.fillStyle='#010102';x.fillRect(wx,wy,ww,wh);
    x.globalCompositeOperation='lighter';S.p.forEach(p=>{p.x-=dt*.004*p.z;if(p.x<0)p.x+=1;const a=(.45+.55*Math.abs(Math.sin(t*p.f+p.ph)))*p.z,sx=wx+p.x*ww,sy=wy+p.y*wh;x.globalAlpha=a;x.fillStyle='#f2f5ff';x.beginPath();x.arc(sx,sy,p.s*.75,0,7);x.fill();if(p.s>1.2){x.globalAlpha=a*.6;x.drawImage(tint('rgb(190,210,255)'),sx-5,sy-5,10,10)}});x.globalAlpha=1;x.globalCompositeOperation='source-over';
    const wim=fimg('scn/wing.webp');if(wim){const s=Math.max(ww/wim.naturalWidth,wh/wim.naturalHeight)*1.02,dw=wim.naturalWidth*s,dh=wim.naturalHeight*s,ox=wx+ww-dw*1.0+dw*.02,oy=wy+wh*.5-dh*.45+Math.sin(t*.6)*wh*.002;x.drawImage(wim,ox,oy,dw,dh);S.wl=[ox+dw*.305,oy+dh*.378]}
    const blink=(t%1.6)<.1,[nx,ny]=S.wl||[wx+ww*.3,wy+wh*.38];x.globalCompositeOperation='lighter';x.globalAlpha=.6+.4*Math.sin(t*2);x.drawImage(tint('rgb(255,50,40)'),nx-8,ny-8,16,16);if(blink){x.globalAlpha=1;x.drawImage(tint('rgb(255,255,255)'),nx-14,ny-14,28,28)}x.globalAlpha=1;x.globalCompositeOperation='source-over';
    x.restore();
    x.fillStyle='#040405';x.beginPath();x.rect(0,0,w,h);x.roundRect(wx,wy,ww,wh,rr);x.fill('evenodd');
    x.lineWidth=2;x.strokeStyle='rgba(70,72,80,.45)';x.beginPath();x.roundRect(wx-1,wy-1,ww+2,wh+2,rr+1);x.stroke();
    x.lineWidth=m*.6;x.strokeStyle='rgba(20,21,25,.9)';x.beginPath();x.roundRect(wx-m*.5,wy-m*.5,ww+m,wh+m,rr+m*.5);x.stroke()}
  else if(id==='lunar'){const bg=cache(cv,'lun4',(y,W,H)=>{y.fillStyle=lg(y,0,H,[[0,'#010205'],[.7,'#03050c'],[1,'#050811']]);y.fillRect(0,0,W,H);const r=mkR(7);
      for(let i=0;i<5;i++){const cx=r()*W,cy=r()*H*.7,s=W*(.3+r()*.4);y.fillStyle=rg(y,cx,cy,s,[[0,'rgba(30,45,90,.10)'],[1,'rgba(0,0,0,0)']]);y.fillRect(cx-s,cy-s,s*2,s*2)}
      const lim=fimg('scn/lunar.webp');if(lim){const s=H*.3/lim.naturalHeight,dw=Math.max(W,lim.naturalWidth*s),dh=dw/lim.naturalWidth*lim.naturalHeight;y.drawImage(lim,(W-dw)/2,H-H*.3-(dh-H*.3)*0,dw,dh);y.fillStyle=lg(y,H-dh,H-dh*.7,[[0,'rgba(1,2,5,.0)'],[1,'rgba(1,2,5,0)']]);}});
    x.drawImage(bg,0,0,w,h);x.globalCompositeOperation='lighter';S.p.forEach(p=>{x.globalAlpha=.3+.6*Math.abs(Math.sin(t*p.f*.5+p.ph));x.fillStyle='#fff';x.beginPath();x.arc(p.x*w,p.y*h,p.s*.6,0,7);x.fill()});x.globalAlpha=1;
    if(!S.m&&R()<dt*.12)S.m={x:.3+R()*.65,y:R()*.3,vx:-(.4+R()*.3),vy:.08+R()*.1,l:0};
    if(S.m){const m=S.m;m.l+=dt;m.x+=m.vx*dt*.8;m.y+=m.vy*dt*.8;const hx=m.x*w,hy=m.y*h,al=Math.max(0,1-m.l/1.1)*Math.max(0,Math.min(1,(h*.66-hy)/(h*.06)));const g=x.createLinearGradient(hx,hy,hx-m.vx*w*.12,hy-m.vy*h*.12);g.addColorStop(0,`rgba(255,255,255,${al*.8})`);g.addColorStop(1,'rgba(160,190,255,0)');x.strokeStyle=g;x.lineWidth=1.2;x.beginPath();x.moveTo(hx,hy);x.lineTo(hx-m.vx*w*.12,hy-m.vy*h*.12);x.stroke();if(m.l>1.2)S.m=null}}
  else if(id==='meteor'){const bg=cache(cv,'mtbg3',(y,W,H)=>{y.fillStyle=lg(y,0,H,[[0,'#010205'],[.7,'#03050e'],[.9,'#070b1c'],[1,'#03050c']]);y.fillRect(0,0,W,H);
      fogBand(y,W,H,H*.945,H*.022,'rgba(120,140,200,.12)');ridge(y,W,H,.955,.025,'#060a18','#03050c',9,5)});
    x.drawImage(bg,0,0,w,h);
    x.globalCompositeOperation='lighter';S.p.forEach(p=>{x.globalAlpha=.3+.55*Math.abs(Math.sin(t*p.f+p.ph));x.fillStyle='#fff';x.beginPath();x.arc(p.x*w,p.y*h,p.s*.65,0,7);x.fill()});x.globalAlpha=1;
    if(!S.m&&R()<dt*.45)S.m={x:.35+R()*.6,y:R()*.35,vx:-(.5+R()*.4),vy:.22+R()*.2,l:0};
    if(S.m){const m=S.m;m.l+=dt;m.x+=m.vx*dt*.9;m.y+=m.vy*dt*.9;const L=.16,hx=m.x*w,hy=m.y*h,tx=(m.x-m.vx*L)*w,ty=(m.y-m.vy*L)*h,al=Math.max(0,1-m.l/1.1);
      const g=x.createLinearGradient(hx,hy,tx,ty);g.addColorStop(0,`rgba(255,255,255,${al})`);g.addColorStop(1,'rgba(160,190,255,0)');x.strokeStyle=g;x.lineWidth=1.6;x.lineCap='round';x.beginPath();x.moveTo(hx,hy);x.lineTo(tx,ty);x.stroke();
      x.globalAlpha=al;x.drawImage(sprite(),hx-6,hy-6,12,12);x.globalAlpha=1;if(m.l>1.2)S.m=null}}

  else if(id==='forest'){const bg=cache(cv,'fobg5',(y,W,H)=>{const im=fimg('scn/forest.webp');if(im){const s=Math.max(W/im.naturalWidth,H/im.naturalHeight),dw=im.naturalWidth*s,dh=im.naturalHeight*s;y.drawImage(im,(W-dw)/2,Math.min(0,Math.max(H-dh,H*.55-.55*dh)),dw,dh)}else{y.fillStyle='#071512';y.fillRect(0,0,W,H)}
      const mx=W*.72,my=H*.13,mr=Math.min(W,H)*.045;y.save();y.globalCompositeOperation='lighter';y.fillStyle=rg(y,mx,my,H*.4,[[0,'rgba(200,225,210,.16)'],[1,'rgba(0,0,0,0)']]);y.fillRect(0,0,W,H);y.restore();moonTex(y,mx,my,mr);
      y.fillStyle='rgba(0,0,0,.18)';y.fillRect(0,0,W,H)});
    x.drawImage(bg,0,0,w,h);
    x.fillStyle='#fff';S.p.forEach(p=>{x.globalAlpha=.2+.4*Math.abs(Math.sin(t*.8+p.ph));x.beginPath();x.arc(p.x*w,p.y*h,p.s*.5,0,7);x.fill()});x.globalAlpha=1;
    x.globalCompositeOperation='lighter';for(let i=0;i<3;i++){const fx=((t*.012*(i+1)+i*.37)%1.4-.2)*w,fy=h*(.6+i*.08);x.fillStyle=rg(x,fx,fy,w*.45,[[0,'rgba(140,190,165,.08)'],[1,'rgba(0,0,0,0)']]);x.fillRect(0,0,w,h)}
    S.q.forEach(q=>{q.x+=(q.vx+Math.sin(t*.3+q.ph)*.004)*dt;q.y+=(q.vy+Math.cos(t*.25+q.ph)*.003)*dt;if(q.x<-.05)q.x=1.05;if(q.x>1.05)q.x=-.05;if(q.y<.5)q.vy=Math.abs(q.vy);if(q.y>.97)q.vy=-Math.abs(q.vy);
      const a=Math.max(0,Math.sin(t*q.f+q.ph))**2;if(a<.02)return;x.globalAlpha=a;x.drawImage(tint('rgb(215,255,120)'),q.x*w-3,q.y*h-3,6,6);x.globalAlpha=a*.3;x.drawImage(tint('rgb(190,255,110)'),q.x*w-8,q.y*h-8,16,16)});x.globalAlpha=1;x.globalCompositeOperation='source-over';{const FA=ctlGet('forest','a');if(FA>.02)SFX.draw(x,'fogfx',w,h,dpr,t,FA)}}
  else if(id==='sunrise'||id==='tide'||id==='park'){S.np=1;const M=id==='sunrise'?window.SUNRISE:id==='tide'?window.TIDE:window.PARK;let ok=false;
    if(M){try{M.draw(x,w,h,Math.min(dpr,/iPhone|iPad|Android/i.test(navigator.userAgent)?1.25:1.5),t,Math.max(dt,.001));ok=true}catch(e){console.log(e)}}
    if(!ok){x.fillStyle=id==='sunrise'?'#1a2a4a':id==='tide'?'#3a1206':'#3a3a38';x.fillRect(0,0,w,h)}}
  else if(id==='ufo'||id==='senko'){S.np=1;const M=id==='ufo'?window.UFOCAT:window.SENKO;let ok=false;
    if(M){try{ok=M.draw(x,w,h,dpr,t,Math.max(dt,.001))!==false}catch(e){console.log(e)}}
    if(!ok){x.fillStyle='#000';x.fillRect(0,0,w,h)}}
  else if(id==='kingyo'||id==='koi'||id==='aquarium'||id==='touro'){const A=id==='touro'?(typeof TOURO!=='undefined'?TOURO:null):id==='aquarium'?(typeof AQUA2!=='undefined'?AQUA2:null):(typeof AQUA3D!=='undefined'?AQUA3D:null);let ok=false;S.np=1;/* 昼の水辺なので、夜用の暗い縁取りはかけない */
    if(A&&A.ok()){const Q=window.__AQ||(window.__AQ={});if(Q[id]===undefined){try{Q[id]=id==='aquarium'?A.make({base:'fish/'}):id==='touro'?A.make():A.make(id)}catch(e){Q[id]=null}}const o=Q[id];
      if(o){/* 重い端末では描画の細かさを自動で下げる */const q=Q.q||(Q.q={sc:/iPhone|iPad|Android/i.test(navigator.userAgent)?.8:1,fa:0,fn:0});q.fa+=dt;q.fn++;if(q.fn>=40){const av=q.fa/q.fn;q.fa=0;q.fn=0;if(av>1/36&&q.sc>.5)q.sc=Math.max(.5,q.sc*.85);else if(av<1/55&&q.sc<1)q.sc=Math.min(1,q.sc*1.06)}
        try{ok=o.draw(x,w,h,dpr,t,Math.max(dt,.001),q.sc)}catch(e){console.log(e);Q[id]=null}}}
    if(!ok)x.clearRect(0,0,w,h)}
  else if(SFX.has(id)){if(!SFX.draw(x,id,w,h,dpr,t,id==='dawn'?.4:ctlGet(id,'a'))){x.fillStyle='#05070c';x.fillRect(0,0,w,h)}}
  else if(id==='pool'){/* 雨の量・波紋の量は、いま鳴っている雨の音で自動で決める（優しい雨／本降り／水滴） */
    const on=n=>{try{return active.has(window._sid(n))}catch(e){return false}};let tr=.12,tp=.25;
    if(on('水滴')||on('軒先の水滴')){tr=Math.max(tr,.18);tp=Math.max(tp,.38)}if(on('優しい雨')){tr=Math.max(tr,.42);tp=Math.max(tp,.52)}if(on('雨（本降り）')){tr=Math.max(tr,.9);tp=Math.max(tp,.85)}
    const P=S._pa||(S._pa={r:tr,p:tp});const kk=Math.min(1,dt*.8);P.r+=(tr-P.r)*kk;P.p+=(tp-P.p)*kk;
    if(!POOLGL.draw(x,w,h,dpr,t,dt,P.r,P.p)){x.fillStyle=lg(x,0,h,[[0,'#0c3440'],[1,'#04141a']]);x.fillRect(0,0,w,h)}}
  else if(id==='glass'){const im=fimg('scn/lp_glass.webp?v=1');
    const tg=window.__glassRain!=null?window.__glassRain:Math.max(.12,rainFromSounds());GLASS_R=GLASS_R==null?tg:GLASS_R+(tg-GLASS_R)*Math.min(1,dt*.6);
    if(!(im&&im.complete&&im.naturalWidth&&RAINGLASS.draw(x,im,w,h,dpr,t,GLASS_R))){if(im&&im.naturalWidth){const s=Math.max(w/im.naturalWidth,h/im.naturalHeight);x.filter='blur(8px)';x.drawImage(im,(w-im.naturalWidth*s)/2,(h-im.naturalHeight*s)/2,im.naturalWidth*s,im.naturalHeight*s);x.filter='none'}else{x.fillStyle='#0a0c14';x.fillRect(0,0,w,h)}}}
  else if(id==='puddle'){
    /* 水たまりに映る夜空：大きな月と、ぼんやりした桜の枝。底の小石もうっすら見える */
    const bg=cache(cv,'pdl4',(y,W,H)=>{const r=mkR(7);
      y.fillStyle=lg(y,0,H,[[0,'#0f1f28'],[.45,'#12262f'],[1,'#0a161d']]);y.fillRect(0,0,W,H);
      const mx=W*.64,my=H*.27,mr=W*.068;
      y.fillStyle=rg(y,mx,my,W*.95,[[0,'rgba(110,160,185,.30)'],[.35,'rgba(70,115,140,.15)'],[1,'rgba(0,0,0,0)']]);y.fillRect(0,0,W,H);
      /* 桜の枝（水面に映った、ぼけた影）と花のかたまり */
      y.filter='blur('+Math.max(1,W*.008|0)+'px)';y.lineCap='round';
      const br=(x0,y0,a,len,wd,d)=>{if(d>6||len<W*.02)return;const x1=x0+Math.cos(a)*len,y1=y0+Math.sin(a)*len;y.strokeStyle='rgba(3,7,10,.85)';y.lineWidth=wd;y.beginPath();y.moveTo(x0,y0);y.quadraticCurveTo((x0+x1)/2+(r()-.5)*len*.3,(y0+y1)/2+(r()-.5)*len*.3,x1,y1);y.stroke();
        if(d>=3&&r()<.75){y.fillStyle=`rgba(${190+r()*40|0},${140+r()*30|0},${160+r()*30|0},${.08+r()*.10})`;y.beginPath();y.arc(x1,y1,W*(.02+r()*.03),0,7);y.fill()}
        br(x1,y1,a+(r()-.5)*.9,len*(.62+r()*.2),wd*.68,d+1);if(r()<.75)br(x1,y1,a+(r()-.5)*1.4,len*(.5+r()*.2),wd*.6,d+1)};
      br(-W*.05,H*.04,.45,W*.42,W*.035,0);br(-W*.08,H*.40,.12,W*.30,W*.025,1);
      y.filter='none';
      /* 月のまわりのうすい光（月そのものは水面の波でゆらすため、シェーダーで描く） */
      y.save();y.translate(mx,my);y.scale(1,1.6);y.fillStyle=rg(y,0,0,W*.42,[[0,'rgba(255,225,170,.26)'],[.3,'rgba(210,190,160,.10)'],[1,'rgba(0,0,0,0)']]);y.fillRect(-W,-W,W*2,W*2);y.restore();
      /* 底の小石 */
      for(let i=0;i<520;i++){const u=r(),v=.42+r()*.58;y.fillStyle=`rgba(${60+r()*40|0},${55+r()*35|0},${45+r()*30|0},${.04+r()*.07})`;y.beginPath();y.arc(u*W,v*H,W*(.002+r()*.006),0,7);y.fill()}
      const v=y.createRadialGradient(W/2,H/2,H*.2,W/2,H/2,H*.75);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(0,0,0,.62)');y.fillStyle=v;y.fillRect(0,0,W,H)});
    const HV=(()=>{try{return active.has(window._sid('雨（本降り）'))}catch(e){return false}})();
    if(!GLFX.water(x,S,'p',bg,[0,0,1,1],[0,0,w,h],{gw:120,gh:260,pe:1,ry:1,rate:HV?42:18,amp:1.5,rad:1.2,disp:.035,spec:.5,pw:30,gl:1.1,light:[.25,-.45,.86],sc:'255,232,200',damp:.975,sm:.15,wv:.0012,moon:[.64,.27,.068,.068*w/h]},dt,t,dpr))x.drawImage(bg,0,0,w,h);
    /* 水に浮かぶ桜の花びら：ゆっくり流れて回る。上下のはしはピントが外れてぼける */
    if(!S.pet){const r=mkR(11);S.pet=[];for(let i=0;i<17;i++){const v=r();const far=v<.2||v>.82;S.pet.push({u:r(),v,rot:r()*7,vr:(r()-.5)*.07,vu:(r()-.5)*.010,vv:(r()-.35)*.006,kind:i<3?1:0,blur:far?(v<.1||v>.9?6:3):0,sz:i<3?.085:.042+r()*.022,ph:r()*7})}}
    S.pet.forEach(p=>{p.u+=p.vu*dt;p.v+=p.vv*dt;p.rot+=p.vr*dt;if(p.u<-.1)p.u+=1.2;if(p.u>1.1)p.u-=1.2;if(p.v<-.1)p.v+=1.2;if(p.v>1.1)p.v-=1.2;
      const sp=PETAL.get(p.kind,p.blur),s2=p.sz*w*(p.blur?1.15:1);x.save();x.translate(p.u*w+Math.sin(t*.45+p.ph)*1.6,p.v*h+Math.cos(t*.38+p.ph)*1.2);x.rotate(p.rot+Math.sin(t*.6+p.ph)*.05);x.globalAlpha=p.blur?.85:.95;x.drawImage(sp,-s2,-s2,s2*2,s2*2);x.restore()});
    }
  else if(PH[id]){const P=PH[id];warm=!!P.warm;const im=fimg(P.img||('scn/lp_'+id+'.webp?v=3')),mim=P.mask?fimg('scn/lp_'+id+'_m.png?v=10'):null;
    let M={X:u=>w*u,Y:v=>h*v,dw:w,dh:h};const sw=P.sway?Math.sin(t*1.7)*P.sway+Math.sin(t*4.3)*P.sway*.3:0;
    if(im){const s=Math.max(w/im.naturalWidth,h/im.naturalHeight)*1.01,dw=im.naturalWidth*s,dh=im.naturalHeight*s,ox=(w-dw)/2,oy=(h-dh)/2+sw;x.drawImage(im,ox,oy,dw,dh);M={X:u=>ox+u*dw,Y:v=>oy+v*dh,dw,dh,ox,oy}}else{x.fillStyle='#05070c';x.fillRect(0,0,w,h)}
    const B=b=>[M.X(b[0]),M.Y(b[1]),M.X(b[2])-M.X(b[0]),M.Y(b[3])-M.Y(b[1])];
    const st=k=>S[k]||(S[k]=[]);
    const layer=()=>{let L=cv._L;if(!L||L.c.width!==cv.width||L.c.height!==cv.height){const c=document.createElement('canvas');c.width=cv.width;c.height=cv.height;L=cv._L={c,x:c.getContext('2d')}}L.x.setTransform(1,0,0,1,0,0);L.x.globalCompositeOperation='source-over';L.x.globalAlpha=1;L.x.clearRect(0,0,L.c.width,L.c.height);L.x.setTransform(dpr,0,0,dpr,0,0);return L};
    const doFx=(x,f,fi)=>{const K='f'+fi;const clip=(bx,fn)=>{x.save();x.beginPath();(Array.isArray(bx[0])?bx:[bx]).forEach(b=>{const r=B(b);x.rect(r[0],r[1],r[2],r[3])});x.clip();fn();x.restore()};
      if(f.t==='glrain'){const r=B(f.b);if(!GLFX.rain(x,S,K,im,M,r,f,dt,t,dpr)&&f.fb)doFx(x,f.fb,fi);return}
      if(f.t==='sil3d'){if(!(typeof AQUA3D!=='undefined'&&AQUA3D.sil&&M.ox!=null&&AQUA3D.sil(x,M,dpr,t,dt))&&f.fb)doFx(x,f.fb,fi);return}
      if(f.t==='rays'){x.save();x.globalCompositeOperation='lighter';const cx=M.X(f.u),cy=M.Y(f.v);for(let i=0;i<f.n;i++){const a=f.a0+(f.a1-f.a0)*i/(f.n-1)+Math.sin(t*.2+i)*.03,L=M.dh*f.len,wd=f.wd*(1+.3*Math.sin(t*.5+i*2));
          const al=f.al*(.5+.5*Math.sin(t*.35+i*1.7));const g=x.createLinearGradient(cx,cy,cx+Math.sin(a)*L,cy+Math.cos(a)*L);g.addColorStop(0,`rgba(${f.c},${al})`);g.addColorStop(1,`rgba(${f.c},0)`);x.fillStyle=g;
          x.beginPath();x.moveTo(cx-M.dw*.01,cy);x.lineTo(cx+Math.sin(a-wd)*L,cy+Math.cos(a-wd)*L);x.lineTo(cx+Math.sin(a+wd)*L,cy+Math.cos(a+wd)*L);x.closePath();x.fill()}x.restore()}
      else if(f.t==='bubbles'){const q=st(K);if(q.length<f.n&&R()<dt*f.n*.25)q.push({u:f.b[0]+R()*(f.b[2]-f.b[0]),v:f.b[3],r:.5+R()*1.6,sp:.03+R()*.05,ph:R()*9});
        x.strokeStyle='rgba(220,240,255,.5)';x.lineWidth=.8;S[K]=q.filter(p=>{p.v-=p.sp*dt;const X=M.X(p.u)+Math.sin(t*2+p.ph)*3,Y=M.Y(p.v);if(p.v<f.b[1])return false;x.globalAlpha=Math.min(1,(p.v-f.b[1])*8)*.8;x.beginPath();x.arc(X,Y,p.r*1.6,0,7);x.stroke();x.globalAlpha=1;return true})}
      else if(f.t==='caustic'){x.save();x.globalCompositeOperation='lighter';clip(f.b,()=>{const r=B(f.b);for(let i=0;i<f.n;i++){const ph=i*2.399,cx=r[0]+r[2]*((.5+.45*Math.sin(t*.13+ph*1.3)+i*.618)%1),cy=r[1]+r[3]*((.5+.45*Math.cos(t*.11+ph)+i*.382)%1),rr=r[2]*(.05+.04*Math.sin(t*.4+ph)),al=f.al*(.55+.45*Math.sin(t*.9+ph*3));
          x.fillStyle=rg(x,cx,cy,rr,[[0,`rgba(${f.c},${al})`],[1,`rgba(${f.c},0)`]]);x.beginPath();x.ellipse(cx,cy,rr*1.6,rr*.6,Math.sin(t*.2+ph),0,7);x.fill()}});x.restore()}
      else if(f.t==='dust'){const q=st(K);while(q.length<f.n)q.push({u:f.b[0]+R()*(f.b[2]-f.b[0]),v:f.b[1]+R()*(f.b[3]-f.b[1]),ph:R()*9,s:.6+R()*1.2});x.save();x.globalCompositeOperation='lighter';
        q.forEach(p=>{p.v+=Math.sin(t*.3+p.ph)*.0006;p.u+=Math.cos(t*.25+p.ph)*.0004;x.globalAlpha=(.25+.5*Math.abs(Math.sin(t*.7+p.ph)))*f.al;x.drawImage(tint(`rgb(${f.c})`),M.X(p.u)-p.s*2,M.Y(p.v)-p.s*2,p.s*4,p.s*4)});x.restore();x.globalAlpha=1}
      else if(f.t==='glints'){const q=st(K);while(q.length<f.n){const v=R();q.push({u:f.cu+(R()-.5)*(f.w0+(f.w1-f.w0)*v)*(R()<.75?1:2.2),v:f.b[1]+(f.b[3]-f.b[1])*v,ph:R()*9,f:1+R()*3,s:.6+R()*1.6})}
        x.save();x.globalCompositeOperation='lighter';q.forEach(p=>{const a=Math.max(0,Math.sin(t*p.f+p.ph))**3;if(a<.05)return;x.globalAlpha=a*f.al;const s=p.s*(1+(p.v-f.b[1])*3);x.drawImage(tint(`rgb(${f.c})`),M.X(p.u)-s*2,M.Y(p.v)-s,s*4,s*2)});x.restore();x.globalAlpha=1}
      else if(f.t==='glow'){const fl=f.fl?(.82+.18*Math.sin(t*7.3+fi)*Math.sin(t*3.1)+.08*Math.sin(t*13)):(.9+.1*Math.sin(t*.8+fi));x.save();x.globalCompositeOperation='lighter';const r=M.dw*f.r;x.fillStyle=rg(x,M.X(f.u),M.Y(f.v),r,[[0,`rgba(${f.c},${f.al*fl})`],[1,`rgba(${f.c},0)`]]);x.fillRect(M.X(f.u)-r,M.Y(f.v)-r,r*2,r*2);x.restore()}
      else if(f.t==='steam'||f.t==='smoke'){const q=st(K);if(R()<dt*f.rate)q.push({x:0,y:0,l:0,L:f.L||3,ph:R()*9,s:M.dw*(f.s||.02)});x.save();if(f.t==='steam')x.globalCompositeOperation='lighter';
        S[K]=q.filter(p=>{p.l+=dt;const k=p.l/p.L;if(k>=1)return false;const X=M.X(f.u)+Math.sin(p.l*1.4+p.ph)*M.dw*.012*(1+k*2),Y=M.Y(f.v)-k*M.dh*(f.hh||.06),s=p.s*(1+k*2.5);x.globalAlpha=Math.sin(Math.PI*k)*f.al;x.drawImage(tint(`rgb(${f.c})`),X-s,Y-s,s*2,s*2);return true});x.restore();x.globalAlpha=1}
      else if(f.t==='flame'){const q=st(K),cx=M.X(f.u),by=M.Y(f.v),sc=M.dw*f.s;x.save();x.globalCompositeOperation='lighter';
        x.fillStyle=rg(x,cx,by-sc*.2,sc*1.6,[[0,`rgba(255,140,60,${.16*(f.gl||1)})`],[1,'rgba(0,0,0,0)']]);x.fillRect(cx-sc*1.6,by-sc*1.8,sc*3.2,sc*3.2);
        const n=Math.round(dt*(f.rate||300));for(let i=0;i<n;i++){const u=(R()+R()+R())/3-.5;q.push({x:cx+u*sc*f.wd,y:by,vx:-u*sc*.3,vy:-(sc*(1+R()*.9))*(f.vs||1),l:0,L:(.6+R()*.5)*(f.ls||1),s:sc*(.16+R()*.14)})}
        S[K]=q.filter(p=>p.l<p.L);S[K].forEach(p=>{p.l+=dt;const k=p.l/p.L;p.vx+=(cx-p.x)*dt*1.4+Math.sin(t*1.7+p.y*.05)*sc*.02;p.x+=p.vx*dt;p.y+=p.vy*dt*(1-k*.3);const ci=Math.min(f.cmax||4,Math.floor(k*5)),s=p.s*(.75+.5*Math.min(1,k*4))*(1-k*(f.shr||.75));x.globalAlpha=Math.min(1,k*4)*(1-k)*(f.fade?Math.max(0,1-Math.max(0,k-.45)*2.2):1)*(f.al||.3);x.drawImage(tint(FIRE_COL[ci]),p.x-s,p.y-s,s*2,s*2)});
        if(R()<dt*(f.emb||2))st(K+'e').push({x:cx+(R()-.5)*sc*.4,y:by-sc*.6,vx:(R()-.5)*sc*.2,vy:-sc*(.4+R()*.5),l:0,L:1.5+R()*2,ph:R()*9});
        S[K+'e']=st(K+'e').filter(p=>p.l<p.L);S[K+'e'].forEach(p=>{p.l+=dt;p.x+=(p.vx+Math.sin(t+p.ph)*sc*.15)*dt;p.y+=p.vy*dt;x.globalAlpha=Math.max(0,1-p.l/p.L)*(.6+.4*Math.sin(t*3+p.ph));x.drawImage(tint('rgb(255,170,80)'),p.x-1.5,p.y-1.5,3,3)});x.restore();x.globalAlpha=1}
      else if(f.t==='drops'){const q=st(K);const area=f.b.reduce((a,b)=>a+(b[2]-b[0])*(b[3]-b[1]),0);
        for(let ii=0,nn=Math.round(dt*f.n*.35*(f.burst||1)+R()-.5);ii<nn&&q.length<f.n;ii++){const b=f.b[Math.floor(R()*f.b.length)];q.push({u:b[0]+R()*(b[2]-b[0]),v:b[1]+R()*(b[3]-b[1]),r:(.6+R()*R()*2.6)*(f.sz||1),run:R()<f.run,vy:0,tr:[],age:0,b})}
        clip(f.b,()=>{S[K]=q.filter(p=>{p.age+=dt;if(p.run){p.vy=Math.min(.12,p.vy+dt*.02*(1+Math.sin(p.age*3)))*(R()<.02?0:1);p.v+=p.vy*dt;p.u+=Math.sin(p.age*2+p.r)*.00015+(f.wx||0)*p.vy*dt;if(R()<.3)p.tr.push([p.u,p.v]);if(p.tr.length>60)p.tr.shift()}
          if(p.v>p.b[3]+.01||p.age>(p.run?40:18+p.r*6))return false;const X=M.X(p.u),Y=M.Y(p.v),r=p.r*M.dw/390*1.6,fade=Math.min(1,p.age*2)*(p.run?1:Math.min(1,(18+p.r*6-p.age)/2));
          if(p.run&&p.tr.length>1){x.strokeStyle=`rgba(${f.c||'200,220,230'},${.10*fade})`;x.lineWidth=r*.9;x.lineCap='round';x.beginPath();x.moveTo(M.X(p.tr[0][0]),M.Y(p.tr[0][1]));p.tr.forEach(q2=>x.lineTo(M.X(q2[0]),M.Y(q2[1])));x.stroke()}
          x.globalAlpha=fade;x.fillStyle='rgba(0,0,0,.28)';x.beginPath();x.arc(X,Y+r*.15,r,0,7);x.fill();x.fillStyle=`rgba(${f.c||'200,220,230'},.22)`;x.beginPath();x.arc(X,Y,r*.85,0,7);x.fill();
          x.fillStyle='rgba(255,255,255,.55)';x.beginPath();x.arc(X-r*.3,Y-r*.35,r*.25,0,7);x.fill();x.globalAlpha=1;return true})})}
      else if(f.t==='streaks'){const q=st(K);while(q.length<f.n)q.push({u:R(),v:R(),l:.02+R()*.05,sp:.6+R()*.5});clip(f.b,()=>{const r=B(f.b);x.strokeStyle=`rgba(${f.c},${f.al})`;x.lineWidth=1;x.beginPath();
        q.forEach(p=>{p.v+=p.sp*dt;if(p.v>1.1){p.v=-.1;p.u=R()}const X=r[0]+p.u*r[2],Y=r[1]+p.v*r[3];x.moveTo(X,Y);x.lineTo(X-r[3]*p.l*.12,Y+r[3]*p.l)});x.stroke()})}
      else if(f.t==='bokeh'){x.save();x.globalCompositeOperation='lighter';f.pts.forEach(([u,v,rr,c],i)=>{const a=f.al*(.55+.45*Math.sin(t*(.4+i*.13)+i*2.1));const r=M.dw*rr;x.fillStyle=rg(x,M.X(u),M.Y(v),r,[[0,`rgba(${c},${a})`],[.6,`rgba(${c},${a*.5})`],[1,`rgba(${c},0)`]]);x.beginPath();x.arc(M.X(u),M.Y(v),r,0,7);x.fill()});x.restore()}
      else if(f.t==='pass'){const q=st(K);if(R()<dt*f.rate)q.push({u:f.u0,v:f.v0+(R()-.5)*f.dv,c:f.cols[Math.floor(R()*f.cols.length)],s:.6+R()*.8});clip(f.b,()=>{x.save();x.globalCompositeOperation='lighter';
        S[K]=q.filter(p=>{p.u+=f.sp*dt;if((f.sp<0&&p.u<f.u1)||(f.sp>0&&p.u>f.u1))return false;const X=M.X(p.u),Y=M.Y(p.v),L=Math.abs(f.sp)*M.dw*.06;const g=x.createLinearGradient(X,Y,X-Math.sign(f.sp)*L,Y);g.addColorStop(0,`rgba(${p.c},.9)`);g.addColorStop(1,`rgba(${p.c},0)`);x.strokeStyle=g;x.lineWidth=2.2*p.s;x.lineCap='round';x.beginPath();x.moveTo(X,Y);x.lineTo(X-Math.sign(f.sp)*L,Y);x.stroke();
          x.globalAlpha=.35;x.drawImage(tint(`rgb(${p.c})`),X-8*p.s,Y-8*p.s,16*p.s,16*p.s);x.globalAlpha=1;return true});x.restore()})}
      else if(f.t==='approach'){const q=st(K);if(R()<dt*f.rate)q.push({k:0});x.save();x.globalCompositeOperation='lighter';S[K]=q.filter(p=>{p.k+=dt/f.dur;if(p.k>1)return false;const e=p.k*p.k*p.k;const X=M.X(f.a[0]+(f.b2[0]-f.a[0])*e),Y=M.Y(f.a[1]+(f.b2[1]-f.a[1])*e),s=(2+e*f.grow)*M.dw/390;
          x.globalAlpha=Math.min(1,p.k*5)*(1-Math.max(0,(p.k-.85)/.15));x.drawImage(tint(`rgb(${f.c})`),X-s*3,Y-s*3,s*6,s*6);x.fillStyle=`rgba(${f.c},.8)`;x.beginPath();x.arc(X,Y,s*.6,0,7);x.fill();return true});x.restore();x.globalAlpha=1}
      else if(f.t==='wiper'){const W=S.wp||(S.wp={a:f.rest,ph:0,next:t+3});let a=f.rest;if(t>W.next){const k=(t-W.next)/f.dur;if(k>=1){W.next=t+f.gap[0]+R()*(f.gap[1]-f.gap[0])}else{a=f.rest+(f.max-f.rest)*Math.sin(Math.PI*k)}}
        const px=M.X(f.p[0]),py=M.Y(f.p[1]),L=M.dw*f.len;const prev=W.a;W.a=a;
        const dq=S[f.drops];if(dq&&Math.abs(a-prev)>1e-4){const lo=Math.min(a,prev)-.04,hi=Math.max(a,prev)+.04;S[f.drops]=dq.filter(p=>{const dx=M.X(p.u)-px,dy=M.Y(p.v)-py,ang=Math.atan2(dy,dx),d=Math.hypot(dx,dy);return !(d<L&&ang>=lo&&ang<=hi)})}
        clip(f.b,()=>{x.save();x.translate(px,py);x.rotate(a);x.fillStyle='rgba(6,7,10,.95)';x.fillRect(0,-M.dw*.007,L,M.dw*.014);x.fillStyle='rgba(4,5,8,.98)';x.fillRect(L*.08,-M.dw*.011,L*.9,M.dw*.01);x.fillStyle='rgba(70,76,92,.5)';x.fillRect(L*.08,-M.dw*.011,L*.9,M.dw*.0025);x.restore()})}
      else if(f.t==='wiper2'){const fim=fimg('scn/lp_'+id+'_f.webp?v=10'),wsm=fimg('scn/lp_'+id+'_'+f.mask+'.png?v=9');if(!fim||!wsm)return;const hv=f.hv;
        const W=S[K+'w']||(S[K+'w']={a:f.a0,next:t+1,k:-1});const gap=hv?f.gapH:f.gapL,dur=hv?f.durH:f.durL;let a=f.a0;if(W.k<0&&t>W.next)W.k=0;if(W.k>=0){W.k+=dt/dur;if(W.k>=1){W.k=-1;W.next=t+gap}else{const e=.5-.5*Math.cos(Math.PI*2*W.k);a=f.a0+(f.a1-f.a0)*e}}const pa=W.a;W.a=a;
        const px=M.X(f.p[0]),py=M.Y(f.p[1]),r0=M.dw*f.r0,r1=M.dw*f.r1,sy=f.sy||1;
        const FW=Math.max(2,Math.round(w/3)),FH=Math.max(2,Math.round(h/3));let F=cv['_W'+K];if(!F||F.c.width!==FW||F.c.height!==FH){const c=document.createElement('canvas');c.width=FW;c.height=FH;F=cv['_W'+K]={c,x:c.getContext('2d')}}
        S[K+'r']=(S[K+'r']||0)+dt*(hv?.5:.2);if(S[K+'r']>=1/255){const a2=Math.floor(S[K+'r']*255)/255;S[K+'r']-=a2;F.x.globalCompositeOperation='destination-out';F.x.fillStyle=`rgba(0,0,0,${a2})`;F.x.fillRect(0,0,FW,FH)}
        if(Math.abs(a-pa)>1e-5){F.x.globalCompositeOperation='source-over';F.x.fillStyle='#fff';F.x.save();F.x.translate(px/3,py/3);F.x.scale(1,sy);F.x.beginPath();F.x.moveTo(Math.cos(pa)*r0/3,Math.sin(pa)*r0/3);F.x.arc(0,0,r1/3,Math.min(pa,a)-.01,Math.max(pa,a)+.01);F.x.arc(0,0,r0/3,Math.max(pa,a)+.01,Math.min(pa,a)-.01,true);F.x.fill();F.x.restore();
          const lo=Math.min(a,pa)-.03,hi=Math.max(a,pa)+.03;S[K]=(S[K]||[]).filter(p=>{const dx=M.X(p.u)-px,dy=(M.Y(p.v)-py)/sy,d=Math.hypot(dx,dy);let an=Math.atan2(dy,dx);if(an<0)an+=Math.PI*2;return !(d>r0&&d<r1&&an>=lo&&an<=hi)})}
        const q=st(K);const nmax=hv?f.nH:f.nL;for(let i=0,nn=Math.round(dt*nmax*.5+R()-.5);i<nn&&q.length<nmax;i++)q.push({u:f.b[0]+R()*(f.b[2]-f.b[0]),v:f.b[1]+R()*(f.b[3]-f.b[1]),r:(.5+R()*R()*2)*(hv?.5:.35),age:0,vy:0,run:R()<(hv?.25:.08)});
        const L=layer(),y=L.x;y.drawImage(fim,M.ox,M.oy,M.dw,M.dh);y.globalCompositeOperation='destination-out';y.setTransform(1,0,0,1,0,0);y.drawImage(F.c,0,0,L.c.width,L.c.height);y.setTransform(dpr,0,0,dpr,0,0);y.globalCompositeOperation='source-over';
        S[K]=q.filter(p=>{p.age+=dt;if(p.run){p.vy=Math.min(.08,p.vy+dt*.03);p.v+=p.vy*dt}if(p.v>f.b[3]||p.age>30)return false;const X=M.X(p.u),Y=M.Y(p.v),r=p.r*M.dw/390*1.6,fd=Math.min(1,p.age*3);y.globalAlpha=fd;y.fillStyle='rgba(0,0,0,.28)';y.beginPath();y.arc(X,Y+r*.15,r,0,7);y.fill();y.fillStyle='rgba(225,220,230,.25)';y.beginPath();y.arc(X,Y,r*.85,0,7);y.fill();y.fillStyle='rgba(255,255,255,.55)';y.beginPath();y.arc(X-r*.3,Y-r*.35,r*.25,0,7);y.fill();y.globalAlpha=1;return true});
        y.save();y.translate(px,py);y.scale(1,sy);y.rotate(a);y.fillStyle='#050608';y.fillRect(r0,-M.dw*.007,r1-r0,M.dw*.014);y.fillStyle='#0a0b0e';y.fillRect(r0-M.dw*.08,-M.dw*.005,r1-r0,M.dw*.01);y.fillStyle='rgba(90,96,110,.45)';y.fillRect(r0,-M.dw*.007,r1-r0,M.dw*.002);y.restore();
        y.globalCompositeOperation='destination-in';y.drawImage(wsm,M.ox,M.oy,M.dw,M.dh);y.globalCompositeOperation='source-over';x.drawImage(L.c,0,0,w,h)}
      else if(f.t==='splash'){const q=st(K);const n=Math.round(dt*f.rate+R());for(let i=0;i<n;i++){const v=f.b[1]+R()*(f.b[3]-f.b[1]);q.push({u:f.b[0]+R()*(f.b[2]-f.b[0]),v,l:0,L:.35+R()*.25,s:.4+(v-f.b[1])/(f.b[3]-f.b[1])})}
        x.save();x.globalCompositeOperation='lighter';x.lineWidth=1;S[K]=q.filter(p=>{p.l+=dt;const k=p.l/p.L;if(k>=1)return false;const X=M.X(p.u),Y=M.Y(p.v),r=M.dw*.012*p.s*(.3+k);x.strokeStyle=`rgba(${f.c},${(1-k)*(f.a||.35)})`;x.beginPath();x.ellipse(X,Y,r,r*.3,0,0,7);x.stroke();if(k<.3){x.fillStyle=`rgba(${f.c},${(.3-k)*1.2})`;x.fillRect(X-.6,Y-r*1.5*(1-k*3),1.2,r*1.2)}return true});x.restore()}
      else if(f.t==='fish3'){if(!S[K]){S[K]=[];for(let i=0;i<2;i++){const dir=R()<.5?1:-1;S[K].push({u:.15+R()*.7,v:f.v0+R()*(f.v1-f.v0),dir,sp:.025+R()*.025,s:(.7+R()*.5)*f.s,ph:R()*9,bob:R()*9})}}
        const q=S[K];if(q.length<f.max&&R()<dt*f.rate){const dir=R()<.5?1:-1;q.push({u:dir>0?-.15:1.15,v:f.v0+R()*(f.v1-f.v0),dir,sp:.025+R()*.025,s:(.7+R()*.5)*f.s,ph:R()*9,bob:R()*9})}
        S[K]=q.filter(p=>{p.u+=p.dir*p.sp*dt*(1+.3*Math.sin(t*.6+p.ph));p.v+=Math.sin(t*.45+p.bob)*.00012;if(p.u<-.2||p.u>1.2)return false;
          const tt=Math.max(0,Math.min(1,(p.v-f.bt[2])/(f.bb[2]-f.bt[2]))),bc=f.bt[0]+(f.bb[0]-f.bt[0])*tt,hw=f.bt[1]+(f.bb[1]-f.bt[1])*tt,li=Math.max(0,1-Math.abs(p.u-bc)/hw)**1.4;
          const L=M.dw*p.s,X=M.X(p.u),Y=M.Y(p.v),w2=Math.sin(t*5+p.ph);x.save();x.translate(X,Y);x.scale(p.dir,1);x.rotate(Math.sin(t*.8+p.ph)*.04);
          const c0=[7,16,18],c1=[150,185,180],col=c0.map((c,i)=>Math.round(c+(c1[i]-c)*li*.7));x.fillStyle=`rgb(${col})`;x.globalAlpha=.93;
          const b=w2*L*.03,tl=w2*L*.07;
          x.beginPath();x.moveTo(L*.5,0);x.bezierCurveTo(L*.44,-L*.1,L*.18,-L*.15,-L*.05,-L*.12);x.quadraticCurveTo(-L*.25,-L*.07+b,-L*.33,-L*.02+b);
          x.lineTo(-L*.5,-L*.15+tl);x.quadraticCurveTo(-L*.43,b,-L*.5,L*.15+tl);x.lineTo(-L*.33,L*.02+b);
          x.quadraticCurveTo(-L*.25,L*.07+b,-L*.05,L*.11);x.bezierCurveTo(L*.18,L*.13,L*.44,L*.09,L*.5,0);x.fill();
          x.beginPath();x.moveTo(L*.12,-L*.13);x.lineTo(-L*.02,-L*.22);x.lineTo(-L*.08,-L*.12);x.fill();x.beginPath();x.moveTo(L*.02,L*.1);x.lineTo(-L*.08,L*.17);x.lineTo(-L*.1,L*.09);x.fill();
          x.restore();x.globalAlpha=1;return true})}
      else if(f.t==='fish2'){const fb=fimg('scn/fish_body.png?v=4'),ft=fimg('scn/fish_tail.png?v=4');if(!fb||!ft)return;
        const sil=k=>{const key='_fs'+k;if(cv[key])return cv[key];const src=k?ft:fb,c=document.createElement('canvas');c.width=src.naturalWidth;c.height=src.naturalHeight;const y=c.getContext('2d');y.drawImage(src,0,0);y.globalCompositeOperation='source-in';y.fillStyle='rgb(10,22,24)';y.fillRect(0,0,c.width,c.height);return cv[key]=c};
        if(!S[K]){S[K]=[];for(let i=0;i<2;i++){const dir=R()<.5?1:-1;S[K].push({u:.15+R()*.7,v:f.v0+R()*(f.v1-f.v0),dir,sp:.02+R()*.02,s:(.75+R()*.45)*f.s,ph:R()*9,bob:R()*9})}}
        const q=S[K];if(q.length<f.max&&R()<dt*f.rate){const dir=R()<.5?1:-1;q.push({u:dir>0?-.15:1.15,v:f.v0+R()*(f.v1-f.v0),dir,sp:.02+R()*.02,s:(.75+R()*.45)*f.s,ph:R()*9,bob:R()*9})}
        const W0=fb.naturalWidth+ft.naturalWidth-6,H0=fb.naturalHeight;
        S[K]=q.filter(p=>{p.u+=p.dir*p.sp*dt*(1+.3*Math.sin(t*.6+p.ph));p.v+=Math.sin(t*.45+p.bob)*.00012;if(p.u<-.2||p.u>1.2)return false;
          const tt=Math.max(0,Math.min(1,(p.v-f.bt[2])/(f.bb[2]-f.bt[2]))),bc=f.bt[0]+(f.bb[0]-f.bt[0])*tt,hw=f.bt[1]+(f.bb[1]-f.bt[1])*tt,li=Math.max(0,1-Math.abs(p.u-bc)/hw)**1.4;
          const L=M.dw*p.s,sc=L/W0,X=M.X(p.u),Y=M.Y(p.v),wag=Math.sin(t*4+p.ph)*.22;x.save();x.translate(X,Y);x.scale(p.dir*sc,sc);x.rotate(Math.sin(t*.8+p.ph)*.05);x.translate(-W0*.5,-H0*.5);
          const jx=ft.naturalWidth-6,jy=H0*.48;
          const drawPart=(img,s2)=>{x.globalAlpha=.95;x.drawImage(s2,0,0);if(li>.03){x.globalAlpha=li*.6;x.drawImage(img,0,0)}};
          x.save();x.translate(jx,jy);x.rotate(wag);x.translate(-jx,-jy);drawPart(ft,sil(1));x.restore();
          x.save();x.translate(jx-0,0);drawPart(fb,sil(0));x.restore();
          x.restore();x.globalAlpha=1;return true})}
      else if(f.t==='roadside'){const r=B(f.b),sp=f.sp*M.dw,gap=f.gap*M.dw,off=(t*sp)%gap,poles=[];for(let px=r[0]+r[2]+gap-off;px>r[0]-gap;px-=gap)poles.push(px);
        const tr=fimg('scn/lp_train_trees.png?v=4');const q=st(K);if(R()<dt*f.rate){q.push({x:r[0]+r[2]+20,ty:R()<.6?'tree':'grass',sx:R(),w:(.25+R()*.5)*M.dw})}
        S[K]=q.filter(o=>{o.x-=sp*dt;if(o.x+o.w<r[0]-10)return false;if(o.ty==='tree'&&tr){const hh=M.dh*f.th,sw=o.w/hh*tr.naturalHeight;const sx=o.sx*(tr.naturalWidth-sw);x.drawImage(tr,sx,0,sw,tr.naturalHeight,o.x,r[1]+r[3]-hh,o.w,hh)}
          else{x.fillStyle='#070b0c';x.beginPath();const by=r[1]+r[3];x.moveTo(o.x,by);for(let i=0;i<=24;i++){const gx=o.x+o.w*i/24,gh=M.dh*(.012+.012*Math.abs(Math.sin(i*1.7+o.sx*9)));x.lineTo(gx,by-gh);x.lineTo(gx+o.w/48,by-gh*.3)}x.lineTo(o.x+o.w,by);x.fill()}return true});
        const top=r[1]-4,pw=M.dw*.016,ay=M.Y(f.arm),aw=M.dw*.055;poles.forEach((px,pi)=>{const pid=Math.round((t*sp-px)/gap);x.save();x.translate(px,0);
          const g=x.createLinearGradient(-pw/2,0,pw/2,0);g.addColorStop(0,'#05070a');g.addColorStop(.35,'#1a1d22');g.addColorStop(1,'#07090c');x.fillStyle=g;
          x.beginPath();x.moveTo(-pw*.38,top);x.lineTo(pw*.38,top);x.lineTo(pw*.55,r[1]+r[3]+4);x.lineTo(-pw*.55,r[1]+r[3]+4);x.fill();
          const aw=M.dw*.055;x.fillStyle='#090b0e';x.fillRect(-aw,ay-M.dw*.004,aw*2,M.dw*.008);x.fillRect(-aw*.75,ay+M.dw*.03,aw*1.5,M.dw*.007);
          x.fillStyle='#14171c';[-aw*.9,-aw*.3,aw*.3,aw*.9].forEach(ix=>{x.fillRect(ix-M.dw*.003,ay-M.dw*.014,M.dw*.006,M.dw*.011)});
          x.strokeStyle='#090b0e';x.lineWidth=M.dw*.003;x.beginPath();x.moveTo(-aw*.6,ay+M.dw*.004);x.lineTo(0,ay+M.dw*.025);x.lineTo(aw*.6,ay+M.dw*.004);x.stroke();
          if(((pid%3)+3)%3===1){x.fillStyle='#0b0d11';x.fillRect(pw*.5,ay+M.dw*.05,M.dw*.03,M.dw*.045);x.fillStyle='rgba(60,66,76,.35)';x.fillRect(pw*.5,ay+M.dw*.05,M.dw*.004,M.dw*.045)}
          x.fillStyle='rgba(70,76,86,.25)';for(let k=0;k<6;k++){const yy=ay+M.dw*(.1+k*.045);x.fillRect(k%2?pw*.4:-pw*.4-M.dw*.006,yy,M.dw*.006,M.dw*.002)}
          x.restore()})}
      else if(f.t==='fogm'){const fim=fimg('scn/lp_'+id+'_f.webp?v=4');if(!fim)return;const FW=Math.max(2,Math.round(w/3)),FH=Math.max(2,Math.round(h/3));let F=cv['_F'+K];if(!F||F.c.width!==FW||F.c.height!==FH){const c=document.createElement('canvas');c.width=FW;c.height=FH;F=cv['_F'+K]={c,x:c.getContext('2d')}}
        const q=st(K);if(q.length<f.n&&R()<dt*f.rate)q.push({u:f.b[0]+R()*(f.b[2]-f.b[0]),v:f.b[1]+R()*(f.b[3]-f.b[1])*.7,r:.6+R()*.6,vy:0,ph:R()*9,stop:0});
        F.x.globalCompositeOperation='destination-out';F.x.fillStyle=`rgba(0,0,0,${Math.min(1,dt*(f.refog||.05))})`;F.x.fillRect(0,0,FW,FH);F.x.globalCompositeOperation='source-over';F.x.strokeStyle='#fff';F.x.lineCap='round';
        S[K]=q.filter(p=>{const nz=.5+.5*Math.sin(t*.9+p.ph)*Math.sin(t*.37+p.ph*2.1),tgt=.012+.05*nz*nz;p.vy+=(tgt-p.vy)*Math.min(1,dt*1.2);const ou=p.u,ov=p.v;p.v+=p.vy*dt;p.u+=((f.wx||0)+Math.sin(p.v*38+p.ph)*.06+Math.sin(p.v*11+p.ph*3)*.08)*p.vy*dt;if(p.v-ov>0){F.x.lineWidth=Math.max(1.5,p.r*2.2*FW/390*1.6);F.x.beginPath();F.x.moveTo(M.X(ou)/3,M.Y(ov)/3);F.x.lineTo(M.X(p.u)/3,M.Y(p.v)/3);F.x.stroke()}return p.v<f.b[3]+.02});
        x.globalAlpha=.6;x.drawImage(fim,M.ox,M.oy,M.dw,M.dh);x.globalCompositeOperation='destination-out';x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(F.c,0,0,cv.width,cv.height);x.setTransform(dpr,0,0,dpr,0,0);x.globalCompositeOperation='source-over';
        const mic=cache(cv,'micm'+id,(y,W,H)=>{const rr=mkR(11);for(let i=0;i<1400;i++){const X=rr()*W,Y=rr()*H,s=.25+rr()*rr()*1;y.fillStyle='rgba(235,230,220,.25)';y.beginPath();y.arc(X,Y,s,0,7);y.fill()}});x.globalAlpha=.7;x.drawImage(mic,0,0,w,h);x.globalAlpha=1}
      else if(f.t==='pulse'){const s=S[K+'p']||(S[K+'p']={n:t+2,k:-1,u:f.u});if(s.k<0&&t>s.n){s.k=0;s.u=f.u+(R()-.5)*.3;s.n=t+f.gap[0]+R()*(f.gap[1]-f.gap[0])}if(s.k>=0){s.k+=dt/f.dur;if(s.k>1)s.k=-1;else{const a=f.al*Math.sin(Math.PI*s.k)**2,r=M.dw*f.r,cx=M.X(s.u+(f.du||0)*s.k),cy=M.Y(f.v);x.save();x.globalCompositeOperation='lighter';x.fillStyle=rg(x,cx,cy,r,[[0,`rgba(${f.c},${a})`],[1,`rgba(${f.c},0)`]]);x.fillRect(0,0,w,h);x.restore()}}}
      else if(f.t==='fish'){if(!S[K]){S[K]=[];for(let i=0;i<2;i++){const dir=R()<.5?1:-1;S[K].push({u:.2+R()*.6,v:f.v0+R()*(f.v1-f.v0),dir,sp:.025+R()*.025,s:(.6+R()*.5)*f.s,ph:R()*9,bob:R()*9})}}const q=st(K);if(q.length<f.max&&R()<dt*f.rate){const dir=R()<.5?1:-1;q.push({u:dir>0?-.1:1.1,v:f.v0+R()*(f.v1-f.v0),dir,sp:.025+R()*.025,s:(.6+R()*.5)*f.s,ph:R()*9,bob:R()*9})}
        S[K]=q.filter(p=>{p.u+=p.dir*p.sp*dt*(1+.25*Math.sin(t*.7+p.ph));p.v+=Math.sin(t*.5+p.bob)*.00012;if(p.u<-.15||p.u>1.15)return false;
          const bc=f.bt[0]+(f.bb[0]-f.bt[0])*Math.max(0,Math.min(1,(p.v-f.bt[2])/(f.bb[2]-f.bt[2]))),hw=f.bt[1]+(f.bb[1]-f.bt[1])*Math.max(0,Math.min(1,(p.v-f.bt[2])/(f.bb[2]-f.bt[2]))),li=Math.max(0,1-Math.abs(p.u-bc)/hw)**1.5;
          const X=M.X(p.u),Y=M.Y(p.v),L=M.dw*p.s,wag=Math.sin(t*5+p.ph)*.35;x.save();x.translate(X,Y);x.scale(p.dir,1);x.rotate(Math.sin(t*.9+p.ph)*.06);
          const c0=[8,16,18],c1=[120,150,140],col=c0.map((c,i)=>Math.round(c+(c1[i]-c)*li*.75));x.fillStyle=`rgb(${col})`;x.globalAlpha=.92;
          x.beginPath();x.moveTo(L*.5,0);x.bezierCurveTo(L*.45,-L*.2,L*.05,-L*.24,-L*.2,-L*.12);x.quadraticCurveTo(-L*.3,-L*.06,-L*.32,0);x.quadraticCurveTo(-L*.3,L*.06,-L*.2,L*.12);x.bezierCurveTo(L*.05,L*.22,L*.45,L*.18,L*.5,0);x.fill();
          x.save();x.translate(-L*.3,0);x.rotate(wag);x.beginPath();x.moveTo(0,0);x.quadraticCurveTo(-L*.25,-L*.35,-L*.48,-L*.3);x.quadraticCurveTo(-L*.3,-L*.05,-L*.42,L*.02);x.quadraticCurveTo(-L*.3,L*.1,-L*.46,L*.32);x.quadraticCurveTo(-L*.22,L*.32,0,0);x.globalAlpha=.75;x.fill();x.restore();
          x.beginPath();x.moveTo(L*.05,-L*.2);x.quadraticCurveTo(-L*.05,-L*.38,-L*.18,-L*.14);x.globalAlpha=.6;x.fill();
          if(li>.05){x.globalCompositeOperation='lighter';x.globalAlpha=li*.35;x.strokeStyle='rgb(170,230,215)';x.lineWidth=1;x.beginPath();x.moveTo(L*.45,-L*.1);x.bezierCurveTo(L*.3,-L*.22,L*0,-L*.22,-L*.2,-L*.12);x.stroke()}
          x.restore();x.globalAlpha=1;return true})}
      else if(f.t==='bolt'){const s=S[K+'b']||(S[K+'b']={n:t+3+R()*4,k:null});const r=B(f.b);
        if(t>s.n&&!s.k){let px=r[0]+r[2]*(.2+R()*.6),py=r[1]-5,d=[[px,py]];const yEnd=r[1]+r[3]*(f.end||.85);const br=[];while(py<yEnd){py+=r[3]*(.03+R()*.05);px+=(R()-.5)*r[2]*.12;d.push([px,py]);if(R()<.2&&br.length<3){let bx=px,by=py;const bd=[[bx,by]],dirn=R()<.5?-1:1;for(let i=0;i<3+R()*4;i++){by+=r[3]*(.02+R()*.03);bx+=dirn*r[2]*(.02+R()*.05);bd.push([bx,by])}br.push(bd)}}
          const seq=[[0,1],[.07,.15],[.13,.9],[.22,.25],[.3,.75],[.45,0]];s.k={s:t,seq,d,br};s.n=t+(f.gap?f.gap[0]+R()*(f.gap[1]-f.gap[0]):9+R()*8)}
        if(s.k){const k=t-s.k.s;let i=0;while(i<s.k.seq.length-1&&k>s.k.seq[i+1][0])i++;const v=s.k.seq[i][1];if(k>s.k.seq[s.k.seq.length-1][0]+.05)s.k=null;else if(v>0){
          x.save();x.globalCompositeOperation='lighter';x.fillStyle=`rgba(${f.c||'190,215,255'},${v*(f.fl||.35)})`;x.fillRect(r[0],r[1],r[2],r[3]);
          const line=(pts,wd,a)=>{x.beginPath();x.moveTo(pts[0][0],pts[0][1]);pts.forEach(p=>x.lineTo(p[0],p[1]));x.lineWidth=wd;x.strokeStyle=`rgba(225,235,255,${a})`;x.stroke()};x.lineJoin='round';
          line(s.k.d,9,v*.12);line(s.k.d,4,v*.3);line(s.k.d,1.6,v);s.k.br.forEach(b=>{line(b,3,v*.15);line(b,1,v*.7)});x.restore()}}}
      else if(f.t==='fogwin'){const cim=fimg('scn/lp_'+id+'_c.webp?v=3');const FW=Math.max(2,Math.round(w/3)),FH=Math.max(2,Math.round(h/3));let F=cv._F;if(!F||F.c.width!==FW||F.c.height!==FH){const c=document.createElement('canvas');c.width=FW;c.height=FH;F=cv._F={c,x:c.getContext('2d')}}
        const q=st(K);if(!S[K+'i']){S[K+'i']=1;for(let i=0;i<4;i++)q.push({u:f.b[0]+R()*(f.b[2]-f.b[0]),v:f.b[1]+R()*.5,r:.6+R()*.7,vy:.02,ph:R()*9,dr:0})}if(q.length<f.n&&R()<dt*f.rate)q.push({u:f.b[0]+R()*(f.b[2]-f.b[0]),v:R()<.35?f.b[1]+R()*.45:f.b[1]-.01,r:.6+R()*.7,vy:0,ph:R()*9,dr:0});
        S[K+'a']=(S[K+'a']||0)+dt*.006;if(S[K+'a']>=1/255){const a2=Math.floor(S[K+'a']*255)/255;S[K+'a']-=a2;F.x.globalCompositeOperation='destination-out';F.x.fillStyle=`rgba(0,0,0,${a2})`;F.x.fillRect(0,0,FW,FH)}F.x.globalCompositeOperation='source-over';F.x.strokeStyle='#fff';F.x.lineCap='round';
        S[K]=q.filter(p=>{const nz=.5+.5*Math.sin(t*.9+p.ph)*Math.sin(t*.37+p.ph*2.1),tgt=.012+.05*nz*nz;p.vy+=(tgt-p.vy)*Math.min(1,dt*1.2);if(R()<dt*.25)p.dr=(R()-.5)*.9;p.dr*=1-dt*.8;const ou=p.u,ov=p.v;p.v+=p.vy*dt;p.u+=(Math.sin(p.v*38+p.ph)*.12+Math.sin(p.v*9+p.ph*3)*.2+p.dr)*p.vy*dt;
          F.x.lineWidth=p.r*2*FW/390*1.6;F.x.beginPath();F.x.moveTo(M.X(ou)/3,M.Y(ov)/3);F.x.lineTo(M.X(p.u)/3,M.Y(p.v)/3);F.x.stroke();return p.v<f.b[3]+.02});
        if(cim){const L=layer();L.x.drawImage(cim,M.ox,M.oy,M.dw,M.dh);L.x.globalCompositeOperation='destination-in';L.x.setTransform(1,0,0,1,0,0);L.x.drawImage(F.c,0,0,L.c.width,L.c.height);L.x.setTransform(dpr,0,0,dpr,0,0);L.x.globalCompositeOperation='source-over';x.drawImage(L.c,0,0,w,h)}
        const mic=cache(cv,'mic'+id,(y,W,H)=>{const rr=mkR(7);for(let i=0;i<900;i++){const X=rr()*W,Y=rr()*H,s=.3+rr()*rr()*1.4;y.fillStyle='rgba(0,0,0,.25)';y.beginPath();y.arc(X,Y+s*.2,s,0,7);y.fill();y.fillStyle='rgba(230,225,215,.22)';y.beginPath();y.arc(X,Y,s*.8,0,7);y.fill();y.fillStyle='rgba(255,255,255,.45)';y.beginPath();y.arc(X-s*.3,Y-s*.3,s*.3,0,7);y.fill()}});
        x.globalAlpha=.8;x.drawImage(mic,0,0,w,h);x.globalAlpha=1;
        S[K].forEach(p=>{const X=M.X(p.u),Y=M.Y(p.v),r=p.r*M.dw/390*.9;x.fillStyle='rgba(235,225,210,.16)';x.beginPath();x.ellipse(X,Y,r*.7,r*1.1,0,0,7);x.fill();x.fillStyle='rgba(255,255,255,.3)';x.beginPath();x.arc(X-r*.2,Y-r*.3,r*.22,0,7);x.fill()})}
      else if(f.t==='scroll'){const ims=f.layers.map(l=>fimg(l.src+'?v=3'));const r=B(f.b);x.fillStyle=lg(x,r[1],r[1]+r[3],[[0,'#0a1426'],[.6,'#16243a'],[1,'#1b2a3c']]);x.fillRect(r[0],r[1],r[2],r[3]);
        if(f.moon){const mx=M.X(f.moon[0]),my=M.Y(f.moon[1]),mr=M.dw*f.moon[2];x.save();x.globalCompositeOperation='lighter';x.fillStyle=rg(x,mx,my,mr*6,[[0,'rgba(210,220,240,.25)'],[1,'rgba(0,0,0,0)']]);x.fillRect(mx-mr*6,my-mr*6,mr*12,mr*12);x.restore();x.fillStyle='#f3efe0';x.beginPath();x.arc(mx,my,mr,0,7);x.fill()}
        f.layers.forEach((l,li)=>{const im2=ims[li];if(!im2)return;const hh=M.dh*l.h,ww=hh*im2.naturalWidth/im2.naturalHeight,y0=M.Y(l.y),off=((t*l.sp*M.dw)%ww+ww)%ww;for(let xx=r[0]-off;xx<r[0]+r[2];xx+=ww){x.drawImage(im2,xx,y0,ww,hh)}});
        x.fillStyle='rgba(10,14,24,.18)';x.fillRect(r[0],r[1],r[2],r[3])}
      else if(f.t==='bokehpass'){const q=st(K);if(R()<dt*f.rate)q.push({u:f.u0,v:f.b[1]+R()*(f.b[3]-f.b[1]),r:f.r0+R()*(f.r1-f.r0),c:f.cols[Math.floor(R()*f.cols.length)],sp:f.sp*(.7+R()*.6)});x.save();x.globalCompositeOperation='lighter';
        S[K]=q.filter(p=>{p.u+=p.sp*dt;if((p.sp<0&&p.u<f.u1)||(p.sp>0&&p.u>f.u1))return false;const X=M.X(p.u),Y=M.Y(p.v),rr=M.dw*p.r,a=f.al*Math.min(1,Math.abs(p.u-f.u0)*6)*Math.min(1,Math.abs(f.u1-p.u)*6);x.fillStyle=rg(x,X,Y,rr,[[0,`rgba(${p.c},${a})`],[.7,`rgba(${p.c},${a*.7})`],[1,`rgba(${p.c},0)`]]);x.beginPath();x.arc(X,Y,rr,0,7);x.fill();return true});x.restore()}
      else if(f.t==='sweep'){const s=S[K+'s']||(S[K+'s']={n:t+2,k:-1});if(s.k<0&&t>s.n){s.k=0;s.n=t+f.gap[0]+R()*(f.gap[1]-f.gap[0])}if(s.k>=0){s.k+=dt/f.dur;if(s.k>1)s.k=-1;else{const cx=M.X(f.u0+(f.u1-f.u0)*s.k);x.save();x.globalCompositeOperation='lighter';const g=x.createLinearGradient(cx-w*.5,0,cx+w*.5,0);g.addColorStop(0,`rgba(${f.c},0)`);g.addColorStop(.5,`rgba(${f.c},${f.al*Math.sin(Math.PI*s.k)})`);g.addColorStop(1,`rgba(${f.c},0)`);x.fillStyle=g;x.fillRect(0,0,w,h);x.restore()}}}
    };
    const HV=(()=>{try{return active.has(window._sid('雨（本降り）'))}catch(e){return false}})(),LV=!HV&&(()=>{try{return active.has(window._sid('優しい雨'))}catch(e){return false}})();P.fx.forEach((f,fi)=>{if(f.on&&!(f.on==='heavy'?HV:f.on==='light'?LV:f.on==='rain'?(HV||LV):true))return;f.hv=HV;const mk=f.m===1?mim:f.m?fimg('scn/lp_'+id+'_'+f.m+'.png?v=4'):null;if(f.m&&!(mk&&M.ox!=null))return;if(f.m){const L=layer();doFx(L.x,f,fi);L.x.globalCompositeOperation='destination-in';L.x.globalAlpha=1;L.x.drawImage(mk,M.ox,M.oy,M.dw,M.dh);L.x.globalCompositeOperation='source-over';x.drawImage(L.c,0,0,w,h)}else doFx(x,f,fi)});
    if(P.dark){x.fillStyle=`rgba(0,0,0,${P.dark})`;x.fillRect(0,0,w,h)}}
  if(!S.np)post(x,w,h,cv,warm);x.globalCompositeOperation='source-over';x.globalAlpha=1}
let raf=0;
/* ホームの「今夜の景色」も、見えている間は動かす */
const heroVis=el=>el.classList.contains('hcv')&&!document.hidden&&!document.body.classList.contains('scene-mode')&&document.getElementById('v-home').classList.contains('on')&&(()=>{const r=el.getBoundingClientRect();return r.width>0&&r.bottom>0&&r.top<innerHeight})();
function loop(now){raf=0;let any=false;const vis=el=>heroVis(el)||el.closest('.zen.show')||el.closest('#sheet.show')||(el.closest('#pager')&&!el.closest('#pager').hidden&&(()=>{const r=el.getBoundingClientRect();return r.width>0&&r.bottom>0&&r.top<innerHeight})());
  document.querySelectorAll('canvas.fsc').forEach(cv=>{if(vis(cv)&&!FSV[cv.dataset.sc]){any=true;sceneDraw(cv,now)}});
  const t=now/1000;document.querySelectorAll('svg.wob').forEach(s=>{if(!vis(s))return;any=true;s.lastElementChild.setAttribute('d',blobD(t,+s.dataset.seed))});
  if(any)raf=requestAnimationFrame(loop)}
Z.FSV=FSV;Z.kick=()=>{if(!raf)raf=requestAnimationFrame(loop)};setInterval(()=>{if(!document.hidden&&(document.querySelector('#pager:not([hidden]) canvas.fsc')||[...document.querySelectorAll('canvas.hcv')].some(heroVis)))Z.kick()},500);
/* =====================================================================
   集中タイマー
   ===================================================================== */
const FMIN=[3,5,8,10,...Array.from({length:35},(_,i)=>15+i*5)];   // 3,5,8,10,15…180
const FMODE=[['down','カウントダウン','決めた時間で終わる'],['up','カウントアップ','止めるまで計る'],['pomo','ポモドーロ','集中と休憩をくり返す']];
const FTAG=['勉強','仕事','読書','運動','家事','その他'];
const F=Object.assign({min:25,mode:'down',snd:'',bgm:'',tag:'勉強',sc:'fire',short:5,long:15,every:4,cycles:4,autoBrk:true,autoFocus:false},store.get('focus3',{}));
if(!FMIN.includes(F.min))F.min=25;if(!FSC.some(x=>x[0]===F.sc))F.sc='fire';
const saveF=()=>store.set('focus3',F);
let FR=null;
const IC={pause:'<svg viewBox="0 0 24 24"><rect x="7" y="5.5" width="3" height="13" rx="1.2"/><rect x="14" y="5.5" width="3" height="13" rx="1.2"/></svg>',play:IC_PLAY,stop:'<svg viewBox="0 0 24 24"><rect x="6.5" y="6.5" width="11" height="11" rx="2.4"/></svg>',check:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'};
function fPhaseLen(ph){return ph==='focus'?F.min:ph==='short'?F.short:F.long}
const modeVal=()=>F.mode==='pomo'?`ポモドーロ・${F.cycles}回`:FMODE.find(x=>x[0]===F.mode)[1];
const scIdx=()=>Math.max(0,FSC.findIndex(x=>x[0]===F.sc));
function openFocus(){const r=FR;
  if(r){Z.imm=true;openZen(`<div class="fzr"><canvas class="fsc" data-sc="${F.sc}"></canvas>${vidTag(F.sc)}<div class="fzr-sh"></div>
     <div class="fzr-top">${F.mode==='pomo'?`<span>${r.phase==='focus'?'集中':'休憩'}</span><em>${r.round} / ${F.cycles}</em>`:`<span>${esc(F.tag)}</span>`}</div>
     <div class="fzr-bot"><div class="fzr-tw"><div class="fzr-t" id="fcTime"></div><div class="fzr-s" id="fcSub"></div></div>
      <div class="fz-ic"><button class="zic ghost" id="fcEnd" aria-label="終わりにする">${IC.stop}</button><button class="zic" id="fcPause" aria-label="${r.wait||r.paused?'再開':'一時停止'}">${r.wait||r.paused?IC.play:IC.pause}</button></div></div></div>`,'focus');
    $('#fcPause').onclick=()=>{if(FR&&FR.wait)fStart(FR.phase,FR.round);else fPause()};
    $('#fcEnd').onclick=()=>fEnd(true);Z.kick();fTick();return}
  openZen(`${head('focus','集中')}
  <div class="fz">
   <div class="fz-scene" id="fzScene"><canvas class="fsc" data-sc="${F.sc}"></canvas><span class="fsv-w">${vidTag(F.sc)}</span>
    <div class="fz-cap"><div class="fz-nm"><small>SITUATION</small><b id="fzNm">${fscN(F.sc)}</b></div>
     <div class="fz-dots">${FSC.map((x,i)=>`<i class="${i===scIdx()?'on':''}"></i>`).join('')}</div>
     <button class="fz-all" id="fcScene" aria-label="シチュエーションを選ぶ"><svg viewBox="0 0 24 24"><rect x="4" y="4" width="6.5" height="6.5" rx="1.6"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.6"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.6"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.6"/></svg></button></div></div>
   <div class="fz-time" id="fcTime">${F.mode==='up'?'0:00':F.min+':00'}</div>
   ${F.mode==='up'?'<div class="rp rp-off"><p>止めるまで時間を計ります</p></div>':picker('fcPick',FMIN,F.min,{major:v=>v<=10||v%30===0})}
   <div class="zsel2">${selRow('fcSnd','音',sndLabel(F))}${selRow('fcMode','モード',modeVal())}</div>
   <div class="ztags">${FTAG.map(t=>`<button class="chip" data-ft="${t}" aria-pressed="${F.tag===t}">${t}</button>`).join('')}</div>
   <div class="zbtns"><button class="btn" id="fcGo">はじめる</button></div>
  </div>`,'focus');
  bindHead();Z.kick();
  bindPicker('fcPick',(v,live)=>{F.min=v;const t=$('#fcTime');if(t)t.textContent=v+':00';if(!live)saveF()});
  const sc=$('#fzScene');let sx=0,sy=0,dn=false;
  const setSc=d=>{const i=(scIdx()+d+FSC.length)%FSC.length;F.sc=FSC[i][0];saveF();const cv=sc.querySelector('canvas');sc.classList.remove('sw');void sc.offsetWidth;sc.classList.add('sw');cv.dataset.sc=F.sc;const vw=sc.querySelector('.fsv-w');if(vw)vw.innerHTML=vidTag(F.sc);$('#fzNm').textContent=fscN(F.sc);sc.querySelectorAll('.fz-dots i').forEach((e,j)=>e.classList.toggle('on',j===i));buzz(6)};
  sc.addEventListener('pointerdown',e=>{if(e.target.closest('#fcScene'))return;dn=true;sx=e.clientX;sy=e.clientY});
  sc.addEventListener('pointerup',e=>{if(!dn)return;dn=false;if(zenKind!=='focus'||!sc.isConnected)return;const dx=e.clientX-sx;if(Math.abs(dx)>36&&Math.abs(dx)>Math.abs(e.clientY-sy))setSc(dx<0?1:-1);else if(Math.abs(dx)<6)scenePick()});
  sc.addEventListener('pointercancel',()=>dn=false);sc.addEventListener('pointerleave',()=>dn=false);
  $('#fcScene').onclick=scenePick;
  $('#fcSnd').onclick=()=>sndPick('focus',F,()=>{saveF();openFocus()});
  $('#fcMode').onclick=modeSheet;
  document.querySelectorAll('[data-ft]').forEach(b=>b.onclick=()=>{F.tag=b.dataset.ft;saveF();document.querySelectorAll('[data-ft]').forEach(x=>x.setAttribute('aria-pressed',x===b))});
  $('#fcGo').onclick=()=>fStart('focus',1)}
function scenePick(){if(zenKind!=='focus'||!$('#fzScene'))return;openSheet(`<h2>シチュエーション</h2><div class="fsc-g">${FSC.map(([k,n])=>`<button data-fs="${k}" class="${k===F.sc?'on':''}"><canvas class="fsc" data-sc="${k}"></canvas>${vidTag(k)}<span>${n}</span></button>`).join('')}</div>`);Z.kick();
  document.querySelectorAll('[data-fs]').forEach(b=>b.onclick=()=>{F.sc=b.dataset.fs;saveF();closeSheet();openFocus()})}
function modeSheet(){const st=(k,u,lim)=>`<div class="stepper"><button data-pm="${k}:-${lim[2]}">−</button><b>${F[k]}${u}</b><button data-pm="${k}:${lim[2]}">＋</button></div>`;
  const LIM={short:[1,30,1],long:[5,60,5],every:[2,8,1],cycles:[1,12,1]};
  openSheet(`<h2>モード</h2><div class="zopt">${FMODE.map(([k,n,d])=>`<button data-zo="${k}" class="${k===F.mode?'on':''}"><b>${n}</b><small>${d}</small></button>`).join('')}</div>
   ${F.mode==='pomo'?`<div class="pomo">
     <div class="pm-r"><span>短い休憩</span>${st('short','分',LIM.short)}</div><div class="pm-r"><span>長い休憩</span>${st('long','分',LIM.long)}</div>
     <div class="pm-r"><span>長い休憩までの回数</span>${st('every','回',LIM.every)}</div><div class="pm-r"><span>くり返す回数</span>${st('cycles','回',LIM.cycles)}</div>
     <div class="pm-r"><span>休憩を自動で開始</span><button class="switch" role="switch" aria-checked="${F.autoBrk}" data-pt="autoBrk"></button></div>
     <div class="pm-r"><span>集中を自動で開始</span><button class="switch" role="switch" aria-checked="${F.autoFocus}" data-pt="autoFocus"></button></div></div>`:''}
   <button class="btn zsp-ok" id="pmOk">これにする</button>`);
  const S=$('#sheetBody');
  S.querySelectorAll('[data-zo]').forEach(b=>b.onclick=()=>{F.mode=b.dataset.zo;saveF();modeSheet()});
  S.querySelectorAll('[data-pm]').forEach(b=>b.onclick=()=>{const [k,d]=b.dataset.pm.split(':');const l=LIM[k];F[k]=Math.max(l[0],Math.min(l[1],F[k]+ +d));saveF();modeSheet()});
  S.querySelectorAll('[data-pt]').forEach(b=>b.onclick=()=>{F[b.dataset.pt]=!F[b.dataset.pt];b.setAttribute('aria-checked',F[b.dataset.pt]);saveF()});
  $('#pmOk').onclick=()=>{closeSheet();openFocus()}}
function fStart(phase,round){const up=F.mode==='up'&&phase==='focus';FR={phase,round,start:Date.now(),end:up?0:Date.now()+fPhaseLen(phase)*60000,paused:false,up};
  if(phase==='focus')playSet(F);else stopSet();
  clearInterval(Z.fT);Z.fT=setInterval(fTick,500);chime(phase==='focus'?660:520,1,.12);openFocus()}
function fPause(){if(!FR)return;if(!FR.paused){FR.paused=true;FR.left=FR.up?0:FR.end-Date.now();FR.el=Date.now()-FR.start;stopSet()}else{FR.paused=false;if(FR.up)FR.start=Date.now()-FR.el;else FR.end=Date.now()+FR.left;if(FR.phase==='focus')playSet(F)}
  const b=$('#fcPause');if(b){b.innerHTML=FR.paused?IC.play:IC.pause}fTick()}
function fLogFocus(ms){const min=ms/60000;if(min>=.5)logAdd({k:'focus',min:+min.toFixed(1),snd:F.snd||'',tag:F.tag,mode:F.mode})}
function fEnd(manual,re=true){if(!FR)return;if(FR.phase==='focus'&&!FR.wait){const ms=FR.paused?(FR.up?FR.el:fPhaseLen('focus')*60000-FR.left):(Date.now()-FR.start);fLogFocus(ms)}
  clearInterval(Z.fT);FR=null;stopSet();if(re&&zenKind==='focus')openFocus()}
function fTick(){const t=$('#fcTime'),sub=$('#fcSub');if(!FR)return;
  const r=FR;let left=r.paused?r.left:r.end-Date.now(),el=r.paused?r.el:Date.now()-r.start;
  if(t)t.textContent=r.wait?mmss(fPhaseLen(r.phase)*60):r.up?mmss(el/1000):mmss(left/1000);
  if(sub)sub.textContent=r.wait?(r.phase==='focus'?'次の集中をはじめましょう':'休憩をはじめましょう'):r.paused?'一時停止中':r.phase==='focus'?'':r.phase==='short'?'短い休憩':'長い休憩';
  if(r.up||r.paused||r.wait||left>0)return;
  chime(880,1.6);buzz([200,100,200]);
  if(r.phase==='focus'){fLogFocus(fPhaseLen('focus')*60000);
    if(F.mode!=='pomo'||r.round>=F.cycles){clearInterval(Z.fT);FR=null;stopSet();toast('おつかれさまでした');if(zenKind==='focus')openFocus();return}
    const ph=r.round%F.every===0?'long':'short';if(F.autoBrk)fStart(ph,r.round);else{FR={phase:ph,round:r.round,wait:true,end:0,start:0};stopSet();if(zenKind==='focus')openFocus()}}
  else{if(F.autoFocus)fStart('focus',r.round+1);else{FR={phase:'focus',round:r.round+1,wait:true,end:0,start:0};if(zenKind==='focus')openFocus()}}}
/* =====================================================================
   呼吸法
   ===================================================================== */
const BR={
  b478:{n:'4-7-8呼吸法',tag:'就寝前に',seq:[['in',4],['hold',7],['out',8]]},
  b448:{n:'4-4-8呼吸法',tag:'はじめての人に',seq:[['in',4],['hold',4],['out',8]]},
  b44:{n:'4拍呼吸法',tag:'いつでも手軽に',seq:[['in',4],['out',4]]},
  box:{n:'ボックス呼吸',tag:'集中・緊張する前に',seq:[['in',4],['hold',4],['out',4],['hold',4]]},
  eq55:{n:'等間隔呼吸',tag:'気持ちを落ちつける',seq:[['in',5],['out',5]]},
  b46:{n:'安眠呼吸',tag:'ふとんの中で',seq:[['in',4],['out',6]]},
  b426:{n:'ストレスをほどく呼吸',tag:'イライラしたとき',seq:[['in',4],['hold',2],['out',6]]},
  b66:{n:'体をゆるめる呼吸',tag:'肩の力をぬく',seq:[['in',6],['out',6]]},
  b711:{n:'心をほぐす呼吸',tag:'不安なとき',seq:[['in',7],['out',11]]},
  b42:{n:'エネルギー呼吸',tag:'朝・眠気ざまし',seq:[['in',4],['out',2]]}};
const BL={in:'吸って',hold:'止めて',out:'吐いて'},BS={in:'鼻から、ゆっくり',hold:'そのまま、楽にして',out:'口から、細く長く'};
const BMIN=[...Array(60)].map((_,i)=>i+1);
const B=Object.assign({m:'b478',min:3,snd:'',bgm:''},store.get('breath4',{}));if(!BR[B.m])B.m='b478';
const saveB=()=>store.set('breath4',{m:B.m,min:B.min,snd:B.snd,bgm:B.bgm});
let BRN=null;
const patHTML=M=>`<div class="b3pat">${M.seq.map(([k,s])=>`<span><b>${s}</b><em>${BL[k]}</em></span>`).join('<i></i>')}</div>`;
function openBreath(){const M=BR[B.m];
  openZen(`${head('breath','呼吸法')}
  <div class="b3stage"><div class="b3orb idle">${blobSVG()}</div>${patHTML(M)}</div>
  <div class="zopts">
   <div class="b3methods">${Object.entries(BR).map(([k,v])=>`<button data-bm="${k}" class="${k===B.m?'on':''}"><b>${v.n}</b><em>${v.tag}</em></button>`).join('')}</div>
   ${picker('b3Pick',BMIN,B.min,{num:true,major:v=>v%5===0})}
   <div class="zsel2">${selRow('b3Snd','音',sndLabel(B))}</div>
   <div class="zbtns"><button class="btn" id="b3Go">ととのえる</button></div></div>`,'breath');
  bindHead();
  document.querySelectorAll('[data-bm]').forEach(b=>b.onclick=()=>{B.m=b.dataset.bm;saveB();document.querySelectorAll('[data-bm]').forEach(x=>x.classList.toggle('on',x===b));const p=$('.b3pat');if(p)p.outerHTML=patHTML(BR[B.m])});
  bindPicker('b3Pick',(v,live)=>{B.min=v;if(!live)saveB()});
  $('#b3Snd').onclick=()=>sndPick('breath',B,()=>{saveB();openBreath()});
  $('#b3Go').onclick=bStart;Z.kick()}
function bStart(){saveB();BRN={k:0,t0:0,total:B.min*60000,pre:true};Z.imm=true;
  const fx=[...Array(34)].map(()=>{const s=(1+Math.random()*2.2).toFixed(1);return `<span style="left:${(Math.random()*100).toFixed(1)}%;width:${s}px;height:${s}px;animation-duration:${(9+Math.random()*10).toFixed(1)}s;animation-delay:-${(Math.random()*18).toFixed(1)}s;opacity:${(.25+Math.random()*.6).toFixed(2)}"></span>`}).join('');
  openZen(`<div class="b3run" id="b3Run"><div class="b3fx">${fx}</div>
   <div class="b3center"><div class="b3orb" id="b3Orb">${blobSVG()}</div><div class="b3say" id="b3Say"><b></b><small></small></div></div>
   <div class="b3pre" id="b3Pre"><b id="b3Cd">3</b><p>丸がふくらんだら、鼻から吸って<br>しぼんでいくときに、ゆっくり吐きましょう</p></div>
   <div class="b3foot"><b id="b3Left">${mmss(B.min*60)}</b><span class="b3hold"><svg viewBox="0 0 20 20"><circle cx="10" cy="10" r="8"/><circle cx="10" cy="10" r="8" class="hp" pathLength="100"/></svg>長押しで、途中でも終了します</span></div></div>`,'breath');
  playSet(B);Z.kick();
  // 長押しで終了
  const run=$('#b3Run');let ht=0;const cancel=()=>{clearTimeout(ht);run.classList.remove('holding')};
  run.addEventListener('pointerdown',()=>{run.classList.add('holding');ht=setTimeout(()=>{run.classList.remove('holding');buzz(40);stopBreath(true)},1300)});
  ['pointerup','pointercancel','pointerleave'].forEach(ev=>run.addEventListener(ev,cancel));
  run.addEventListener('contextmenu',e=>e.preventDefault());
  // 3・2・1
  let c=3;const cd=()=>{if(!BRN)return;const el=$('#b3Cd');if(!el)return;if(c>0){el.textContent=c;el.classList.remove('pop');void el.offsetWidth;el.classList.add('pop');c--;Z.bT=setTimeout(cd,1000)}else{el.textContent='スタート';el.classList.add('go');Z.bT=setTimeout(()=>{const p=$('#b3Pre');if(p)p.classList.add('hide');BRN.pre=false;BRN.t0=Date.now();clearInterval(Z.bI);Z.bI=setInterval(bLeft,250);bStep()},700)}};cd()}
function bLeft(){if(!BRN||BRN.pre)return;const l=$('#b3Left');if(l)l.textContent=mmss(Math.max(0,BRN.total-(Date.now()-BRN.t0))/1000)}
function bStep(){if(!BRN||!$('#b3Orb'))return;const M=BR[B.m],[k,sec]=M.seq[BRN.k];
  const orb=$('#b3Orb');orb.className='b3orb ph-'+k;
  orb.style.transition=`transform ${sec}s ${k==='in'?'cubic-bezier(.33,.05,.4,1)':'cubic-bezier(.45,0,.55,1)'}`;
  if(k!=='hold')orb.style.transform=`scale(${k==='in'?1:.08})`;
  const say=$('#b3Say');say.classList.remove('show');void say.offsetWidth;say.querySelector('b').textContent=BL[k];say.querySelector('small').textContent=BS[k];say.classList.add('show');buzz(15);
  clearTimeout(Z.bT);Z.bT=setTimeout(()=>{if(!BRN)return;BRN.k++;if(BRN.k>=M.seq.length){BRN.k=0;if(Date.now()-BRN.t0>=BRN.total-500){bDone();return}}bStep()},sec*1000)}
function bDone(){const min=(Date.now()-BRN.t0)/60000;logAdd({k:'breath',min:+min.toFixed(1),snd:B.snd||'',m:BR[B.m].n});clearTimeout(Z.bT);clearInterval(Z.bI);BRN=null;stopSet();buzz([60,80,60]);
  const s=$('#b3Say');if(s){s.querySelector('b').textContent='おつかれさまでした';s.querySelector('small').textContent='からだが、少しゆるみましたね';s.classList.add('show','done')}const o=$('#b3Orb');if(o){o.style.transition='transform 2.4s ease';o.style.transform='scale(.45)'}
  const f=$('.b3foot');if(f)f.style.opacity=0;setTimeout(()=>{if(zenKind==='breath'&&!BRN)openBreath()},2800)}
function stopBreath(manual,re=true){clearTimeout(Z.bT);clearInterval(Z.bI);if(BRN){const min=BRN.t0?(Date.now()-BRN.t0)/60000:0;if(manual&&min>=.5)logAdd({k:'breath',min:+min.toFixed(1),snd:B.snd||'',m:BR[B.m].n});BRN=null;stopSet();if(re&&zenKind==='breath')openBreath()}}
/* =====================================================================
   仮眠
   ===================================================================== */
const NMIN=[...Array(60)].map((_,i)=>i+1);
const NWAKE=[['風鈴','風鈴','やさしい音色'],['鳥の声','鳥の声','朝の森のように'],['chime','やさしいチャイム','ポーンと静かに'],['竹笛のメロディー','竹笛','ゆったりしたメロディー']];
const N=Object.assign({min:5,snd:'',bgm:'',wake:'風鈴',ramp:true},store.get('nap3',{}));const saveN=()=>store.set('nap3',N);if(!NMIN.includes(N.min))N.min=Math.max(1,Math.min(60,Math.round(N.min)||5));
let NR=null;
const NTIP=new Proxy({},{get:(_,k)=>{const v=+k;return v<5?'ちょっと目をとじる':v<10?'ひと休み':v<20?'さっと回復':v<30?'パワーナップ':v<=45?'しっかり休む':'ぐっすり休む'}});
const fx=n=>[...Array(n)].map(()=>{const s=(1+Math.random()*2).toFixed(1);return `<span style="left:${(Math.random()*100).toFixed(1)}%;width:${s}px;height:${s}px;animation-duration:${(12+Math.random()*12).toFixed(1)}s;animation-delay:-${(Math.random()*22).toFixed(1)}s;opacity:${(.15+Math.random()*.45).toFixed(2)}"></span>`}).join('');
function openNap(){const r=NR;
  if(r){Z.imm=true;openZen(`<div class="nzr${r.pre?' pre':''}"><div class="b3fx">${fx(22)}</div>
    <div class="nzr-c"><div class="nzr-t" id="nTime">${r.pre?'':mmss(N.min*60)}</div><div class="nzr-s" id="nSub">${r.ring?'おはようございます':'おやすみなさい'}</div></div>
    ${r.pre?`<div class="b3pre" id="nPre"><b id="nCd">10</b><p>スマホを置いて<br>楽な姿勢になりましょう</p></div>`:''}
    <div class="nzr-bot">${r.ring?`<button class="zic" id="nStop" aria-label="起きた">${IC.check}</button>`:`<button class="zic ghost" id="nStop" aria-label="やめる">${IC.stop}</button>`}</div></div>`,'nap');
    $('#nStop').onclick=()=>nStop();nTick();return}
  openZen(`${head('nap','仮眠')}
  <div class="nz"><div class="nz-mid"><div class="fz-time nz-time" id="nTime">${N.min+':00'}</div><div class="fcsub" id="nSub">${NTIP[N.min]||''}</div></div>
   ${picker('nPick',NMIN,N.min,{major:v=>v===1||v%5===0})}
   <div class="zsel2">${selRow('nSnd','眠る音',sndLabel(N))}${selRow('nWake','起きる音',(NWAKE.find(x=>x[0]===N.wake)||NWAKE[0])[1])}<div class="zsel zsw"><span class="zsel-l">だんだん大きくして起こす</span><button class="switch" role="switch" aria-checked="${N.ramp}" id="nRamp"></button></div></div>
   <div class="zbtns"><button class="btn" id="nGo">目をとじる</button></div></div>`,'nap');
  bindHead();
  bindPicker('nPick',(v,live)=>{N.min=v;const t=$('#nTime');if(t)t.textContent=v+':00';const s=$('#nSub');if(s)s.textContent=NTIP[v]||'';if(!live)saveN()});
  $('#nSnd').onclick=()=>sndPick('nap',N,()=>{saveN();openNap()});
  $('#nWake').onclick=wakeSheet;
  $('#nRamp').onclick=e=>{N.ramp=!N.ramp;e.currentTarget.setAttribute('aria-checked',N.ramp);saveN()};
  $('#nGo').onclick=nBegin}
function wakePrev(k){wakeStop();if(k==='chime'){chime(660,2,.2);Z.wp='chime';Z.wT=setTimeout(wakeStop,2200)}else{const s=byName[k];if(s&&!isLocked(s)&&!isManualOn(s.id)){toggleSound(s.id);Z.wp=s.id;Z.wT=setTimeout(wakeStop,6000)}}}
function wakeStop(){clearTimeout(Z.wT);if(Z.wp&&Z.wp!=='chime'&&isManualOn(Z.wp))toggleSound(Z.wp);Z.wp=null}
Z.wakeStop=wakeStop;
function wakeSheet(){const draw=()=>{openSheet(`<h2>起きる音</h2><div class="zbl">${NWAKE.map(([k,n,d])=>`<div class="zbr zwk${k===N.wake?' on':''}" data-wk="${k}"><button class="zwk-p${Z.wp&&(Z.wp===k||(byName[k]&&Z.wp===byName[k].id))?' on':''}" data-wp="${k}" aria-label="試聴">${Z.wp&&(Z.wp===k||(byName[k]&&Z.wp===byName[k].id))?IC_STOPS:IC_PLAY}</button><span><b>${n}</b><small>${d}</small></span><i class="ck"></i></div>`).join('')}</div><button class="btn zsp-ok" id="wkOk">これにする</button>`);
    document.querySelectorAll('[data-wk]').forEach(b=>b.onclick=e=>{if(e.target.closest('[data-wp]'))return;N.wake=b.dataset.wk;saveN();draw()});
    document.querySelectorAll('[data-wp]').forEach(b=>b.onclick=()=>{const k=b.dataset.wp,on=b.classList.contains('on');if(on)wakeStop();else wakePrev(k);draw()});
    $('#wkOk').onclick=()=>{wakeStop();closeSheet();openNap()}};draw()}
function nBegin(){saveN();NR={pre:true,t0:0};playSet(N);openNap();let c=10;
  const cd=()=>{if(!NR||!NR.pre)return;const el=$('#nCd');if(!el)return;if(c>0){el.textContent=c;el.classList.remove('pop');void el.offsetWidth;el.classList.add('pop');c--;Z.nC=setTimeout(cd,1000)}else{NR={end:Date.now()+N.min*60000,t0:Date.now()};const p=$('#nPre');if(p)p.classList.add('hide');const nz=$('.nzr');if(nz)nz.classList.remove('pre');clearInterval(Z.nT);Z.nT=setInterval(nTick,500);nTick()}};cd()}
function nTick(){const t=$('#nTime');if(!NR||NR.pre)return;const left=NR.end-Date.now();if(t&&!NR.ring)t.textContent=mmss(left/1000);
  if(!NR.ring&&left<=0){NR.ring=true;logAdd({k:'nap',min:N.min,snd:N.snd||''});stopSet();let v=N.ramp?.05:.2,c=0;const ring=()=>{if(!NR||!NR.ring)return;if(N.wake==='chime'||!byName[N.wake])chime(660,2,v);else if(c===0)sndOn(N.wake);v=Math.min(.3,v+.03);buzz(300);c++;Z.nR=setTimeout(ring,4000)};ring();if(zenKind==='nap')openNap()}}
function nStop(re=true){if(NR&&!NR.ring&&!NR.pre){const min=(Date.now()-NR.t0)/60000;if(min>=1)logAdd({k:'nap',min:+min.toFixed(1),snd:N.snd||''})}clearInterval(Z.nT);clearTimeout(Z.nR);clearTimeout(Z.nC);const was=NR&&NR.ring;NR=null;stopSet();if(was)sndOff();if(re&&zenKind==='nap')openNap()}
/* ---------- ホームのカード・出入り ---------- */
window.updateFocusCard=function(){};
window.openFocus=openFocus;window.openBreath=openBreath;window.openNap=openNap;window.stopBreath=stopBreath;
const _close=window.closeZen;window.closeZen=function(){if(zenKind==='breath')stopBreath(true,false);_close&&_close();if(FR)fEnd(false,false);if(NR)nStop(false);pvStop();stopSet()};
const _open=window.openZen;window.openZen=function(h,k){const imm=!!Z.imm;Z.imm=false;const sc=!imm&&$('#zen')&&zenKind===k&&!$('#zen').classList.contains('imm')?$('#zen').scrollTop:0;_open(h,k);const z=$('#zen');z.classList.toggle('imm',imm);$('#zenX').onclick=window.closeZen;z.scrollTop=sc;Z.kick()};
const _os=window.openSheet;window.openSheet=function(h,k){$('#sheet').classList.remove('zst-sheet');return _os(h,k)};
const _cs=window.closeSheet;window.closeSheet=function(){if(PV.on)pvStop();if(Z.wp)wakeStop();return _cs.apply(this,arguments)};
Z.bindCards=()=>{document.querySelectorAll('[data-zc]').forEach(b=>b.onclick=()=>({breath:openBreath,focus:openFocus,nap:openNap})[b.dataset.zc]())};
})();
Z2.bindCards();