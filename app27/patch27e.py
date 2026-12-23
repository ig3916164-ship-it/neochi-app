# 動作ログを足す：タップ、音が実際に鳴り始めた時、ダウンロードの開始・完了・失敗（「ダウンロード中にほかの音が鳴らない気がする」の切り分け用）
P='/home/claude/neochi-app/www/index.html';s=open(P).read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(s.count(old),old[:70]);s=s.replace(old,new)
rep("function toggleSound0(sid){\n  const s=byId[sid];","function toggleSound0(sid){\n  const s=byId[sid];try{dlog('tap '+sid+(isManualOn(sid)?' 止める':' 鳴らす'))}catch(_){}")
rep("const go=()=>{if(!dead&&onReady)onReady()};if(p.e.readyState>=3)go();","const go=()=>{if(!dead){dlog('鳴った '+String(raw).slice(0,28));onReady&&onReady()}};if(p.e.readyState>=3)go();")
rep("const go=()=>{if(!ready&&!dead){ready=true;onReady&&onReady()}};\n  if(P[0].e.readyState>=3)go();","const go=()=>{if(!ready&&!dead){ready=true;dlog('鳴った '+String(raw).slice(0,28));onReady&&onReady()}};\n  if(P[0].e.readyState>=3)go();")
rep("return rIdb('readonly',s=>s.get(k)).catch(()=>null).then(b=>b||rFetch(p)).then(b=>{const u=URL.createObjectURL(b);RURL[k]=u;return u})}","return rIdb('readonly',s=>s.get(k)).catch(()=>null).then(b=>b||rFetchL(p)).then(b=>{const u=URL.createObjectURL(b);RURL[k]=u;return u})}\nfunction rFetchL(p){const k=rKey(p),t0=Date.now(),was=!!RDL[k],pr=rFetch(p);if(!was){dlog('DL開始 '+k);pr.then(()=>dlog('DL完了 '+k+' '+Math.round((Date.now()-t0)/1000)+'秒'),e=>dlog('DL失敗 '+k+' '+(e&&e.message)))}return pr}")
open(P,'w').write(s);print('ok')
