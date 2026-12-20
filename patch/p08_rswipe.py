# レシピ：公式⇄マイの横スワイプをなめらかに。上の黄色い項目は指の動きと同時に切りかえる（ラグをなくす）
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
rep("function rsMove(dx){const {cur,ot,W,dir}=rs;const x=(!ot||dx*dir>0)?dx*.25:dx;cur.style.transform=`translate3d(${x}px,0,0)`;if(ot)ot.style.transform=`translate3d(${x+dir*W}px,0,0)`}",
"""const rsMark=k=>{document.querySelectorAll('[data-rmode]').forEach(b=>{const on=b.dataset.rmode===k;if(b.getAttribute('aria-pressed')!==String(on))b.setAttribute('aria-pressed',String(on))})};
  function rsMove(dx){const {cur,ot,W,dir}=rs;const x=(!ot||dx*dir>0)?dx*.25:dx;cur.style.transform=`translate3d(${x}px,0,0)`;if(ot)ot.style.transform=`translate3d(${x+dir*W}px,0,0)`;if(ot)rsMark(Math.abs(x)>W*.5?rs.n:rmode)}""")
rep("function rsEnd(dx,fast){const r=rs;rs=null;const ok=!!r.ot&&dx*r.dir<0&&(Math.abs(dx)>r.W*.28||fast),T='transform .24s cubic-bezier(.2,.8,.2,1)';",
    "function rsEnd(dx,fast){const r=rs;rs=null;const ok=!!r.ot&&dx*r.dir<0&&(Math.abs(dx)>r.W*.28||fast),left=ok?r.W-Math.abs(dx):Math.abs(dx),D=Math.max(.2,Math.min(.36,left/r.W*.42)),T=`transform ${D}s cubic-bezier(.22,.9,.24,1)`;rsMark(ok?r.n:rmode);")
rep("      if(r.wr)r.wr.style.position='';requestAnimationFrame(()=>{r.cur.style.transition=''})},250)}",
    "      if(r.wr)r.wr.style.position='';requestAnimationFrame(()=>{r.cur.style.transition=''})},D*1000+20)}")
open(p,'w').write(s);print('ok')
