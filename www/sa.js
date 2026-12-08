/* ===== SA: scene animations (natural motion) ===== */
const SA=(()=>{let run=false,fid=0;const H={},vis=new WeakMap();
  const rand=(a,b)=>a+Math.random()*(b-a);
  function act(el,k){if(!k)return 1;const s=el.closest('.slide');return s&&s.classList.contains('a-'+k)?1:0}
  function shown(el){const sv=el.ownerSVGElement||el.closest('svg');if(!sv)return false;let v=vis.get(sv);if(!v||v.f!==fid){const r=sv.getBoundingClientRect();v={f:fid,ok:r.width>0&&r.bottom>0&&r.right>0&&r.top<innerHeight&&r.left<innerWidth};vis.set(sv,v)}return v.ok}
  function frame(now){fid++;const els=document.querySelectorAll('.sa');if(!els.length||document.hidden){run=false;return}const t=now/1000;
    els.forEach(el=>{if(!shown(el))return;const c=el._c||(el._c=JSON.parse(el.dataset.sa));const a=act(el,c.k);el._a=el._a==null?a:el._a+(a-el._a)*.025;const f=H[c.ty];if(f)try{f(el,c,t,el._a,a)}catch(e){}});
    requestAnimationFrame(frame)}
  const noise=(t,s)=>Math.sin(t*1.0+s)*.5+Math.sin(t*2.3+s*1.7)*.3+Math.sin(t*.43+s*2.9)*.2;

  /* ---- cut-out part motions ---- */
  H.part=(el,c,t,A)=>{const m=c.mo,[px,py]=c.pv||[0,0],amp=(m.a||0)+((m.aa==null?m.a:m.aa)-(m.a||0))*A,w=m.w||1,ph=m.ph||0;let tr='';
    if(m.ty==='swing'){let g=noise(t*w,ph);if(m.gust){el._g=el._g||0;if(Math.random()<.004*w)el._gv=rand(.6,1.4)*(Math.random()<.5?-1:1);el._gv=(el._gv||0)*.985;el._g+=(el._gv-el._g)*.04;g=g*.6+el._g*.6}
      el._v=el._v||0;el._p=el._p||0;const tgt=g*amp;el._v+=(tgt-el._p)*(m.k||.04)-el._v*(m.d||.06);el._p+=el._v;tr=`rotate(${el._p.toFixed(2)} ${px} ${py})`}
    else if(m.ty==='sway'){const ang=noise(t*w,ph)*amp;tr=`translate(${px} ${py}) skewX(${ang.toFixed(2)}) translate(${-px} ${-py})`}
    else if(m.ty==='bob'){const y=Math.sin(t*w+ph)*amp,r=Math.sin(t*w*.71+ph+1)*(m.r||0)*(amp?1:0)+Math.sin(t*w*.71+ph+1)*(m.r0||0);tr=`translate(0 ${y.toFixed(2)}) rotate(${r.toFixed(2)} ${px} ${py})`}
    else if(m.ty==='flick'){// ear twitch: still, then a quick flick now and then
      const s=el._f||(el._f={n:t+rand(.8,m.max||8),q:[]});if(t>s.n){s.q=[{s:t,d:rand(.26,.38),a:rand(.75,1)}];if(Math.random()<.3)s.q.push({s:t+.42,d:.3,a:rand(.5,.8)});s.n=t+rand(m.min||4,m.max||10)}
      let v=0;s.q.forEach(b=>{const k=(t-b.s)/b.d;if(k>0&&k<1)v+=Math.sin(k*Math.PI)*b.a});tr=`rotate(${(v*amp+Math.sin(t*.6+ph)*.6).toFixed(2)} ${px} ${py})`}
    else if(m.ty==='nod'){// slow look-around with pauses
      if(!el._n||t>el._n.e){el._n={s:t,e:t+rand(2.5,5.5),f:el._n?el._n.to:0,to:rand(-1,1)}}const k=Math.min(1,(t-el._n.s)/1.6),e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2,v=el._n.f+(el._n.to-el._n.f)*e;
      const ang=v*amp+Math.sin(t*1.3)*amp*.08;tr=(m.dx?`translate(${(v*m.dx).toFixed(2)} 0) `:'')+`rotate(${ang.toFixed(2)} ${px} ${py})`}
    else if(m.ty==='jaw'){// chewing bursts
      if(!el._j||t>el._j.e+el._j.gap){el._j={s:t,e:t+rand(1.6,3.2),gap:rand(1.5,4)}}const on=t<el._j.e?Math.min(1,(t-el._j.s)*3,(el._j.e-t)*3):0;
      const y=Math.max(0,Math.sin(t*m.w*Math.PI*2))*amp*on,r=Math.sin(t*m.w*Math.PI*2)*(m.r||0)*on;tr=`translate(${(r*.4).toFixed(2)} ${y.toFixed(2)}) rotate(${(r).toFixed(2)} ${px} ${py})`}
    else if(m.ty==='swim'){const s=el._s||(el._s={x:m.cx,y:m.cy,vx:.4,vy:0,tx:m.cx,ty:m.cy,f:1,nt:0,sp:1});
      if(t>s.nt||Math.hypot(s.tx-s.x,s.ty-s.y)<4){const a=Math.random()*6.283,r=Math.sqrt(Math.random());s.tx=m.cx+Math.cos(a)*m.rx*r;s.ty=m.cy+Math.sin(a)*m.ry*r;s.nt=t+rand(2,5);s.sp=Math.random()<.18?2.6:rand(.6,1.1)}
      const dx=s.tx-s.x,dy=s.ty-s.y,d=Math.hypot(dx,dy)||1,mx=(m.v||14)*s.sp/60;s.vx+=(dx/d*mx-s.vx)*.03;s.vy+=(dy/d*mx-s.vy)*.03;s.x+=s.vx;s.y+=s.vy;s.sp+=(1-s.sp)*.01;
      const dir=s.vx>=0?1:-1;s.f+=(dir-s.f)*.06;const spd=Math.hypot(s.vx,s.vy),tilt=Math.max(-18,Math.min(18,Math.atan2(s.vy,Math.abs(s.vx)+.01)*57))*Math.sign(s.f||1),wig=Math.sin(t*(6+spd*6))*(2+spd*4);
      tr=`translate(${s.x.toFixed(1)} ${s.y.toFixed(1)}) rotate(${(tilt*.6+wig*.3).toFixed(2)}) scale(${(s.f*(m.flip||1)).toFixed(3)} 1) translate(${-m.fx} ${-m.fy})`;
      if(el._wg===undefined)el._wg=el.querySelector('.tailw');if(el._wg)el._wg.setAttribute('transform',`rotate(${(Math.sin(t*(7+spd*8))*(8+spd*10)).toFixed(1)} ${m.tx} ${m.ty})`)}
    el.setAttribute('transform',tr)};

  /* ---- eye blink ---- */
  H.blink=(el,c,t)=>{const s=el._b||(el._b={n:t+rand(1,4),q:[]});if(t>s.n){const d=c.slow?.42:.24;s.q=[{s:t,d}];if(Math.random()<.25)s.q.push({s:t+d+.12,d});s.n=t+rand(c.min||2.5,c.max||6.5)}
    let v=0;s.q.forEach(b=>{const k=(t-b.s)/b.d;if(k>0&&k<1)v=Math.max(v,k<.45?k/.45:1-(k-.45)/.55)});if(c.sleepy)v=Math.max(v,.35+.08*Math.sin(t*.4));
    if(!el._l)el._l=[...el.querySelectorAll('.lid')];el._l.forEach(l=>{const h=+l.dataset.h;l.setAttribute('height',(h*Math.min(1,v)).toFixed(2))})};

  /* ---- cat tail (wave) ---- */
  H.tail=(el,c,t,A)=>{if(!el._t){const P=c.p,N=30,d=[];let tot=0;for(let i=1;i<P.length;i++){const l=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);d.push(l);tot+=l}
      const pts=[];for(let k=0;k<=N;k++){let q=k/N*tot,i=0;while(i<d.length-1&&q>d[i]){q-=d[i];i++}const f=Math.min(1,q/d[i]);pts.push([P[i][0]+(P[i+1][0]-P[i][0])*f,P[i][1]+(P[i+1][1]-P[i][1])*f])}
      const ang=[];for(let k=0;k<N;k++)ang.push(Math.atan2(pts[k+1][1]-pts[k][1],pts[k+1][0]-pts[k][0]));
      el._t={x:pts[0][0],y:pts[0][1],L:tot/N,ang,N,w:c.w,b:el.querySelector('.ctail-b'),r:el.querySelector('.ctail-r'),c:el.ownerSVGElement.querySelector('.ctail-c'),fl:[]}}
    const T=el._t,N=T.N;T.fl=T.fl.filter(f=>t-f.s<f.d);if(!T.fl.length&&Math.random()<.006)T.fl.push({s:t,d:.8+Math.random()*.5,a:.35+Math.random()*.25});
    let fk=0;T.fl.forEach(f=>{const k=(t-f.s)/f.d;fk+=f.a*Math.sin(Math.PI*k)**2*Math.sin(k*Math.PI*3)});
    const W=c.wave||1,sw=Math.sin(t*.5)*.6+Math.sin(t*.21+1.7)*.4;let x=T.x,y=T.y;const C=[[x,y]],Aa=[];
    for(let k=0;k<N;k++){const s=(k+.5)/N;
      const a=T.ang[k]+.14*sw*Math.min(1,s*3)
        +W*Math.pow(s,1.1)*(.55*Math.sin(t*1.25-s*5.2)+.2*Math.sin(t*2.1-s*7.5+1))
        +.12*Math.sin(t*.33)*s*s+fk*Math.pow(s,2.2)*1.6;
      Aa.push(a);x+=Math.cos(a)*T.L;y+=Math.sin(a)*T.L;C.push([x,y])}
    const Lf=[],Rt=[];for(let k=0;k<=N;k++){const a=Aa[Math.min(k,N-1)],a2=Aa[Math.max(0,k-1)],m=Math.atan2(Math.sin(a)+Math.sin(a2),Math.cos(a)+Math.cos(a2)),s=k/N,hw=T.w*(1.08-.14*s);
      const nx=-Math.sin(m),ny=Math.cos(m);Lf.push([C[k][0]+nx*hw,C[k][1]+ny*hw]);Rt.push([C[k][0]-nx*hw,C[k][1]-ny*hw])}
    const f=v=>v.toFixed(1),aE=Aa[N-1],tw=T.w*.94,tip=C[N];
    const sm=P=>{let d='';for(let i=1;i<P.length-1;i++){const mx=(P[i][0]+P[i+1][0])/2,my=(P[i][1]+P[i+1][1])/2;d+=`Q${f(P[i][0])} ${f(P[i][1])} ${f(mx)} ${f(my)}`}return d};
    const rv=Rt.slice().reverse();let d=`M${f(Lf[0][0])} ${f(Lf[0][1]-6)}L${f(Lf[0][0])} ${f(Lf[0][1])}`+sm(Lf)+`L${f(Lf[N][0])} ${f(Lf[N][1])}`;
    d+=`A${f(tw)} ${f(tw)} 0 0 0 ${f(Rt[N][0])} ${f(Rt[N][1])}`+sm(rv)+`L${f(rv[N][0])} ${f(rv[N][1])}L${f(rv[N][0])} ${f(rv[N][1]-6)}Z`;
    let r=`M${f(Rt[2][0])} ${f(Rt[2][1])}`;for(let k=3;k<=N;k++)r+=`L${f(Rt[k][0])} ${f(Rt[k][1])}`;r+=`L${f(tip[0]+Math.cos(aE)*tw*.9)} ${f(tip[1]+Math.sin(aE)*tw*.9)}`;
    T.b.setAttribute('d',d);if(T.c)T.c.setAttribute('d',d);T.r.setAttribute('d',r)};

  /* ---- wall clock (real time) ---- */
  H.clock=(el,c,t,A)=>{const n=new Date(),s=n.getSeconds()+n.getMilliseconds()/1000,mi=n.getMinutes()+s/60,h=(n.getHours()%12)+mi/60;
    if(!el._h)el._h=[el.querySelector('.hh'),el.querySelector('.hm'),el.querySelector('.hs')];const [hh,hm,hs]=el._h,[x,y]=c.c;
    const tick=Math.floor(s)+Math.min(1,(s%1)*8)**.5;
    hh.setAttribute('transform',`rotate(${h*30} ${x} ${y})`);hm.setAttribute('transform',`rotate(${mi*6} ${x} ${y})`);hs.setAttribute('transform',`rotate(${tick*6} ${x} ${y})`);hs.setAttribute('opacity',A.toFixed(2))};

  /* ---- lightning from the top ---- */
  function boltPath(x0,y0,y1,spread){let x=x0,y=y0,d=`M${x.toFixed(1)} ${y.toFixed(1)}`;const br=[];const st=(y1-y0)/rand(14,20);
    while(y<y1){y+=st*rand(.6,1.3);x+=rand(-1,1)*spread*.9+(Math.random()<.15?rand(-1,1)*spread*1.6:0);d+=`L${x.toFixed(1)} ${y.toFixed(1)}`;
      if(Math.random()<.18&&br.length<4){let bx=x,by=y,bd=`M${bx.toFixed(1)} ${by.toFixed(1)}`;const n=Math.round(rand(3,7)),dir=Math.random()<.5?-1:1;for(let i=0;i<n;i++){by+=st*rand(.5,1);bx+=dir*rand(.3,1.2)*spread;bd+=`L${bx.toFixed(1)} ${by.toFixed(1)}`}br.push(bd)}}
    return {d,br}}
  H.bolt=(el,c,t,A,on)=>{const s=el._s||(el._s={n:t+rand(1.5,4),k:null});const [x0,y0,w,h]=c.box;
    if(!el._e)el._e={m:el.querySelector('.bm'),g:el.querySelector('.bg'),b:el.querySelector('.bb'),f:el.querySelector('.bf')};const E=el._e;
    if(on&&t>s.n&&!s.k){const p=boltPath(x0+w*rand(.15,.85),y0-4,y0+h*rand(c.ymin||.55,c.ymax||.8),w*.035);E.m.setAttribute('d',p.d);E.g.setAttribute('d',p.d);E.b.setAttribute('d',p.br.join(''));
      const seq=[[0,1],[.06,.15],[.12,.9],[.2,.25],[.28,.7],[.42,0]];if(Math.random()<.4)seq.splice(4,0,[.34,.95],[.38,.2]);s.k={s:t,seq};s.n=t+rand(c.gmin||6,c.gmax||13)}
    let v=0;if(s.k){const k=t-s.k.s;let i=0;while(i<s.k.seq.length-1&&k>s.k.seq[i+1][0])i++;v=s.k.seq[i][1];if(k>s.k.seq[s.k.seq.length-1][0]+.05){s.k=null;v=0}}
    E.m.setAttribute('opacity',v);E.g.setAttribute('opacity',v*.8);E.b.setAttribute('opacity',v*.7);if(E.f)E.f.setAttribute('opacity',(v*(c.fo||.35)).toFixed(3))};

  /* ---- canvas fire (same feel as the focus timer bonfire) ---- */
  const FC=['rgb(255,246,214)','rgb(255,214,120)','rgb(255,158,62)','rgb(232,92,30)','rgb(150,44,18)'];const SPR={};
  function spr(col){if(SPR[col])return SPR[col];const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,col);g.addColorStop(.35,col.replace('rgb','rgba').replace(')',',.55)'));g.addColorStop(1,col.replace('rgb','rgba').replace(')',',0)'));x.fillStyle=g;x.fillRect(0,0,64,64);return SPR[col]=c}
  H.fire=(el,c,t)=>{const cv=el.querySelector('canvas');if(!cv)return;const x=cv.getContext('2d'),W=cv.width,Hh=cv.height,S=el._f||(el._f={p:[],e:[],last:t});const dt=Math.min(.05,t-S.last);S.last=t;
    x.globalCompositeOperation='source-over';x.clearRect(0,0,W,Hh);x.globalCompositeOperation='lighter';
    const cx=W/2,by=Hh*(c.by||.86),sc=W*(c.sc||.5),fl=.93+.07*Math.sin(t*2.3)*Math.sin(t*1.4+1),R=Math.random;
    const g=x.createRadialGradient(cx,by-sc*.15,0,cx,by-sc*.15,sc*.9*fl);g.addColorStop(0,`rgba(255,140,60,${.22*(c.glow||1)})`);g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,W,Hh);
    const n=Math.round(dt*(c.rate||300));for(let i=0;i<n;i++){const u=(R()+R()+R())/3-.5;S.p.push({x:cx+u*sc*.5,y:by,vx:-u*sc*.18+(R()-.5)*sc*.03,vy:-(sc*(.55+R()*.5)),l:0,L:.8+R()*.6,s:sc*(.09+R()*.09)})}
    S.p=S.p.filter(p=>p.l<p.L);S.p.forEach(p=>{p.l+=dt;const k=p.l/p.L;p.vx+=(cx-p.x)*dt*1.2+Math.sin(t*1.7+p.y*.05)*sc*.01;p.x+=p.vx*dt;p.y+=p.vy*dt*(1-k*.3);const ci=Math.min(4,Math.floor(k*5)),s=p.s*(.75+.5*Math.min(1,k*4))*(1-k*.75);
      x.globalAlpha=Math.min(1,k*4)*(1-k)*(c.al||.3);x.drawImage(spr(FC[ci]),p.x-s,p.y-s,s*2,s*2)});x.globalAlpha=1;
    if(R()<dt*(c.emb||3))S.e.push({x:cx+(R()-.5)*sc*.3,y:by-sc*.4,vx:(R()-.5)*sc*.1,vy:-sc*(.2+R()*.25),l:0,L:1.5+R()*2,ph:R()*9});
    S.e=S.e.filter(p=>p.l<p.L);S.e.forEach(p=>{p.l+=dt;p.x+=(p.vx+Math.sin(t*.9+p.ph)*sc*.08)*dt;p.y+=p.vy*dt;x.globalAlpha=Math.max(0,1-p.l/p.L)*(.6+.4*Math.sin(t*3+p.ph));const s=Math.max(1.2,W*.008);x.drawImage(spr('rgb(255,170,80)'),p.x-s,p.y-s,s*2,s*2)});x.globalAlpha=1};

  /* ---- fireworks (canvas, trails) ---- */
  const FWC=[[255,190,120],[160,210,255],[255,150,190],[200,255,190],[255,230,150]];
  H.fw=(el,c,t,A,on)=>{const cv=el.querySelector('canvas');if(!cv)return;const x=cv.getContext('2d'),W=cv.width,Hh=cv.height,S=el._w||(el._w={r:[],p:[],n:t+.5,last:t});const dt=Math.min(.05,t-S.last);S.last=t;const R=Math.random;
    x.globalCompositeOperation='destination-out';x.fillStyle=`rgba(0,0,0,${Math.min(1,dt*5)})`;x.fillRect(0,0,W,Hh);x.globalCompositeOperation='lighter';
    if(on&&t>S.n){S.r.push({x:W*(.15+R()*.7),y:Hh,ty:Hh*(.12+R()*.3),v:Hh*(.75+R()*.2),c:FWC[Math.floor(R()*FWC.length)],big:R()<.7});S.n=t+(R()<.3?.6:2+R()*3)}
    S.r=S.r.filter(r=>{r.y-=r.v*dt;r.v*=1-dt*.6;x.globalAlpha=.8;x.fillStyle='rgba(255,220,170,1)';x.fillRect(r.x+Math.sin(r.y*.1)*.6,r.y,1.4,4);
      if(r.y<=r.ty){const n=r.big?130:80,sp=Hh*(r.big?.42:.3);for(let i=0;i<n;i++){const a=R()*6.283,m=sp*(.55+.45*Math.sqrt(R()));S.p.push({x:r.x,y:r.y,vx:Math.cos(a)*m,vy:Math.sin(a)*m,l:0,L:1.6+R()*1.2,c:r.c,gl:R()<.3})}S.fl=1;return false}return true});
    S.p=S.p.filter(p=>p.l<p.L);S.p.forEach(p=>{p.l+=dt;p.vx*=1-dt*1.2;p.vy*=1-dt*1.2;p.vy+=Hh*.07*dt;const ox=p.x,oy=p.y;p.x+=p.vx*dt;p.y+=p.vy*dt;const k=p.l/p.L,a=(1-k)*(p.gl?(.5+.5*Math.sin(p.l*40)):1);
      x.globalAlpha=Math.max(0,a);x.strokeStyle=`rgb(${p.c[0]},${p.c[1]},${p.c[2]})`;x.lineWidth=2.6;x.beginPath();x.moveTo(ox,oy);x.lineTo(p.x,p.y);x.stroke();if(k<.7){x.globalAlpha=Math.max(0,a)*.35;x.drawImage(spr(`rgb(${p.c[0]},${p.c[1]},${p.c[2]})`),p.x-6,p.y-6,12,12)}});x.globalAlpha=1;
    const fl=el.querySelector('.fwf');if(fl){S.fl=(S.fl||0)*.9;fl.setAttribute('opacity',(S.fl*.18).toFixed(3))}};

  /* ---- drifting stars seen from a moving plane ---- */
  H.stars=(el,c,t)=>{const [x0,y0,w,h]=c.box;if(!el._st){el._st=[...el.querySelectorAll('circle')].map(n=>({n,x:x0+Math.random()*w,y:y0+Math.random()*h,v:.4+Math.random()*.9,ph:Math.random()*9}));el._lt=t}
    const dt=Math.min(.05,t-el._lt);el._lt=t;el._st.forEach(s=>{s.x-=s.v*(c.v||10)*dt;if(s.x<x0-4){s.x=x0+w+4;s.y=y0+Math.random()*h}s.n.setAttribute('cx',s.x.toFixed(1));s.n.setAttribute('cy',s.y.toFixed(1));s.n.setAttribute('opacity',(.45+.45*Math.abs(Math.sin(t*.8+s.ph))).toFixed(2))})};

  /* ---- flapping birds flock ---- */
  H.birds=(el,c,t)=>{if(!el._bd)el._bd=[...el.querySelectorAll('path')].map((n,i)=>({n,ph:Math.random()*6,b:c.pts[i]}));
    el._bd.forEach((b,i)=>{const [bx,by,s]=b.b,fx=Math.sin(t*.23+i)*6+Math.sin(t*.11)*10,fy=Math.sin(t*.31+i*1.7)*4,f=Math.sin(t*7.5+b.ph),wy=f*4*s,x=bx+fx,y=by+fy;
      b.n.setAttribute('d',`M${(x-9*s).toFixed(1)} ${(y-wy).toFixed(1)}Q${(x-4*s).toFixed(1)} ${(y-wy*.4-1.5*s).toFixed(1)} ${x.toFixed(1)} ${(y+1*s).toFixed(1)}Q${(x+4*s).toFixed(1)} ${(y-wy*.4-1.5*s).toFixed(1)} ${(x+9*s).toFixed(1)} ${(y-wy).toFixed(1)}`)})};

  /* ---- flowing water stream (bamboo pipe) ---- */
  H.stream=(el,c,t,A)=>{if(!el._d)el._d=[...el.querySelectorAll('.wd')];const L=c.len;el._d.forEach((d,i)=>{const o=((t*(c.v||220)+i*L/el._d.length)%L);d.setAttribute('stroke-dashoffset',(-o).toFixed(1))})};

  /* ---- twinkling windows ---- */
  H.wins=(el,c,t,A)=>{if(!el._r)el._r=[...el.querySelectorAll('rect')].map(r=>({r,ph:Math.random()*20,sp:.15+Math.random()*.4,off:Math.random()<.15}));
    el._r.forEach(w=>{let v=.75+.25*Math.sin(t*w.sp+w.ph);if(w.off)v*=Math.sin(t*.07+w.ph)>.6?0:1;w.r.setAttribute('opacity',(v).toFixed(2))});el.setAttribute('opacity',A.toFixed(2))};


  /* ---- wind-blown snow / petals drifting sideways ---- */
  H.drift=(el,c,t)=>{const [x0,y0,w,h]=c.box;if(!el._p){el._p=[...el.querySelectorAll('circle')].map(n=>({n,x:x0+Math.random()*w,y:y0+Math.random()*h,v:.6+Math.random()*.8,ph:Math.random()*9,a:.3+Math.random()*.6}));el._lt=t}
    const dt=Math.min(.05,t-el._lt);el._lt=t;const g=.75+.35*Math.sin(t*.7)+.2*Math.sin(t*1.9);
    el._p.forEach(p=>{p.x+=p.v*(c.v||160)*g*dt;p.y+=((c.fall||25)+Math.sin(t*2+p.ph)*30)*dt;if(p.x>x0+w+10||p.y>y0+h+10){p.x=x0-10-Math.random()*60;p.y=y0+Math.random()*h*.9}p.n.setAttribute('cx',p.x.toFixed(1));p.n.setAttribute('cy',p.y.toFixed(1));p.n.setAttribute('opacity',p.a)})};
  return{kick(){if(!run){run=true;requestAnimationFrame(frame)}}}})();
setInterval(()=>{if(!document.hidden&&document.querySelector('.sa'))SA.kick()},400);
