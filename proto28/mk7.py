# ②飛び出す絵本の直し（12/24夜）：めくる紙を写真のコマ送り（3コマ）から、計算で毎フレーム描く紙に。項目の色は6段階のちがいが分かる配色に。前のめくり方・前の色も切りかえで残す
import json
s=open('build.py',encoding='utf8').read();G=json.load(open('turn7.json'))
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r('<div class="pops" id="pops">','<canvas id="pgc" width="10" height="10"></canvas>\n     <div class="pops" id="pops">')
r('.pops{position:absolute;','.mv>canvas{position:absolute;left:0;top:0;width:100%;height:100%;z-index:3;pointer-events:none}\n.cmp{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 14px;margin:14px 20px 0;font-size:12px;color:var(--mu)}.cmp span{display:flex;align-items:center;gap:6px}.cmp button{height:34px;padding:0 11px;border-radius:9px;border:1px solid rgba(255,255,255,.16);font-size:12px;color:var(--mu)}.cmp button[aria-pressed=true]{background:rgba(255,255,255,.14);color:var(--tx);border-color:rgba(236,213,146,.6)}\n.pops{position:absolute;')
JS=r'''
  /* ---- めくる紙（新）：写真のコマをつなぐのではなく、1枚の紙を毎フレーム計算して描く ----
     紙は背（のど）を軸に、右から左へ。はしが先に持ち上がり、しなりながら倒れて、最後に根もとが追いつく */
  const TG=__G__,cv=$('#pgc'),cx=cv.getContext('2d'),sh=document.createElement('canvas'),sx=sh.getContext('2d'),KU=TG.FR.length-1,MV=5,UPK=.78,IW=1399,IH=864;
  const TXR=new Image(),TXL=new Image();TXR.src='ph/pg_r.jpg';TXL.src='ph/pg_l.jpg';
  const lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t],pg=(F,N,i,v)=>lerp(F[i],N[i],v);
  /* 行ごとの材料：右に寝たときの点・左に寝たときの点・その行の横幅 */
  const ROW=[];for(let j=0;j<=MV;j++){const v=j/MV,Rp=[],Lp=[];for(let i=0;i<=KU;i++){Rp.push(pg(TG.FR,TG.NR,i,v));Lp.push(pg(TG.FL,TG.NL,i,v))}ROW.push({v,Rp,Lp,w:Rp[KU][0]-Rp[0][0]})}
  function fitCv(){const d=Math.min(3,window.devicePixelRatio||1)*(+getComputedStyle(sc).getPropertyValue('--k')||1),w=Math.round(__W__*d),h=Math.round(292.5*d);if(cv.width!==w||cv.height!==h){cv.width=sh.width=w;cv.height=sh.height=h}}
  const sm=t=>t*t*(3-2*t);
  /* q＝0（もとの側に寝ている）〜1（反対側に寝ている）。dir＝1：右→左、-1：左→右（鏡うつし） */
  function sheetNew(q,dir){fitCv();cx.setTransform(1,0,0,1,0,0);cx.clearRect(0,0,cv.width,cv.height);
    if(q==null||q<=0||q>=1||!TXR.complete||!TXL.complete){set({open:[1,1]});return false}
    set({open:[1,1]});const k=cv.width/IW;cx.setTransform(k,0,0,k,0,0);
    const P=[],PH=[];let zmax=0;
    for(let j=0;j<=MV;j++){const R=ROW[j],tv=cl(q+.045*(2*R.v-1)*Math.sin(Math.PI*q)),tip=sm(cl(tv/.86)),hin=sm(cl((tv-.11)/.89));
      let p=R.Rp[0].slice(),z=0;const row=[p.slice()],ph=[];
      if(dir<0)p=R.Lp[0].slice(),row[0]=p.slice();
      for(let i=0;i<KU;i++){const u=(i+.5)/KU;let f=Math.PI*(hin+(tip-hin)*Math.pow(u,1.35));if(dir<0)f=Math.PI-f;
        const c=Math.cos(f),sn=Math.sin(f),a=R.Rp,b=R.Lp,dz=sn*R.w/KU;
        if(c>=0)p=[p[0]+c*(a[i+1][0]-a[i][0]),p[1]+c*(a[i+1][1]-a[i][1])-dz*UPK];
        else p=[p[0]-c*(b[i+1][0]-b[i][0]),p[1]-c*(b[i+1][1]-b[i][1])-dz*UPK];
        z+=dz;row.push(p.slice());ph.push(f)}
      zmax=Math.max(zmax,z/R.w);P.push(row);PH.push(ph)}
    /* 下のページに落ちる影：紙の真下あたりを、ぼかして暗く */
    const lift=cl(zmax/.22);if(lift>.01){cx.save();cx.beginPath();const far=P[0],near=P[MV],x0=Math.min(...far.map(p=>p[0]),...near.map(p=>p[0])),x1=Math.max(...far.map(p=>p[0]),...near.map(p=>p[0]));
      const fl=(x,F,N,v)=>{const a=x>=583?[TG.FR,TG.NR]:[TG.FL,TG.NL],E=v?a[1]:a[0];let t=Math.abs(x-E[0][0])/Math.abs(E[KU][0]-E[0][0]);t=cl(t)*KU;const i=Math.min(KU-1,Math.floor(t));return lerp(E[i],E[i+1],t-i)};
      const n=14,pts=[];for(let i=0;i<=n;i++)pts.push(fl(x0+(x1-x0)*i/n,0,0,0));for(let i=n;i>=0;i--)pts.push(fl(x0+(x1-x0)*i/n,0,0,1));
      const OFF=4000;cx.shadowColor=`rgba(38,20,4,${(.5*lift*(1-.45*cl(zmax))).toFixed(3)})`;cx.shadowBlur=(9+16*cl(zmax))*k;cx.shadowOffsetY=OFF*k;cx.fillStyle='#000';
      pts.forEach((p,i)=>i?cx.lineTo(p[0],p[1]-OFF):cx.moveTo(p[0],p[1]-OFF));cx.closePath();cx.fill();cx.restore()}
    /* 紙：小さな四角に分けて、表（右ページの絵）か裏（左ページの絵）をはる。向きで明るさを変える */
    const TW=TXR.naturalWidth,TH=TXR.naturalHeight;sx.setTransform(1,0,0,1,0,0);sx.clearRect(0,0,sh.width,sh.height);sx.setTransform(k,0,0,k,0,0);
    for(let i=0;i<KU;i++)for(let j=0;j<MV;j++){const A=P[j][i],B=P[j][i+1],C=P[j+1][i],D=P[j+1][i+1];
      const ux=B[0]-A[0],uy=B[1]-A[1],vx=C[0]-A[0],vy=C[1]-A[1],cr=ux*vy-uy*vx;if(Math.abs(cr)<.02)continue;const front=cr>0,f=PH[j][i];
      const mx=(A[0]+B[0]+C[0]+D[0])/4,my=(A[1]+B[1]+C[1]+D[1])/4,ex=p=>[p[0]+(p[0]-mx)*.06+(p[0]>mx?.35:-.35),p[1]+(p[1]-my)*.06+(p[1]>my?.35:-.35)],a=ex(A),b=ex(B),c=ex(C),d=ex(D);
      cx.save();cx.beginPath();cx.moveTo(a[0],a[1]);cx.lineTo(b[0],b[1]);cx.lineTo(d[0],d[1]);cx.lineTo(c[0],c[1]);cx.closePath();cx.clip();
      const su=TW/KU,sv=TH/MV;cx.transform(ux/su,uy/su,vx/sv,vy/sv,A[0],A[1]);cx.drawImage(front?TXR:TXL,i*su-.5,j*sv-.5,su+1,sv+1,-.5,-.5,su+1,sv+1);
      /* 光は左上から。上を向いた面は明るく、光に背を向けた面は暗く */
      let nx=-Math.sin(f),nz=Math.cos(f);if(!front){nx=-nx;nz=-nz}const lam=cl((nx*-.34+nz*.94)/.94),dk=(1-lam)*.4;
      cx.restore();
      /* 明るさは別の紙に不透明でぬって、あとで重ねる（ます目のつなぎ目が出ないように） */
      sx.fillStyle=`rgb(${Math.round(255*(1-dk*.8))},${Math.round(255*(1-dk*.9))},${Math.round(255*(1-dk))})`;sx.beginPath();sx.moveTo(a[0],a[1]);sx.lineTo(b[0],b[1]);sx.lineTo(d[0],d[1]);sx.lineTo(c[0],c[1]);sx.closePath();sx.fill()}
    cx.save();cx.setTransform(1,0,0,1,0,0);cx.globalCompositeOperation='multiply';cx.drawImage(sh,0,0);cx.restore();
    /* 紙のふち：下のページと見分けがつくよう、うすい線 */
    cx.beginPath();const E=[...P[0],...P.map(r=>r[KU]).slice(1),...P[MV].slice(0,KU).reverse()];E.forEach((p,i)=>i?cx.lineTo(p[0],p[1]):cx.moveTo(p[0],p[1]));cx.strokeStyle=`rgba(92,60,28,${(.5*lift).toFixed(3)})`;cx.lineWidth=1.1;cx.lineJoin='round';cx.stroke();
    return true}
  let NEWTURN=true;
  function turnDraw(q,dir){if(NEWTURN){if(!sheetNew(q,dir)&&q>0&&q<1)sheet(dir>0?q:1-q)}else{sheetNew(null);sheet(q==null?null:dir>0?q:1-q)}}
'''.replace('__G__',json.dumps(G,separators=(',',':'))).replace('__W__',s.split('.mv{position:absolute;left:0;top:0;width:')[1].split('px')[0])
r("  /* 本のひらきぐあい：t＝0","__JS7__  /* 本のひらきぐあい：t＝0")
s=s.replace('__JS7__',JS.lstrip('\n'))
r("function prog(dir,p){pop(1-cl(p/.16),false);const e=cl((p-.1)/.9);sheet(dir>0?e:1-e)}","function prog(dir,p){pop(1-cl(p/.16),false);const e=cl((p-.1)/.9);turnDraw(e,dir)}")
r("function finish(n){cur=n;sheet(null);","function finish(n){cur=n;turnDraw(null,1);")
r("tween(1150,p=>prog(dir,io(p)),()=>finish(n))","tween(NEWTURN?1500:1150,p=>prog(dir,NEWTURN?p:io(p)),()=>finish(n))")
r("()=>{sheet(null);pop(1,true);busy=false})},","()=>{turnDraw(null,1);pop(1,true);busy=false})},")
# 色：1つの色みの中で、明るさ・あざやかさ・色みを少しずつずらした段階（くり返さない）
COL=r'''  /* 項目の色（新）：レシピの色を軸に、明るい→深い・色みも少しずつずらして、となりと見分けがつくように。濃すぎる色は使わない */
  const lin=c=>{c/=255;return c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4)},gam=c=>{c=c<=.0031308?12.92*c:1.055*Math.pow(c,1/2.4)-.055;return Math.round(cl(c)*255)};
  function lch(h){const r=lin(parseInt(h.slice(1,3),16)),g=lin(parseInt(h.slice(3,5),16)),b=lin(parseInt(h.slice(5,7),16)),l=Math.cbrt(.4122214708*r+.5363325363*g+.0514459929*b),m=Math.cbrt(.2119034982*r+.6806995451*g+.1073969566*b),s2=Math.cbrt(.0883024619*r+.2817188376*g+.6299787005*b),L=.2104542553*l+.793617785*m-.0040720468*s2,A=1.9779984951*l-2.428592205*m+.4505937099*s2,B=.0259040371*l+.7827717662*m-.808675766*s2;return[L,Math.hypot(A,B),Math.atan2(B,A)]}
  function hex(L,C,H){const A=C*Math.cos(H),B=C*Math.sin(H),l=Math.pow(L+.3963377774*A+.2158037573*B,3),m=Math.pow(L-.1055613458*A-.0638541728*B,3),s2=Math.pow(L-.0894841775*A-1.291485548*B,3);return'#'+[4.0767416621*l-3.3077115913*m+.2309699292*s2,-1.2684380046*l+2.6097574011*m-.3413193965*s2,-.0041960863*l-.7034186147*m+1.707614701*s2].map(v=>gam(v).toString(16).padStart(2,'0')).join('')}
  let NEWCOL=true;
  function ramp(bg,n){const[,C,H]=lch(bg),c0=Math.max(.045,Math.min(.1,C));return Array.from({length:n},(_,k)=>{const t=n>1?k/(n-1):0;return hex(.915-.275*t,c0*(.5+.95*t),H+(.42-.84*t))})}
'''
r("  function show(){const r=R[cur],tone=k=>`color-mix(in srgb,${r.bg} ${[90,72,56][k%3]}%,#fff)`;",COL+"  function show(){const r=R[cur],RP=ramp(r.bg,r.steps.length),tone=k=>NEWCOL?RP[k]:`color-mix(in srgb,${r.bg} ${[90,72,56][k%3]}%,#fff)`;")
r('<div class="under">','<div class="cmp" role="group" aria-label="前の版とくらべる"><span>めくり<button data-cm="t1" aria-pressed="true">なめらか</button><button data-cm="t0" aria-pressed="false">前の</button></span><span>項目の色<button data-cm="c1" aria-pressed="true">新しい</button><button data-cm="c0" aria-pressed="false">前の</button></span></div>\n  <div class="under">')
r("  $('#bNext').onclick=()=>turn(1);","  document.querySelectorAll('[data-cm]').forEach(b=>b.onclick=()=>{if(busy)return;const k=b.dataset.cm;if(k[0]==='t')NEWTURN=k==='t1';else NEWCOL=k==='c1';document.querySelectorAll(`[data-cm^=${k[0]}]`).forEach(z=>z.setAttribute('aria-pressed',String(z===b)));show()});\n  addEventListener('resize',()=>sheetNew(null));\n  $('#bNext').onclick=()=>turn(1);")
r(".rgrid i{flex:none;width:18px;height:18px;",".rbar{height:6px!important;gap:3px!important}.rbar i{border-radius:3px!important}\n.rgrid i{flex:none;width:18px;height:18px;")
open('build7.py','w',encoding='utf8').write(s);print('ok')
