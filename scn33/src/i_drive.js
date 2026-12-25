/* ---------- 雨のドライブ ----------
   車の中の枠は写真（ガラスの所を抜いたもの）。外の夜の道は計算：街灯・前の車・すれ違う車・街の灯りを奥行きのある場所に置いて、走った分だけ動かす。
   ピントは手前のガラスの雨粒に合っているので、外の光はぜんぶ丸くぼける。ぬれた路面には光が縦にのびて映る
   A 助手席から前（ワイパーあり） / B 後ろの窓（光が遠ざかる） / C サンルーフを見上げる / D 後ろの席の横の窓 */
const LT_VS=`#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec4 a;layout(location=2) in vec4 b;uniform float uAsp;out vec2 q;flat out vec4 c;flat out float rr;void main(){q=p*1.7;c=b;rr=a.z/max(a.w,1e-4);vec2 s=(a.xy+q*a.zw)/vec2(uAsp,1.);gl_Position=vec4(s.x*2.-1.,s.y*2.-1.,0.,1.);}`;
/* b.w: 0=丸いぼけ 1=路面のにじみ 2=やわらかい明るみ 3=横に流れる丸 */
const LT_FS=`in vec2 q;flat in vec4 c;flat in float rr;uniform float uT;out vec4 o;void main(){float d=length(q),a;if(c.w<.5){a=ss(1.,.90,d)*(.70+.42*ss(.30,.95,d))+.16*exp(-d*d*1.4);}else if(c.w<1.5){float n=vn(vec2(q.x*2.+c.r*9.,q.y*7.-uT*1.1))*.8+.4;a=exp(-q.x*q.x*2.6)*exp(-abs(q.y)*2.3)*n;}else if(c.w<2.5){a=exp(-d*d*2.2);}else{vec2 e=vec2(max(abs(q.x)-(1.-rr*0.),0.),q.y);a=ss(1.,.84,abs(q.y))*ss(1.7,.9,abs(q.x))*.8;}o=vec4(c.rgb*a*ss(1.7,1.5,max(abs(q.x),abs(q.y))),0.);}`;
/* 外の下絵：空と道（光は入れない）。上がv=0 */
const RD_FS=`in vec2 v;uniform float uT,uAsp,uHz,uKind,uDist,uCurve;uniform vec3 uAmb;out vec4 o;
void main(){vec2 s=v;vec2 p=vec2((s.x-.5)*uAsp,s.y-uHz);vec3 c;
  if(uKind<1.5){/* 前・後ろ：地平線と路面 */
    if(p.y<0.){float e=-p.y;c=mix(vec3(.030,.024,.040),vec3(.0045,.0055,.0125),ss(0.,.42,e));float cl=fbm(vec2(p.x*2.2,e*4.5)+vec2(uT*.010,0.));c*=.65+.75*cl;c+=vec3(.060,.034,.020)*exp(-e*13.);
      /* 道の両わきの木と建物の影 */float sd=abs(p.x+uCurve*.05)-.035;float tr=ss(.02,-.03,e-(sd*.95+.05*fbm3(vec2(p.x*16.+uDist*.02*sign(p.x),e*9.))));c=mix(c,vec3(.0030,.0036,.0056),tr*.90);}
    else{float z=.42/(p.y+.0035);float x=p.x*z/.42*1.2+uCurve*z*z*.00025;float dd=uDist;float n=fbm(vec2(x*2.6,(z*1.2+dd)*.55)),w=fbm3(vec2(x*.7+3.,(z*1.2+dd)*.10));c=vec3(.0068,.0075,.0105)*(.6+.8*n);
      c+=uAmb*(.045+.10*ss(.42,.7,w))*exp(-p.y*2.6);
      /* 車線：左右の実線と、まん中の破線（ぬれてにじむ） */float zz=z*1.2+dd;float lw=.075;float far=exp(-z*.030);float cn=ss(lw,lw*.35,abs(x-1.75))*step(fract(zz/9.),.5);float el=ss(lw,lw*.35,abs(x+1.85))+ss(lw,lw*.35,abs(x-5.3));c+=(uAmb*.55+vec3(.030))*(cn+el*.8)*far*(.45+.7*n);}}
  else if(uKind<2.5){/* 見上げる空 */float cl=fbm(s*vec2(2.4,3.2)+vec2(0.,-uT*.020)+fbm3(s*3.)*.6);c=mix(vec3(.010,.012,.026),vec3(.034,.034,.056),ss(.30,.75,cl));c+=uAmb*.12*(.5+cl);
    /* 頭の上を過ぎる並木の葉 */vec2 w=vec2((s.x-.5)*uAsp*4.2,s.y*4.2+uDist*.070);float sd=ss(.10,.95,abs(s.x-.5)*2.);vec2 ww=w+(vec2(fbm3(w*1.3),fbm3(w*1.3+7.))-.44)*1.1;float lf=fbm(ww*1.35+1.7)+.42*(fbm(ww*5.2)-.47)+.18*(fbm3(ww*15.)-.44);float m=ss(.505,.425,lf+(1.-sd)*.30-.07*sin(w.y*.9+sign(s.x-.5)*1.4));c=mix(c,vec3(.0028,.0040,.0056)+uAmb*.030*fbm3(w*14.),m*.93);}
  else{/* 横の窓：入り江のむこうの街 */
    if(p.y<0.){float e=-p.y;c=mix(vec3(.040,.030,.046),vec3(.0060,.0072,.0160),ss(0.,.40,e));float cl=fbm(vec2(p.x*1.6+uDist*.0009,e*3.4));c*=.55+.95*cl;c+=vec3(.085,.046,.026)*exp(-e*11.);float bx=(p.x+uDist*.0016)*15.;float bh=.012+.055*pow(vn(vec2(floor(bx),3.)),2.);float b=ss(bh+.012,bh-.012,e);c=mix(c,vec3(.0072,.0082,.0145),b*.85);}
    else{float z=1./(p.y+.02);vec2 w=vec2(p.x*z*.9+uDist*.0016*z*.9,z*1.4);float n=fbm(w*vec2(1.2,3.)+vec2(0.,uT*.35));c=mix(vec3(.030,.024,.034),vec3(.0055,.0070,.0130),ss(0.,.28,p.y))*(.5+n);
      /* 手前の道ばた：ガードレールの影 */float gr=ss(.255,.262,p.y);c=mix(c,vec3(.0050,.0056,.0076)*(.7+.6*vn(vec2(p.x*9.+uDist*.9,p.y*30.))),gr);}}
  o=vec4(c,1.);}`;
/* 色を画面用にして、ぼかしの段を作る元にする */
const TM_FS=`in vec2 v;uniform sampler2D uB;uniform float uE;out vec4 o;void main(){vec3 c=texture(uB,v).rgb*uE;c+=textureLod(uB,v,3.5).rgb*.10*uE;c=aces(c);o=vec4(pow(c,vec3(1./2.2)),1.);}`;
const DG_FS=`in vec2 v;uniform sampler2D uB,uM;uniform float uT,uMist;uniform vec2 uRes;out vec4 o;void main(){vec2 u=vec2(v.x,1.-v.y);vec3 c=textureLod(uB,u,.6).rgb*.72+textureLod(uB,u,2.4).rgb*.28;vec3 a=textureLod(uB,u,5.).rgb;float n=fbm3(u*vec2(4.,6.));c=mix(c,a*1.05,uMist*(.45+.8*n));
  /* ガラスの内側に、うっすら室内の映りこみ */c+=vec3(.006,.007,.010);o=vec4(c+dth(gl_FragCoord.xy)/255.,1.);}`;
const CF_FS=`in vec2 v;uniform sampler2D uF;uniform vec4 uC;uniform vec3 uL,uL2;uniform vec2 uP1,uP2;uniform float uBr;out vec4 o;void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;if(u.x<-.02||u.x>1.02||u.y<-.02||u.y>1.02){o=vec4(0.,0.,0.,1.);return;}vec4 t=texture(uF,u);vec3 c=t.rgb/max(t.a,.004);c*=c;vec2 d1=(u-uP1)*vec2(.5625,1.),d2=(u-uP2)*vec2(.5625,1.);
  /* 過ぎていく街灯の光が、内装をなでる */vec3 l=vec3(uBr)*vec3(.80,.86,1.)+uL*exp(-dot(d1,d1)*5.)*3.4+uL2*exp(-dot(d2,d2)*5.)*2.4;c*=l;c=max(c,0.);o=vec4(sqrt(c)*t.a,t.a);}`;
const WB_FS=`in vec2 v;uniform vec4 uS;uniform vec2 uWH;uniform float uW;uniform vec3 uL;out vec4 o;void main(){vec2 p=vec2(v.x,1.-v.y)*uWH,a=uS.xy,b=uS.zw,d=b-a;float k=clamp(dot(p-a,d)/dot(d,d),0.,1.);vec2 e=p-a-d*k;vec2 n=normalize(vec2(-d.y,d.x));float q=dot(e,n),L=length(e);float w=uW*mix(1.25,.62,k)*ss(.0,.04,k+.04);float al=ss(w+.8,w-.6,L);float rub=ss(.18,.22,k);float bl=ss(uW*.9+.7,uW*.9-.5,abs(q+uW*1.1))*rub*step(.0,k)*ss(.0,2.,uWH.x-0.)*ss(1.2,.0,abs(L)-abs(q)-0.);al=max(al,bl*step(L,uW*3.));vec3 c=vec3(.010,.011,.014)+uL*.20*exp(-pow((q-w*.4)/(w*.35),2.))*ss(.1,.5,k);o=vec4(sqrt(c)*al,al*.985);}`;
const DRV={A:{f:'carA.webp',hz:.455,z:1.0,o:[.5,.5],kind:0,br:.62},B:{f:'carB.webp',hz:.435,z:1.12,o:[.5,.42],kind:1,br:.24},C:{f:'carC.webp',hz:.5,z:1.02,o:[.5,.45],kind:2,br:.34},D:{f:'carD.webp',hz:.47,z:1.02,o:[.10,.35],kind:3,br:.55},
 /* 横の窓①（D）の質感ちがい（12/25昼） J 使いこんだ布と樹脂 K 本革とステッチ L 明るい布 */
 J:{f:'carJ.webp',hz:.47,z:1.02,o:[.10,.35],kind:3,br:.95},K:{f:'carK.webp',hz:.47,z:1.02,o:[.10,.35],kind:3,br:.70},L:{f:'carL.webp',hz:.47,z:1.02,o:[.10,.35],kind:3,br:.70},
 /* 12/25：本物の車の比率（スマホを縦に持って撮った構図） E 助手席から前 / F 後ろの席の横の窓 / G 助手席の横の窓（ドアミラー） / I 運転席から前 */
 E:{f:'carE.webp',hz:.405,z:1,o:[.5,.5],kind:0,br:.60,wp:[[.22,.512,330],[.78,.512,300]]},F:{f:'carF.webp',hz:.415,z:1,o:[.5,.5],kind:3,br:.60},G:{f:'carG.webp',hz:.42,z:1,o:[.5,.5],kind:3,br:.60},I:{f:'carI.webp',hz:.40,z:1,o:[.5,.5],kind:0,br:.60,wp:[[.16,.50,330],[.62,.50,300]]}};
const WARM=[[1.,.55,.20],[1.,.62,.28],[1.,.74,.44],[1.,.50,.16]],CITY=[[1.,.60,.26],[1.,.76,.48],[1.,.90,.74],[.62,.80,1.],[1.,.34,.16],[.42,.92,.76],[1.,.46,.60]];
class Lights{constructor(){this.a=new Float32Array(420*8);this.n=0}add(x,y,rx,ry,c,k,ty){if(this.n>=420)return;const q=this.n*8;this.a[q]=x;this.a[q+1]=y;this.a[q+2]=rx;this.a[q+3]=ry;this.a[q+4]=c[0]*k;this.a[q+5]=c[1]*k;this.a[q+6]=c[2]*k;this.a[q+7]=ty;this.n++}}
SC.drive={draw(x,w,h,dpr,t,dt,o){const Q=DRV[opt.drive];if(!Q)return null;const P0=prog('rd',RD_FS),pl=prog('lt',LT_FS,LT_VS,['p','a','b']),pt=prog('tm',TM_FS),pg_=prog('dg',DG_FS),pf=prog('cf',CF_FS),pw=prog('wb',WB_FS),im=tex(Q.f,0,null,1);if(!P0||!pl||!pt||!pg_||!pf||!pw||!im)return false;
  const S=this['s'+opt.drive]||(this['s'+opt.drive]={d:0,L:new Lights(),r:rng(77),car:[],on:[],nx:3,city:null}),asp=w/h,K=Q.kind,F=1.05;const am=clamp(o.rain==null?.4:o.rain,.12,1);
  /* 走る速さ：ゆったり（時速35kmくらい）で、ゆるく変わる */const sp=(K===2?7.5:9.6)*(1+.16*sin(t*.07));S.d+=sp*dt;const cur=(sin(S.d*.0042)+.6*sin(S.d*.0097+1.3))*(K>1?0:1);
  const L=S.L;L.n=0;let l1=0,l2=0;const BK=.0155;/* 丸いぼけの基本の大きさ */const px=X=>asp*.5+X;
  const proj=(X,Y,Z)=>[px(F*X/Z-cur*Z*Z*.0000105*F+ (K===0?.012:0)),Q.hz+F*(1.25-Y)/Z];
  const spot=(X,Y,Z,c,k,sz)=>{if(Z<2.2)return;const [sx,sy]=proj(X,Y,Z),r=BK*(1+3.2/Z)+F*(sz||.1)/Z,fd=k*min(1,(230-Z)/70)*sst(2.2,6,Z);if(fd<=0||sx<-.2||sx>asp+.2)return;L.add(sx,sy,r,r,c,fd,0);const [rx,ry]=proj(X,-Y*.92,Z);const st=.030+.62/Z*min(1,Y*.35);L.add(rx,min(ry,1.15),r*.92,st+r*1.2,c,fd*.42,1)};
  if(K<2){const dir=K===0?-1:1;
    if(!S.city){const r=rng(5);S.city=[];for(let i=0;i<72;i++)S.city.push([(r()-.5)*1.25,pow(r(),2.2)*.135,CITY[r()*CITY.length|0],.10+r()*r()*.55,r()*9])}
    for(const c of S.city){const sx=px(c[0]-cur*.17);if(sx<-.05||sx>asp+.05)continue;const k=c[3]*(.82+.18*sin(t*(.4+c[4]*.12)+c[4]*7));L.add(sx,Q.hz-.006-c[1],BK*.72,BK*.72,c[2],k,0);if(c[1]<.05)L.add(sx,Q.hz+.022+c[1]*.6,BK*.6,.032,c[2],k*.40,1)}
    /* 街灯 */const G=30,N=8,off=((S.d*-dir)%G+G)%G;for(let i=0;i<N;i++){const Z=i*G+(K===0?G-((S.d)%G):((S.d)%G))+1.5;const id=K===0?floor(S.d/G)+i:-floor(S.d/G)+i;for(const sd of[-1,1]){const X=sd<0?-4.6:8.2;const c=WARM[((id*7+(sd>0?3:0))%4+4)%4];spot(X,7.2,Z,c,1.05*(sd<0?1:.8),.32);if(Z<26){const q=sst(26,5,Z)*sst(1,4,Z);if(sd<0)l1=max(l1,q);else l2=max(l2,q*.7)}}}
    /* 信号・店の看板 */for(let i=0;i<3;i++){const G2=130,Z=K===0?i*G2+G2-(S.d%G2):i*G2+(S.d%G2);const id=(K===0?floor(S.d/G2):-floor(S.d/G2))+i;const v=((id*2654435761)>>>0)/4294967296;spot(-6.2-v*2,3.2+v*1.5,Z+17,CITY[(v*97|0)%7],1.15,.75);spot(9.5+v*2,3.6,Z+61,CITY[(v*53|0)%7],.9,.8);spot(1.6,5.4,Z+94,v<.7?[.16,1.,.62]:[1.,.20,.10],1.05,.18)}
    /* 前（後ろ）を走る車 */if(!S.car.length)S.car=[{z:26,x:0,p:0},{z:62,x:.1,p:3},{z:112,x:-.1,p:5}];for(const c of S.car){const Z=c.z*(1+.16*sin(t*.09+c.p))+3*sin(t*.23+c.p*2),X=c.x+.16*sin(t*.31+c.p);if(K===0){const br=1+.9*sst(.72,.92,sin(t*.17+c.p*1.7));for(const e of[-.68,.68])spot(X+e,.82,Z,[1.,.075,.030],1.35*br,.10)}else for(const e of[-.62,.62])spot(X+e,.66,Z+6,[1.,.88,.68],1.5,.11)}
    /* すれ違う車 */S.nx-=dt;if(S.nx<=0){S.nx=3.4+S.r()*6.5;S.on.push({z:K===0?210:3,c:S.r()})}for(let i=S.on.length-1;i>=0;i--){const c=S.on[i];c.z+=dir*(sp+9.5)*dt;if(c.z<2.4||c.z>225){S.on.splice(i,1);continue}for(const e of[-.62,.62])K===0?spot(3.55+e,.66,c.z,c.c<.6?[1.,.90,.74]:[.86,.93,1.],1.9,.12):spot(3.55+e,.80,c.z,[1.,.075,.030],1.3,.10);if(K===0&&c.z<34){const q=sst(34,7,c.z)*sst(2,6,c.z);l2=max(l2,q*.9);const [sx,sy]=proj(3.55,.66,c.z);L.add(sx,sy,.20,.16,[1.,.86,.66],.09*q,2)}}}
  else if(K===2){/* 見上げる：街灯が下（前）から上（後ろ）へ */const G=30;for(let i=-1;i<4;i++){const y=(i+(S.d%G)/G)*-.52+1.16,id=-floor(S.d/G)+i,sd=((id%2)+2)%2?1:-1,c=WARM[((id*7)%4+4)%4],X=px(sd*.155+.02*sin(id*3.));const k=sst(1.25,.8,y)*sst(-.35,.1,y);L.add(X,y,BK*1.9,BK*1.9,c,1.6*k,0);L.add(X,y,.17,.17,c,.16*k,2);L.add(X+sd*.05,y+.004,BK*1.2,BK*1.2,c,.35*k,0);const q=exp(-pow((y-.5)*2.6,2))*k;if(sd<0)l1=max(l1,q);else l2=max(l2,q)}
    /* 高い建物の窓あかり */if(!S.city){const r=rng(9);S.city=[];for(let i=0;i<34;i++)S.city.push([(r()<.5?-1:1)*(.13+r()*.12),r(),CITY[r()*3|0],.07+r()*.22])}for(const c of S.city){const y=((c[1]*2.4-S.d*.0052)%2.4+2.4)%2.4-.6;L.add(px(c[0]),y,BK*.9,BK*.9,c[2],c[3],0)}}
  else{/* 横の窓：右（前）から左（後ろ）へ */if(!S.city){const r=rng(31);S.city=[];for(let i=0;i<120;i++){const f=r();S.city.push([r()*2.2,pow(r(),1.7)*.105,CITY[r()*CITY.length|0],.14+r()*r()*.75,.0016*(1+f*.5),r()*9])}}
    for(const c of S.city){const sx=((c[0]-S.d*c[4])%2.2+2.2)%2.2-.6;if(sx<-.08||sx>asp+.08)continue;const k=c[3]*(.84+.16*sin(t*(.5+c[5]*.1)+c[5]*5));L.add(sx,Q.hz-.004-c[1],BK*.66,BK*.66,c[2],k,0);L.add(sx,Q.hz+.030+c[1]*.8,BK*.62,.040+c[1]*.3,c[2],k*.46,1)}
    /* 手前の街灯は出さない（12/25：上を横ぎる大きな灯りは不要） */l1=.18;l2=.12}
  const amb=[.55+.5*l1+.4*l2,.32+.26*l1+.24*l2,.18+.10*l1+.12*l2];
  const q=qual('drive',dt,PHONE?1.7:min(dpr,2),1),W=w*q|0,H=h*q|0,bw=w*.8|0,bh=h*.8|0,B=fbo('drv',bw,bh,{hf:1,mip:1}),V=fbo('drvv',bw,bh,{mip:1,wrap:2});
  blend(null);to(B);use(P0,{uT:t,uAsp:asp,uHz:Q.hz,uKind:K,uDist:K===1?-S.d:S.d,uCurve:cur,uAmb:amb.map(v=>v*.10)});quad();blend('add');use(pl,{uAsp:asp,uT:t});instDraw(pl,L.a,L.n);blend(null);mips(B);to(V);use(pt,{uB:B,uE:1.30});quad();mips(V);
  /* 枠の写真の置き方 */const c0=cover(im.w,im.h,w,h),sx=c0[0]/Q.z,sy=c0[1]/Q.z,T=[sx,sy,(1-sx)*Q.o[0],(1-sy)*Q.o[1]];
  /* 雨粒：前の窓は風で上へ、横の窓は斜め後ろへ、屋根は平らなのでゆっくり */
  let D=S.rain;if(!D||S.w!==w||S.h!==h){S.w=w;S.h=h;const k=clamp(w/390,.45,2)*(K===2?1.12:1)*.46;D=S.rain=new Rain({w,h,k,max:5600,rate:190,slide:1.0,seed:3+K});if(K===0){D.dir=(X,Y)=>[(X/w-.5)*.9,.42+.10*sin(t*.6)]}else if(K===2){D.gx=0;D.gy=-.34}else if(K===3){D.gx=-.62;D.gy=.58}else{D.gx=0;D.gy=.8}D.warm(K===0?7:22)}
  D.rate=(K===0?90:26)+250*am*am;D.slide=(K===2?.10:.20)+(K===0?.5:1.)*am;D.step(min(dt,.05));
  const U=(a,b)=>[(a-T[2])/T[0]*w,(b-T[3])/T[1]*h],kp=w/(T[0]*756);let blades=null;
  if(K===0){/* ワイパー：雨が弱いときは間をあけて、強いときは続けて */const Wp=S.wp||(S.wp={k:-1,next:2.5,a:-.045});const dur=am>.62?1.25:1.7,gap=am>.62?.35:mix(6.5,3.2,sst(.2,.6,am));Wp.next-=dt;if(Wp.k<0&&Wp.next<=0)Wp.k=0;const pa=Wp.a;if(Wp.k>=0){Wp.k+=dt/dur;if(Wp.k>=1){Wp.k=-1;Wp.next=gap;Wp.a=-.045}else{const e=.5-.5*cos(TAU*Wp.k);Wp.a=-.045-1.72*e}}
    blades=(Q.wp||[[.235,.694,455],[.665,.697,400]]).map(b=>{const c=U(b[0],b[1]),R_=b[2]*kp;if(abs(Wp.a-pa)>1e-5)D.wipe(c[0],c[1],R_*.16,R_,pa,Wp.a);return [c[0],c[1],c[0]+cos(Wp.a)*R_,c[1]+sin(Wp.a)*R_]})}
  to(null,W,H);use(pg_,{uB:V,uT:t,uRes:[W,H],uMist:K===2?.10:.16});quad();rainDraw(D,w,h,{bg:V,bgT:[1,1,0,0],px:q,K:K===2?.62:.80,lod:.9,gain:1.18,rim:.92});
  const Lw=WARM[1].map(v=>v*l1),Lr=WARM[2].map(v=>v*l2);blend('over');if(blades)for(const b of blades){use(pw,{uS:b,uWH:[w,h],uW:3.1*kp*1.35,uL:Lw});quad()}
  use(pf,{uF:im,uC:T,uL:Lw,uL2:Lr,uP1:K===3?[.05,.35]:[.05,.55],uP2:K===3?[.85,.55]:[.95,.55],uBr:Q.br});quad();blend(null);return out(x,W,H,w,h)}};
/* ---------- 月と雲（B：雲も写真に） ---------- */
const MN_FS=`in vec2 v;uniform sampler2D uM,uA0,uA1,uA2;uniform vec2 uRes;uniform float uT;uniform vec4 uMn;uniform vec4 uK[5];out vec4 o;
void main(){vec2 s=vec2(v.x,1.-v.y);float asp=uRes.x/uRes.y;vec2 p=vec2(s.x*asp,s.y);vec2 mc=vec2(uMn.x*asp,uMn.y);float d=length(p-mc);
  vec3 c=mix(vec3(.0018,.0028,.0072),vec3(.0052,.0080,.0175),ss(0.,1.,s.y));c+=vec3(.040,.047,.062)*exp(-d*9.)+vec3(.010,.0135,.023)*exp(-d*3.0);
  for(int k=0;k<2;k++){float sc=k==0?52.:112.;vec2 g=p*sc,i=floor(g),f=g-i;vec4 r=H4(i+float(k)*41.);float m=ss(k==0?.040+.045*r.w*r.w:.080,0.,length(f-(.2+.6*r.xy)))*step(.87,r.z);c+=vec3(.86,.91,1.)*m*(.55+.45*sin(uT*(.5+1.7*r.x)+r.y*60.))*(k==0?.75:.24)*ss(uMn.z*1.6,uMn.z*4.5,d);}
  vec2 q=(p-mc)/uMn.z*.47+.5;float cov=0.;vec3 cc=vec3(0.);
  for(int i=0;i<5;i++){vec4 K=uK[i];int im=i%3;float ar=im==0?2.567:im==1?1.528:3.273;vec2 u=(p-K.xy)/vec2(K.z*ar,K.z)+.5;if(K.w<0.)u.x=1.-u.x;u+=(vec2(vn(u*5.+vec2(uT*.030,float(i))),vn(u*5.+vec2(float(i)*3.,uT*.026)))-.5)*.030;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)continue;vec4 t=im==0?texture(uA0,u):im==1?texture(uA1,u):texture(uA2,u);float a=t.a*abs(K.w)*ss(0.,.05,u.x)*ss(1.,.95,u.x)*ss(0.,.07,u.y)*ss(1.,.93,u.y);/* 雲の絵のふちを消す（まっすぐな線が出ないように） */vec3 w=t.rgb/max(t.a,.02);w=w*w;float dm=length(p-mc);
    /* 月に近いほど明るく。うすい所は月の光が透けて、ふちが銀色に光る */float nr=exp(-dm*5.2);vec3 l=w*(vec3(.42,.50,.68)+vec3(2.6,2.7,2.7)*nr);l+=vec3(.95,.95,.90)*nr*nr*t.a*(1.-t.a)*1.5;cc=cc*(1.-a)+l*a;cov=cov+a*(1.-cov);}
  vec4 mt=vec4(0.);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){mt=texture(uM,q);vec3 m=mt.rgb*mt.rgb;c=mix(c,m*1.06,mt.a);}
  float tr=pow(1.-cov,1.35);c=c*tr+cc;c+=vec3(.90,.88,.80)*exp(-d*d/(uMn.z*uMn.z*1.7))*cov*.42+vec3(.12,.13,.15)*exp(-d*9.)*(.35+cov);
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.4;c=aces(c*1.12);o=vec4(pow(max(c,0.),vec3(1./2.15))+dth(gl_FragCoord.xy)/255.,1.);}`;
SC.moon={draw(x,w,h,dpr,t,dt){if(opt.moon!=='B')return null;const p=prog('mn',MN_FS),m=tex('moon.webp'),a=[0,1,2].map(i=>tex('ncl'+i+'.webp',0,null,1));if(!p||!m||a.some(z=>!z))return false;const q=qual('moon',dt,PHONE?1.8:min(dpr,2),1),W=w*q|0,H=h*q|0,asp=w/h;
  if(!this.k)this.k=[[.02,.395,.215,.96,.0060],[.40,.150,.200,.70,.0044],[.30,.800,.300,.97,.0036],[-.70,.270,.170,.90,.0060],[.55,.600,.210,.80,.0046]];const K=new Float32Array(20);this.k.forEach((c,i)=>{c[0]+=c[4]*dt;const ar=[2.567,1.528,3.273][i%3]*c[2];if(c[0]-ar/2>asp+.02)c[0]=-ar/2-.02;K.set([c[0],c[1]+.004*sin(t*.11+i),c[2],i%2?-c[3]:c[3]],i*4)});
  to(null,W,H);blend(null);use(p,{uM:m,uA0:a[0],uA1:a[1],uA2:a[2],uRes:[W,H],uT:t,uMn:[.5,.3,min(w,h)*.11/h,0],uK:K});quad();return out(x,W,H,w,h)}};
