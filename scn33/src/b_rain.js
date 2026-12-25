/* =====================================================================
   雨粒：1粒ずつ「場所・大きさ・動き」を持たせて計算する
   - 途中で消える粒はない。なくなるのは「となりの粒と合体した」「下（または風下）へ流れ出た」「ワイパーでぬぐった」ときだけ
   - 新しい雨は、空いた所なら小さな粒になり、粒の上なら、その粒を太らせる。育つと自分の重さで滑り出し、通り道の粒をのみこむ
   - 滑った跡には、細い水の膜と、小さな粒の列が残る
   - 1粒が凸レンズ。水から空気へ出る光の曲がり方（屈折率1.33）をそのまま計算するので、景色が上下さかさまに小さく映り、ふちは暗く締まる
   ===================================================================== */
class Rain{
  constructor(o){o=Object.assign({w:390,h:844,max:2600,k:1,rate:60,gx:0,gy:1,slide:.55,seed:7},o);Object.assign(this,o);const N=this.max;this.n=0;this.r=rng(o.seed);
    for(const k of['X','Y','S','VX','VY','RC','SD','MV','OX','OY','TG','TD','WN'])this[k]=new Float32Array(N);this.FL=new Uint8Array(N);
    this.cs=max(6,14*min(1,this.k/.9));this.gw=Math.ceil(this.w/this.cs)+2;this.gh=Math.ceil(this.h/this.cs)+2;this.hd=new Int32Array(this.gw*this.gh);this.nx=new Int32Array(N);this.film=[];this.acc=0;this.sl=0;this.t=0;this.inst=new Float32Array(N*8);this.fin=new Float32Array(256*8)}
  size(){/* 降ってくる粒の大きさ：ほとんどが小さい */const u=this.r();return this.k*(u<.72?.55+this.r()*.75:u<.95?1.2+this.r()*1.1:2.2+this.r()*1.3)}
  put(x,y,s){if(this.n>=this.max)return -1;const i=this.n++;this.X[i]=x;this.Y[i]=y;this.S[i]=s;this.VX[i]=this.VY[i]=0;this.RC[i]=this.k*(3.3+this.r()*1.9);this.SD[i]=this.r();this.MV[i]=0;this.OX[i]=this.OY[i]=0;this.TG[i]=0;this.TD[i]=0;this.WN[i]=0;this.FL[i]=0;return i}
  del(i){this.FL[i]=2}
  pack(){let j=0;for(let i=0;i<this.n;i++){if(this.FL[i]===2)continue;if(i!==j)for(const k of['X','Y','S','VX','VY','RC','SD','MV','OX','OY','TG','TD','WN','FL'])this[k][j]=this[k][i];j++}this.n=j}
  cell(x,y){const a=clamp(floor(x/this.cs)+1,0,this.gw-1),b=clamp(floor(y/this.cs)+1,0,this.gh-1);return b*this.gw+a}
  grid(){this.hd.fill(-1);for(let i=0;i<this.n;i++){const c=this.cell(this.X[i],this.Y[i]);this.nx[i]=this.hd[c];this.hd[c]=i}}
  near(x,y,rad,f){const x0=clamp(floor((x-rad)/this.cs)+1,0,this.gw-1),x1=clamp(floor((x+rad)/this.cs)+1,0,this.gw-1),y0=clamp(floor((y-rad)/this.cs)+1,0,this.gh-1),y1=clamp(floor((y+rad)/this.cs)+1,0,this.gh-1);
    for(let b=y0;b<=y1;b++)for(let a=x0;a<=x1;a++)for(let j=this.hd[b*this.gw+a];j>=0;j=this.nx[j])if(this.FL[j]!==2&&f(j)===true)return}
  /* j を i に合体：体積を足し、見た目の位置は少しおくれて寄っていく */
  merge(i,j){const a=this.S[i]**3,b=this.S[j]**3,s=Math.cbrt(a+b),w=b/(a+b);const dx=(this.X[j]-this.X[i])*w,dy=(this.Y[j]-this.Y[i])*w;this.X[i]+=dx;this.Y[i]+=dy;this.OX[i]-=dx;this.OY[i]-=dy;this.S[i]=s;this.WN[i]=min(1,this.WN[i]+.35*min(1,this.S[j]/this.S[i]*1.6));this.del(j)}
  drop(x,y,s){let hit=-1;this.near(x,y,s+7*this.k,j=>{const d=hypot(this.X[j]-x,this.Y[j]-y);if(d<(this.S[j]+s)*.92){hit=j;return true}});
    if(hit>=0){const i=hit,a=this.S[i]**3,b=s**3;this.S[i]=Math.cbrt(a+b);const w=b/(a+b);this.X[i]+=(x-this.X[i])*w;this.Y[i]+=(y-this.Y[i])*w;this.WN[i]=min(1,this.WN[i]+.25);return i}
    /* 粒がいっぱいのときは、いちばん近い粒を太らせる（雨を捨てない） */if(this.n>=this.max){let b=-1,bd=30*this.k;this.near(x,y,bd,j=>{const d=hypot(this.X[j]-x,this.Y[j]-y);if(d<bd){bd=d;b=j}});if(b>=0){this.S[b]=Math.cbrt(this.S[b]**3+s**3);this.WN[b]=min(1,this.WN[b]+.2)}return b}
    const i=this.put(x,y,s);if(i>=0){const c=this.cell(x,y);this.nx[i]=this.hd[c];this.hd[c]=i;this.WN[i]=.5}return i}
  /* 風や重力の向き。窓の場所で変えたいときは dir(x,y) を渡す */
  step(dt){this.t+=dt;this.grid();const k=this.k,r=this.r;
    this.acc+=this.rate*dt*(this.w*this.h/329000);let m=0;while(this.acc>=1&&m<400){this.acc--;m++;this.drop(r()*this.w,r()*this.h,this.size())}
    /* ときどき、上のほうの粒に水が足されて滑り出す */
    this.sl+=dt*this.slide;while(this.sl>=1){this.sl--;let b=-1,bs=0;for(let q=0;q<40;q++){const i=r()*this.n|0;if(this.FL[i]===0&&this.Y[i]<this.h*.72&&this.S[i]>bs&&this.S[i]<4.6*k){bs=this.S[i];b=i}}if(b>=0){this.S[b]=max(this.S[b],this.RC[b]+.25*k+r()*.7*k)}}
    const N0=this.n;
    for(let i=0;i<N0;i++){if(this.FL[i]===2)continue;
      const e=exp(-dt*9);this.OX[i]*=e;this.OY[i]*=e;this.WN[i]*=exp(-dt*3.2);
      if(this.FL[i]===0){if(this.S[i]>this.RC[i]){this.FL[i]=1;this.TG[i]=0;this.TD[i]=(3+r()*5)*k}else continue}
      let gx=this.gx,gy=this.gy;if(this.dir){const d=this.dir(this.X[i],this.Y[i]);gx=d[0];gy=d[1]}const gl_=hypot(gx,gy)||1,ux=gx/gl_,uy=gy/gl_;
      const s=this.S[i],over=s/this.RC[i];
      /* 粒の速さ：大きいほど速い。ひっかかって止まりかけたり、急に進んだりする */
      this.TG[i]-=dt;if(this.TG[i]<=0){this.TG[i]=.12+r()*.55;const u=r();this.MV[i]=u<.2?.12:u<.75?.55+r()*.5:1.2+r()*.9}
      const vt=gl_*k*(s/k)**1.7*3.6*this.MV[i]*(over>.8?1:.35);let v=hypot(this.VX[i],this.VY[i]);v+=(vt-v)*min(1,dt*(vt>v?4.5:7));
      /* 近くの下の粒へ、水の道が寄っていく */
      let px=0;const lx=this.X[i]+ux*s*2.2,ly=this.Y[i]+uy*s*2.2;this.near(lx,ly,s*2.4,j=>{if(j===i||this.FL[j]===1)return;const dx=this.X[j]-this.X[i],dy=this.Y[j]-this.Y[i],al=dx*ux+dy*uy;if(al<=0)return;const ac=dx*-uy+dy*ux;px+=ac/(abs(ac)+s)*min(1,this.S[j]/s)});
      const wob=sin(this.t*2.3+this.SD[i]*40)*.10+sin(this.t*5.1+this.SD[i]*90)*.05,lat=clamp(px*.55+wob,-.6,.6);
      this.VX[i]=(ux-uy*lat)*v;this.VY[i]=(uy+ux*lat)*v;const ox=this.X[i],oy=this.Y[i];this.X[i]+=this.VX[i]*dt;this.Y[i]+=this.VY[i]*dt;const mv=hypot(this.X[i]-ox,this.Y[i]-oy);
      if(this.X[i]<-12*k||this.X[i]>this.w+12*k||this.Y[i]>this.h+12*k||this.Y[i]<-16*k){this.del(i);continue}
      /* 通り道の粒をのみこむ */
      this.near(this.X[i],this.Y[i],s+6*k,j=>{if(j===i)return;const d=hypot(this.X[j]-this.X[i],this.Y[j]-this.Y[i]);if(d<(this.S[j]+this.S[i])*.86){if(this.FL[j]===1&&this.S[j]>this.S[i])return;const vx=this.VX[i],vy=this.VY[i];this.merge(i,j);this.VX[i]=vx;this.VY[i]=vy}});
      /* 跡に小さな粒を残す（そのぶん自分は少しやせる） */
      this.TD[i]-=mv;if(mv>0)this.filmAdd(i,ox,oy);
      if(this.TD[i]<=0&&v>4*k){this.TD[i]=(2.2+r()*6.5)*k*(1+v*.006);const q=s*(.10+r()*r()*.30);if(q>.38*k){const bx=this.X[i]-ux*(s*1.05+q)+(r()-.5)*s*.55*-uy,by=this.Y[i]-uy*(s*1.05+q)+(r()-.5)*s*.3*ux;const j=this.put(bx,by,q);if(j>=0)this.RC[j]=k*(3.4+r()*1.6);this.S[i]=Math.cbrt(max(.2,s**3-q**3*1.6))}}
      if(this.S[i]<this.RC[i]*.74||(v<3*k&&this.S[i]<this.RC[i]*.96&&r()<dt*1.2)){this.FL[i]=0;this.VX[i]=this.VY[i]=0;this.RC[i]=max(this.RC[i]*.96,this.S[i]*1.06)}}
    this.pack();const F=this.film;for(let q=F.length-1;q>=0;q--){F[q].a-=dt;if(F[q].a<=0)F.splice(q,1)}}
  /* 滑った跡の水の膜（しばらくすると引いて消える。粒ではなく、ぬれ跡） */
  filmAdd(i,ox,oy){const F=this.film;let f=null;for(let q=F.length-1;q>=0&&q>F.length-40;q--)if(F[q].id===this.SD[i]&&F[q].len<16*this.k){f=F[q];break}
    if(f){f.x1=this.X[i];f.y1=this.Y[i];f.len=hypot(f.x1-f.x0,f.y1-f.y0);f.a=f.A}else if(F.length<250){const A=1.1+this.r()*.7;F.push({id:this.SD[i],x0:ox,y0:oy,x1:this.X[i],y1:this.Y[i],w:this.S[i]*.62,len:0,a:A,A})}}
  /* ワイパー：中心(px,py)、内径r0〜外径r1、角度 a0→a1 の間をぬぐう */
  wipe(px,py,r0,r1,a0,a1,sy){const lo=min(a0,a1)-.02,hi=max(a0,a1)+.02;for(let i=0;i<this.n;i++){const dx=this.X[i]-px,dy=(this.Y[i]-py)/(sy||1),d=hypot(dx,dy);if(d<r0||d>r1)continue;let a=atan2(dy,dx);if(a>PI/2)a-=TAU;if(a>=lo&&a<=hi)this.FL[i]=2}this.pack();this.film=this.film.filter(f=>{const dx=f.x1-px,dy=(f.y1-py)/(sy||1),d=hypot(dx,dy);let a=atan2(dy,dx);if(a>PI/2)a-=TAU;return !(d>r0&&d<r1&&a>=lo&&a<=hi)})}
  warm(sec){const rt=this.rate;/* はじめから、しばらく降ったあとの窓にしておく */for(let i=0;i<this.max*.42;i++)this.put(this.r()*this.w,this.r()*this.h,this.size()*(.8+this.r()*.5));this.grid();for(let i=0;i<this.n;i++){if(this.FL[i]===2)continue;this.near(this.X[i],this.Y[i],8*this.k,j=>{if(j!==i&&hypot(this.X[j]-this.X[i],this.Y[j]-this.Y[i])<(this.S[i]+this.S[j])*.9)this.merge(i,j)})}this.pack();
    const sl=this.slide;this.rate=rt*2;this.slide=sl*3;for(let t=0;t<sec;t+=1/20)this.step(1/20);this.rate=rt;this.slide=sl;this.film.length=0}
}
const DROP_VS=`#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec4 a;layout(location=2) in vec4 b;uniform vec2 uWH;uniform vec4 uTo;out vec2 vq;flat out vec4 vb;flat out vec2 vc;flat out float vr;
void main(){vq=p*1.42;vb=b;vr=a.z;float c=a.w;vec2 dn=vec2(sin(c),cos(c));vec2 q=p*1.42*a.z;q.y*=1.+b.y*.32;vec2 w=vec2(q.x*dn.y+q.y*dn.x,-q.x*dn.x+q.y*dn.y);vec2 s=(a.xy+w)*uTo.xy+uTo.zw;vc=(a.xy*uTo.xy+uTo.zw)/uWH;s/=uWH;gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.);}`;
/* 背景は uBg（上がv=0、折り返しあり）。uK：画面の高さに対する屈折の広がり。uPx：1css pxの実ピクセル */
const DROP_FS=`
in vec2 vq;flat in vec4 vb;flat in vec2 vc;flat in float vr;uniform sampler2D uBg,uMask;uniform vec2 uWH;uniform float uK,uPx,uLod,uHasM,uRim,uGain;uniform vec4 uBgT,uMT;uniform vec3 uTint;out vec4 o;
void main(){float rp=vr*uPx;vec2 q=vq;float sz=ss(1.,5.,vr);
  /* 形：大きい粒ほど、いびつ。滑っている粒は、上が細くて下が丸い */
  float an=atan(q.y,q.x),s1=vb.x*6.283;float R=1.+(.035+.11*sz)*sin(2.*an+s1)+(.02+.07*sz)*sin(3.*an+s1*2.7)+(.01+.03*sz)*sin(5.*an+s1*5.1);R+=vb.z*.10*sin(2.*an+s1+vb.z*9.);
  q.x*=1.+vb.y*.62*ss(.45,-1.25,q.y);R*=mix(1.,.97,vb.y);
  float d=length(q)/R;float aa=1.5/max(rp,1.);float al=ss(1.+aa*.35,1.-aa*.75,d);if(al<.004)discard;
  /* 面の傾き：小さい粒は丸いドーム、大きい粒は上が平ら */
  float dd=min(d,1.);float nr=mix(dd,pow(dd,1.75),sz*.75)*.985;vec2 dir=q/max(length(q),1e-4);vec2 n=dir*nr;
  float s=max(nr,1e-4),st=1.33*s;float tir=ss(.90,1.015,st);float dev=asin(min(st,.999))-asin(min(s,.999));vec2 off=-dir*tan(min(dev,.95))*uK;
  vec2 uv=vc+vq*vr/uWH*vec2(1.)+off*vec2(uWH.y/uWH.x,1.);vec2 bu=uv*uBgT.xy+uBgT.zw;float lod=uLod+mix(1.6,.2,sz);
  vec3 c=textureLod(uBg,bu,lod).rgb;vec3 amb=textureLod(uBg,vec2(.5,.35)*uBgT.xy+uBgT.zw,6.).rgb;
  /* 全反射するふちは暗い。下側のふちは空の明るさが回りこむ */
  c=mix(c*uGain,amb*mix(.10,.42,ss(-.2,.9,dir.y)),tir*uRim);
  c+=amb*.30*ss(.5,.0,length(q-vec2(-.30,-.42)))*(1.-tir)*ss(.9,2.4,vr);
  float m=1.;if(uHasM>.5)m=texture(uMask,(vc+vq*vr/uWH)*uMT.xy+uMT.zw).r;al*=m*vb.w;o=vec4(c*uTint*al,al);}`;
/* ぬれ跡：景色を横に少しずらして、うっすら見せる */
const FILM_VS=`#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec4 a;layout(location=2) in vec4 b;uniform vec2 uWH;uniform vec4 uTo;out vec2 vq;flat out vec4 vb;out vec2 vs;flat out vec2 vd;
void main(){vec2 A=a.xy,B=a.zw,d=B-A;float L=max(length(d),.01);d/=L;vec2 n=vec2(-d.y,d.x);vq=p;vb=b;vd=n;vec2 s=(A+d*(p.y*.5+.5)*L+n*p.x*b.x)*uTo.xy+uTo.zw;s/=uWH;vs=s;gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.);}`;
const FILM_FS=`in vec2 vq;flat in vec4 vb;in vec2 vs;flat in vec2 vd;uniform sampler2D uBg,uMask;uniform vec4 uBgT,uMT;uniform vec2 uWH;uniform float uLod,uHasM;uniform vec3 uTint;out vec4 o;
void main(){float e=1.-vq.x*vq.x;float al=ss(0.,.85,e)*vb.y*.7;vec2 uv=vs-vd*vq.x*.020*vec2(uWH.y/uWH.x,1.);vec3 c=textureLod(uBg,uv*uBgT.xy+uBgT.zw,uLod+.3).rgb*(1.+.07*vq.x*-vd.x);if(uHasM>.5)al*=texture(uMask,vs*uMT.xy+uMT.zw).r;o=vec4(c*uTint*al,al);}`;
let IB=null,IG=null;
function instDraw(p,arr,n){if(!n)return;if(!IB||IG!==g){IB=g.createBuffer();IG=g}g.bindBuffer(g.ARRAY_BUFFER,VB);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);g.vertexAttribDivisor(0,0);g.bindBuffer(g.ARRAY_BUFFER,IB);g.bufferData(g.ARRAY_BUFFER,arr.subarray(0,n*8),g.DYNAMIC_DRAW);
  for(let i=0;i<2;i++){g.enableVertexAttribArray(1+i);g.vertexAttribPointer(1+i,4,g.FLOAT,false,32,i*16);g.vertexAttribDivisor(1+i,1)}g.drawArraysInstanced(g.TRIANGLE_STRIP,0,4,n);for(let i=1;i<3;i++){g.vertexAttribDivisor(i,0);g.disableVertexAttribArray(i)}}
/* o:{bg,bgT:[倍率xy,ずらしxy],mask,maskT,to:[倍率xy,ずらしxy](粒の座標→画面css),K,lod,px,tint,rim,gain} */
function rainDraw(S,w,h,o){const pf=prog('film',FILM_FS,FILM_VS,['p','a','b']),pd=prog('drop',DROP_FS,DROP_VS,['p','a','b']);if(!pf||!pd)return;const U={uWH:[w,h],uTo:o.to||[1,1,0,0],uBg:o.bg,uBgT:o.bgT||[1,1,0,0],uMask:o.mask||noiseTex(),uHasM:o.mask?1:0,uMT:o.maskT||[1,1,0,0],uLod:o.lod==null?2:o.lod,uTint:o.tint||[1,1,1],uK:o.K||.95,uPx:o.px,uRim:o.rim==null?1:o.rim,uGain:o.gain||1};
  blend('over');const F=S.film,fa=S.fin;let n=0;for(const f of F){if(n>=256)break;fa.set([f.x0,f.y0,f.x1,f.y1,f.w,min(1,f.a/f.A*1.2)*.8,0,0],n*8);n++}if(n){use(pf,U);instDraw(pf,fa,n)}
  const I=S.inst;let m=0;for(let pass=0;pass<2;pass++)for(let i=0;i<S.n;i++){if((S.FL[i]===1)!==(pass===1))continue;const v=S.FL[i]===1?hypot(S.VX[i],S.VY[i]):0,q=m*8;I[q]=S.X[i]+S.OX[i];I[q+1]=S.Y[i]+S.OY[i];I[q+2]=S.S[i];I[q+3]=v>2?atan2(S.VX[i],S.VY[i]):0;I[q+4]=S.SD[i];I[q+5]=min(1,v/(70*S.k));I[q+6]=S.WN[i];I[q+7]=1;m++}
  use(pd,U);instDraw(pd,I,m);blend(null)}
