# 12/23夜：音が出ない件の切り分け用ログ。「wait src」のあと、元ファイルの用意に何秒かかったか／再生が始まったか／4秒たっても鳴らないときの状態 を残す
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
assert 'src OK' not in s
rep("p._noSrc=true;try{p.e.removeAttribute('src');p.e.load()}catch(_){}pkUrl(src).then(u=>{if(p.src!==src)return;p._noSrc=false;p.e.src=u;if(p.busy){const pr=p.e.play();if(pr&&pr.catch)pr.catch(e=>{dlog('pool play NG '+(e&&e.name));p._want=true})}})",
    "p._noSrc=true;try{p.e.removeAttribute('src');p.e.load()}catch(_){}const _t0=Date.now();pkUrl(src).then(u=>{if(p.src!==src){dlog('src 用意できたが別の音に変わっていた');return}p._noSrc=false;p.e.src=u;dlog('src OK '+((Date.now()-_t0)/1000).toFixed(1)+'s busy='+(p.busy?1:0));if(p.busy){const pr=p.e.play();if(pr&&pr.then)pr.then(()=>dlog('pool play OK')).catch(e=>{dlog('pool play NG '+(e&&e.name));p._want=true})}})")
rep("if(P[0].p._noSrc)dlog('wait src');else",
    "setTimeout(()=>{try{if(!ready&&!dead){const A=P[0];dlog('4秒たっても鳴らない noSrc='+(A.p._noSrc?1:0)+' paused='+(A.e.paused?1:0)+' rs='+A.e.readyState+' net='+A.e.networkState+' err='+(A.e.error?A.e.error.code:0)+' ctx='+(ctx?ctx.state:'-'))}}catch(_){}},4000);\n  if(P[0].p._noSrc)dlog('wait src '+String(raw).slice(0,24));else")
open(p,'w').write(s);print('ok')
