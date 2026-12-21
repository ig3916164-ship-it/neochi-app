# 12/21昼のUI修正：プレミアムの高さ、前回のつづきをカードに、ミックスバーを完全に隠す、レシピの玉をテーマ色に、
# スクロール時の余白、スワイプ初回の読み込み、マイミックスの検索とカテゴリ行を外す、ミュージックのチップも隠す
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
# 1 プレミアム（FREE）：前の高さ（ステータスバーの下）に。固定はしない
rep("#v-home>.hplan{position:absolute!important;top:calc(var(--ext,0px) + 16px)!important;",
    "#v-home>.hplan{position:absolute!important;top:calc(env(safe-area-inset-top) + 16px)!important;")
# 2 前回のつづき：最近追加された音と同じカード
a="""    return `<button class="rc" data-rc="${i}">${stackIcons(ids.map(k=>byId[k]))}<b>${nm}</b><small>${sub}・${ago(x.at)}<i><svg viewBox="0 0 24 24"><path d="M8.2 5.8v12.4L18.6 12z"/></svg></i></small></button>`}).join('');"""
b="""    const s0=byId[ids[0]];const ico=s0?svg(s0.icon):'';const col=s0?iconCol(s0):'#8fb0c8';
    return `<button class="nwc rcc" data-rc="${i}" style="--ic2:${col}"><span class="nwnew rcb">${m.recipe?'レシピ':ids.length+'つの音'}</span><i class="rcp"><svg viewBox="0 0 24 24"><path d="M8.2 5.8v12.4L18.6 12z"/></svg></i><span class="nwico">${ico}</span><b>${nm}</b><small>${ago(x.at)}</small></button>`}).join('');"""
rep(a,b)
rep('<div class="recent" id="recentList"></div>','<div class="recent nwrail" id="recentList"></div>')
css=r"""
/* ===== 12/21昼のUI修正 ===== */
/* 前回のつづき：最近追加された音と同じカード */
#recentList.nwrail{display:flex!important;gap:10px!important;overflow-x:auto;margin:10px -16px 0!important;padding:2px 16px 6px!important;scroll-snap-type:x mandatory;scroll-padding:0 16px}
#recentList .rcc{background:radial-gradient(120% 90% at 80% 0%,color-mix(in srgb,var(--ic2) 42%,transparent),transparent 60%),linear-gradient(160deg,color-mix(in srgb,var(--ic2) 22%,#1a2133),#121826)!important;border:1px solid rgba(255,255,255,.1)!important;color:#fff!important;cursor:pointer;font:inherit}
#recentList .rcb{background:rgba(255,255,255,.16);color:#fff;letter-spacing:.04em}
#recentList .rcp{position:absolute;top:10px;right:10px;width:26px;height:26px;border-radius:50%;background:#fff;display:grid;place-items:center}
#recentList .rcp svg{width:11px;height:11px;fill:#151b34}
#recentList .rcc b{font:700 13px/1.3 var(--font-display)}
/* ミックスバー：使っていないときは下のメニューの下にも見えないように */
.mix:not(.show){transform:translateY(calc(100% + var(--nav) + 40px + var(--safe-b)))!important;opacity:0;visibility:hidden;transition:transform .3s,opacity .2s,visibility 0s .3s}
.mix.show{visibility:visible}
/* レシピの玉：テーマ色（上の切りかえと同じ色）でおだやかに */
nav.tabs button.center .ic{background:radial-gradient(circle at 35% 30%,color-mix(in srgb,var(--mint) 55%,#fff),var(--mint) 55%,color-mix(in srgb,var(--mint) 80%,#000) 100%)!important;box-shadow:0 0 0 4px rgba(14,18,32,.9),0 6px 16px rgba(0,0,0,.35)!important}
nav.tabs button.center .ic::after{border-color:color-mix(in srgb,var(--mint) 45%,transparent)!important;animation-duration:4s!important}
nav.tabs button.center[aria-current="page"] .ic{box-shadow:0 0 0 4px rgba(14,18,32,.9),0 0 14px color-mix(in srgb,var(--mint) 35%,transparent)!important}
nav.tabs button.center .ic svg,html.light nav.tabs button.center .ic svg{stroke:#1c2230!important;fill:rgba(28,34,48,.1)!important}
nav.tabs button.center{color:var(--mint)!important}
/* スクロールで隠したカテゴリの帯は、高さごとたたむ（余白を残さない）。ミュージックも同じ */
#v-sound .sticky #chips.chide,#v-sound .sticky #mchips.chide{max-height:0!important;opacity:0!important;margin-top:0!important;margin-bottom:0!important;padding-top:0!important;padding-bottom:0!important;pointer-events:none}
#v-sound .sticky:has(#mchips.chide){padding-bottom:14px!important}
/* マイミックス：検索とカテゴリ行は出さない */
#v-sound .sticky.mixm #xchips{max-height:0!important;opacity:0!important;margin-top:0!important;margin-bottom:0!important;padding-top:0!important;padding-bottom:0!important;overflow:hidden;pointer-events:none}
"""
i=s.rfind('</style>');s=s[:i]+css+s[i:]
# 5/10 スクロールでカテゴリ帯を隠す：サウンドとミュージックの両方
a="const set=(c,h)=>{if(c.classList.contains('chide')===h)return;c.classList.toggle('chide',h);mute=performance.now()+420;acc=0};"
b="const set=(c,h)=>{if(c.classList.contains('chide')===h)return;c.classList.toggle('chide',h);const mc=document.getElementById('mchips');if(mc)mc.classList.toggle('chide',h);mute=performance.now()+420;acc=0};"
rep(a,b)
# 7 マイミックス：mixm を付け外し（半分を過ぎた瞬間・setMode のとき）
a="$('#chips').style.display=m==='sound'?'':'none';$('#mchips').style.display=m==='music'?'':'none';$('#xchips').style.display=m==='mix'?'':'none'};"
b="$('#chips').style.display=m==='sound'?'':'none';$('#mchips').style.display=m==='music'?'':'none';$('#xchips').style.display=m==='mix'?'':'none';{const st=document.querySelector('#v-sound .sticky');if(st)st.classList.toggle('mixm',m==='mix')}};"
rep(a,b)
a="$('#chips').style.display=(m==='sound'||m==='fav')?'':'none';$('#mchips').style.display=m==='music'?'':'none';$('#xchips').style.display=m==='mix'?'':'none';"
b=a+"{const st=document.querySelector('#v-sound .sticky');if(st)st.classList.toggle('mixm',m==='mix')}"
rep(a,b)
a="{$('#xchips').style.display=m0==='mix'?'':'none';$('#chips').style.display=m0==='mix'?'none':''}"
b="{$('#xchips').style.display=m0==='mix'?'':'none';$('#chips').style.display=m0==='mix'?'none':'';const st=document.querySelector('#v-sound .sticky');if(st)st.classList.toggle('mixm',m0==='mix')}"
rep(a,b)
# 6 スワイプの初回：となりのページを先に作っておく（サウンドを開いた直後・アプリ起動後すぐ）
a="const prep=()=>{if(shifted||curTab!=='sound')return;"
b="const prep=()=>{if(shifted)return;"
rep(a,b)
a="activate(idx(mode));requestAnimationFrame(()=>{P.scrollLeft=cur*W();setH();setTimeout(prep,1200)});"
b="activate(idx(mode));requestAnimationFrame(()=>{P.scrollLeft=cur*W();setH();const idle=window.requestIdleCallback||(f=>setTimeout(f,300));setTimeout(()=>idle(prep),600)});window.__hpPrep=()=>{if(!shifted)prep()};"
rep(a,b)
rep("function go(tab,opt){opt=opt||{};","function go(tab,opt){opt=opt||{};if(tab==='sound')setTimeout(()=>{try{window.__hpPrep&&window.__hpPrep()}catch(_){}},350);")
open(p,'w').write(s);print('ok')
