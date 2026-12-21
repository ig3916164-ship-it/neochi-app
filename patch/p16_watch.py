# 音が鳴るまで時間がかかる：作り直した直後の音の時計を「止まっている」と誤判定して、作り直しを重ねていたのを直す
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
a="function audioWatch(){clearTimeout(_wdT);_wdT=setTimeout(()=>{try{if(!ctx||paused||!(active.size||(typeof pv!=='undefined'&&pv)))return;const t0=ctx.currentTime,bad="
b="function audioWatch(){clearTimeout(_wdT);_wdT=setTimeout(()=>{try{if(!ctx||paused||!(active.size||(typeof pv!=='undefined'&&pv)))return;if(Date.now()-_hardAt<2500){_wdT=setTimeout(audioWatch,1500);return}const c0=ctx,t0=ctx.currentTime,bad="
rep(a,b)
a="    setTimeout(()=>{try{if(!ctx||paused)return;if(bad()||ctx.currentTime<=t0+.05){dlog('watch2"
b="    setTimeout(()=>{try{if(!ctx||paused)return;if(ctx!==c0||Date.now()-_hardAt<2500)return;if(bad()||ctx.currentTime<=t0+.05){dlog('watch2"
rep(a,b)
a="const t1=ctx.currentTime;setTimeout(()=>{try{if(ctx&&!paused&&(ctx.state!=='running'||ctx.currentTime<=t1+.05))hardReset('watch3')}catch(_){}},1200)"
b="const c1=ctx,t1=ctx.currentTime;setTimeout(()=>{try{if(ctx&&ctx===c1&&!paused&&Date.now()-_hardAt>=2500&&(ctx.state!=='running'||ctx.currentTime<=t1+.05))hardReset('watch3')}catch(_){}},1600)"
rep(a,b)
a="const t0=ctx.currentTime;setTimeout(()=>{try{if(ctx&&(ctx.state!=='running'||ctx.currentTime<=t0+.05)){_hardAt=0;hardReset('fresh')}}catch(_){}},700)"
b="const c0=ctx,t0=ctx.currentTime;setTimeout(()=>{try{if(ctx&&ctx===c0&&(ctx.state!=='running'||ctx.currentTime<=t0+.05)){_hardAt=0;hardReset('fresh')}}catch(_){}},1200)"
rep(a,b)
open(p,'w').write(s);print('ok')
