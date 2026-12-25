# けしきを描く本体（index.html の中）に入れる直し。確認ページにもアプリにも同じものを使う
def patch(s,strict=True):
    def rep(a,b):
        nonlocal s
        n=s.count(a)
        if n!=1:raise SystemExit(('見つからない',n,a[:120]))
        s=s.replace(a,b)
    # 1) 月：写真の質感に
    i=s.index("function moonTex(y,mx,my,mr){");j=s.index("const FIRE_COL=",i)
    s=s[:i]+"function moonTex(y,mx,my,mr,gain){const im=fimg('sc3/moon.webp');if(!im)return;const R=mr/.94;y.save();y.imageSmoothingEnabled=true;y.imageSmoothingQuality='high';y.drawImage(im,mx-R,my-R,R*2,R*2);if(gain){/* 月だけを明るく */y.globalCompositeOperation='lighter';y.globalAlpha=gain;y.drawImage(im,mx-R,my-R,R*2,R*2)}y.restore()}\n"+s[j:]
    # 2) 描き直したシーンは scenes3.js へ
    rep("  if(id==='fire'){warm=true;const im=fimg('scn/firebase.webp');","""  if(window.SCN3&&SCN3.has(id)){let r=null;try{const rn=id==='glass'?(window.__glassRain!=null?window.__glassRain:Math.max(.12,rainFromSounds())):(id==='cafe'||id==='drive')?(rainFromSounds()||null):null;r=SCN3.draw(x,id,w,h,dpr,t,Math.max(dt,.001),{a:SCTL[id]?ctlGet(id,'a'):null,rain:rn})}catch(e){console.log(e)}
    if(r!==null){if(!r){x.fillStyle='#05060a';x.fillRect(0,0,w,h)}x.globalCompositeOperation='source-over';x.globalAlpha=1;return}}
  if(id==='fire'){warm=true;const im=fimg('scn/firebase.webp');""")
    # 3) 雨のしずく：月明かりで空と海を照らす
    rep("const bg=cache(cv,'rbg4',(y,W,H)=>{y.fillStyle=lg(y,0,H,[[0,'#020307'],[.45,'#060a12'],[.5,'#0b1118'],[1,'#03070a']]);y.fillRect(0,0,W,H);",
        "const bg=cache(cv,'rbg6',(y,W,H)=>{y.fillStyle=lg(y,0,H,[[0,'#070c18'],[.28,'#0d1628'],[.46,'#1c2a42'],[.5,'#22324a'],[1,'#08111a']]);y.fillRect(0,0,W,H);")
    rep("y.fillStyle=rg(y,mx,my,H*.35,[[0,'rgba(170,185,220,.14)'],[.3,'rgba(110,125,170,.04)'],[1,'rgba(0,0,0,0)']]);y.fillRect(0,0,W,H);",
        "y.fillStyle=rg(y,mx,my,H*.62,[[0,'rgba(196,210,238,.50)'],[.07,'rgba(170,188,226,.30)'],[.22,'rgba(120,142,192,.15)'],[.55,'rgba(80,100,150,.05)'],[1,'rgba(60,80,130,0)']]);y.fillRect(0,0,W,H);")
    rep("vec3 rc=mix(vec3(.025,.035,.05),vec3(.07,.09,.12),clamp(r.y*3.,0.,1.));\n  vec3 col=mix(vec3(.004,.01,.016),rc,fres)+vec3(.9,.95,1.)*sp;\n  col=mix(col,vec3(.05,.07,.09),smoothstep(.035,.0,hz-p.y)*.7);",
        "float dm=max(0.,dot(r,sun));vec3 rc=mix(vec3(.060,.086,.130),vec3(.085,.115,.165),clamp(r.y*3.,0.,1.))+vec3(.30,.35,.44)*pow(dm,10.)*.55;\n  vec3 col=mix(vec3(.010,.022,.034),rc,.10+.90*fres)+vec3(.9,.95,1.)*(sp*1.25+pow(dm,60.)*.10);\n  float df=hz-p.y;col+=vec3(.040,.052,.074)*exp(-abs(p.x-mo.x)*3.2)*exp(-df*2.2);col=mix(col,vec3(.135,.185,.265),smoothstep(.050,.0,df)*.75);")
    rep("fogBand(y,W,H,gy,H*.02,'rgba(120,150,170,.12)')});\n    x.drawImage(bg,0,0,w,h);const SEA","fogBand(y,W,H,gy,H*.03,'rgba(150,180,215,.20)')});\n    x.drawImage(bg,0,0,w,h);const SEA")
    # 4) 月から見た宇宙：流れ星は画面の端から端まで
    i=s.index("    if(!S.m&&R()<dt*.12)S.m={x:.3+R()*.65,y:R()*.3,");j=s.index("  else if(id==='meteor'){",i)
    s=s[:i]+"""    /* 流れ星：画面の端から端まで、尾を引いて渡る。通ったあとに、うすい光の筋がしばらく残る */
    if(!S.m&&(S.mw=(S.mw==null?2.5:S.mw)-dt)<=0){const rt=R()<.7,y0=.02+R()*.24;S.m={x0:rt?1.05:-.05,x1:rt?-.05:1.05,y0,y1:Math.min(.56,y0+.05+R()*.24),l:0,L:1.5+R()*1.2,b:.72+R()*.28}}
    if(S.m){const m=S.m;m.l+=dt;const k=m.l/m.L,hd=Math.min(1,k),X=q=>(m.x0+(m.x1-m.x0)*q)*w,Y=q=>(m.y0+(m.y1-m.y0)*q)*h,N=30,fo=Math.max(0,1-(k-1)/.9);x.lineCap='butt';
      /* 残る筋 */for(let i=0;i<N;i++){const a=i/N*hd,b=(i+1)/N*hd,ag=(k-b)*m.L,al=m.b*.20*Math.exp(-ag*1.5);if(al<.004)continue;x.strokeStyle=`rgba(170,200,255,${al})`;x.lineWidth=.35+ag*.2;x.beginPath();x.moveTo(X(a),Y(a));x.lineTo(X(b),Y(b));x.stroke()}
      if(k<1.32){const TL=.34;for(let i=0;i<N;i++){const q=i/N,a=k-TL*(1-q),b=k-TL*(1-q-1/N);if(b<0||a>1)continue;const g=q*q*q;x.strokeStyle=`rgba(${190+65*q|0},${212+43*q|0},255,${m.b*g*.95})`;x.lineWidth=.14+.5*q;x.beginPath();x.moveTo(X(Math.max(0,a)),Y(Math.max(0,a)));x.lineTo(X(Math.min(1.02,b)),Y(Math.min(1.02,b)));x.stroke()}
        if(k<=1.03){const hx=X(k),hy=Y(k);x.globalAlpha=m.b;x.drawImage(sprite(),hx-1.4,hy-1.4,2.8,2.8);x.globalAlpha=m.b*.30;x.drawImage(tint('rgb(170,205,255)'),hx-3.5,hy-3.5,7,7);x.globalAlpha=1}}
      if(k>2.1){S.m=null;S.mw=4+R()*9}}}
"""+s[j:]
    # 5) 雷の夜：街あかりの丸を小さく
    rep("float r=.012+.027*pow(h21(id+11.),1.4);","float r=.0052+.0112*pow(h21(id+11.),1.4);")
    rep("float br=(.2+.5*pow(h21(id+23.),1.4))*tw","float br=(.30+.62*pow(h21(id+23.),1.4))*tw")
    # 6) 雨の水たまり：桜を写真の質感に
    i=s.index("const PETAL=(()=>{const spr={};");j=s.index("const GLFX=(()=>{",i)
    s=s[:i]+"""const PETAL=(()=>{const spr={};
  /* 写真の桜（sc3/sakura.webp：1マス192px、横7×縦2。0〜3＝花、4〜13＝花びら）を、夜の水面の明るさに合わせて1枚ずつ作る。影は水の底に落ちるので、少しずらしてぼかす */
  function make(n,blur){const im=fimg('sc3/sakura.webp');if(!im)return null;const C=192,S=blur?120:260,c=document.createElement('canvas');c.width=c.height=S;const y=c.getContext('2d');y.imageSmoothingQuality='high';const d=S*.80,o=(S-d)/2,sx=(n%7)*C,sy=(n/7|0)*C;
    const p=document.createElement('canvas');p.width=p.height=S;const q=p.getContext('2d');q.imageSmoothingQuality='high';q.drawImage(im,sx,sy,C,C,o,o,d,d);
    /* 夜の色：少し暗く青みに。月の側（右上）だけ、ほんのり明るく */q.globalCompositeOperation='source-atop';q.fillStyle='rgba(26,36,64,.30)';q.fillRect(0,0,S,S);const g=q.createLinearGradient(S*.85,S*.1,S*.15,S*.9);g.addColorStop(0,'rgba(255,244,226,.16)');g.addColorStop(.5,'rgba(255,244,226,0)');g.addColorStop(1,'rgba(10,16,34,.26)');q.fillStyle=g;q.fillRect(0,0,S,S);
    if(blur){/* ピントの外：小さく縮めてから広げる（どの端末でも効く） */const k=blur>4?9:16,t=document.createElement('canvas');t.width=t.height=k*2;const z=t.getContext('2d');z.imageSmoothingQuality='high';z.drawImage(p,0,0,k*2,k*2);y.drawImage(t,0,0,S,S)}
    else{y.shadowColor='rgba(0,4,10,.62)';y.shadowBlur=S*.045;y.shadowOffsetX=-S*.030;y.shadowOffsetY=S*.050;y.drawImage(p,0,0);y.shadowColor='transparent'}
    return c}
  return {get:(k,b)=>{const key=k+'_'+b;return spr[key]||(spr[key]=make(k,b))}}})();
"""+s[j:]
    rep("kind:i<3?1:0,blur:far?(v<.1||v>.9?6:3):0,sz:i<3?.085:.042+r()*.022,ph:r()*7})","kind:i<4?i:4+i%10,blur:far?(v<.1||v>.9?6:3):0,sz:i<4?.098+r()*.018:.046+r()*.022,ph:r()*7})")
    rep("for(let i=0;i<17;i++){const v=r();const far","for(let i=0;i<20;i++){const v=r();const far")
    rep("const sp=PETAL.get(p.kind,p.blur),s2=p.sz*w*(p.blur?1.15:1);x.save();","const sp=PETAL.get(p.kind,p.blur),s2=p.sz*w*(p.blur?1.15:1);if(!sp)return;x.save();")
    # 7) 雨のしずく・夜の森：月だけを明るく
    rep("      moonTex(y,mx,my,mr);\n      y.fillStyle=lg(y,gy,H","      moonTex(y,mx,my,mr,.6);\n      y.fillStyle=lg(y,gy,H")
    rep("const bg=cache(cv,'fobg5',","const bg=cache(cv,'fobg6',")
    rep("y.fillRect(0,0,W,H);y.restore();moonTex(y,mx,my,mr);\n      y.fillStyle='rgba(0,0,0,.18)';y.fillRect(0,0,W,H)});","y.fillRect(0,0,W,H);y.restore();y.fillStyle='rgba(0,0,0,.18)';y.fillRect(0,0,W,H);moonTex(y,mx,my,mr,.55)});")
    return s
