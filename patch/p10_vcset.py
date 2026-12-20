# 羊をかぞえる：BGMと大きさの調整を作り込む（BGMは円盤のカード、大きさはアイコン付きのなめらかなバー）
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
a=s.index("function vcSetHTML(){");b=s.index("function vcBindSet(){")
s=s[:a]+r"""function vcSetHTML(){const c=vcSet(),PRI=['m7','m25','m24','m26','m9','m13','m8'],M0=MUSIC.filter(m=>m.use==='睡眠用'),M=[...PRI.map(id=>M0.find(m=>m.id===id)).filter(Boolean),...M0.filter(m=>!PRI.includes(m.id))].slice(0,10);
  const CK='<i class="vbck"><svg viewBox="0 0 24 24"><path d="M6 12.5l4 4 8-9"/></svg></i>';
  const tile=m=>m?`<button class="vbt" data-vb="${m.id}" aria-pressed="${c.bgm===m.id}" style="--bc:${iconCol(m)}"><span class="vbdisc"><span class="vbic">${svg(m.icon)}</span></span><b>${MUSIC_JA[m.id]||m.n}</b><small>${m.sec||''}</small>${CK}</button>`
    :`<button class="vbt none" data-vb="" aria-pressed="${!c.bgm}"><span class="vbdisc"><svg viewBox="0 0 24 24"><path d="M5 5l14 14M9 18V9.5M9 6.5V6l10-2v9.5"/><circle cx="7" cy="18" r="2"/></svg></span><b>BGMなし</b><small>声だけ</small>${CK}</button>`;
  const rng=(id,v,dis,lab,ic)=>`<div class="vcrow2${dis?' off':''}"><span class="vcri"><svg viewBox="0 0 24 24">${ic}</svg></span><span class="vcrl">${lab}</span><input type="range" class="vcrng" min="0" max="100" value="${v}" id="${id}" aria-label="${lab}の大きさ" style="--p:${v}%"${dis?' disabled':''}><output class="vcro">${v}</output></div>`;
  return `<div class="vcset${vcOpenSet?' open':''}" id="vcSet"><div class="vcsetin">
   <div class="vcsh2"><b>BGM</b><small>はじめはBGMだけ。しばらくして声が入ります</small></div>
   <div class="vcbgm2">${tile(null)}${M.map(tile).join('')}</div>
   <div class="vcsh2"><b>大きさ</b></div>
   <div class="vcvol">${rng('vcVV',Math.round(c.vv*100),false,'声','<path d="M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3z"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>')}${rng('vcBV',Math.round(c.bv*100),!c.bgm,'BGM','<path d="M9 18V6l10-2v12"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="16" r="2"/>')}</div></div></div>`}
/* バーの色の量と数字を、指の動きに合わせる */
document.addEventListener('input',e=>{const r=e.target;if(!r.classList||!r.classList.contains('vcrng'))return;r.style.setProperty('--p',r.value+'%');const o=r.parentNode.querySelector('.vcro');if(o)o.textContent=r.value},true);
"""+s[b:]
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
rep("bv.closest('.vcsl').classList.toggle('off',!id);","bv.closest('.vcrow2').classList.toggle('off',!id);",2)
rep("bv.closest('.vcsl').classList.toggle('off',!c.bgm)","bv.closest('.vcrow2').classList.toggle('off',!c.bgm)")
rep("if(vv)vv.value=Math.round(c.vv*100);if(bv){bv.value=Math.round(c.bv*100);","if(vv){vv.value=Math.round(c.vv*100);vv.dispatchEvent(new Event('input',{bubbles:true}))}if(bv){bv.value=Math.round(c.bv*100);bv.dispatchEvent(new Event('input',{bubbles:true}));")
css=r"""
/* ===== 羊をかぞえる：BGMと大きさ ===== */
.vcsh2{display:flex;align-items:baseline;gap:8px;margin:4px 2px 10px}.vcsh2 b{font-size:14px}.vcsh2 small{font-size:11px;opacity:.6}
.vcsh2+.vcvol{margin-top:-2px}
.vcbgm2{display:flex;gap:12px;overflow-x:auto;scrollbar-width:none;margin:0 -14px 14px;padding:4px 14px 6px;scroll-snap-type:x proximity}
.vcbgm2::-webkit-scrollbar{display:none}
.vbt{position:relative;flex:0 0 84px;scroll-snap-align:start;border:0;background:none;color:#fff;display:flex;flex-direction:column;align-items:center;gap:6px;padding:0;text-align:center;font:inherit}
.vbdisc{position:relative;width:72px;height:72px;border-radius:50%;display:grid;place-items:center;
 background:radial-gradient(circle at 50% 50%,rgba(10,12,24,.9) 0 13%,transparent 14%),repeating-radial-gradient(circle at 50% 50%,rgba(255,255,255,.05) 0 1px,transparent 1px 4px),radial-gradient(circle at 30% 25%,color-mix(in srgb,var(--bc,#8a8fa8) 70%,#fff),color-mix(in srgb,var(--bc,#8a8fa8) 55%,#10131f) 70%);
 box-shadow:0 6px 18px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.25);transition:transform .3s cubic-bezier(.3,1.3,.4,1),box-shadow .3s}
.vbt.none .vbdisc{background:rgba(255,255,255,.07);border:1.5px dashed rgba(255,255,255,.25);box-shadow:none}
.vbt.none .vbdisc svg{width:26px;height:26px;fill:none;stroke:rgba(255,255,255,.7);stroke-width:1.6;stroke-linecap:round}
.vbic{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.16);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px)}
.vbic svg{width:18px;height:18px;fill:none;stroke:#fff;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.vbt[aria-pressed="true"] .vbdisc{transform:scale(1.06);box-shadow:0 0 0 2.5px #fff,0 0 22px color-mix(in srgb,var(--bc,#fff) 55%,transparent)}
.vbt[aria-pressed="true"]:not(.none) .vbdisc{animation:vbSpin 9s linear infinite}
@keyframes vbSpin{to{rotate:360deg}}
.vbt b{font-size:11px;line-height:1.3;max-height:2.6em;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;opacity:.85}
.vbt small{font-size:9.5px;opacity:.5;margin-top:-4px}
.vbt[aria-pressed="true"] b{opacity:1;font-weight:700}
.vbck{position:absolute;top:-2px;right:4px;width:20px;height:20px;border-radius:50%;background:#fff;display:grid;place-items:center;opacity:0;transform:scale(.5);transition:.25s cubic-bezier(.3,1.4,.4,1)}
.vbck svg{width:13px;height:13px;fill:none;stroke:#1b1d2b;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.vbt[aria-pressed="true"] .vbck{opacity:1;transform:none}
.vcvol{display:flex;flex-direction:column;gap:6px;padding:8px 12px;border-radius:18px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08)}
.vcrow2{display:flex;align-items:center;gap:10px;height:44px;transition:opacity .3s}
.vcrow2.off{opacity:.35}
.vcri{flex:none;width:30px;height:30px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.08)}
.vcri svg{width:16px;height:16px;fill:none;stroke:#fff;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.vcrl{flex:none;width:34px;font-size:12px;opacity:.8}
.vcro{flex:none;width:28px;text-align:right;font-size:12px;font-variant-numeric:tabular-nums;opacity:.75}
.vcrng{flex:1;-webkit-appearance:none;appearance:none;height:28px;background:none;margin:0;--fc:var(--vc,#e7cf86)}
.vcrng::-webkit-slider-runnable-track{height:6px;border-radius:3px;background:linear-gradient(90deg,color-mix(in srgb,var(--fc) 70%,#fff) 0 var(--p),rgba(255,255,255,.14) var(--p) 100%)}
.vcrng::-webkit-slider-thumb{-webkit-appearance:none;width:22px;height:22px;margin-top:-8px;border-radius:50%;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.35),0 0 0 4px color-mix(in srgb,var(--fc) 25%,transparent);transition:transform .15s}
.vcrng:active::-webkit-slider-thumb{transform:scale(1.15)}
.vcrng::-moz-range-track{height:6px;border-radius:3px;background:rgba(255,255,255,.14)}.vcrng::-moz-range-progress{height:6px;border-radius:3px;background:var(--fc)}.vcrng::-moz-range-thumb{width:22px;height:22px;border:0;border-radius:50%;background:#fff}
#vcf .vcfset .vcset .vcsetin{background:none!important;border:0!important;padding:0!important;margin:0!important}
"""
i=s.rfind('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
