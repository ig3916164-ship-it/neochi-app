# 12/24 横スワイプのカクつき その2：スワイプのたびに、となりのページ（250個のタイル）を描き直していたのをやめる
# ・となりのページは「中身が変わったとき（お気に入り・ロック・しぼりこみ・マイミックス）」だけ描き直す。指がふれている間・スワイプ中はやらない
# ・前の作り（指についてくる幽霊ページ）の「先に作っておく」処理が、今の横スクロールでも裏で動き続けていたので止める
P='/home/claude/neochi-app/www/index.html';s=open(P,encoding='utf8').read();n0=len(s)
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
rep("const prep=()=>{if(shifted)return;[cur-1,cur+1].forEach(i=>{if(i>=0&&i<M.length&&dirty.has(M[i]))renderAt(i)})};",
"""/* となりのページは、中身が変わったときだけ描き直す（スワイプのたびに描き直すと、続けてスワイプしたときにカクつく）。sigOf＝そのページの中身を決めるもの */
    const sigOf=k=>{try{const fv=[...favs].sort(),fs=fv.filter(id=>!(byId[id]&&byId[id].bgm)).join(','),fm=fv.filter(id=>byId[id]&&byId[id].bgm).join(','),lk=SOUNDS.reduce((n,x)=>n+(isLocked(x)?1:0),0);
      return k===0?['s',chip==='fav'?'all':chip,fs,lk].join('|'):k===1?['m',mchip,musicUse,fm,lk].join('|'):['x',JSON.stringify(mixes)].join('|')}catch(_){return 'e'+Math.random()}};
    const sigs=[null,null,null],stale=k=>dirty.has(M[k])||sigs[k]!==sigOf(k);let touching=false;
    P.addEventListener('touchstart',()=>{touching=true;clearTimeout(window.__hpT)},{passive:true});['touchend','touchcancel'].forEach(ev=>P.addEventListener(ev,()=>{touching=false},{passive:true}));
    const prep=()=>{clearTimeout(window.__hpT);if(shifted||touching){window.__hpT=setTimeout(prep,900);return}[cur-1,cur+1].forEach(i=>{if(i>=0&&i<M.length&&stale(i))renderAt(i)})};""")
rep("window.__hsDrop=()=>{M.forEach((m,i)=>{if(i!==cur)dirty.add(m)});clearTimeout(window.__hpT);window.__hpT=setTimeout(prep,500)};",
    "window.__hsDrop=()=>{clearTimeout(window.__hpT);window.__hpT=setTimeout(prep,1200)};")
rep("mode=pm;chip=pc;query=pq;lists[i].id='';if(real)real.id='soundList';window.__hsB=false;dirty.delete(M[i])}",
    "mode=pm;chip=pc;query=pq;lists[i].id='';if(real)real.id='soundList';window.__hsB=false;dirty.delete(M[i]);sigs[i]=sigOf(i)}")
rep("if(i!==cur){const y=scrollY;if(dirty.has(M[i]))renderAt(i);activate(i);",
    "if(i!==cur){const y=scrollY,old=cur;/* 出ていくページは、いまの中身のまま取っておく（検索中だったときだけ、あとで描き直す） */sigs[old]=query?null:sigOf(old);if(!query)dirty.delete(M[old]);if(stale(i))renderAt(i);activate(i);")
rep("try{syncTiles()}catch(_){}M.forEach((m,k)=>{if(k!==i)dirty.add(m)});setTimeout(prep,400)}",
    "try{syncTiles()}catch(_){}clearTimeout(window.__hpT);window.__hpT=setTimeout(prep,900)}")
rep("function hsPrebuild(){clearTimeout(hsPT);hsPT=setTimeout(()=>{if(hs||curTab!=='sound'||hsBuilding)return;",
    "function hsPrebuild(){if(window.__hpOn)return;/* 今の横スクロール（#hsPager）では使わない */clearTimeout(hsPT);hsPT=setTimeout(()=>{if(hs||curTab!=='sound'||hsBuilding)return;")
rep("function hsDrop(){Object.keys(hsCache).forEach(k=>delete hsCache[k]);hsPrebuild()}window.__hsDrop=hsDrop;",
    "function hsDrop(){Object.keys(hsCache).forEach(k=>delete hsCache[k]);hsPrebuild()}if(!window.__hpOn)window.__hsDrop=hsDrop;")
open(P,'w',encoding='utf8').write(s);print('ok',n0,'→',len(s))
