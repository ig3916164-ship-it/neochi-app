/* ===== シリーズ（〇〇系とひとつに）：上に大きなカードを横にすべらせ、下にその仲間の音。5秒ずつ聴きくらべもできる ===== */
const SR_GROUPS=[['seri','仲間で','同じ仲間の音を聴きくらべる'],['kei','手ざわりで','カリカリ・ふわふわ…音の感じでさがす']];
let srGrp=store.get('srGrp','seri'),srSel={seri:0,kei:0};
const srSet=g=>g==='kei'?KEI:SERI;
/* シリーズの中身：決めておいた音＋名前から見つかる仲間（非表示・未収録はのぞく） */
const SR_RX={s_kb:/キーボード|タイプライター/,s_pick:/耳かき|耳の奥をカリカリ|クリクリ/,s_swab:/綿棒|梵天/,s_shampoo:/シャンプー|トリートメント|髪洗い/,s_tap:/タッピング|叩く|トントン|ノック/,s_clock:/時計/,s_paper:/紙|本を|ページ|ペン|鉛筆|万年筆|チョーク|封筒/,s_spray:/スプレー|霧吹き|ミスト/,s_step:/歩く|散歩|踏む|足音/,s_noise:/ノイズ/,s_drone:/ドローン/,s_wave:/波/,s_breath:/寝息|心音|呼吸|いびき/,
 karikari:/カリカリ|耳かき|鉛筆|爪で/,pachipachi:/パチパチ|焚き火|暖炉|炎|はぜ|線香花火|薪/,goshigoshi:/ゴシゴシ|泡立て|こする|シャンプー/,fuwafuwa:/ふわ|ブラシ|梵天|なでる/,nyurunyuru:/オイル|ジェル|ローション|スライム/,shakashaka:/シャカ|ブラッシング|歯ブラシ|マラカス/,kasakasa:/カサカサ|葉ずれ|紙を丸める|落ち葉/,sarasara:/さらさら|サラサラ|砂|米を流す/,tonton:/トントン|とんとん|叩く|タッピング/,chikutaku:/時計/,potsupotsu:/雨どい|水滴|しずく|ぽたぽた|ぽつ/,zaza:/土砂降り|本降り|雷雨|嵐/,chapuchapu:/ちゃぷ|湯船|水を触る|桟橋|水たまり/,kopokopo:/コポコポ|ドリップ|ポンプ|注ぐ/,shuwashuwa:/シュワ|炭酸/,zakuzaku:/雪の上|砂利|ザク|踏む/,rinrin:/鈴|風鈴|ベル/,gorogoro:/ゴロゴロ|雷/,goo:/ゴォー|換気扇|ドライヤー|飛行機|新幹線|ハイウェイ/,saa:/ホワイトノイズ|シャワー|滝|ミスト/,susu:/寝息|すーすー|呼吸/,tokutoku:/心音|トクトク|鼓動/};
const srList=k=>{const ok=s=>s&&!s.missing&&!s.hid&&!s.bgm&&s.file;const a=k[4].map(id=>byId[id]).filter(ok),seen=new Set(a.map(s=>s.id)),rx=SR_RX[k[0]];
  if(rx)ALLS.forEach(s=>{if(ok(s)&&!seen.has(s.id)&&rx.test(s.n)){seen.add(s.id);a.push(s)}});return a.slice(0,24)};
const srCol=(g,k)=>g==='kei'?(KEI_C[k[0]]||'#9bb'):(()=>{const x=srList(k)[0];return x?iconCol(x):'#9bb'})();
const srIco=(g,k)=>g==='kei'?`<svg viewBox="0 0 24 24">${KEI_IC[k[0]]||''}</svg>`:(()=>{const x=srList(k)[0];return x?svg(x.icon):''})();
function seriSheet(g,i){if(g)srGrp=g;if(i!=null)srSel[srGrp]=i;
  openZen(`<div class="srh"><small class="srk">SERIES</small><h2 class="sh-t">シリーズ</h2><p class="sub">仲間の音や、音の手ざわりで、聴きくらべる</p></div>
   <div class="srseg" id="srSeg">${SR_GROUPS.map(([k,n])=>`<button data-srg="${k}" aria-pressed="${k===srGrp}">${n}</button>`).join('')}<i class="srsegi"></i></div>
   <div class="srrail" id="srRail"></div><div id="srBody"></div>`,'kei');
  $('#srSeg').querySelectorAll('[data-srg]').forEach(b=>b.onclick=()=>{if(srGrp===b.dataset.srg)return;srGrp=b.dataset.srg;store.set('srGrp',srGrp);srDraw(true)});
  srDraw(true)}
function srDraw(full){const g=srGrp,S=srSet(g).map((k,i)=>[k,i]).filter(([k])=>srList(k).length);if(!S.length)return;if(!S.some(([,i])=>i===srSel[g]))srSel[g]=S[0][1];
  const seg=$('#srSeg');seg.querySelectorAll('[data-srg]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.srg===g)));seg.classList.toggle('r',g==='kei');
  const rail=$('#srRail');
  if(full){rail.innerHTML=S.map(([k,i])=>{const L=srList(k),c=srCol(g,k);return `<button class="src" data-sr="${i}" aria-pressed="${i===srSel[g]}" style="--sc:${c}"><span class="srcico">${srIco(g,k)}</span><b>${k[1]}${g==='kei'?'<i>系</i>':''}</b><small>${L.length}の音</small><span class="srcmini">${L.slice(0,4).map(x=>icoMini(x,'sm')).join('')}</span></button>`}).join('');
    rail.querySelectorAll('[data-sr]').forEach(b=>b.onclick=()=>{srSel[g]=+b.dataset.sr;rail.querySelectorAll('[data-sr]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
      const r=rail.getBoundingClientRect(),br=b.getBoundingClientRect();rail.scrollBy({left:br.left-r.left-(r.width-br.width)/2,behavior:'smooth'});srBody()});
    requestAnimationFrame(()=>{const b=rail.querySelector('[aria-pressed="true"]');if(b)rail.scrollLeft=b.offsetLeft-(rail.clientWidth-b.offsetWidth)/2})}
  srBody()}
function srBody(){const g=srGrp,k=srSet(g)[srSel[g]],L=srList(k),el=$('#srBody');if(!el||!k)return;const c=srCol(g,k);
  el.style.setProperty('--sc',c);el.classList.remove('srin');void el.offsetWidth;el.classList.add('srin');
  el.innerHTML=`<div class="srhd"><span class="srhdico">${srIco(g,k)}</span><span class="srhdt"><b>${k[1]}${g==='kei'?'系':''}</b><small>${k[2]}</small></span></div>
   <button class="srplay" id="srPlay" type="button"><svg viewBox="0 0 24 24"><path d="M8.2 5.8v12.4L18.6 12z"/></svg>${L.length}の音を、5秒ずつ聴きくらべる</button>
   <div class="grid" id="keiGrid">${L.map(s=>tileHTML(s)).join('')}</div>`;
  bindTiles($('#keiGrid'),toggleSound);
  $('#srPlay').onclick=()=>{const ids=L.filter(x=>!isLocked(x)&&x.file).map(x=>x.id);if(!ids.length){toast('この中に流せる音がありません');return}closeZen();sampStartIds(k[1]+(g==='kei'?'系':''),ids)}}
function keiHome(){seriSheet('kei')}
