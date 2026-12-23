# 12/23夜：①サウンド一覧のスワイプで、検索とチップも横にすべる（マイミックスに入るときのカクンをなくす）
#          ②全画面の再生画面（レシピ・気分のミックス）。左上の∨で下の再生バーへ、画面タップで背景だけに
#          ③瞑想・朗読も羊と同じ全画面に。全画面は「設定が見えている → タップで絵だけ」に
#          ④「いまの気分は？」の提案に、瞑想・朗読・羊・公式レシピもまぜる
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
# ---------- ① 横スワイプ ----------
rep("""let mk='';const mark=m=>{if(m===mk)return;mk=m;document.querySelectorAll('.modes button[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===m)));
      $('#chips').style.display=m==='sound'?'':'none';""","""let mk='';const mark=m0=>{if(m0===mk)return;mk=m0;document.querySelectorAll('.modes button[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===m0)));
      /* スワイプ中は、検索とチップを「たたまない形」のまま保つ（マイミックスとの行き来では、検索ごと横にすべらせる） */
      const m=shifted&&(m0==='mix'||cur===2)?'music':m0;
      $('#chips').style.display=m==='sound'?'':'none';""")
rep("""    function shift(){const st=document.querySelector('#v-sound .sticky'),sb=st?st.getBoundingClientRect().bottom:0,pt=P.getBoundingClientRect().top;off=Math.max(0,sb-pt);shifted=true;
      pages.forEach((x,k)=>{x.style.transform=k===cur||!off?'':`translate3d(0,${off}px,0)`})}""","""    let hxH=0;const hxEls=()=>[$('#qForm'),$('#chips'),$('#mchips')].filter(Boolean);
    function shift(){const st=document.querySelector('#v-sound .sticky');
      /* マイミックスでは検索とチップがたたまれる。その高さ（hxH）ぶん、ミックスのページを上にずらして見せ、切りかわる瞬間に段差が出ないようにする */
      if(st){st.classList.add('hxm');if(cur===2){st.classList.remove('mixm');$('#mchips').style.display='';$('#chips').style.display='none';$('#xchips').style.display='none'}
        const a=st.getBoundingClientRect().height;st.classList.add('mixm');const b=st.getBoundingClientRect().height;st.classList.remove('mixm');hxH=Math.max(0,a-b)}
      const sb=st?st.getBoundingClientRect().bottom:0,pt=P.getBoundingClientRect().top;off=Math.max(0,sb-pt);shifted=true;
      pages.forEach((x,k)=>{const y=(k===cur?0:off)-(k===2?hxH:0);x.style.transform=y?`translate3d(0,${y}px,0)`:''})}""")
rep("""      else pages.forEach(x=>x.style.transform='');shifted=false;off=0;setH();mk=''}""","""      else pages.forEach(x=>x.style.transform='');
      hxEls().forEach(el=>{el.style.transform=''});{const st=document.querySelector('#v-sound .sticky');if(st){st.classList.toggle('mixm',mode==='mix');
        $('#chips').style.display=(mode==='sound'||mode==='fav')?'':'none';$('#mchips').style.display=mode==='music'?'':'none';$('#xchips').style.display=mode==='mix'?'':'none';requestAnimationFrame(()=>st.classList.remove('hxm'))}}
      shifted=false;off=0;hxH=0;setH();mk=''}""")
rep("""mark(M[Math.min(M.length-1,Math.max(0,Math.round(f)))]);clearTimeout(stT);stT=setTimeout(settle,120)},{passive:true});""","""mark(M[Math.min(M.length-1,Math.max(0,Math.round(f)))]);
      if(shifted){const t=Math.min(1,Math.max(0,f-1)),x=t>.001?`translate3d(${(-t*W()).toFixed(1)}px,0,0)`:'';hxEls().forEach(el=>{el.style.transform=x})}
      clearTimeout(stT);stT=setTimeout(settle,120)},{passive:true});""")
rep("'#hsPager,#mix,#mixDel,#mixEdit,","'#npf,#vcf,#hsPager,#mix,#mixDel,#mixEdit,")
# ---------- ② バーをタップ：レシピ・気分のミックスは全画面へ ----------
rep("""if(typeof VP!=='undefined'&&VP){vcFull(VP.k);return}drawMix()};""","""if(typeof VP!=='undefined'&&VP){vcFull(VP.k);return}if(rp&&!rp.fast&&npfOpen('recipe'))return;if(condPlay&&active.size&&window._npfMix&&npfOpen('mix',window._npfMix))return;drawMix()};""")
rep("""playMix({items});condPlay=key;const x=box.querySelector('.condrail').scrollLeft;""","""playMix({items});condPlay=key;window._npfMix={title:C.m[i][0],kind:C.n+'のミックス',img:CDBG.has(key)?'img/cd/'+key+'.jpg':''};npfOpen('mix',window._npfMix);const x=box.querySelector('.condrail').scrollLeft;""")
# ---------- ④ 気分の提案に、瞑想・朗読・羊・公式レシピ ----------
rep("""</span></div>`}).join('')}</div>`:'');
  box.querySelectorAll('[data-cd]')""","""</span></div>`}).join('')}${condExtra(C)}</div>`:'');
  box.querySelectorAll('[data-cx]').forEach(b=>b.onclick=()=>condExtraGo(b.dataset.cx));
  box.querySelectorAll('[data-cd]')""")
# ---------- ③ 瞑想・朗読も全画面。全画面はタップで絵だけに ----------
rep("""$('#zenIn').querySelectorAll('[data-vc]').forEach(b=>b.onclick=()=>vcPlay(b.dataset.vc));vcBindSet();vcSync()}
function pgOpen""","""$('#zenIn').querySelectorAll('[data-vc]').forEach(b=>b.onclick=()=>{const k=b.dataset.vc;if(!(VP&&VP.k===k))vcPlay(k);vcFull(k)});vcBindSet();vcSync()}
function pgOpen""")
rep("""w.dataset.k=k;w.classList.remove('set');""","""w.dataset.k=k;w.dataset.g=v.g||'sheep';w.classList.remove('bare');w.classList.add('set');""")
rep("""<small class="vcfk">羊をかぞえる</small>""","""<small class="vcfk">${v.g==='medi'?'瞑想':v.g==='story'?'朗読':'羊をかぞえる'}</small>""")
rep("""<div class="vcfsheep"><img src="img/vc/${v.img||'one2'}.png" alt=""></div>""","""<div class="vcfsheep">${v.g==='medi'||v.g==='story'?`<img class="vcfline" src="img/pg/${v.g}_line.svg" alt="">`:`<img src="img/vc/${v.img||'one2'}.png" alt="">`}</div>""")
rep("""<small class="vcfhint">画面をタップすると、声とBGMの大きさ、数える間を変えられます</small>""","""<small class="vcfhint">画面をタップすると、絵だけになります</small>""")
rep("""${vcSetHTML().replace(' id="vcSet"','').replace('class="vcset','class="vcset open')}</div>`;
  requestAnimationFrame(()=>w.classList.add('on'));document.body.classList.add('vcf-mode');""","""${vcSetHTML(v.g==='medi'||v.g==='story'?1:undefined).replace(' id="vcSet"','').replace('class="vcset','class="vcset open')}</div>`;
  requestAnimationFrame(()=>w.classList.add('on'));document.body.classList.add('vcf-mode');""")
rep("""w.onclick=e=>{if(e.target.closest('#vcfSet,#vcfP,#vcfX'))return;w.classList.toggle('set')};""","""w.onclick=e=>{if(e.target.closest('#vcfSet,#vcfP,#vcfX'))return;w.classList.toggle('bare')};""")
rep("""title='羊をかぞえる（'+v.t+'）';""","""title=(v.g==='medi'?'瞑想':v.g==='story'?'朗読':'羊をかぞえる')+'（'+v.t+'）';""")
ADD=r'''
<style>
/* ===== 12/23夜：全画面の再生画面（レシピ・気分のミックス） ===== */
#npf{position:fixed;inset:0;z-index:80;background:#0d1120;color:#fff;opacity:0;pointer-events:none;transition:opacity .45s ease;overflow:hidden}
#npf.on{opacity:1;pointer-events:auto}
.npfbg{position:absolute;inset:0;background:center/cover no-repeat}
#npf.k-recipe .npfbg{inset:-60px;filter:blur(38px) brightness(.5) saturate(1.15)}
.npfshade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,10,22,.3) 0%,rgba(8,10,22,.05) 26%,rgba(8,10,22,.7) 58%,rgba(8,10,22,.95) 100%);transition:opacity .45s}
#npf.k-recipe .npfshade{background:linear-gradient(180deg,rgba(8,10,22,0) 30%,rgba(8,10,22,.5) 100%)}
#npf.bare .npfshade{opacity:0}
.npfcol{position:relative;height:100%;box-sizing:border-box;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 0 calc(18px + env(safe-area-inset-bottom))}
.npfx{position:absolute;left:14px;top:calc(12px + env(safe-area-inset-top));width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.28);background:rgba(10,12,24,.35);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);display:grid;place-items:center;color:#fff;z-index:3;transition:opacity .35s;padding:0}
.npfx svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.npfartw{flex:1;min-height:0;display:grid;place-items:center;padding:64px 0 14px}
.npfart{display:block;height:100%;max-height:280px;max-width:68vw;aspect-ratio:1;object-fit:cover;border-radius:28px;box-shadow:0 18px 44px rgba(0,0,0,.45);transition:transform .5s cubic-bezier(.2,.8,.2,1)}
#npf.bare .npfart{transform:translateY(22%) scale(1.14)}
.npfui{flex:none;padding:0 20px;transition:opacity .35s,transform .45s}
#npf.bare .npfui,#npf.bare .npfx{opacity:0;pointer-events:none}
#npf.bare .npfui{transform:translateY(14px)}
.npfk{display:block;font:700 12px/1.3 var(--font-display);letter-spacing:.12em;color:var(--mint)}
.npfui h2{margin:4px 0 0;font:700 24px/1.35 var(--font-display);color:#fff}
.npfnow{display:flex;justify-content:space-between;align-items:baseline;margin:10px 0 8px;font-size:12.5px;color:rgba(255,255,255,.7)}
.npfnow b{font:700 15px/1.3 var(--font-display);color:#fff;margin-left:6px}.npfnow em{font:700 12px/1 var(--font-display);font-style:normal;letter-spacing:.08em;color:var(--mint)}
.npfsegs{display:flex;gap:3px}.npfsegs span{height:7px;border-radius:4px;background:rgba(255,255,255,.2);overflow:hidden;display:flex}.npfsegs i{display:block;height:100%;border-radius:4px;transition:width .5s linear}
.npfctl{display:flex;align-items:center;justify-content:center;gap:24px;margin:16px 0 14px}
.npfctl button{width:52px;height:52px;border-radius:50%;border:1px solid rgba(255,255,255,.28);background:rgba(10,12,24,.25);color:#fff;display:grid;place-items:center;padding:0}
.npfctl button svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.npfctl .npfpp{width:68px;height:68px;border:0;background:var(--mint);color:#1c2230}.npfctl .npfpp svg{width:28px;height:28px;fill:currentColor;stroke:none}
.npfsteps{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin:0 -20px;padding:2px 20px}.npfsteps::-webkit-scrollbar{display:none}
.npfsteps button{flex:none;height:44px;padding:0 13px 0 9px;border-radius:14px;border:1px solid rgba(255,255,255,.16);background:rgba(10,12,24,.35);color:#fff;display:flex;align-items:center;gap:7px;font:700 13px/1 var(--font-display)}
.npfsteps button i{width:20px;height:20px;border-radius:50%;color:#1c2230;font:700 11px/20px var(--font-display);font-style:normal;text-align:center}
.npfsteps button em{font:500 11px/1 var(--font-body);font-style:normal;color:rgba(255,255,255,.62)}
.npfsteps button.cur{border-color:var(--mint);background:rgba(230,218,146,.18)}.npfsteps button.done{opacity:.5}
.npfpanel{margin-top:14px;border-radius:18px;padding:12px 14px 6px;background:rgba(16,20,36,.62);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border:1px solid rgba(255,255,255,.1);max-height:34vh;overflow-y:auto}
.npfbase{display:flex;align-items:center;gap:10px;margin-bottom:8px}.npfbase svg{flex:none;width:18px;height:18px;fill:none;stroke:var(--mint);stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.npfbase small{display:block;font-size:11px;line-height:1.3;color:rgba(255,255,255,.62)}.npfbase b{font:700 14px/1.3 var(--font-display)}
.npfvol{display:flex;align-items:center;gap:12px;min-height:44px}.npfvol b{flex:0 0 42%;min-width:0;font:700 13px/1.3 var(--font-display);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.npfvol input,.npfpanel>input{flex:1;min-width:0;width:100%}
.npfmore{display:block;width:100%;height:44px;border:0;background:none;color:rgba(255,255,255,.75);font:500 12.5px/1 var(--font-body)}
body.npf-mode{overflow:hidden}
/* 瞑想・朗読・羊の全画面：タップで絵だけに */
#vcf .vcfin,#vcf .vcfset,#vcf .vcfx{transition:opacity .35s}
#vcf.bare .vcfin>*:not(.vcfsheep),#vcf.bare .vcfset,#vcf.bare .vcfx{opacity:0!important;pointer-events:none!important}
#vcf .vcfline{width:132px;height:auto;opacity:.92}
#vcf[data-g="medi"] .vcfflock,#vcf[data-g="story"] .vcfflock{display:none}
/* 気分の提案：瞑想・朗読・羊のカード */
.condc.cdx em{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
/* 横スワイプ中：検索とチップは、たたむ動きをさせない */
#v-sound .sticky.hxm,#v-sound .sticky.hxm #qForm,#v-sound .sticky.hxm #chips,#v-sound .sticky.hxm #mchips{transition:none!important}
</style>
<script>
/* ===== 12/23夜：気分の提案に、瞑想・朗読・羊・公式レシピ ===== */
const COND_X={sleep:['vc:vc_sheepE','vc:vc_medi40','rc:0'],relax:['vc:vc_medi30','rc:5'],calm:['vc:vc_medi10','vc:vc_story10'],stress:['vc:vc_medi30','rc:2'],think:['vc:vc_medi10','vc:vc_sheepE'],lonely:['vc:vc_story30','rc:7'],wake:['vc:vc_medi10','vc:vc_sheepL'],nap:['vc:vc_story10'],focus:['rc:3']};
function condExtra(C){try{return (COND_X[C.k]||[]).map(x=>{const [t,k]=x.split(':');
  if(t==='vc'){const v=VC_LIST.find(y=>y.k===k);if(!v)return '';const g=v.g==='medi'?'瞑想':v.g==='story'?'朗読':'羊をかぞえる';
    return `<div class="condc cv cdx" data-cx="${x}" role="button" tabindex="0" style="background:linear-gradient(160deg,${v.c||'#2a3356'},${v.c2||'#141a2e'})"><small>${g}${v.g!=='sheep'&&v.min?'・約'+v.min+'分':''}</small><b>${v.t}</b><em>${v.d||''}</em><span class="condp">${CD_PLAY}</span></div>`}
  const r=OFFICIAL[+k];if(!r||!OC_ART[+k])return '';const mins=r.steps.reduce((a,z)=>a+z.min,0),u=OC_ART[+k];
  return `<div class="condc cv cdimg cdx" data-cx="${x}" role="button" tabindex="0" style="--cvbg:url(${u});background:linear-gradient(180deg,rgba(8,10,22,.05) 0%,rgba(8,10,22,.35) 45%,rgba(8,10,22,.88) 100%),url(${u}) center/cover"><small>公式レシピ・約${mins}分</small><b>${r.name}</b><em>${r.desc||''}</em><span class="condp">${CD_PLAY}</span></div>`}).join('')}catch(e){return ''}}
function condExtraGo(x){const [t,k]=x.split(':');if(t==='vc'){initAudio();if(!(typeof VP!=='undefined'&&VP&&VP.k===k))vcPlay(k);vcFull(k)}else playRecipe(OFFICIAL[+k])}
/* ===== 12/23夜：全画面の再生画面 ===== */
let npfK=null,npfM=null,npfT0=0,npfKey='';
const npfE=x=>String(x==null?'':x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function npfArt(r){try{const all=OFFICIAL.concat(typeof OFFICIAL_PREP!=='undefined'?OFFICIAL_PREP:[]);const i=all.findIndex(x=>x.name===r.name);if(i>=0&&OC_ART[i])return OC_ART[i]}catch(_){}
  try{const ids=[r.base,...r.steps.map(z=>z.sid)].filter(Boolean);return cvUrl(cvVar(coverOf(ids),ids))}catch(_){}return ''}
function npfOpen(kind,meta){
  if(kind==='recipe'&&!rp)return false;if(kind==='mix'&&!meta)return false;
  npfK=kind;npfM=meta||{};npfT0=Date.now();
  let w=$('#npf');if(!w){w=document.createElement('div');w.id='npf';document.body.appendChild(w);
    w.addEventListener('click',e=>{if(e.target.closest('button,input,.npfpanel,.npfsteps'))return;w.classList.toggle('bare')})}
  const img=kind==='recipe'?npfArt(rp.recipe):(npfM.img||'');
  w.className='k-'+kind;
  w.innerHTML=`<div class="npfbg"${img?` style="background-image:url(${img})"`:''}></div><div class="npfshade"></div>
   <button class="npfx" id="npfX" aria-label="とじて、下の再生バーにもどす"><svg viewBox="0 0 24 24"><path d="M5 9l7 7 7-7"/></svg></button>
   <div class="npfcol"><div class="npfartw">${kind==='recipe'&&img?`<img class="npfart" src="${img}" alt="">`:''}</div><div class="npfui" id="npfUi"></div></div>`;
  $('#npfX').onclick=e=>{e.stopPropagation();npfClose()};
  npfKey='';document.body.classList.add('npf-mode');requestAnimationFrame(()=>{w.classList.add('on');npfSync()});npfSync();return true}
function npfClose(){const w=$('#npf');if(!w)return;w.classList.remove('on','bare');document.body.classList.remove('npf-mode');npfK=null;setTimeout(()=>{if(!w.classList.contains('on'))w.innerHTML=''},450)}
function npfBuild(){const ui=$('#npfUi');if(!ui)return;
  const PP='<button class="npfpp" id="npfPP" aria-label="一時停止"><svg viewBox="0 0 24 24"></svg></button>',MORE='<button class="npfmore" id="npfMore">タイマーなどの設定</button>';
  if(npfK==='recipe'){const r=rp.recipe;
    ui.innerHTML=`<small class="npfk">${r.official===false?'マイレシピ':'レシピ'}</small><h2>${npfE(r.name)}</h2>
     <p class="npfnow"><span>いま<b id="npfNow"></b></span><em id="npfPos"></em></p>
     <div class="npfsegs" id="npfSegs">${r.steps.map((z,k)=>`<span style="flex:${z.min} 1 0"><i style="background:${iconCol(byId[z.sid])};width:0%"></i></span>`).join('')}</div>
     <div class="npfctl"><button id="npfPrev" aria-label="まえの音にもどる"><svg viewBox="0 0 24 24"><path d="M7 6v12M18.5 6.5v11L10 12z"/></svg></button>${PP}<button id="npfNext" aria-label="つぎの音へとばす"><svg viewBox="0 0 24 24"><path d="M17 6v12M5.5 6.5v11L14 12z"/></svg></button></div>
     <div class="npfsteps" id="npfSteps">${r.steps.map((z,k)=>`<button data-j="${k}" aria-label="${npfE(dispName(byId[z.sid]))}から流す"><i style="background:${iconCol(byId[z.sid])}">${k+1}</i><span>${npfE(dispName(byId[z.sid]))}</span><em>${z.min}分</em></button>`).join('')}</div>
     <div class="npfpanel">${rp.base&&byId[rp.base]&&active.has(rp.base)?`<div class="npfbase"><svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.5z"/></svg><span><small>うしろで流れて、朝まで残る音</small><b>${npfE(dispName(byId[rp.base]))}</b></span></div><input type="range" min="0" max="100" value="${Math.round(active.get(rp.base).vol*100)}" data-v="${rp.base}" aria-label="朝まで残る音の音量">`:''}${MORE}</div>`;
    const jump=k=>{if(!rp||!rp.plan)return;const n=rp.plan.length;k=Math.max(0,Math.min(n-1,k));seekRecipe(rp.plan[k].start+.05)};
    $('#npfPrev').onclick=()=>jump((rp.idx<0?0:rp.idx)-1);$('#npfNext').onclick=()=>jump((rp.idx<0?-1:rp.idx)+1);
    ui.querySelectorAll('[data-j]').forEach(b=>b.onclick=()=>jump(+b.dataset.j));
  }else{const ids=[...active.keys()].filter(i=>byId[i]&&!byId[i].bgm);
    ui.innerHTML=`<small class="npfk">${npfE(npfM.kind||'ミックス')}</small><h2>${npfE(npfM.title||'現在のミックス')}</h2>
     <div class="npfctl">${PP}</div>
     <div class="npfpanel">${ids.map(sid=>`<label class="npfvol"><b>${npfE(dispName(byId[sid]))}</b><input type="range" min="0" max="100" value="${Math.round(uiOf(sid,active.get(sid))*100)}" data-v="${sid}" aria-label="${npfE(dispName(byId[sid]))}の音量"></label>`).join('')}${MORE}</div>`}
  $('#npfPP').onclick=()=>$('#playBtn').onclick();
  $('#npfMore').onclick=()=>{npfClose();drawMix()};
  ui.querySelectorAll('input[data-v]').forEach(x=>x.oninput=()=>{const k=x.dataset.v,a=active.get(k);if(!a)return;if(rp){a.vol=x.value/100;a.lv.gain.setTargetAtTime(Math.pow(a.vol,1.6),ctx.currentTime,.05)}else setUi(k,x.value/100)})}
function npfSync(){const w=$('#npf');if(!w||!npfK)return;
  if(npfK==='recipe'){if(!rp){npfClose();return}}else if(!active.size&&Date.now()-npfT0>1500){npfClose();return}
  const key=npfK==='recipe'?rp.recipe.name+'|'+(rp.base||'')+'|'+(rp.base&&active.has(rp.base)?1:0):[...active.keys()].join(',');
  if(key!==npfKey){npfKey=key;npfBuild()}
  const pb=$('#npfPP');if(pb){pb.firstElementChild.innerHTML=paused?ICON_PLAY:ICON_PAUSE;pb.setAttribute('aria-label',paused?'再生':'一時停止')}
  if(npfK==='recipe'){const r=rp.recipe,n=r.steps.length,i=rp.idx;
    $('#npfNow').textContent=i<0?'まもなく始まります':i>=n?'朝まで小さく流れています':dispName(byId[r.steps[i].sid]);$('#npfPos').textContent=i<0||i>=n?'':(i+1)+' / '+n;
    let pos=0;try{pos=typeof rpPos==='function'?rpPos():(rp.pp!=null?rp.pp:(ctx.currentTime-rp.t0))}catch(_){}
    [...$('#npfSegs').children].forEach((sp,k)=>{const pl=rp.plan&&rp.plan[k];let f=k<i?1:k>i?0:.5;if(pl&&isFinite(pos)&&k===i)f=Math.max(0,Math.min(1,(pos-pl.start)/pl.len));sp.firstElementChild.style.width=(f*100).toFixed(1)+'%'});
    [...$('#npfSteps').children].forEach((b,k)=>{b.classList.toggle('cur',k===i);b.classList.toggle('done',k<i)})}}
{const _rf27=refresh;refresh=function(){const r=_rf27.apply(this,arguments);try{npfSync()}catch(_){}return r};setInterval(()=>{try{npfSync()}catch(_){}},1000);
 const _pr27=playRecipe;playRecipe=function(r,fast){const x=_pr27.apply(this,arguments);try{if(rp&&rp.recipe===r&&!fast){if(typeof sheetKind!=='undefined'&&sheetKind)closeSheet();npfOpen('recipe')}}catch(_){}return x}}
</script>
'''
i=s.rindex('</body>');s=s[:i]+ADD+s[i:]
open(p,'w').write(s);print('ok',len(s))
