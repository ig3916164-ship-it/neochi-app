
/* ===== 羊をかぞえる：全画面（声ごとの色の世界）。画面をタップすると調整が出る ===== */
function vcRemain(){if(!VP)return '';const v=VC_LIST.find(x=>x.k===VP.k);if(VP.loading)return '準備中 '+Math.round((VP.dl||0)*100)+'%';
  if(VP.wait){const l=VP.hold?VP.left/1000:Math.max(0,VC_DELAY[v.g]-(Date.now()-VP.t0)/1000);return 'まもなく声が始まります '+Math.ceil(l)+'秒'}
  const a=VP.el,d=a.duration||0;return d?'のこり '+vcFmt(d-a.currentTime):''}
function vcMixSync(){if(!VP)return;const s=$('#mixSub');if(s&&s.dataset.vc)s.textContent=vcRemain()+(bgmId?'・♪ '+(MUSIC_JA[bgmId]||byId[bgmId].n):'')+(vcPaused()?'・一時停止中':'')}
function vcFull(k){const v=VC_LIST.find(x=>x.k===k);if(!v)return;let w=$('#vcf');if(!w){w=document.createElement('div');w.id='vcf';document.body.appendChild(w)}
  const stars=Array.from({length:54},()=>{const r=Math.random(),q=Math.random();return `<i style="left:${(r*100).toFixed(1)}%;top:${(q*62).toFixed(1)}%;--d:${(2+r*4).toFixed(1)}s;--o:${(.25+q*.6).toFixed(2)};width:${q>.85?3:2}px;height:${q>.85?3:2}px"></i>`}).join('');
  w.style.setProperty('--vc',v.c);w.style.setProperty('--vc2',v.c2);w.dataset.k=k;w.classList.remove('set');
  w.innerHTML=`<div class="vcfsky">${stars}</div><div class="vcfglow"></div><div class="vcfhill"></div><img class="vcfflock" src="img/vc/flock.png" alt="">
   <button class="vcfx" id="vcfX" aria-label="とじる"><svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></button>
   <div class="vcfin"><small class="vcfk">羊をかぞえる</small><h2>${v.t}</h2><p>${v.d}</p>
    <div class="vcfsheep"><img src="img/vc/${v.img||'one2'}.png" alt=""></div>
    <button class="vcfp" id="vcfP" aria-label="再生・一時停止"></button>
    <div class="vcft" id="vcfT"></div><div class="vcfbar"><i id="vcfB"></i></div>
    <small class="vcfhint">画面をタップすると、声とBGMの大きさを変えられます</small></div>
   <div class="vcfset" id="vcfSet"><div class="vcfgrab"></div>${vcSetHTML().replace(' id="vcSet"','').replace('class="vcset','class="vcset open')}</div>`;
  requestAnimationFrame(()=>w.classList.add('on'));document.body.classList.add('vcf-mode');
  $('#vcfX').onclick=e=>{e.stopPropagation();vcFullClose()};
  $('#vcfP').onclick=e=>{e.stopPropagation();if(VP&&VP.k===k)vcToggle();else vcPlay(k)};
  w.onclick=e=>{if(e.target.closest('#vcfSet,#vcfP,#vcfX'))return;w.classList.toggle('set')};
  const S=$('#vcfSet');S.querySelectorAll('[data-vb]').forEach(b=>b.onclick=()=>{const id=b.dataset.vb;vcSave({bgm:id});S.querySelectorAll('[data-vb]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
    const bv=S.querySelector('#vcBV');bv.disabled=!id;bv.closest('.vcsl').classList.toggle('off',!id);
    if(VP){if(VP.bgm&&VP.bgm!==id){if(bgmId===VP.bgm)toggleBgm(VP.bgm);VP.bgm=null}if(id)vcBgmStart()}refresh()});
  S.querySelector('#vcVV').oninput=e=>{const x=e.target.value/100;vcSave({vv:x});if(VP&&VP.g)try{VP.g.gain.setTargetAtTime(vcGain(x),ctx.currentTime,.05)}catch(_){}};
  S.querySelector('#vcBV').oninput=e=>{const x=e.target.value/100;vcSave({bv:x});if(VP&&VP.bgm&&active.has(VP.bgm))setUi(VP.bgm,x)};
  vcFullSync()}
function vcFullClose(){const w=$('#vcf');if(!w)return;w.classList.remove('on','set');document.body.classList.remove('vcf-mode');setTimeout(()=>{if(!w.classList.contains('on'))w.remove()},450);
  const z=$('#zenIn');if(z&&z.querySelector('#vcSet')){const c=vcSet();const vv=z.querySelector('#vcVV'),bv=z.querySelector('#vcBV');if(vv)vv.value=Math.round(c.vv*100);if(bv){bv.value=Math.round(c.bv*100);bv.disabled=!c.bgm;bv.closest('.vcsl').classList.toggle('off',!c.bgm)}z.querySelectorAll('[data-vb]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.vb===(c.bgm||''))))}
  refresh()}
function vcFullSync(){const w=$('#vcf');if(!w)return;const k=w.dataset.k,on=VP&&VP.k===k,pl=on&&!VP.loading&&!vcPaused();
  const p=$('#vcfP');if(p){const h=pl?VC_PAUSE:VC_PLAY;if(p.innerHTML!==h)p.innerHTML=h}w.classList.toggle('pl',!!pl);
  const t=$('#vcfT');if(t)t.textContent=on?vcRemain()+(vcPaused()?'・一時停止中':''):'タップして流す';
  const b=$('#vcfB');if(b){const a=on&&VP.el;b.style.width=(a&&a.duration&&!VP.wait?a.currentTime/a.duration*100:0)+'%'}}
