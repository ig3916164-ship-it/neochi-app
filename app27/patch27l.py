# 12/23夜：①下のメニューを切りかえる瞬間、真ん中の「レシピ」の丸がわずかに動いて見えるのを止める
#          ②サウンド⇄ミュージック⇄マイミックスの行き来で、各ページのスクロール位置を覚える（ほかのタブへ出たら忘れる）
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
assert '__chMute' not in s
# --- ② ページごとの位置を覚える ---
rep("let cur=0,shifted=false,off=0,stT=0,inSet=false;const dirty=new Set(M);",
    "let cur=0,shifted=false,off=0,stT=0,inSet=false;const dirty=new Set(M);"
    "/* 各ページの「一覧の上はしが画面のどこにあったか」を覚える。サウンドの外（ホームやレシピ）へ出たら忘れる */"
    "const mem=[null,null,null];{const vs=document.getElementById('v-sound');if(vs)new MutationObserver(()=>{if(!vs.classList.contains('on'))mem.fill(null)}).observe(vs,{attributes:true,attributeFilter:['class']})}")
rep("function shift(){const st=document.querySelector('#v-sound .sticky');",
    "function shift(){const st=document.querySelector('#v-sound .sticky');"
    "{const p0=P.getBoundingClientRect().top,u=st?st.getBoundingClientRect().bottom+Math.min(0,parseFloat(getComputedStyle(st).marginBottom)||0)-p0:0;mem[cur]=(query||u<8)?null:p0}")
rep("pages.forEach((x,k)=>{const y=(k===cur?0:off)-(k===2?hxH:0);x.style.transform=y?`translate3d(0,${y}px,0)`:''})}",
    "let hh=pages[cur].scrollHeight;pages.forEach((x,k)=>{const y=k===cur?(k===2?-hxH:0):(mem[k]!=null?mem[k]-pt:off-(k===2?hxH:0));x.style.transform=y?`translate3d(0,${y}px,0)`:'';if(k!==cur&&x.scrollHeight)hh=Math.max(hh,x.scrollHeight+y)});"
    "if(hh>P.clientHeight)P.style.height=hh+'px'}")
rep("function settle(){const w=W(),i=Math.round(P.scrollLeft/w);if(Math.abs(P.scrollLeft-i*w)>2)return;",
    "function settle(){const w=W(),i=Math.round(P.scrollLeft/w);if(Math.abs(P.scrollLeft-i*w)>2)return;let tgt=null;")
rep("P.scrollLeft=i*w;setH();scrollTo(0,Math.max(0,y-off));",
    "P.scrollLeft=i*w;setH();if(mem[i]==null)scrollTo(0,Math.max(0,y-off));else tgt=mem[i];")
rep("shifted=false;off=0;hxH=0;setH();mk=''}",
    "/* 覚えていた位置へ：上の部分の形がととのってから、一覧の上はしを元の高さに合わせる。このスクロールでチップが出たり消えたりしないよう、少しのあいだ止める */"
    "if(tgt!=null){window.__chMute=1;scrollTo(0,Math.max(0,scrollY+P.getBoundingClientRect().top-tgt));clearTimeout(window.__chMT);window.__chMT=setTimeout(()=>{window.__chMute=0;try{document.dispatchEvent(new Event('scroll',{bubbles:true}))}catch(_){}},320)}"
    "shifted=false;off=0;hxH=0;setH();mk=''}")
rep("const y=window.scrollY||document.documentElement.scrollTop||0,dy=y-lastY;lastY=y;\n  if(y<40){set(c,false);return}if(performance.now()<mute)return;",
    "const y=window.scrollY||document.documentElement.scrollTop||0,dy=y-lastY;lastY=y;if(window.__chMute){acc=0;return}\n  if(y<40){set(c,false);return}if(performance.now()<mute)return;")
# --- ① 下のメニュー ---
ADD='''
<style>
/* ===== 12/23夜：下のメニューを切りかえる瞬間、真ん中の丸がわずかに動いて見えるのを止める =====
   ・選んだとき／外したときで影の形が変わらないようにする（色だけ、ふわっと変える）
   ・すべる光と丸を、いつも同じ重ね方で描く（切りかえの最中だけ描き方が変わると、iPhoneで1ピクセルほどずれて見えることがある） */
.navglow{will-change:transform,opacity}
nav.tabs button.center .ic{will-change:transform;transition:background-color .55s ease,transform .55s cubic-bezier(.22,.61,.36,1),box-shadow .4s ease!important;
  box-shadow:0 0 0 4px rgba(14,18,32,.9),0 6px 16px rgba(0,0,0,.35),0 0 14px transparent!important}
nav.tabs button.center[aria-current="page"] .ic{box-shadow:0 0 0 4px rgba(14,18,32,.9),0 6px 16px rgba(0,0,0,.35),0 0 14px color-mix(in srgb,var(--mint) 35%,transparent)!important}
</style>
'''
i=s.rindex('</body>');s=s[:i]+ADD+s[i:];open(p,'w').write(s);print('ok')
