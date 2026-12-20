  /* ---------- サウンドの横スクロール：3つのページを横に並べ、ブラウザ本来のスクロールで切りかえる ---------- */
  (function(){const P=$('#hsPager');if(!P)return;window.__hpOn=1;const M=['sound','music','mix'],pages=[...P.querySelectorAll('.hsPage')],lists=pages.map(x=>x.querySelector('.hsList'));
    const idx=m=>Math.max(0,M.indexOf(m==='fav'||m==='story'?'sound':m));let cur=0,shifted=false,off=0,stT=0,inSet=false;const dirty=new Set(M);
    const W=()=>P.clientWidth||innerWidth;
    const activate=i=>{lists.forEach((l,k)=>{if(k===i)l.id='soundList';else if(l.id==='soundList')l.id=''});cur=i;pages.forEach((x,k)=>x.classList.toggle('on',k===i))};
    const setH=()=>{const h=pages[cur].scrollHeight;if(h)P.style.height=h+'px'};
    const ro=new ResizeObserver(()=>{if(!shifted)setH()});lists.forEach(l=>ro.observe(l));
    function renderAt(i){if(i===cur)return;const real=$('#soundList'),pm=mode,pc=chip,pq=query;window.__hsB=true;if(real)real.id='';lists[i].id='soundList';
      try{mode=M[i];if(chip==='fav'||M[i]!=='sound')chip='all';query='';renderSound()}catch(e){try{dlog('hp '+e.message)}catch(_){}}
      mode=pm;chip=pc;query=pq;lists[i].id='';if(real)real.id='soundList';window.__hsB=false;dirty.delete(M[i])}
    const prep=()=>{if(shifted||curTab!=='sound')return;[cur-1,cur+1].forEach(i=>{if(i>=0&&i<M.length&&dirty.has(M[i]))renderAt(i)})};
    window.__hsDrop=()=>{M.forEach((m,i)=>{if(i!==cur)dirty.add(m)});clearTimeout(window.__hpT);window.__hpT=setTimeout(prep,500)};
    /* ほかから setMode / renderSound されたとき：そのページへすぐ移る */
    window.__hpEnsure=()=>{const i=idx(mode);if(i!==cur||!lists[i].id){activate(i);if(!shifted)P.scrollLeft=i*W()}dirty.delete(M[i])};
    /* 上の項目とチップは、半分を過ぎた瞬間に切りかえる（あとから光るラグをなくす） */
    let mk='';const mark=m=>{if(m===mk)return;mk=m;document.querySelectorAll('.modes button[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===m)));
      $('#chips').style.display=m==='sound'?'':'none';$('#mchips').style.display=m==='music'?'':'none';$('#xchips').style.display=m==='mix'?'':'none'};
    function shift(){const st=document.querySelector('#v-sound .sticky'),sb=st?st.getBoundingClientRect().bottom:0,pt=P.getBoundingClientRect().top;off=Math.max(0,sb-pt);shifted=true;
      pages.forEach((x,k)=>{x.style.transform=k===cur||!off?'':`translate3d(0,${off}px,0)`})}
    function settle(){const w=W(),i=Math.round(P.scrollLeft/w);if(Math.abs(P.scrollLeft-i*w)>2)return;
      if(i!==cur){const y=scrollY;if(dirty.has(M[i]))renderAt(i);activate(i);pages.forEach(x=>x.style.transform='');window.__hpSet=1;try{setMode(M[i],true)}catch(_){}window.__hpSet=0;
        lists[i].classList.remove('fadein');P.scrollLeft=i*w;setH();scrollTo(0,Math.max(0,y-off));try{syncTiles()}catch(_){}M.forEach((m,k)=>{if(k!==i)dirty.add(m)});setTimeout(prep,400)}
      else pages.forEach(x=>x.style.transform='');shifted=false;off=0;setH();mk=''}
    P.addEventListener('scroll',()=>{const f=P.scrollLeft/W();if(!shifted&&Math.abs(f-cur)>.01)shift();mark(M[Math.min(M.length-1,Math.max(0,Math.round(f)))]);clearTimeout(stT);stT=setTimeout(settle,120)},{passive:true});
    if('onscrollend'in window)P.addEventListener('scrollend',()=>{clearTimeout(stT);settle()});
    /* 上の「サウンド・ミュージック・マイミックス」をタップ：となりへすべる */
    document.querySelectorAll('.modes button[data-mode]').forEach(b=>{const i=M.indexOf(b.dataset.mode);if(i<0)return;const o=b.onclick;b.onclick=()=>{if(curTab!=='sound'||mode==='fav'||mode==='story'){o&&o();return}if(i===cur)return;if(dirty.has(M[i]))renderAt(i);P.scrollTo({left:i*W(),behavior:'smooth'})}});
    activate(idx(mode));requestAnimationFrame(()=>{P.scrollLeft=cur*W();setH();setTimeout(prep,1200)});addEventListener('resize',()=>{P.scrollLeft=cur*W();setH()})})();
