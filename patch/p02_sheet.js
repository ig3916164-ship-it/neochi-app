function sampSheet(fromMix){if(fromMix&&!SP_TH.some(t=>t.k===spSet.th))spSet.th='mix';
  /* 全画面：上に星空と文字盤、テーマはカードでえらぶ、下に「はじめる」 */
  const IC={rand:'<path d="M4 7h3.5c2.5 0 3.5 1.2 5 4.2S16 17 18.5 17H20M4 17h3.5c1.2 0 2-.3 2.7-.9M15.8 7.9c.7-.6 1.5-.9 2.7-.9H20M17.5 4.5 20 7l-2.5 2.5M17.5 14.5 20 17l-2.5 2.5"/>',fav:'<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.6 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>',mix:'<circle cx="9" cy="12" r="5"/><circle cx="15" cy="12" r="5"/>'};
  const icon=t=>{if(IC[t.k])return `<span class="sptic"><svg viewBox="0 0 24 24">${IC[t.k]}</svg></span>`;const x=spPool(t)[0];return x?`<span class="sptic">${icoMini(x)}</span>`:'<span class="sptic"></span>'};
  const SECS=[3,5,8,10];if(!SECS.includes(spSet.sec))spSet.sec=5;
  openZen(`<div class="sph"><div class="sphimg" style="background-image:url(img/pg/samp.jpg)"><svg class="sphdial" viewBox="0 0 100 100" fill="none" stroke="#fff" stroke-linecap="round"><circle cx="50" cy="50" r="34" stroke-width=".6" opacity=".45"/><circle cx="50" cy="50" r="24" stroke-width=".4" opacity=".22"/><path d="M50 16a34 34 0 0 1 32.3 23.5" stroke-width="1.3"/><g fill="#fff" stroke="none"><circle cx="50" cy="16" r="2.3"/><circle cx="82.3" cy="39.5" r="1.6"/><circle cx="70" cy="77.5" r="1.1" opacity=".45"/><circle cx="30" cy="77.5" r="1.1" opacity=".45"/><circle cx="17.7" cy="39.5" r="1.1" opacity=".45"/></g><text x="50" y="57" text-anchor="middle" fill="#fff" stroke="none" font-size="19" font-family="Zen Maru Gothic" font-weight="700">5</text></svg></div>
    <small class="spkick">SLEEP PROGRAM</small><h2 class="sh-t">5秒ずつ聴く</h2><p class="sub">えらんだテーマの音が、少しずつ次々に流れます。<br>気に入った音で止めて、そのまま流せます。</p></div>
   <section class="sps"><div class="spsh"><b>テーマ</b><small>どんな音を聴く？</small></div>
    <div class="spgrid">${SP_TH.map(t=>{const n=spPool(t).length;return `<button class="spcard" data-th="${t.k}" aria-pressed="${spSet.th===t.k}" ${n?'':'disabled'}>${icon(t)}<b>${t.n}</b><small>${n}の音</small><i class="spck"><svg viewBox="0 0 24 24"><path d="M6 12.5l4 4 8-9"/></svg></i></button>`}).join('')}</div></section>
   <section class="sps"><div class="spsh"><b>聴きかた</b></div>
    <div class="spset"><div class="sprow"><span>1つの音の長さ</span><span class="spseg">${SECS.map(v=>`<button data-sec="${v}" aria-pressed="${spSet.sec===v}">${v}秒</button>`).join('')}</span></div>
    <label class="sprow"><span>最初にささやく<small>テーマに合うささやきから始まります</small></span><input type="checkbox" class="spsw" id="spWh" ${spSet.wh?'checked':''}></label></div></section>
   <div class="spgo"><button class="spgob" id="spGo" type="button"><svg viewBox="0 0 24 24"><path d="M8.2 5.8v12.4L18.6 12z"/></svg>はじめる</button></div>`,'samp');
  const z=$('#zenIn');
  z.querySelectorAll('[data-th]').forEach(b=>b.onclick=()=>{spSet.th=b.dataset.th;store.set('spSet',spSet);z.querySelectorAll('[data-th]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))});
  z.querySelectorAll('[data-sec]').forEach(b=>b.onclick=()=>{spSet.sec=+b.dataset.sec;store.set('spSet',spSet);z.querySelectorAll('[data-sec]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)))});
  $('#spWh').onchange=e=>{spSet.wh=e.target.checked;store.set('spSet',spSet)};
  $('#spGo').onclick=()=>{closeZen();sampStart()}}
