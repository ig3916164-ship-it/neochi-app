# 12/24 サウンドの横スワイプ（サウンド⇄ミュージック⇄マイミックス）がカクつく件
import re,sys
P='/home/claude/neochi-app/www/index.html';s=open(P,encoding='utf8').read();n0=len(s)
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]);s=s.replace(a,b)
# ① マイミックスの上の28本の棒：高さを毎コマ変えていた（＝配置の計算が毎コマ走る。ミュージックを開いた時点から裏でずっと動く）→ 伸び縮み（transform）に
rep("@keyframes mxb{from{height:20%}to{height:100%}}","@keyframes mxb{from{height:20%}to{height:100%}} @keyframes mxb2{from{transform:scaleY(.2)}to{transform:scaleY(1)}} :is(#soundList,.hsList) .mxhero2 .mxbars i{height:100%;transform-origin:50% 100%;animation-name:mxb2;will-change:transform} .hsPage:not(.on) .mxbars i{animation-play-state:paused} .mix-text .mxbars i{animation:none!important}")
# ② 背景の光の粒（画面いっぱいのキャンバスを毎コマ描き直している）：横スワイプの間だけ止める
rep("const loop=t=>{const dt=Math.min(.05,(t-last)/1000);last=t;","const loop=t=>{if(window.__fxHold&&t<window.__fxHold){last=t;requestAnimationFrame(loop);return}const dt=Math.min(.05,(t-last)/1000);last=t;")
rep("off=Math.max(0,sb-pt);shifted=true;","off=Math.max(0,sb-pt);shifted=true;window.__fxHold=performance.now()+1500;")
rep("shifted=false;off=0;hxH=0;setH();mk=''}","shifted=false;off=0;hxH=0;setH();mk='';window.__fxHold=0}")
open(P,'w',encoding='utf8').write(s);print('ok',n0,'→',len(s))
