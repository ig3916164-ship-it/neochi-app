# 「いまの気分は？」の試作：まるい顔（まばたき・きょろきょろ）＋横にならぶ気分。えらぶと表情と色が変わり、下に色つきの棚が出る
import json,sys,os,shutil
sys.path.insert(0,'/home/claude/work/design27/gen')
from mood import MOODS
COL={'none':['#d2f5e6','#62dfd4','#a6ea7c','#2f8f93'],'sleep':['#d6e6ff','#86aef5','#8fdcec','#4a66d0'],'relax':['#ffe2ee','#f5a3c2','#ffc79c','#de6f9c'],'calm':['#eee6ff','#c3b2f5','#9fc6ff','#8f79dc'],
     'stress':['#ffe8cc','#f3b27a','#f79090','#e07f4a'],'think':['#e6eefa','#a3b8dc','#bcaae8','#6f88c0'],'lonely':['#fdf0e0','#e9c39c','#f4aca2','#cc9468'],'wake':['#e6e3fe','#a9a3ea','#80b6f2','#6f68cc'],
     'nap':['#e9f9e1','#a9dfa0','#f1e28c','#6dbb7a'],'focus':['#fff6d2','#f3d67c','#f8b56a','#dba63f']}
M=[]
for k,lab,ph,c,mx in MOODS:
    for j in range(len(mx)):shutil.copy(f'/home/claude/neochi-app/www/img/cd/{k}{j}.jpg',f'site/img/{k}{j}.jpg')
    M.append(dict(k=k,lab=lab,ph=ph,mx=[[t,s] for t,s in mx]))
HTML=r'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>いまの気分は？ 試作</title>
<meta name="claude:search" content="ねおちレシピの「いまの気分は？」の試作。まばたきして、きょろきょろするまるい顔が、えらんだ気分で表情と色を変え、下に色つきのおすすめの棚が出る。">
<style>
@font-face{font-family:ZM;src:url(fonts/zenmaru-700.woff) format("woff");font-weight:700;font-display:swap}
@font-face{font-family:ZM;src:url(fonts/zenmaru-500.woff) format("woff");font-weight:500;font-display:swap}
@font-face{font-family:NS;src:url(fonts/noto-500.woff) format("woff");font-weight:500;font-display:swap}
@property --c1{syntax:"<color>";inherits:true;initial-value:#d2f5e6}
@property --c2{syntax:"<color>";inherits:true;initial-value:#5fc7b6}
@property --c3{syntax:"<color>";inherits:true;initial-value:#b9de6c}
@property --c4{syntax:"<color>";inherits:true;initial-value:#2f8f93}
:root{--bg:#14182a;--tx:#f2f1f4;--mu:#a8a9b1;--ink:#1c2230;--eye:#1d2444}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;background:var(--bg);color:var(--tx);font-family:NS,"Noto Sans JP",system-ui,sans-serif;font-weight:500}
button{font:inherit;color:inherit;border:0;background:none;padding:0;cursor:pointer;text-align:left}
.app{max-width:430px;margin:0 auto;min-height:100dvh;padding:calc(env(safe-area-inset-top) + 16px) 0 40px;overflow:hidden;background:radial-gradient(120% 50% at 55% -8%,rgba(230,224,160,.2),rgba(120,150,130,.07) 45%,transparent 72%) top/100% 100vh no-repeat}
.note{margin:0 20px 22px;font-size:12px;line-height:1.7;color:var(--mu)}
.note b{font:700 11px/1 ZM,sans-serif;padding:3px 9px;border-radius:999px;border:1px solid rgba(255,255,255,.22);margin-right:8px}
.mood{--c1:#d2f5e6;--c2:#5fc7b6;--c3:#b9de6c;--c4:#2f8f93;}
.mood h2{margin:0 20px 12px;font:700 19px/1.4 ZM,sans-serif}
.row{display:flex;align-items:center}
/* ---------- まるい顔 ---------- */
.orbw{position:relative;flex:none;width:62px;height:62px;margin:8px 4px 0 24px;z-index:2}
.bd{position:absolute;inset:0;transform-origin:50% 62%}
.orb{position:absolute;inset:0;border-radius:50%;overflow:hidden;background:var(--c2);box-shadow:0 8px 22px color-mix(in srgb,var(--c2) 42%,transparent);-webkit-mask-image:radial-gradient(#000 0 100%);mask-image:radial-gradient(#000 0 100%)}
.orb{filter:saturate(1.3) contrast(1.1)}
.orb i{position:absolute;border-radius:50%;filter:blur(8px);will-change:transform;background:var(--c3)}
.orb .g5{left:58%;top:60%;width:46%;height:46%;background:var(--c4);opacity:.55;animation:g1 21s ease-in-out infinite reverse}
.orb .g1{left:52%;top:-16%;width:58%;height:58%;opacity:1;animation:g1 13s ease-in-out infinite}
.orb .g2{left:-18%;top:30%;width:50%;height:50%;opacity:.95;animation:g2 17s ease-in-out infinite}
.orb .g3{left:24%;top:66%;width:60%;height:54%;opacity:.95;animation:g3 15s ease-in-out infinite}
.orb .g4{left:70%;top:44%;width:40%;height:40%;opacity:.85;animation:g2 19s ease-in-out infinite reverse}
.orb::after{content:"";position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 0 1px rgba(255,255,255,.14)}
@keyframes g1{0%,100%{transform:translate(0,0)}50%{transform:translate(-26%,16%)}}
@keyframes g2{0%,100%{transform:translate(0,0)}50%{transform:translate(20%,-22%)}}
@keyframes g3{0%,100%{transform:translate(0,0)}50%{transform:translate(-22%,-14%)}}
.face{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.eyes{transition:transform .38s cubic-bezier(.3,.8,.3,1)}
.v{opacity:0;fill:var(--eye);transition:opacity .22s ease,transform .1s ease;transform-box:fill-box;transform-origin:center}
.v.s{fill:none;stroke:var(--eye);stroke-width:4;stroke-linecap:round;stroke-linejoin:round}
.orbw[data-eye=open] .v-open,.orbw[data-eye=big] .v-big,.orbw[data-eye=sleep] .v-sleep,.orbw[data-eye=happy] .v-happy,.orbw[data-eye=half] .v-half,.orbw[data-eye=line] .v-line,.orbw[data-eye=narrow] .v-narrow,.orbw[data-eye=squint] .v-squint,.orbw[data-eye=wide] .v-wide{opacity:1}
.eyes.blink .v-open,.eyes.blink .v-big,.eyes.blink .v-half,.eyes.blink .v-narrow,.eyes.blink .v-wide{transform:scaleY(.08)}
.cheek{fill:rgba(255,110,150,.0);transition:fill .5s}
.hb{fill:none;stroke:#f4f0e6;stroke-width:4.6;stroke-linecap:round}.hc{fill:#f4f0e6}.hi{fill:#cfc8b8}.hp{filter:drop-shadow(0 1.5px 1.5px rgba(0,0,0,.16))}
.orbw[data-m=relax] .cheek{fill:rgba(255,110,150,.34)}.orbw[data-m=lonely] .cheek{fill:rgba(240,130,110,.2)}
/* からだの動き（気分ごとにずっと続く） */
.orbw[data-b=float] .bd{animation:float 4.2s ease-in-out infinite}
.orbw[data-b=breathe] .bd{animation:breathe 4.8s ease-in-out infinite}
.orbw[data-b=sway] .bd{animation:sway 3.6s ease-in-out infinite}
.orbw[data-b=nod] .bd{animation:nod 2.8s ease-in-out infinite}
.orbw[data-b=tilt] .bd{animation:tilt 5s ease-in-out infinite}
.orbw[data-b=pulse] .bd{animation:pulse 2.4s ease-in-out infinite}
.orbw[data-b=shake] .bd{animation:shake .22s linear infinite}
.orbw[data-b=puff] .bd{animation:puff 2.3s ease-in-out infinite}
.orbw[data-b=droop] .bd{animation:droop 3s ease-in-out infinite}
.orbw.hop .bd{animation:hop .5s cubic-bezier(.3,1.6,.5,1)!important}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
@keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}
@keyframes sway{0%,100%{transform:rotate(0)}25%{transform:rotate(-5deg)}75%{transform:rotate(5deg)}}
@keyframes nod{0%,100%{transform:translateY(0) rotate(0)}55%{transform:translateY(3px) rotate(7deg)}70%{transform:translateY(2px) rotate(5deg)}}
@keyframes tilt{0%,100%{transform:rotate(0) translateY(0)}50%{transform:rotate(-6deg) translateY(2px)}}
@keyframes pulse{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}
@keyframes shake{0%,100%{transform:translateX(-1.4px)}50%{transform:translateX(1.4px)}}
@keyframes puff{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}
@keyframes droop{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(2.5px) rotate(-4deg)}}
@keyframes hop{0%{transform:translateY(0)}40%{transform:translateY(-5px)}100%{transform:translateY(0)}}
/* 顔のまわりの小さな演出 */
.fx{position:absolute;pointer-events:none;opacity:0;transition:opacity .4s}
.zz{right:-6px;top:-8px;font:700 13px/1 ZM,sans-serif;color:var(--c1)}
.zz i{position:absolute;right:0;top:0;font-style:normal;opacity:0;animation:zz 3.2s ease-out infinite}.zz i+i{animation-delay:1.6s;font-size:10px}
@keyframes zz{0%{opacity:0;transform:translate(-6px,10px) scale(.6)}25%{opacity:.95}100%{opacity:0;transform:translate(8px,-14px) scale(1.15)}}
.orbw[data-m=sleep] .zz,.orbw[data-m=nap] .zz{opacity:1}
.ring{inset:0;border-radius:50%;border:1.5px solid var(--c1)}
@keyframes ripple{0%{transform:scale(1);opacity:.55}70%,100%{transform:scale(1.28);opacity:0}}
.orbw[data-m=calm] .ring{opacity:1;animation:ripple 4.8s ease-out infinite}
.dots{right:-4px;top:-10px;display:flex;gap:3px}.dots i{width:5px;height:5px;border-radius:50%;background:var(--c1);animation:dot 1.5s ease-in-out infinite}.dots i:nth-child(2){animation-delay:.25s}.dots i:nth-child(3){animation-delay:.5s}
@keyframes dot{0%,100%{opacity:.25;transform:translateY(0)}40%{opacity:1;transform:translateY(-3px)}}
.orbw[data-m=think] .dots{opacity:1}
.heart{right:-2px;top:-4px;width:13px;height:13px;fill:var(--c1)}
@keyframes heart{0%{opacity:0;transform:translateY(8px) scale(.5)}30%{opacity:.95}100%{opacity:0;transform:translateY(-14px) scale(1.1)}}
.orbw[data-m=lonely] .heart{opacity:1;animation:heart 3.4s ease-out infinite}
.aim{inset:-6px;border-radius:50%;border:1.5px dashed var(--c1);animation:spin 9s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.orbw[data-m=focus] .aim{opacity:.75}
.steam{left:50%;top:-12px;width:30px;margin-left:-15px;display:flex;justify-content:space-between}
.steam i{width:3px;height:9px;border-radius:2px;background:var(--c1);opacity:0;animation:steam 3.5s ease-out infinite}.steam i:nth-child(2){animation-delay:.12s;height:11px}.steam i:nth-child(3){animation-delay:.24s}
@keyframes steam{0%,34%{opacity:0;transform:translateY(6px)}46%{opacity:.9}80%,100%{opacity:0;transform:translateY(-8px)}}
.orbw[data-m=stress] .steam{opacity:1}
/* ---------- 気分のチップ（横に流れる） ---------- */
.chips{flex:1;min-width:0;display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding:6px 20px 6px 12px;margin-left:-2px;-webkit-mask-image:linear-gradient(90deg,transparent,#000 14px,#000 calc(100% - 26px),transparent);mask-image:linear-gradient(90deg,transparent,#000 14px,#000 calc(100% - 26px),transparent)}
.chips::-webkit-scrollbar{display:none}
.chips button{flex:none;height:44px;padding:0 16px;border-radius:22px;font:700 13.5px/1 ZM,sans-serif;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);color:#dcdee6;transition:background .35s,color .35s,border-color .35s,transform .2s}
.chips button:active{transform:scale(.96)}
.chips button[aria-pressed=true]{background:var(--c2);border-color:var(--c2);color:var(--ink)}
/* ---------- 下に出る色つきの棚 ---------- */
.pw{display:grid;grid-template-rows:0fr;transition:grid-template-rows .5s cubic-bezier(.3,.9,.3,1)}
.pw.on{grid-template-rows:1fr}
.pin{overflow:hidden;min-height:0}
.panel{position:relative;margin:16px 12px 0;padding:16px 0 16px;border-radius:24px;background:linear-gradient(180deg,color-mix(in srgb,var(--c2) 40%,#161b30),color-mix(in srgb,var(--c4) 30%,#141829));border:1px solid color-mix(in srgb,var(--c2) 50%,transparent)}
.panel::before{content:"";position:absolute;left:42px;top:-8px;width:16px;height:16px;border-radius:4px 0 0 0;transform:rotate(45deg);background:color-mix(in srgb,var(--c2) 40%,#161b30);border-left:1px solid color-mix(in srgb,var(--c2) 50%,transparent);border-top:1px solid color-mix(in srgb,var(--c2) 50%,transparent)}
.ph{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:0 16px;transition:opacity .25s}
.ph b{font:700 15px/1.4 ZM,sans-serif;color:var(--c1)}
.ph span{font-size:11.5px;color:rgba(255,255,255,.72)}
.car{display:flex;gap:10px;margin-top:12px;padding:0 16px;overflow-x:auto;scrollbar-width:none;scroll-snap-type:x mandatory;scroll-padding:0 16px;transition:opacity .25s}
.car::-webkit-scrollbar{display:none}
.panel.sw .car,.panel.sw .ph{opacity:0}
.cd{position:relative;flex:none;width:208px;height:138px;border-radius:18px;overflow:hidden;scroll-snap-align:start;background:#0f1220}
.cd img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cd::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,24,0) 30%,rgba(10,12,24,.92))}
.cd b{position:absolute;left:12px;right:62px;bottom:26px;z-index:1;font:700 15px/1.35 ZM,sans-serif;color:#fff}
.cd small{position:absolute;left:12px;right:62px;bottom:10px;z-index:1;font-size:10.5px;line-height:1.3;color:#d6d9e6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cd i{position:absolute;right:10px;bottom:10px;z-index:1;width:44px;height:44px;border-radius:50%;background:#fff;display:grid;place-items:center}
.cd i svg{width:20px;height:20px;fill:var(--ink)}
.next{margin:30px 20px 0;opacity:.5}
.next h3{margin:0 0 12px;font:700 17px/1.4 ZM,sans-serif}
.sk{display:flex;gap:10px}.sk i{flex:none;width:150px;height:110px;border-radius:18px;background:rgba(255,255,255,.07)}

/* ---------- 試作用：パターンの切りかえ ---------- */
.pick{margin:0 20px 18px;display:grid;gap:8px}
.pick div{display:flex;align-items:center;gap:6px;overflow-x:auto;scrollbar-width:none}
.pick div::-webkit-scrollbar{display:none}
.pick em{flex:none;width:62px;font:700 11px/1.3 ZM,sans-serif;font-style:normal;color:var(--mu)}
.pick button{flex:none;height:32px;padding:0 11px;border-radius:16px;font:700 11.5px/1 ZM,sans-serif;border:1px solid rgba(255,255,255,.18);color:#c9ccd6}
.pick button[aria-pressed=true]{background:#e6da92;border-color:#e6da92;color:#1c2230}
/* ---------- 顔の置き場所と大きさ ---------- */
.hrow{display:flex;align-items:center;justify-content:flex-start;gap:12px;margin:0 20px 10px;min-height:44px}
.hrow h2{margin:0}
.mood[data-pos="1"] .orbw{zoom:.8;margin:8px 4px 0 26px}
.mood[data-pos="2"] .orbw,.mood[data-pos="3"] .orbw{zoom:.64;margin:0}
.mood[data-pos="3"] .ph .orbw{margin:0 12px 0 0;align-self:center}
.mood[data-pos="2"] .chips,.mood[data-pos="3"] .chips{padding-left:20px;margin-left:0;-webkit-mask-image:linear-gradient(90deg,#000 calc(100% - 26px),transparent);mask-image:linear-gradient(90deg,#000 calc(100% - 26px),transparent)}
.mood[data-pos="3"] .ph{align-items:center;justify-content:flex-start}.mood[data-pos="3"] .ph span{margin-left:auto}
/* ---------- 顔の種類 ---------- */
.oring{position:absolute;inset:-10px;border-radius:50%;background:conic-gradient(from 210deg,var(--c1),var(--c3) 28%,var(--c1) 58%,transparent 60%,transparent 68%,var(--c1) 70%);-webkit-mask:radial-gradient(farthest-side,transparent calc(100% - 4.5px),#000 calc(100% - 4px));mask:radial-gradient(farthest-side,transparent calc(100% - 4.5px),#000 calc(100% - 4px));opacity:0;animation:spin 26s linear infinite}
.mood[data-fv=d] .oring{opacity:.95}.mood[data-fv=d] .hp{display:none}
.mood:not([data-fv=a]) .cheek,.mood:not([data-fv=a]) .heart,.mood:not([data-fv=a]) .steam,.mood:not([data-fv=a]) .dots{display:none}
.mood:not([data-fv=a]) .v-big circle+circle{display:none}
.mood[data-fv=b] .v-sleep,.mood[data-fv=b] .v-happy,.mood[data-fv=b] .v-line,.mood[data-fv=b] .v-squint,.mood[data-fv=b] .v-half,.mood[data-fv=b] .v-narrow{scale:.6}.mood[data-fv=b] .v.s{stroke-width:5.5}
.mood[data-fv=d] .eyes>g>*{scale:.78}
.mood[data-fv=c] .v-open,.mood[data-fv=c] .v-wide,.mood[data-fv=c] .v-big,.mood[data-fv=c] .v-half,.mood[data-fv=c] .v-narrow{transform:scaleY(.3)}
.mood[data-fv=c] .eyes.blink .v-open,.mood[data-fv=c] .eyes.blink .v-wide,.mood[data-fv=c] .eyes.blink .v-big,.mood[data-fv=c] .eyes.blink .v-half,.mood[data-fv=c] .eyes.blink .v-narrow{transform:scaleY(.05)}
.mood[data-fv=c] .eyes>g>*{scale:.8}.mood[data-fv=c] .v.s{stroke-width:3.4}
.mood:not([data-fv=a]) .zz{opacity:0!important}
/* ---------- 下の出し方 ---------- */
.mood:not([data-pv="1"]) .panel::before{display:none}
.mood[data-pv="3"] .panel{background:none;border:0;border-radius:0;margin:10px 0 0;padding:4px 0 6px}
.mood[data-pv="3"] .ph,.mood[data-pv="4"] .ph{padding:0 20px}.mood[data-pv="3"] .car,.mood[data-pv="4"] .car{padding:0 20px;scroll-padding:0 20px}
.mood[data-pv="4"] .panel{border:0;border-radius:0;margin:14px 0 0;padding:22px 0 24px;background:linear-gradient(180deg,transparent,color-mix(in srgb,var(--c2) 24%,transparent) 16%,color-mix(in srgb,var(--c4) 22%,transparent) 84%,transparent)}
.hp{display:none}.mood[data-hp="1"] .hp1,.mood[data-hp="2"] .hp2,.mood[data-hp="3"] .hp3,.mood[data-hp="4"] .hp4,.mood[data-hp="5"] .hp5{display:block}
.toast{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom) + 22px);transform:translate(-50%,20px);padding:11px 18px;border-radius:999px;background:rgba(31,36,51,.96);border:1px solid rgba(255,255,255,.14);font-size:12.5px;opacity:0;transition:opacity .3s,transform .3s;pointer-events:none;white-space:nowrap;z-index:9}
.toast.on{opacity:1;transform:translate(-50%,0)}
@media (prefers-reduced-motion:reduce){.bd,.orb i,.fx,.fx i{animation:none!important}}
</style>
</head>
<body>
<div class="app">
 <p class="note"><b>試作</b>顔は「いまの気分は？」の隣に置きました。上の段で、ヘッドホンの形を切りかえて見くらべられます。気分をタップすると、顔の表情と色が変わり、下におすすめが出ます。</p>
 <div class="pick" id="pick">
  <div data-g="hp"><em>ヘッドホン</em><button data-v="1">1 前のまま</button><button data-v="2">2 細い・丸</button><button data-v="3">3 大きめ</button><button data-v="4">4 イヤホン</button><button data-v="5">5 色つき</button><button data-v="0">なし</button></div>
 </div>
 <section class="mood" id="mood" data-fv="b" data-pos="2" data-pv="4" data-hp="1">
  <div class="hrow"><h2>いまの気分は？</h2><span id="slotH"></span></div>
  <div class="row">
   <button class="orbw" id="orbw" data-m="none" data-eye="open" data-b="float" aria-label="気分の顔">
    <span class="oring"></span><span class="fx ring"></span><span class="fx aim"></span>
    <span class="bd"><span class="orb"><i class="g1"></i><i class="g2"></i><i class="g3"></i><i class="g4"></i><i class="g5"></i></span>
     <svg class="face" viewBox="0 0 72 72" aria-hidden="true">
      <circle class="cheek" cx="16" cy="45" r="5.5"/><circle class="cheek" cx="56" cy="45" r="5.5"/>
      <g class="eyes" id="eyes">
       <g transform="translate(24.5 37)"><ellipse class="v v-open" rx="4.3" ry="6"/><ellipse class="v v-wide" rx="4.8" ry="6.8"/><g class="v v-big"><circle r="6.2"/><circle cx="-1.9" cy="-2.2" r="2" fill="#fff"/></g><path class="v s v-sleep" d="M-5.6,-1.6 Q0,6 5.6,-1.6"/><path class="v s v-happy" d="M-5.6,3 Q0,-6 5.6,3"/><path class="v v-half" d="M-4.8,-0.5 H4.8 A4.8,5.2 0 0 1 -4.8,-0.5Z"/><path class="v s v-line" d="M-5,0 H5"/><ellipse class="v v-narrow" rx="4.8" ry="2.7" transform="rotate(12)"/><path class="v s v-squint" d="M-4,-4 L3.5,0 L-4,4"/></g>
       <g transform="translate(47.5 37)"><ellipse class="v v-open" rx="4.3" ry="6"/><ellipse class="v v-wide" rx="4.8" ry="6.8"/><g class="v v-big"><circle r="6.2"/><circle cx="-1.9" cy="-2.2" r="2" fill="#fff"/></g><path class="v s v-sleep" d="M-5.6,-1.6 Q0,6 5.6,-1.6"/><path class="v s v-happy" d="M-5.6,3 Q0,-6 5.6,3"/><path class="v v-half" d="M-4.8,-0.5 H4.8 A4.8,5.2 0 0 1 -4.8,-0.5Z"/><path class="v s v-line" d="M-5,0 H5"/><ellipse class="v v-narrow" rx="4.8" ry="2.7" transform="rotate(-12)"/><path class="v s v-squint" d="M4,-4 L-3.5,0 L4,4"/></g>
      </g>
      <g class="hp hp1"><path class="hb" d="M-1,33 A37,38 0 0 1 73,33"/><rect class="hc" x="-7.5" y="24" width="12" height="25" rx="6"/><rect class="hc" x="67.5" y="24" width="12" height="25" rx="6"/><rect class="hi" x="1.500" y="27" width="3.500" height="19" rx="1.700"/><rect class="hi" x="67" y="27" width="3.500" height="19" rx="1.700"/></g>
      <g class="hp hp2"><path d="M1,35 A35,36 0 0 1 71,35" fill="none" stroke="#f4f0e6" stroke-width="3" stroke-linecap="round"/><circle cx="-1" cy="38" r="8.500" fill="#f4f0e6"/><circle cx="73" cy="38" r="8.500" fill="#f4f0e6"/><circle cx="-1" cy="38" r="4.200" fill="#cfc8b8"/><circle cx="73" cy="38" r="4.200" fill="#cfc8b8"/></g>
      <g class="hp hp3"><path d="M-3,34 A39,40 0 0 1 75,34" fill="none" stroke="#f4f0e6" stroke-width="6.500" stroke-linecap="round"/><rect x="-11" y="21" width="15.500" height="32" rx="7.700" fill="#f4f0e6"/><rect x="67.500" y="21" width="15.500" height="32" rx="7.700" fill="#f4f0e6"/><rect x="0.500" y="24.500" width="5" height="25" rx="2.500" fill="#b9b2a2"/><rect x="66.500" y="24.500" width="5" height="25" rx="2.500" fill="#b9b2a2"/></g>
      <g class="hp hp4"><circle cx="0.500" cy="40" r="5.200" fill="#f4f0e6"/><rect x="-1.300" y="42" width="3.600" height="11" rx="1.800" fill="#f4f0e6"/><circle cx="71.500" cy="40" r="5.200" fill="#f4f0e6"/><rect x="69.700" y="42" width="3.600" height="11" rx="1.800" fill="#f4f0e6"/></g>
      <g class="hp hp5"><path d="M-1,33 A37,38 0 0 1 73,33" fill="none" stroke="#232b52" stroke-width="4.600" stroke-linecap="round"/><rect x="-7.500" y="24" width="12" height="25" rx="6" fill="var(--c4)"/><rect x="67.500" y="24" width="12" height="25" rx="6" fill="var(--c4)"/><rect x="1.500" y="27" width="3.500" height="19" rx="1.700" fill="#232b52"/><rect x="67" y="27" width="3.500" height="19" rx="1.700" fill="#232b52"/></g>
     </svg>
    </span>
    <span class="fx zz"><i>z</i><i>z</i></span><span class="fx dots"><i></i><i></i><i></i></span><span class="fx steam"><i></i><i></i><i></i></span>
    <svg class="fx heart" viewBox="0 0 24 24"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>
   </button>
   <div class="chips" id="chips" role="group" aria-label="気分をえらぶ"></div>
  </div>
  <div class="pw" id="pw"><div class="pin"><div class="panel" id="panel"><div class="ph"><b id="pT"></b><span id="pN"></span></div><div class="car" id="car"></div></div></div></div>
 </section>
 <div class="next"><h3>前回の続き</h3><div class="sk"><i></i><i></i><i></i></div></div>
</div>
<div class="toast" id="toast" role="status"></div>
<script>
const M=__M__,COL=__COL__;const $=s=>document.querySelector(s);
const orbw=$('#orbw'),eyes=$('#eyes'),mood=$('#mood');
/* 気分ごとの表情と動き。eye＝目の形、b＝からだの動き、gaze＝きょろきょろの幅、path＝決まった順に見る、seq＝表情を順にくり返す */
const ACT={none:{eye:'open',b:'float',gaze:5,blink:[1800,4600]},
 sleep:{eye:'sleep',b:'breathe',fix:[0,2.5]},
 relax:{eye:'happy',b:'sway',fix:[0,0]},
 calm:{eye:'half',b:'breathe',gaze:2,blink:[3600,6800]},
 stress:{seq:[['squint',1150,'shake'],['happy',2300,'puff']],fix:[0,0]},
 think:{eye:'open',b:'float',path:[[-4,-4],[4,-4],[1,-5],[-3,-3]],blink:[2600,5200]},
 lonely:{eye:'big',b:'tilt',path:[[-3,3],[2,3.500],[0,2]],blink:[3000,6200]},
 wake:{seq:[['half',1700,'droop'],['wide',750,'float'],['half',1400,'droop'],['sleep',1200,'droop']],fix:[0,1]},
 nap:{eye:'sleep',b:'nod',fix:[0,2.5]},
 focus:{eye:'narrow',b:'pulse',fix:[0,0],blink:[5200,9000]}};
let cur='none',T=[];const later=(f,ms)=>{const id=setTimeout(f,ms);T.push(id);return id},rnd=(a,b)=>a+Math.random()*(b-a);
const look=(x,y)=>{eyes.style.transform=`translate(${x}px,${y}px)`};
function blink(){eyes.classList.add('blink');setTimeout(()=>eyes.classList.remove('blink'),120)}
/* 色はパッと変えず、1.4秒かけてじんわり変える（どの端末でも同じになるよう、自分で少しずつ混ぜる） */
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));let colNow=COL.none.map(hex),colId=0;
function fade(to){const from=colNow.map(c=>c.slice()),tg=to.map(hex),t0=performance.now(),id=++colId;const f=now=>{if(id!==colId)return;const t=Math.min(1,(now-t0)/1400),e=t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
    colNow=from.map((c,i)=>c.map((v,j)=>v+(tg[i][j]-v)*e));colNow.forEach((c,i)=>mood.style.setProperty('--c'+(i+1),`rgb(${c.map(Math.round).join(',')})`));if(t<1)requestAnimationFrame(f)};requestAnimationFrame(f)}
function setMood(k){T.forEach(clearTimeout);T=[];cur=k;const a=ACT[k],c=COL[k];orbw.dataset.m=k;
  fade(c);
  if(a.seq){let i=0;const step=()=>{const s=a.seq[i%a.seq.length];orbw.dataset.eye=s[0];orbw.dataset.b=s[2];i++;later(step,s[1])};step()}else{orbw.dataset.eye=a.eye;orbw.dataset.b=a.b}
  if(a.fix)look(a.fix[0],a.fix[1]);
  if(a.gaze){const g=()=>{const r=Math.random();if(r<.25)look(0,0);else look(rnd(-a.gaze,a.gaze).toFixed(1),rnd(-a.gaze*.6,a.gaze*.6).toFixed(1));later(g,rnd(900,2600))};later(g,500)}
  if(a.path){let i=0;const g=()=>{const p=a.path[i++%a.path.length];look(p[0],p[1]);later(g,rnd(1300,2300))};later(g,400)}
  if(a.blink){const b=()=>{blink();if(Math.random()<.22)setTimeout(blink,260);later(b,rnd(a.blink[0],a.blink[1]))};later(b,rnd(700,a.blink[0]))}}
/* 試作用：パターンの切りかえ。顔は、置き場所に合わせて入れものを移す */
function place(){const p=mood.dataset.pos,row=document.querySelector('.row'),ph=document.querySelector('.ph');if(p==='1')row.prepend(orbw);else if(p==='3'&&cur!=='none')ph.prepend(orbw);else $('#slotH').append(orbw)}
document.querySelectorAll('#pick div').forEach(d=>{const g=d.dataset.g,sync=()=>d.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.v===mood.dataset[g])));d.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;mood.dataset[g]=b.dataset.v;sync();place()});sync()});
/* チップと下の棚 */
const chips=$('#chips'),pw=$('#pw'),panel=$('#panel');let tT=0;
function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('on');clearTimeout(tT);tT=setTimeout(()=>e.classList.remove('on'),1800)}
chips.innerHTML=M.map(m=>`<button data-k="${m.k}" aria-pressed="false">${m.lab}</button>`).join('');
function fill(m){$('#pT').textContent=m.ph;$('#pN').textContent=m.mx.length+'つのミックス';
  $('#car').innerHTML=m.mx.map((x,j)=>`<button class="cd" data-t="${x[0]}"><img alt="" src="img/${m.k}${j}.jpg" draggable="false"><b>${x[0]}</b><small>${x[1]}</small><i><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg></i></button>`).join('')+'<i style="flex:none;width:6px"></i>';$('#car').scrollLeft=0}
function pick(k){const on=cur!==k;chips.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(on&&b.dataset.k===k)));
  /* まず、えらんだ気分のほうをちらっと見てから、表情を変える */
  T.forEach(clearTimeout);T=[];look(5,0);
  setTimeout(()=>{setMood(on?k:'none');place();
    if(!on){pw.classList.remove('on');return}
    const m=M.find(x=>x.k===k);if(pw.classList.contains('on')){panel.classList.add('sw');setTimeout(()=>{fill(m);panel.classList.remove('sw')},230)}else{fill(m);pw.classList.add('on')}},200)}
chips.addEventListener('click',e=>{const b=e.target.closest('button');if(b)pick(b.dataset.k)});
$('#car').addEventListener('click',e=>{const c=e.target.closest('.cd');if(c)toast('「'+c.dataset.t+'」を流します（試作なので音は出ません）')});
orbw.addEventListener('click',()=>{orbw.classList.remove('hop');void orbw.offsetWidth;orbw.classList.add('hop');blink();setTimeout(()=>orbw.classList.remove('hop'),520)});
setMood('none');place();
</script>
</body>
</html>
'''
open('site/index.html','w').write(HTML.replace('__M__',json.dumps(M,ensure_ascii=False)).replace('__COL__',json.dumps(COL)));print('ok',len(HTML),len(os.listdir('site/img')))
