# 下のメニュー：浮いたガラスのカプセル＋選んだタブへすべる光、真ん中のレシピは金の玉（輪は文字に重ねない）
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
css=r"""
/* ===== 下のメニュー：浮いたガラスのカプセル ===== */
:root{--nav:74px}
nav.tabs{left:12px!important;right:12px!important;bottom:calc(8px + var(--safe-b))!important;max-width:436px;margin:0 auto;padding-bottom:0!important;border-radius:32px!important;border:1px solid rgba(255,255,255,.12)!important;border-top:1px solid rgba(255,255,255,.16)!important;
 background:linear-gradient(180deg,rgba(40,48,72,.62),rgba(18,22,38,.72))!important;backdrop-filter:blur(20px) saturate(1.4)!important;-webkit-backdrop-filter:blur(20px) saturate(1.4)!important;box-shadow:0 12px 34px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.08)!important}
nav.tabs .in{position:relative;height:66px!important;max-width:none!important}
nav.tabs button{position:relative;z-index:1;font-size:10.5px!important;gap:2px!important;padding:0 0 3.5px!important}
nav.tabs .ic{width:44px!important;height:30px!important;background:none!important}
nav.tabs button[aria-current="page"]{color:#fff!important}
nav.tabs button[aria-current="page"] svg{stroke:#f3d98c!important;fill:rgba(243,217,140,.25)!important}
.navglow{position:absolute;z-index:0;top:7px;bottom:7px;left:0;width:20%;border-radius:24px;background:radial-gradient(80% 90% at 50% 30%,rgba(255,236,180,.2),rgba(255,255,255,.07));border:1px solid rgba(255,255,255,.12);box-shadow:inset 0 1px 0 rgba(255,255,255,.12),0 0 18px rgba(243,217,140,.12);transition:transform .45s cubic-bezier(.3,1.25,.4,1),opacity .3s;pointer-events:none}
.navglow.oncenter{opacity:0}
nav.tabs button.center .ic{position:relative;width:54px!important;height:54px!important;border-radius:50%!important;margin-top:-34px!important;margin-bottom:6px;border:0!important;
 background:radial-gradient(circle at 35% 30%,#fff3c4,#f1c75a 45%,#c9952c 100%)!important;box-shadow:0 0 0 4px rgba(14,18,32,.9),0 8px 22px rgba(241,199,90,.35)!important}
nav.tabs button.center .ic::after{content:"";position:absolute;inset:-6px;border-radius:50%;border:1.5px solid rgba(243,217,140,.55);animation:navRing 3.2s ease-out infinite;pointer-events:none}
@keyframes navRing{0%{transform:scale(.92);opacity:.8}70%,100%{transform:scale(1.12);opacity:0}}
nav.tabs button.center .ic svg,html.light nav.tabs button.center .ic svg{stroke:#3a2a08!important;fill:rgba(58,42,8,.12)!important;width:24px!important;height:24px!important}
nav.tabs button.center[aria-current="page"] .ic{box-shadow:0 0 0 4px rgba(14,18,32,.9),0 0 26px rgba(241,199,90,.6)!important}
nav.tabs button.center{color:#f3d98c!important}
html.light nav.tabs{background:rgba(255,255,255,.78)!important}
"""
i=s.rfind('</style>');s=s[:i]+css+s[i:]
js="""
/* 下のメニュー：選んだタブへ光がすべる */
(function(){const inn=$('#navIn');if(!inn)return;const g=document.createElement('span');g.className='navglow';inn.prepend(g);
  const mv=()=>{const b=inn.querySelector('button[aria-current="page"]');if(!b){g.style.opacity='0';return}g.style.opacity='';g.classList.toggle('oncenter',b.classList.contains('center'));g.style.width=(b.offsetWidth-8)+'px';g.style.transform=`translateX(${b.offsetLeft+4}px)`};
  new MutationObserver(mv).observe(inn,{subtree:true,attributes:true,attributeFilter:['aria-current']});addEventListener('resize',mv);requestAnimationFrame(mv);setTimeout(mv,400)})();
"""
a="document.querySelectorAll('nav.tabs button').forEach(b=>b.onclick=()=>go(b.dataset.tab));"
assert s.count(a)==1;s=s.replace(a,a+js)
open(p,'w').write(s);print('ok')
