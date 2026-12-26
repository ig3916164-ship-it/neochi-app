/* =====================================================================
   SCN3：けしきシーンの描き直し（2026-12-24〜）
   - 質感は写真の素材（sc3/）、動きは計算。どのシーンも1枚の共通WebGLキャンバスに描いて、画面のキャンバスへ写す
   - SCN3.draw(x,id,w,h,dpr,t,dt) が true を返したら描けた。false なら、いままでの描き方に戻る
   - 候補があるシーンは SCN3.opt.id で切りかえる
   ===================================================================== */
(()=>{'use strict';
const BASE=window.SC3_BASE||'sc3/';
const PHONE=/iPhone|iPad|Android/i.test(navigator.userAgent);
const {sin,cos,abs,min,max,sqrt,pow,exp,floor,hypot,atan2,PI}=Math,R=Math.random,TAU=PI*2;
const clamp=(v,a,b)=>v<a?a:v>b?b:v,mix=(a,b,t)=>a+(b-a)*t,sst=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const rng=seed=>{let s=seed>>>0;return()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^(s>>>15),1|s);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}};
/* ---------- 画像 ---------- */
const IM={};
function img(n){let i=IM[n];if(!i){i=IM[n]=new Image();i.decoding='async';i.onload=()=>{try{window.Z2&&window.Z2.kick&&window.Z2.kick()}catch(e){}};i.src=/^scn\//.test(n)?(window.SCN_BASE||'')+n:BASE+n}return i.complete&&i.naturalWidth?i:null}
/* ---------- WebGL の小道具 ---------- */
let C=null,g=null,VB=null,HF=false,LIN=false,P={},TX={},FB={},dead=false;
function gl(){if(g)return g;if(dead)return null;C=document.createElement('canvas');C.width=C.height=2;
  g=C.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,depth:false,stencil:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});if(!g){dead=true;return null}
  P={};TX={};FB={};HF=!!(g.getExtension('EXT_color_buffer_float')||g.getExtension('EXT_color_buffer_half_float'));LIN=!!g.getExtension('OES_texture_half_float_linear')||true;g.getExtension('OES_texture_float_linear');
  const me=C;C.addEventListener('webglcontextlost',e=>{e.preventDefault();if(C===me){g=null;C=null;P={};TX={};FB={};for(const k in SC)SC[k]._gl=null}});
  VB=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,VB);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),g.STATIC_DRAW);g.disable(g.DEPTH_TEST);g.disable(g.CULL_FACE);return g}
const VS='#version 300 es\nin vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
/* 共通のGLSL。乱れはノイズ画像（uN）から読むので、sinの桁落ちがなくて速い */
const HEAD=`#version 300 es
precision highp float;precision highp sampler2D;
uniform sampler2D uN;
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){float t=clamp((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t);}
vec4 N4(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return texture(uN,(i+f+.5)/256.);}
float vn(vec2 p){return N4(p).r;}
float fbm(vec2 p){float s=0.,a=.5;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<5;i++){s+=a*vn(p);p=m*p+7.3;a*=.5;}return s;}
float fbm3(vec2 p){float s=0.,a=.5;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<3;i++){s+=a*vn(p);p=m*p+7.3;a*=.5;}return s;}
vec4 H4(vec2 p){return texelFetch(uN,ivec2(floor(p))&255,0);}
float dth(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))))-.5;}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
`;
function prog(k,fs,vs,attrs){if(P[k]!==undefined)return P[k];const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS)&&!g.isContextLost()){console.log('SCN3 '+k+' '+g.getShaderInfoLog(o));return null}return o};
  const a=sh(g.VERTEX_SHADER,vs||VS),b=sh(g.FRAGMENT_SHADER,/^#version/.test(fs)?fs:HEAD+fs);if(!a||!b)return P[k]=null;const p=g.createProgram();g.attachShader(p,a);g.attachShader(p,b);(attrs||['p']).forEach((n,i)=>g.bindAttribLocation(p,i,n));g.linkProgram(p);
  if(!g.getProgramParameter(p,g.LINK_STATUS)){if(!g.isContextLost())console.log('SCN3 link '+k+' '+g.getProgramInfoLog(p));return P[k]=null}
  const u={},n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const q=g.getActiveUniform(p,i),nm=q.name.replace('[0]','');u[nm]={l:g.getUniformLocation(p,q.name),t:q.type,n:q.size}}return P[k]={p,u}}
let UN=0;
/* 値をまとめて渡す。テクスチャは {tex} をそのまま渡せば番号を割りあてる */
function use(p,o){g.useProgram(p.p);UN=0;if(p.u.uN)set(p,'uN',noiseTex());for(const k in o)set(p,k,o[k])}
function set(p,k,v){const q=p.u[k];if(!q||v==null)return;const l=q.l;if(v.t){g.activeTexture(g.TEXTURE0+UN);g.bindTexture(g.TEXTURE_2D,v.t);g.uniform1i(l,UN++);return}
  if(typeof v==='number'){q.t===g.INT||q.t===g.BOOL?g.uniform1i(l,v):g.uniform1f(l,v)}else if(q.t===g.FLOAT)g.uniform1fv(l,v);else if(q.t===g.FLOAT_VEC2)g.uniform2fv(l,v);else if(q.t===g.FLOAT_VEC3)g.uniform3fv(l,v);else if(q.t===g.FLOAT_VEC4)g.uniform4fv(l,v)}
function quad(){g.bindBuffer(g.ARRAY_BUFFER,VB);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);g.vertexAttribDivisor(0,0);for(let i=1;i<4;i++)g.disableVertexAttribArray(i);g.drawArrays(g.TRIANGLE_STRIP,0,4)}
function noiseTex(){if(TX._n)return TX._n;const r=rng(20261224),d=new Uint8Array(256*256*4);for(let i=0;i<d.length;i++)d[i]=r()*256|0;const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA,256,256,0,g.RGBA,g.UNSIGNED_BYTE,d);for(const w of[g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,w,g.REPEAT);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);return TX._n={t}}
/* 画像→テクスチャ（上が v=0）。wrap: 0=端で止める 1=くり返す 2=折り返す。pm=1：透明のある絵（色に透け具合をかけた状態で渡す。縁が黒くならない） */
function tex(n,wrap,src,pm){const k=n+'|'+(wrap||0);if(TX[k])return TX[k];const im=src||img(n);if(!im)return null;const t=g.createTexture();g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!!pm);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.generateMipmap(g.TEXTURE_2D);const w=wrap===1?g.REPEAT:wrap===2?g.MIRRORED_REPEAT:g.CLAMP_TO_EDGE;g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,w);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,w);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);return TX[k]={t,w:im.naturalWidth||im.width,h:im.naturalHeight||im.height}}
function fbo(k,w,h,o){o=o||{};w=max(1,w|0);h=max(1,h|0);let f=FB[k];if(f&&f.w===w&&f.h===h)return f;if(f){g.deleteTexture(f.t);g.deleteFramebuffer(f.f)}const hf=o.hf&&HF,t=g.createTexture();g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,t);const lv=o.mip?floor(Math.log2(max(w,h)))+1:1;
  g.texStorage2D(g.TEXTURE_2D,lv,hf?g.RGBA16F:g.RGBA8,w,h);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,o.mip?g.LINEAR_MIPMAP_LINEAR:o.near?g.NEAREST:g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,o.near?g.NEAREST:g.LINEAR);const wr=o.wrap===2?g.MIRRORED_REPEAT:o.wrap===1?g.REPEAT:g.CLAMP_TO_EDGE;g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,wr);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,wr);
  const fb=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,fb);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);g.viewport(0,0,w,h);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);return FB[k]={t,f:fb,w,h,fresh:true}}
function to(f,W,H){if(f){g.bindFramebuffer(g.FRAMEBUFFER,f.f);g.viewport(0,0,f.w,f.h)}else{g.bindFramebuffer(g.FRAMEBUFFER,null);if(C.width<W||C.height<H){C.width=max(C.width,W);C.height=max(C.height,H)}g.viewport(0,0,W,H)}}
function mips(f){g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,f.t);g.generateMipmap(g.TEXTURE_2D)}
const blend=m=>{if(!m){g.disable(g.BLEND);return}g.enable(g.BLEND);g.blendEquation(g.FUNC_ADD);m==='add'?g.blendFunc(g.ONE,g.ONE):m==='screen'?g.blendFunc(g.ONE,g.ONE_MINUS_SRC_COLOR):g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA)};
/* 仕上がりを画面のキャンバスへ */
function out(x,W,H,w,h){x.drawImage(C,0,C.height-H,W,H,0,0,w,h);return true}
/* 縦長の写真を画面いっぱいに置くときの、画面(0〜1)→写真(0〜1)の変換。[倍率x,倍率y,ずらしx,ずらしy] */
function cover(iw,ih,w,h,fx,fy){const s=max(w/iw,h/ih),sx=w/(iw*s),sy=h/(ih*s);return [sx,sy,(1-sx)*(fx==null?.5:fx),(1-sy)*(fy==null?.5:fy)]}
/* 描く細かさ：端末が重いときは自動で下げる */
const QL={};function qual(id,dt,hi,lo){const q=QL[id]||(QL[id]={s:hi,a:0,n:0});q.a+=dt;q.n++;if(q.n>=45){const av=q.a/q.n;q.a=q.n=0;if(av>1/34&&q.s>lo)q.s=max(lo,q.s*.86);else if(av<1/54&&q.s<hi)q.s=min(hi,q.s*1.05)}return q.s}
const SC={};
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
/* ---------- 雨の窓ガラス ---------- */
const CITY_FS=`in vec2 v;uniform sampler2D uP;uniform float uT,uAsp;uniform vec4 uC;out vec4 o;
float disc(vec2 p,vec2 c,float r){float d=length((p-c)*vec2(uAsp,1.));return ss(r,r*.86,d)*(.72+.35*ss(r*.35,r*.95,d));}
void main(){vec2 u=v;vec2 q=u;/* 中間の絵は、上がv=0 */
  /* ぬれた路面のにじみが、ゆっくりゆれる */
  float rd=ss(.70,.92,u.y);q.x+=rd*(vn(vec2(u.x*9.,u.y*38.-uT*.35))-.5)*.022;q.y+=rd*(vn(vec2(u.x*14.+4.,u.y*22.-uT*.28))-.5)*.010;
  vec3 c=texture(uP,q*uC.xy+uC.zw).rgb;c=c*c;float l=max(c.r,max(c.g,c.b));
  /* 街の灯りの、かすかなまたたき */
  c*=1.+(vn(vec2(u.x*6.5,u.y*11.)+vec2(uT*.32,uT*.11))-.5)*.42*ss(.12,.55,l);
  /* 遠くの車：ヘッドライトとテールランプが、ゆっくり横切る */
  for(int i=0;i<6;i++){float fi=float(i);float dir=i<3?1.:-1.;float sp=.016+.006*fract(fi*.37);float x=fract(uT*sp+fi*.29+.1*fi);x=dir>0.?x*1.5-.25:1.25-x*1.5;float y=.655+.022*fract(fi*.61)+(i<3?.018:0.);
    vec3 cc=i<3?vec3(1.,.86,.62):vec3(1.,.10,.06);float r=.021+.008*fract(fi*.53);float a=(disc(u,vec2(x,y),r)+disc(u,vec2(x+.055*(1.+fract(fi*.7)*.3),y+.002),r))*.30;a+=ss(.0,.02,u.y-y)*exp(-pow((u.x-x-.03)*uAsp*22.,2.))*exp(-(u.y-y)*9.)*.10;c+=cc*a*(.75+.25*vn(vec2(uT*.8,fi*7.)));}
  o=vec4(sqrt(max(c,0.)),1.);}`;
const GLASS_FS=`in vec2 v;uniform sampler2D uB;uniform vec2 uRes;uniform float uT;out vec4 o;
void main(){vec2 u=vec2(v.x,1.-v.y);vec3 c=textureLod(uB,u,1.6).rgb*.6+textureLod(uB,u,3.2).rgb*.4;
  /* ガラスのうすいくもり */
  float f=fbm3(u*vec2(3.,5.));vec3 a=textureLod(uB,u,5.5).rgb;c=mix(c,a,.10+.10*f);c+=dth(gl_FragCoord.xy)/255.;o=vec4(c,1.);}`;
SC.glass={draw(x,w,h,dpr,t,dt,o){const p1=prog('city',CITY_FS),p2=prog('glass',GLASS_FS),bg=tex('city.webp',2)||null;if(!p1||!p2||!bg)return false;
  const am=clamp(o.rain==null?.35:o.rain,.1,1);if(!this.S||this.w!==w||this.h!==h){this.w=w;this.h=h;const k=clamp(w/390,.45,2)*.44;/* 粒は小さく（前の半分以下）。そのぶん数を増やす */this.S=new Rain({w,h,k,max:8000,rate:330,slide:1.1,gy:1,seed:11});this.S.warm(26);this.a=am}
  this.a+=(am-this.a)*min(1,dt*.5);const S=this.S;S.rate=26+240*this.a*this.a;S.slide=.16+1.5*this.a;S.step(min(dt,.05));
  const q=qual('glass',dt,PHONE?1.7:min(dpr,2),1.1),W=w*q|0,H=h*q|0,T=cover(bg.w,bg.h,w,h),B=fbo('city',W/2,H/2,{mip:1,wrap:2});
  to(B);blend(null);use(p1,{uP:bg,uT:t,uAsp:w/h,uC:T});quad();mips(B);
  to(null,W,H);use(p2,{uB:B,uRes:[W,H],uT:t});quad();
  rainDraw(S,w,h,{bg:B,bgT:[1,1,0,0],px:q,K:.92,lod:2.2,gain:1.12});return out(x,W,H,w,h)}};
/* ---------- 雨のカフェ ----------
   下絵（sc3/cafe.webp）は、窓に描かれていた止まった雨粒と、描かれた炎を消したもの。窓の雨・街の灯り・炎・湯気・明かりのゆれは全部計算 */
/* 窓の外（写真の座標）。街の灯りのまたたき、ぬれた路面のゆらぎ、横切る車 */
const CAFE_WIN=`in vec2 v;uniform sampler2D uP;uniform float uT;out vec4 o;
float disc(vec2 p,vec2 c,float r){float d=length((p-c)*vec2(.558,1.));return ss(r,r*.84,d)*(.75+.3*ss(r*.35,r*.95,d));}
void main(){vec2 u=v,q=u;float rd=ss(.44,.60,u.y);q.x+=rd*(vn(vec2(u.x*16.,u.y*70.-uT*.55))-.5)*.016;q.y+=rd*(vn(vec2(u.x*24.+4.,u.y*46.-uT*.45))-.5)*.007;
  vec3 c=texture(uP,q).rgb;c*=c;float l=max(c.r,max(c.g,c.b));
  c*=1.+(vn(vec2(u.x*9.,u.y*15.)+vec2(uT*.40,-uT*.15))-.5)*.55*ss(.10,.5,l);
  /* 店の看板は、古い電球のように小さくちらつく */
  float sg=ss(.26,.18,u.x)*ss(.31,.33,u.y)*ss(.40,.38,u.y);c*=1.+sg*(.10*sin(uT*2.1)+.10*(vn(vec2(uT*5.,3.))-.5));
  for(int i=0;i<5;i++){float fi=float(i),dir=i<3?-1.:1.;float x=fract(uT*(.013+.005*fract(fi*.37))+fi*.31);x=dir>0.?.22+x*.85:1.07-x*.85;float y=.468+.012*fract(fi*.61);vec3 cc=i<3?vec3(1.,.90,.74):vec3(1.,.13,.10);float r=.0125+.004*fract(fi*.53);
    float a=(disc(u,vec2(x,y),r)+disc(u,vec2(x+.045,y+.001),r))*.42;a+=ss(0.,.02,u.y-y)*exp(-pow((u.x-x-.02)*26.,2.))*exp(-(u.y-y)*22.)*.12;c+=cc*a*ss(.24,.34,u.x);}
  o=vec4(sqrt(max(c,0.)),1.);}`;
const CAFE_FS=`in vec2 v;uniform sampler2D uP,uW,uM;uniform vec4 uC;uniform vec2 uRes;uniform float uT,uFl,uSw,uH;out vec4 o;
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;float m=texture(uM,u).r;vec3 p=texture(uP,u).rgb;p*=p;
  vec3 w=textureLod(uW,u,1.).rgb*.7+textureLod(uW,u,2.5).rgb*.3;w*=w;w=mix(w,textureLod(uW,u,5.).rgb*textureLod(uW,u,5.).rgb,.08);
  /* 室内：ろうそくの明かりは、近いほど強くゆれる。影の向きも炎と一緒に少し動く */
  vec2 d=(u-vec2(.7418,.640))*vec2(.558,1.);float r=length(d);float near=exp(-r*7.5),mid=exp(-r*3.2);
  float k=1.+near*(uFl-1.)*1.7+mid*(uFl-1.)*.7+near*uSw*d.x*6.;p*=max(k,.2);p+=vec3(1.,.42,.12)*(near*near*.075+mid*.010)*uFl;
  /* 窓辺の木枠にも、外の街あかりがほんのり */
  vec3 c=mix(p,w,m);
  /* 炎のガラスの映りこみ（左右のガラスの壁） */
  float gy=ss(.622,.634,u.y)*ss(.667,.652,u.y);c+=vec3(1.,.55,.2)*gy*(exp(-pow((u.x-.7135-uSw*.0016)*520.,2.))+.8*exp(-pow((u.x-.7685-uSw*.0016)*520.,2.)))*.16*uFl;
  /* 窓ガラスに映る、ぼんやりした炎 */
  c+=vec3(1.,.55,.22)*m*exp(-length((u-vec2(.690+uSw*.002,.560))*vec2(.558,.55))*52.)*.16*uFl;
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.35;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* 小さな炎（ろうそくのシーンと同じ動き：芯を軸に根もとから先へしなり、先が細くのびちぢみする） */
const FLAME=`
vec4 flameAt(vec2 f,float t,float A){/* f：芯の先を原点、上が+。高さ1が炎の長さ */
  float sw=(vn(vec2(t*1.15,2.))-.5)*.62+(vn(vec2(t*2.9,8.))-.5)*.22+.05*sin(t*7.);float len=.94+.18*(vn(vec2(t*1.6,5.))-.5)+.10*(vn(vec2(t*6.,9.))-.5);
  float y=f.y/len;float bend=sw*A*pow(max(y,0.),1.6)*.42+.018*sin(t*10.+y*9.)*A*ss(.15,1.,y);float x=f.x-bend;
  /* 幅：根もとで丸くふくらみ、先へ細く */
  float wd=.190*pow(max(y+.06,0.),.42)*pow(max(1.-y,0.),.78)*1.72;float e=abs(x)/max(wd,1e-3);float in_=ss(-.06,.03,y)*ss(1.,.93,y);
  float body=ss(1.,.35,e)*in_;float core=ss(.72,.10,e)*ss(.14,.34,y)*ss(.97,.60,y);float blue=ss(1.15,.55,e)*ss(-.05,.03,y)*ss(.30,.06,y);float dark=ss(.42,.0,e)*ss(.0,.05,y)*ss(.27,.12,y);
  vec3 c=vec3(1.,.44,.10)*body*(.55+.45*ss(.0,.5,y))+vec3(1.,.80,.42)*ss(.92,.30,e)*in_*ss(.10,.32,y)*.85+vec3(1.,.93,.74)*core*.85;c=mix(c,c*vec3(.55,.36,.30),dark*.75);c+=vec3(.10,.24,.95)*blue*.62*(1.-core);
  return vec4(c,clamp(body+blue*.4,0.,1.));}`;
const CFLM_FS=`in vec2 v;uniform float uT,uFl;out vec4 o;`+FLAME+`
void main(){vec2 f=vec2((v.x-.5)*2.6,v.y*2.4-.45);vec4 c=flameAt(f,uT,1.);
  float g_=exp(-length((f-vec2(0.,.42))*vec2(1.25,.85))*2.6)*.55*uFl;vec3 q=c.rgb+vec3(1.,.50,.17)*g_*g_*1.25;float e=ss(0.,.10,v.x)*ss(1.,.90,v.x)*ss(0.,.10,v.y)*ss(1.,.88,v.y);o=vec4(q*e,c.a*e*.35);}`;
const STEAM_FS=`in vec2 v;uniform float uT;out vec4 o;
void main(){vec2 p=vec2(v.x-.5,v.y);float y=p.y;float mv=(fbm3(vec2(y*2.2-uT*.22,uT*.07))-.5)*.62*y;p.x-=mv;float w=mix(.10,.30,y);float n=fbm(vec2(p.x*5.5+3.,y*3.2-uT*.42)+vec2(fbm3(vec2(y*4.-uT*.5,p.x*4.))*.9,0.));
  float a=ss(w,0.,abs(p.x))*ss(.36,.72,n)*ss(0.,.10,y)*ss(1.,.35,y);a*=.30;o=vec4(vec3(1.,.93,.86)*a,a*.25);}`;
function flick(t){/* 炎の明るさ */const n=(a,b)=>{const i=floor(a),f=a-i,s=f*f*(3-2*f),q=x=>{const z=sin(x*127.1+b*311.7)*43758.5453;return z-floor(z)};return mix(q(i),q(i+1),s)};return {f:.90+.20*(n(t*1.7,1)-.5)+.16*(n(t*6.3,2)-.5)+.06*(n(t*13,3)-.5)+.08,s:(n(t*1.15,4)-.5)*1.24+(n(t*2.9,5)-.5)*.44}}
function rectDraw(p,W,H,x0,y0,x1,y1,U,m){/* 画面(0〜1、上が0)の四角の中だけに描く */const a=floor(x0*W),b=floor((1-y1)*H),c=max(1,floor((x1-x0)*W)),d=max(1,floor((y1-y0)*H));g.viewport(a,b,c,d);blend(m);use(p,U);quad();blend(null);g.viewport(0,0,W,H)}
SC.cafe={draw(x,w,h,dpr,t,dt,o){const p1=prog('cafewin',CAFE_WIN),p2=prog('cafe',CAFE_FS),p3=prog('cflame',CFLM_FS),p4=prog('steam',STEAM_FS),im=tex('cafe.webp'),mk=tex('cafe_m.webp');if(!p1||!p2||!p3||!p4||!im||!mk)return false;
  /* 雨粒は写真の座標で計算する（幅390ぶん）。窓の範囲だけ */
  const RW=352,RH=500;if(!this.S){this.S=new Rain({w:RW,h:RH,k:.25,max:9000,rate:650,slide:1.6,seed:23});this.S.warm(26);this.a=.4}
  const am=clamp(o.rain==null?.42:max(.25,o.rain),.1,1);this.a+=(am-this.a)*min(1,dt*.5);const S=this.S;S.rate=30+230*this.a*this.a;S.slide=.12+.95*this.a;S.step(min(dt,.05));
  const q=qual('cafe',dt,PHONE?1.8:min(dpr,2),1.1),W=w*q|0,H=h*q|0,T=cover(im.w,im.h,w,h),B=fbo('cafewin',384,688,{mip:1,wrap:2});
  to(B);blend(null);use(p1,{uP:im,uT:t});quad();mips(B);const fk=flick(t);
  to(null,W,H);use(p2,{uP:im,uW:B,uM:mk,uC:T,uRes:[W,H],uT:t,uFl:fk.f,uSw:fk.s,uH:h});quad();
  /* 写真の座標→画面 */const ks=w/(T[0]*390),ox=-T[2]/T[0]*w,oy=-T[3]/T[1]*h;
  rainDraw(S,w,h,{bg:B,bgT:T,mask:mk,maskT:T,to:[ks,ks,ox,oy],px:q*ks,K:.55,lod:1.2,gain:1.05,rim:.9});
  const U=(u,vv)=>[(u-T[2])/T[0],(vv-T[3])/T[1]],a=U(.7418,.6512),fh=.0205/T[1],fw=fh*h/w;
  /* 炎：芯の先が (0.7418,0.6512)。枠は幅2.6×高さ2.4（炎の長さを1として） */rectDraw(p3,W,H,a[0]-fw*1.3,a[1]-fh*1.95,a[0]+fw*1.3,a[1]+fh*.45,{uT:t,uFl:fk.f},'over');
  const b=U(.826,.633),sh=.125/T[1],sw=.17/T[0];rectDraw(p4,W,H,b[0]-sw/2,b[1]-sh,b[0]+sw/2,b[1],{uT:t},'over');
  return out(x,W,H,w,h)}};
/* ---------- 生きた写真：朝焼けの海・夜明けの浅瀬 ----------
   空：高い所の雲ほど大きく流れ、水平線と太陽は動かない。形もゆっくり変わる
   海：写真の波を手前へ流し（2枚を交互に重ねるので継ぎ目が出ない）、うねりの明暗と、光の道のきらめきを計算で足す
   浅瀬：岩と、水から出ている砂は動かさない（マスク） */
const PHOTO_FS=`in vec2 v;uniform sampler2D uP,uM;uniform vec4 uC,uSk,uWt,uGl;uniform vec2 uRes,uSun;uniform float uT,uHz,uHasM,uSea,uExp;out vec4 o;
vec3 P(vec2 u){vec3 c=texture(uP,u).rgb;return c*c;}
/* 手前から見た水面の位置：奥ほど細かく縮む */
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec3 c;float sd=length((u-uSun)*vec2(.5625,1.));
  if(u.y<uHz){float e=(uHz-u.y)/uHz,k=pow(e,.75)*ss(.02,.16,sd);
    vec2 n=vec2(fbm3(u*vec2(3.2,5.)+vec2(uT*.011,2.)),fbm3(u*vec2(3.2,5.)+vec2(7.,uT*.013)))-.44;
    vec2 q=u+vec2(uSk.x*sin(uT*uSk.z+uSk.w)*k,0.)+n*uSk.y*k;q.y=min(q.y,uHz-.0012);c=P(q);
    /* 太陽のまわりの光が、大気でかすかにゆらぐ */
    c+=vec3(1.,.58,.26)*uGl.x*exp(-sd*8.)*(.5+.5*vn(vec2(uT*.35,1.)));}
  else{float d=(u.y-uHz)/(1.-uHz),m=uHasM>.5?texture(uM,u).r:ss(0.,.006,d);float z=1./(d+.035);vec2 w=vec2((u.x-.5)*z*.62,z);
    /* さざ波：奥行きに合わせた模様が、手前へ寄せてくる */
    vec2 rp=vec2(vn(w*vec2(5.,3.4)+vec2(uT*.22,uT*.55))-.5,vn(w*vec2(4.2,4.)+vec2(5.-uT*.18,uT*.62))-.5)+.55*vec2(vn(w*vec2(13.,8.)+vec2(-uT*.4,uT*1.1))-.5,vn(w*vec2(11.,9.)+vec2(uT*.35,uT*1.2))-.5);
    float amp=uWt.z*(.10+pow(d,.9))*m;vec2 r=rp*vec2(.55,1.)*amp;
    /* 写真の波を手前へ流す */
    float ph=uT/uWt.y+vn(vec2(u.x*2.2+3.,d*2.6))*.9,a=fract(ph),b=fract(ph+.5),wa=1.-abs(2.*a-1.);vec2 dr=vec2(0.,1.)*uWt.x*(.03+pow(d,1.2))*m;
    vec2 qa=u+r-dr*(a-.5),qb=u+r-dr*(b-.5);qa.y=max(qa.y,uHz+.001);qb.y=max(qb.y,uHz+.001);vec3 A=P(qa),B=P(qb);c=mix(B,A,ss(0.,1.,wa));
    vec3 av=textureLod(uP,u,3.5).rgb;av*=av;float loss=1.-abs(2.*wa-1.);c=max(av+(c-av)*(1.+.42*loss*m*step(.0001,uWt.x)),0.);
    /* うねり：長い波が、横に波打ちながら手前へ */
    float x=w.x,sw=0.;sw+=sin(z*2.6+uT*.95+1.8*vn(vec2(x*.8,z*.5))+x*.35);sw+=.6*sin(z*4.7+uT*1.35+2.2*vn(vec2(x*1.3+4.,z*.8))-x*.5);sw+=.8*(vn(w*vec2(2.4,2.2)+vec2(0.,uT*.7))-.5)*2.;
    c*=1.+sw*uWt.w*m*ss(.0,.10,d)*(1.-.35*d);
    /* 光の道のきらめき */
    float pw=.012+.13*pow(d,.8);float path=exp(-pow((u.x-uSun.x)/pw,2.));vec2 gp=vec2((u.x-.5)*mix(300.,95.,d),pow(d,.55)*150.);float gl=vn(gp+vec2(0.,uT*2.6))*vn(gp*vec2(.62,1.43)+vec2(9.,uT*1.9));gl=ss(uGl.w,uGl.w+.22,gl);float g2=vn(gp*vec2(2.1,2.3)+vec2(4.,uT*4.2));gl*=.30+.70*ss(.015,.16,dot(c,vec3(.4,.4,.2)));c+=vec3(1.,.66,.30)*gl*(.45+.9*g2)*path*uGl.y*m*ss(.004,.03,d);
    /* 水面のあちこちで、空の色が小さく光る */
    float tw=ss(.70,.92,vn(gp*vec2(.55,.8)+vec2(3.,uT*1.5))*.6+.4*vn(gp*vec2(1.3,1.7)+vec2(0.,-uT*2.)));c+=av*tw*uGl.z*m;}
  /* 水平線のもや */
  c*=uExp;vec2 vg=s-.5;c*=1.-dot(vg,vg)*.28;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
const PH_SET={
 /* hz:水平線 sun:太陽 sk:[流れる幅, 形の変化, 速さ, はじめの位置] wt:[手前へ流す量, 周期(秒), さざ波, うねりの明暗] gl:[太陽のゆらぎ, 光の道, 水面のきらめき, きらめきの出にくさ] */
 sunA:{im:'sunA.webp',hz:.6705,sun:[.6435,.655],sk:[.080,.030,.021,1.0],wt:[.027,6.5,.0070,.11],gl:[.05,.60,.30,.30]},
 sunB:{im:'sunB.webp',hz:.6705,sun:[.6345,.638],sk:[.060,.028,.019,.6],wt:[.027,6.5,.0070,.11],gl:[.07,.60,.30,.30]},
 sunC:{im:'sunC.webp',hz:.6705,sun:[.6435,.655],sk:[.080,.034,.021,2.0],wt:[.027,6.5,.0070,.11],gl:[.05,.60,.30,.30]},
 tideA:{im:'tideA.webp',m:'tideA_m.webp',hz:.4990,sun:[.02,.45],sk:[.070,.024,.018,.4],wt:[.012,9.,.0062,.050],gl:[0,0,.22,.4]},
 tideB:{im:'tideB.webp',m:'tideB_m.webp',hz:.4995,sun:[.44,.47],sk:[.055,.028,.018,.9],wt:[.0,9.,.0085,.045],gl:[0,0,.16,.4]},
 tideC:{im:'tideC.webp',m:'tideC_m.webp',hz:.5025,sun:[.5010,.487],sk:[.070,.026,.018,.2],wt:[.016,8.,.0058,.07],gl:[.05,.50,.25,.32]}};
function photo(k,x,w,h,dpr,t,dt){const Q=PH_SET[k],p=prog('photo',PHOTO_FS),im=tex(Q.im,2),mk=Q.m?tex(Q.m):null;if(!p||!im||(Q.m&&!mk))return false;const q=qual('photo',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0;
  to(null,W,H);blend(null);use(p,{uP:im,uM:mk||noiseTex(),uHasM:mk?1:0,uC:cover(im.w,im.h,w,h),uRes:[W,H],uT:t,uHz:Q.hz,uSun:Q.sun,uSk:Q.sk,uWt:Q.wt,uGl:Q.gl,uSea:0,uExp:Q.ex||1});quad();return out(x,W,H,w,h)}
SC.sunrise={draw(x,w,h,dpr,t,dt){return photo('sun'+opt.sunrise,x,w,h,dpr,t,dt)}};
SC.tide={draw(x,w,h,dpr,t,dt){return photo('tide'+opt.tide,x,w,h,dpr,t,dt)}};
/* ---------- 雪の夜 ----------
   雪原は写真。結晶のきらめき・地面をはう粉雪・降る雪（手前ほど大きくぼける）・星を重ねる */
const SNOW_FS=`in vec2 v;uniform sampler2D uP;uniform vec4 uC;uniform vec2 uRes;uniform float uT,uA;out vec4 o;
const float HZ=.502;
float flakes(vec2 p,float t,float A){float a=0.;for(int L=0;L<6;L++){float l=float(L),sc=34.-l*4.2,rd=.034+.007*l,bl=.016+.015*l;vec2 q=p*sc;q.x+=sin(q.y*.16+t*.22+l*2.)*.55+t*(.10+.05*l);float cx=floor(q.x);vec4 hc=H4(vec2(cx+l*37.,l*11.+3.));q.y-=t*(.62+.16*l)*(.8+.4*hc.x)+hc.y*17.;
    vec2 i=vec2(cx,floor(q.y)),f=vec2(q.x-cx,q.y-i.y);vec4 r=H4(i+vec2(l*53.,l*29.));if(r.x>.15+A*.40-l*.012)continue;vec2 c=vec2(.5)+(r.yz-.5)*(.86-2.*(rd+bl))+vec2(sin(t*(.6+r.w)+r.y*40.)*.07,0.);float d=length((f-c)*vec2(1.,1.+.25*(r.w-.5)));a+=ss(rd+bl,max(rd-bl,0.),d)*(.34+.42*r.w)*(1.-l*.055);}return a;}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec3 c=texture(uP,u).rgb;c*=c;vec2 p=vec2(s.x*uRes.x/uRes.y,s.y);
  if(u.y<HZ-.006){/* 星 */vec2 g=p*62.,i=floor(g),f=g-i;vec4 r=H4(i);float st=ss(.060+.05*r.w,0.,length(f-(.2+.6*r.xy)))*step(.88,r.z)*(.35+.65*vn(vec2(uT*(.6+r.x),r.y*90.)))*(.35+.8*r.w);vec2 g2=p*128.;vec4 r2=H4(floor(g2)+77.);st+=ss(.11,0.,length(fract(g2)-(.25+.5*r2.xy)))*step(.93,r2.z)*.28;c+=vec3(.80,.88,1.)*st*ss(HZ,HZ-.22,u.y)*.75;}
  else{float d=(u.y-HZ)/(1.-HZ),z=1./(d+.06);
    /* 月の光が、うすい雲ごしにゆっくり強くなったり弱くなったり */
    c*=1.+.16*(vn(vec2(uT*.045+u.x*.8,z*.12+uT*.02))-.5)*2.;
    /* 結晶のきらめき：場所は地面に固定。一粒ずつ、ときどきだけ光る */
    vec2 w=vec2((u.x-.5)*z,z)*vec2(74.,58.),i=floor(w),f=w-i;vec4 r=H4(i);float on=pow(max(0.,sin(uT*(.35+.9*r.z)+r.w*44.)),46.);vec2 e=(f-(.2+.6*r.xy))/vec2(z*74.,z*z*58.)*uRes.y*vec2(1.,1.);
    float px=uRes.y/844.;float dd=length(e/px);float gl=on*step(.92,r.x+r.y*.5)*(ss(1.35,.2,dd)+.22*ss(5.,0.,abs(e.x/px))*ss(.75,0.,abs(e.y/px))+.22*ss(5.,0.,abs(e.y/px))*ss(.75,0.,abs(e.x/px)));c+=vec3(.86,.93,1.)*gl*ss(.10,.45,d)*.95;
    /* 地面をはう粉雪 */
    vec2 pw=vec2((u.x-.5)*z*3.2-uT*.55,z*2.6+uT*.03);float n=fbm(pw*vec2(.8,1.8)+vec2(fbm3(pw*.7)*1.5,0.));float gust=ss(.42,.75,vn(vec2(uT*.09,z*.10)));c=mix(c,vec3(.17,.205,.28),ss(.50,.78,n)*gust*.30*ss(.0,.06,d)*ss(1.,.35,d));}
  /* 地平線の冷たいもや */
  c=mix(c,vec3(.030,.040,.066),.28*exp(-pow((u.y-HZ)*26.,2.)));
  float a=clamp(flakes(p,uT,uA),0.,1.);c=mix(c,vec3(.72,.79,.93),a*.55);
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.5;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
SC.snow={draw(x,w,h,dpr,t,dt,o){const p=prog('snow',SNOW_FS),im=tex('snow.webp');if(!p||!im)return false;const q=qual('snow',dt,PHONE?1.7:min(dpr,2),1),W=w*q|0,H=h*q|0;to(null,W,H);blend(null);use(p,{uP:im,uC:cover(im.w,im.h,w,h),uRes:[W,H],uT:t,uA:o.a==null?0:o.a});quad();return out(x,W,H,w,h)}};
/* ---------- オーロラ ----------
   本物と同じ立体の作り：上空に「カーテンの足もとの線」を何本もひき（上から見た図）、それを磁力線にそって上へ伸ばした光の膜を、視線ぞいに足し合わせる
   - 下のふちは鋭く、上へいくほど淡く。色は高さで決まる（下のふちは桃色がかった緑、中ほどは緑、上は青緑から紫）
   - 細い光のすじ（レイ）が、カーテンにそって流れる
   - 雪山と湖は写真。湖にはオーロラが映り、雪はオーロラの色にうっすら染まる */
const AUF_FS=`in vec2 v;uniform float uT;out vec4 o;
/* x:-6〜6（左右）, z:0〜12（奥行き）。値はその真上の光の強さ */
void main(){vec2 q=vec2(v.x*12.-6.,v.y*12.);float T=uT;
  /* 渦で折りたたむ */
  vec2 a=vec2(fbm3(q*.42+vec2(T*.016,1.3)),fbm3(q*.42+vec2(4.7,T*.013)))-.44;vec2 b=vec2(fbm3(q*1.05+vec2(-T*.030,8.1)),fbm3(q*1.05+vec2(2.2,-T*.026)))-.44;vec2 w=q+a*vec2(3.0,2.6)+b*vec2(.95,.85);
  float s=0.,r=0.;for(int i=0;i<5;i++){float f=float(i);float y0=1.05+f*1.18+.35*sin(f*2.1+T*.011);float yc=y0+.42*sin(w.x*.62+f*1.9+T*.028)+.20*sin(w.x*1.45-f*2.3-T*.041);float d=w.y-yc;
    /* 膜の厚み：手前側（下のふちが見える側）は鋭く、裏側はぼんやり */
    float wd=.038+.010*f;float m=exp(-d*d/(wd*wd))+.30*exp(-abs(d)/(.16+.05*f))*ss(-.02,.05,d);
    /* 明るいところが、カーテンにそってゆっくり移っていく */
    float al=ss(.34,.70,vn(vec2(w.x*.55-T*.045+f*5.3,f*3.1+T*.02)));al=.12+1.15*al;
    /* 細い光のすじ */
    float ry=vn(vec2(w.x*13.-T*.33+f*9.,f*7.+T*.10))*.62+vn(vec2(w.x*31.+T*.52,f*13.+T*.16))*.38;ry=.30+1.25*ry*ry*1.7;
    s+=m*al*ry*(1.-f*.09);r+=m*al;}
  o=vec4(s,r,0.,1.);}`;
const AUR_FS=`in vec2 v;uniform sampler2D uF,uH;uniform float uT,uHz,uAsp,uMix,uFr;out vec4 o;
vec3 col(float t){vec3 c=mix(vec3(.80,.20,.55),vec3(.26,1.,.42),ss(.0,.050,t));c=mix(c,vec3(.10,.86,.50),ss(.14,.34,t));c=mix(c,vec3(.10,.52,.62),ss(.32,.56,t));c=mix(c,vec3(.46,.20,.78),ss(.50,.80,t));return mix(c,vec3(.62,.13,.42),ss(.80,1.,t));}
void main(){vec2 s=v;float K=2.15;vec3 d=normalize(vec3((s.x-.5)*uAsp*K*1.25,(uHz-s.y)*K,1.));vec3 c=vec3(0.);
  if(d.y>.012){float j=fract(dth(gl_FragCoord.xy)+.5+uFr*.618);float od=0.;const int N=44;
    for(int i=0;i<N;i++){float k=(float(i)+j)/float(N);float t=k*k*.55+k*.45;float h=.82+t*1.55;vec2 q=d.xz/d.y*h;if(q.y>12.||abs(q.x)>6.)continue;vec2 f=texture(uF,vec2((q.x+6.)/12.,q.y/12.)).rg;
      float dt=(.45+1.10*k)/float(N);float pr=ss(0.,.028,t)*(exp(-t*4.4)*1.05+.55*exp(-t*17.)+.16*exp(-t*1.25))*ss(1.,.55,t);float far=exp(-length(q)*.105);
      c+=col(t+.05*(f.g-.5))*(f.r+.10*f.g)*pr*dt*far;}
    c*=3.1/max(d.y*.72+.30,.2);}
  c=max(c,0.);vec3 hs=texture(uH,v).rgb;o=vec4(mix(c,hs,uMix),1.);}`;
const AUC_FS=`in vec2 v;uniform sampler2D uP,uM,uA;uniform vec4 uC;uniform vec2 uRes;uniform float uT,uHz,uI;out vec4 o;
vec3 star(vec2 p,float t){vec3 c=vec3(0.);for(int k=0;k<2;k++){float sc=k==0?66.:135.;vec2 g=p*sc,i=floor(g),f=g-i;vec4 r=H4(i+float(k)*91.);float th=k==0?.90:.90;float m=ss(k==0?.060+.055*r.w*r.w:.10,0.,length(f-(.2+.6*r.xy)))*step(th,r.z);float tw=.55+.45*vn(vec2(t*(.7+1.6*r.x),r.y*99.));c+=mix(vec3(.75,.86,1.),vec3(1.,.90,.76),r.x)*m*tw*(k==0?.35+1.1*r.w*r.w:.28);}return c;}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec3 ph=texture(uP,u).rgb;ph*=ph;vec4 m=texture(uM,u);float land=m.r,lake=m.g;float asp=uRes.x/uRes.y;
  float e=clamp((uHz-s.y)/uHz,0.,1.);vec3 sky=mix(vec3(.0050,.0120,.0200),vec3(.0016,.0030,.0090),ss(0.,.75,e));sky+=vec3(.004,.012,.012)*exp(-e*9.);
  vec3 A=texture(uA,s).rgb*uI;float lum=dot(A,vec3(.3,.6,.1));vec3 st=star(vec2(s.x*asp,s.y),uT)*ss(.004,.05,e)*exp(-lum*2.2);
  /* 光のまわりのにじみ */
  vec3 gl=(textureLod(uA,s,3.).rgb*.5+textureLod(uA,s,5.).rgb*.5)*uI;vec3 c=sky+st+A+gl*.13;
  /* 雪山：オーロラの色にうっすら染まる */
  vec3 am=textureLod(uA,vec2(mix(.5,s.x,.6),.38),6.).rgb*uI;vec3 lnd=ph*(vec3(.75)+am*7.)+ph.g*am*1.2;c=mix(c,lnd,land);
  /* 湖：上下さかさまに映す。さざ波で縦にのび、横にゆれる */
  if(lake>.001){float d=max(s.y-uHz,0.);float z=1./(d+.02);vec2 w=vec2((s.x-.5)*z*.9,z*.55);float n1=vn(w*vec2(5.,6.)+vec2(uT*.20,uT*.42))-.5,n2=vn(w*vec2(14.,15.)+vec2(-uT*.35,uT*.8))-.5;vec2 of=vec2(n1*.008+n2*.004,(n1*.10+n2*.055)*(.10+d*1.6));
    float yr=uHz-d*.96+of.y;vec2 rs=vec2(s.x+of.x,clamp(yr,0.,uHz));float lv=1.2+d*9.;vec3 R=textureLod(uA,rs,lv).rgb*uI*.92+sky*.8;vec2 ru=rs*uC.xy+uC.zw;float rl=texture(uM,ru).r;vec3 rp=texture(uP,ru).rgb;rp*=rp;R=mix(R,rp*(vec3(.75)+am*7.),rl);
    float fr=mix(.86,.34,ss(0.,.26,d));vec3 L=ph*(vec3(.55)+am*5.)*.8+R*fr*(1.+n2*.5);c=mix(c,L,lake);}
  c=aces(c*1.18);vec2 vg=s-.5;c*=1.-dot(vg,vg)*.42;o=vec4(pow(max(c,0.),vec3(1./2.15))+dth(gl_FragCoord.xy+3.)/255.,1.);}`;
SC.aurora={draw(x,w,h,dpr,t,dt,o){const p1=prog('auf',AUF_FS),p2=prog('aur',AUR_FS),p3=prog('auc',AUC_FS),nm=opt.aurora==='M'?'aur':'aurN',im=tex(nm+'.webp'),mk=tex(nm+'_m.webp');/* N：山なし（12/25〜の標準） M：雪山あり */if(!p1||!p2||!p3||!im||!mk)return false;
  const q=qual('aurora',dt,PHONE?1.7:min(dpr,2),1),W=w*q|0,H=h*q|0,T=cover(im.w,im.h,w,h),hz=(.6705-T[3])/T[1],aw=w*.62|0,ah=h*.62|0,F=fbo('auf',512,512,{hf:1}),a=fbo('aur0',aw,ah,{hf:1,mip:1}),b=fbo('aur1',aw,ah,{hf:1,mip:1});this.k=(this.k|0)^1;const D=this.k?a:b,E=this.k?b:a,fresh=E.fresh;E.fresh=D.fresh=false;
  blend(null);to(F);use(p1,{uT:t});quad();to(D);use(p2,{uF:F,uH:E,uT:t,uHz:hz,uAsp:w/h,uMix:fresh?0:.80,uFr:(this.n=((this.n|0)+1)%32)});quad();mips(D);
  const I=.50+1.35*(o.a==null?.55:o.a);to(null,W,H);use(p3,{uP:im,uM:mk,uA:D,uC:T,uRes:[W,H],uT:t,uHz:hz,uI:I});quad();return out(x,W,H,w,h)}};
/* ---------- 夜間飛行 ----------
   翼は写真の素材（緑を抜いたもの）。A 小型機・後ろの席 / B 前の席・丸いエンジン / C 大型機・しなる長い翼 / D 前の席・すっきり */
const PLANE_FS=`in vec2 v;uniform sampler2D uW;uniform vec2 uRes,uTip,uRoot;uniform vec4 uC,uWin;uniform float uT,uDir,uRad,uGreen,uFlash,uPx,uBr;out vec4 o;
float rr(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
vec3 stars(vec2 p,float t){vec3 c=vec3(0.);for(int k=0;k<3;k++){float sc=k==0?30.:k==1?64.:130.;vec2 g=p*sc;g.x+=t*uDir*(k==0?.050:k==1?.080:.120);vec2 i=floor(g),f=g-i;vec4 r=H4(i+float(k)*57.);float rad=k==0?.026+.030*r.w*r.w:k==1?.046:.085;float m=ss(rad,0.,length(f-(.2+.6*r.xy)))*step(k==0?.87:k==1?.84:.86,r.z);float tw=.72+.28*sin(t*(.5+2.2*r.x)+r.y*50.);
    vec3 cc=r.x<.25?vec3(1.,.86,.70):r.x<.6?vec3(1.):vec3(.72,.83,1.);c+=cc*m*tw*(k==0?1.1:k==1?.62:.26);if(k==0)c+=cc*.055*exp(-length(f-(.2+.6*r.xy))*20.)*step(.96,r.z);}return c;}
void main(){vec2 s=vec2(v.x,1.-v.y);vec2 px=s*uRes;vec2 wc=(uWin.xy+uWin.zw)*.5,wb=(uWin.zw-uWin.xy)*.5;float d=rr(px-wc,wb,uRad);vec3 c;float asp=uRes.x/uRes.y;
  /* 窓の外 */
  vec2 q=vec2(s.x*asp,s.y);float hz=.665+.012*(s.x-.5)*uDir;float e=hz-s.y;
  vec3 sky=mix(vec3(.0085,.0145,.030),vec3(.0012,.0018,.0052),ss(0.,.42,e));sky+=vec3(.010,.020,.040)*exp(-abs(e)*20.);
  /* 天の川：ごくうすく */
  float mw=exp(-pow((q.x*.75+s.y*.62-.50+.05*fbm3(q*4.)),2.)*46.);sky+=vec3(.010,.011,.017)*mw*(.35+1.1*fbm(q*vec2(9.,7.)+vec2(uT*.0008,0.)));
  c=sky+stars(q,uT)*ss(-.01,.16,e)*(.9+.6*mw);
  /* はるか下の雲海：月明かりでうっすら */
  if(e<.02){float z=1./(max(-e,0.)+.030);vec2 w=vec2((s.x-.5)*z*1.15+uT*uDir*.055,z*.95);float n=fbm(w*vec2(.55,.60)+vec2(fbm3(w*.35)*1.2,uT*.004)),n2=fbm(w*vec2(.55,.60)+vec2(fbm3(w*.35)*1.2,uT*.004)+vec2(.10,-.16));float dn=ss(.32,.70,n);float li=clamp(.55+(n-n2)*3.4,0.,1.5);vec3 cl=mix(vec3(.0030,.0050,.0105),vec3(.034,.046,.074)*li,dn);cl=mix(cl,vec3(.0120,.0190,.036),ss(.0,.06,.06+e*.55)*ss(-.075,0.,e));c=mix(c,cl,ss(.004,-.012,e));}
  /* 翼：先へいくほど、ゆっくり上下にしなる */
  vec2 u=s*uC.xy+uC.zw;vec2 ax=uTip-uRoot;float tp=clamp(dot(u-uRoot,ax)/dot(ax,ax),0.,1.2);float fx=(sin(uT*.62)*.0021+sin(uT*1.37+1.)*.0008+(vn(vec2(uT*.45,2.))-.5)*.0036)*tp*tp;vec2 uu=u+vec2(0.,fx);
  if(uu.x>0.&&uu.x<1.&&uu.y>0.&&uu.y<1.){vec4 W=texture(uW,uu);vec3 wc3=W.rgb/max(W.a,.004);wc3*=wc3;
    float L=dot(wc3,vec3(.3,.5,.2));/* 月明かり：雲ごしに強さがゆっくり変わる */
    float mo=.86+.28*vn(vec2(uT*.05,7.))+.10*(vn(uu*vec2(3.,2.)+vec2(uT*.06*uDir,0.))-.5);vec3 wl=mix(wc3,vec3(L),.35)*vec3(.30,.37,.52)*1.18*mo*uBr;
    /* つやのある金属に、星空の明るさがうっすら */
    wl+=vec3(.016,.026,.046)*ss(.12,.5,L)*.45*uBr;
    vec2 td=(uu-uTip)*vec2(.5625,1.);float tl=length(td);wl+=wc3*vec3(.85,.93,1.)*uFlash*exp(-tl*5.2)*2.3;wl+=wc3*mix(vec3(1.,.10,.05),vec3(.06,1.,.32),uGreen)*exp(-tl*24.)*.95;c=c*(1.-W.a)+wl*W.a;}
  /* 翼端の灯り：赤（左の翼）か緑（右の翼）。白い閃光はゆっくり */
  {vec2 tu=uTip-vec2(0.,fx);vec2 ts=(tu-uC.zw)/uC.xy;vec2 dd=(s-ts)*vec2(asp,1.);float r=length(dd);vec3 nc=mix(vec3(1.,.13,.06),vec3(.10,1.,.38),uGreen);c+=nc*(exp(-r*r*62000.)*1.6+exp(-r*150.)*.55+exp(-r*36.)*.075);c+=vec3(.86,.93,1.)*uFlash*(exp(-r*r*26000.)*2.2+exp(-r*74.)*.62+exp(-r*17.)*.085);}
  /* 窓ガラス：二重窓の反射と、ふちの霜 */
  float in_=ss(uPx*.8,-uPx*.8,d);float ed=ss(-uRad*.75,0.,d);c*=1.-.55*pow(ed,3.);float fr=fbm(q*38.)*fbm3(q*9.+3.);c+=vec3(.030,.040,.056)*ss(.26,.50,fr)*ss(-uRad*.16,-uRad*.01,d)*.16;c+=vec3(.010,.012,.016)*exp(-pow((s.x-.24-(s.y-.4)*.42)*9.,2.))*.5;
  /* 室内：窓のまわりの樹脂パネル。内側のくぼみに、窓の明るさがほんのり */
  float g=fbm3(px*.55/uPx)*.5+.5*vn(px*1.4/uPx);vec3 pn=vec3(.0062,.0066,.0078)*(.86+.28*g);float bv=d/uPx;/* css px */
  vec3 rim=pn;rim=mix(vec3(.0010),rim,ss(0.,2.4,bv));rim+=vec3(.020,.023,.029)*exp(-pow((bv-4.2)/1.9,2.))*(.35+.65*ss(.25,.85,s.y));rim*=1.-.62*exp(-pow((bv-10.5)/3.4,2.));rim+=vec3(.011,.0125,.0155)*exp(-pow((bv-17.)/4.5,2.))*(.3+.7*ss(.8,.2,s.y));rim+=vec3(.8,.9,1.)*uFlash*.0045*exp(-bv*.10);
  c=mix(rim,c,in_);c=aces(c*1.55);o=vec4(pow(max(c,0.),vec3(1./2.2))+dth(gl_FragCoord.xy)/255.*1.2,1.);}`;
/* tip:翼端の灯り root:付け根 z:写真の置き方 [大きさ, 上へのずらし]（右下を窓の右下に合わせる） br:明るさ dir:星の流れる向き g:右の翼なら緑 */
const WING={A:{im:'wingA.webp',tip:[.163,.349],root:[1,.80],z:[.90,0],br:.62,dir:1,g:0},B:{im:'wingB.webp',tip:[.228,.3335],root:[1,.52],z:[.88,.035],br:.66,dir:-1,g:1},C:{im:'wingC.webp',tip:[.0735,.2575],root:[1,.80],z:[.82,0],br:.36,dir:1,g:0},D:{im:'wingD.webp',tip:[.0875,.3715],root:[1,.75],z:[.83,.03],br:.60,dir:-1,g:1},
 /* E（12/25）：Bと同じ形のエンジンを、本物の比率で小さく */E:{im:'wingE.webp',tip:[.069,.326],root:[1,.52],z:[.76,.10],br:.66,dir:-1,g:1},
 /* F・G（12/25昼）：小さいエンジンの角度ちがい。F ななめ後ろを見下ろす / G ほぼ真横 */F:{im:'wingF.webp',tip:[.083,.262],root:[1,.52],z:[.80,-.03],br:.62,dir:-1,g:1},G:{im:'wingG.webp',tip:[.037,.366],root:[1,.52],z:[.78,.08],br:.60,dir:-1,g:1}};
/* ---------- 写真の夜間飛行（12/25夜） P 夜明け前 / Q 夜の街 ----------
   本物の「窓から見たエンジンと翼」の写真を土台にする。機体は動かさず、下の雲（街）だけが後ろへ流れる。
   手前ほど速く、水平線の近くはほとんど動かない。星と街の灯りはまたたき、翼の先の白い灯りが、ときどき光る */
const PL2_FS=`in vec2 v;uniform sampler2D uB,uA,uM;uniform vec4 uC,uFl;uniform vec2 uRes,uDr;uniform float uT,uCity;out vec4 o;
vec3 B(vec2 u){vec3 c=texture(uB,u).rgb;return c*c;}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec3 m=texture(uM,u).rgb;vec3 c;
  if(m.r>.004){/* 2枚を交互に重ねて、つなぎ目なく流しつづける */float ph=uT/uDr.y+vn(u*vec2(4.,6.))*.7,a=fract(ph),b=fract(ph+.5),wa=1.-abs(2.*a-1.);vec2 dr=vec2(.94,-.30)*uDr.x*uDr.y*m.r;
    c=mix(B(u-dr*(b-.5)),B(u-dr*(a-.5)),ss(0.,1.,wa));
    /* 街の灯り：1つずつ、ちらちら */
    if(uCity>.5){vec2 g=(u-vec2(.94,-.30)*uDr.x*uT*m.r)*vec2(756.,1344.);float tw=.72+.5*vn(g*.55+vec2(uT*2.3,-uT*1.7))*(.6+.8*vn(g*.21+vec2(-uT*1.1,uT*.8)));float L=dot(c,vec3(.3,.59,.11));c*=mix(1.,tw,ss(.02,.14,L)*m.g);}}
  else c=B(u);
  /* 星のまたたき */
  float st=ss(.02,.14,dot(c,vec3(.33))-dot(textureLod(uB,u,3.).rgb*textureLod(uB,u,3.).rgb,vec3(.33)));c*=mix(1.,.45+1.1*vn(u*vec2(210.,373.)+vec2(uT*1.9,-uT*1.4)),st*m.b);
  /* 機体 */
  vec4 k=texture(uA,u);vec3 ac=k.rgb/max(k.a,.001);ac*=ac;
  /* 翼の先の白い灯り（2回ずつ光る）：近くの機体も一瞬だけ照らす */
  float d=length((u-uFl.xy)*vec2(.5625,1.));ac*=1.+uFl.z*1.6*exp(-d*d*60.);
  c=mix(c,ac,k.a);c+=vec3(.9,.95,1.)*uFl.z*(exp(-d*d*90000.)*1.6+exp(-d*d*2500.)*.10);
  /* 緑の灯り（つきっぱなし、わずかにゆらぐ） */
  float dg=length((u-uFl.xy-vec2(.004,.004))*vec2(.5625,1.));c+=vec3(.15,1.,.45)*uFl.w*(exp(-dg*dg*160000.)*.9+exp(-dg*dg*9000.)*.05);
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.35;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
const PL2={P:{n:'planeP',sp:.0085,pe:6.5,tip:[.459,.402],city:0,gn:.5},Q:{n:'planeQ',sp:.0062,pe:7,tip:[.459,.402],city:1,gn:0}};
function plane2(Q,x,w,h,dpr,t,dt){const p=prog('pl2',PL2_FS),bg=tex(Q.n+'_bg.webp'),fg=tex(Q.n+'_fg.webp',0,null,1),mk=tex(Q.n+'_m.webp');if(!p||!bg||!fg||!mk)return false;
  const q=qual('plane2',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0,f=(t%3.1),fl=(f<.4?exp(-f*18):0)+(f>.2&&f<.7?exp(-(f-.2)*18)*.8:0);
  to(null,W,H);blend(null);use(p,{uB:bg,uA:fg,uM:mk,uC:cover(bg.w,bg.h,w,h,.42,.5),uRes:[W,H],uT:t,uDr:[Q.sp,Q.pe],uCity:Q.city,uFl:[Q.tip[0],Q.tip[1],fl,Q.gn*(.9+.1*sin(t*3.))]});quad();return out(x,W,H,w,h)}
/* ---- 写真の土台・その2（12/25夜）：下の景色を「地面の地図」として流す。雲も街も、手前は速く・遠くはゆっくり、とぎれずに後ろへ流れつづける ----
   地面の位置＝（横 (u.x-.5)*.5625/dy ，奥 1/(dy*K)）［飛んでいる高さを1とした長さ］。そこへ進んだ分を足して、真上から見た絵（くり返し）を読む。
   水平線のすぐ下（遠く）だけは、もとの写真をそのまま使う（遠くはほとんど動かないので） */
const PL3_FS=`in vec2 v;uniform sampler2D uB,uA,uW,uW2;uniform vec4 uC,uFl,uG,uWs;uniform vec2 uV,uSh,uRd;uniform vec3 uWc,uGn;uniform float uT,uCity,uFx,uBc;out vec4 o;
vec3 B(vec2 u){vec3 c=texture(uB,u).rgb;return c*c;}
vec3 A1(vec2 t){vec3 c=texture(uW,t*vec2(1.,.53125)).rgb;return c*c;}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw+uSh;vec3 c=B(u);float dy=u.y-uG.x;
  if(dy>uG.w){float gz=1./(dy*uG.y);vec2 ta=(vec2((u.x-.5)*.5625/dy,gz)+uV)/uG.z;float f=ss(uG.w,uG.w*2.6,dy);vec3 cw;
    if(uCity>.5){vec2 tb=ta*.25;
      /* 近く：低い高さの街（向きを変えたものと、場所ごとに入れかえて、くり返しを目立たなくする） */
      vec3 a1=A1(ta),a2=A1(vec2(ta.y,-ta.x)+.37);float mk=ss(.40,.60,textureLod(uW2,tb*vec2(.5,.53125)+.21,4.5).g*uGn.z);
      vec3 bl=textureLod(uW2,tb*vec2(1.,.53125),3.5).rgb;float M=clamp(dot(bl*bl,vec3(.5,.35,.15))*uGn.y,.35,1.5);
      vec3 nr=mix(a1,a2,mk)*M;
      /* 遠く：広い範囲の街 */
      vec3 fr=texture(uW2,tb*vec2(1.,.53125)).rgb;fr*=fr;fr*=2.6+3.*ss(4.,12.,gz);
      cw=mix(nr,fr,ss(2.2,5.5,gz))*uGn.x;
      cw*=.74+.52*vn(ta*128.+vec2(uT*1.9,-uT*1.3));
      /* もや：遠いほど、灯りがにじんで、あたたかい色に */
      cw=mix(cw,vec3(.050,.032,.020)*(1.+cw*6.),ss(5.,16.,gz)*.55);
    }else{/* 雲：近くは細かい凹凸、遠くは同じ絵を大きく使って、もこもこした山に */
      float d=texture(uW,ta*vec2(1.,.53125)).r,d2=texture(uW,ta*vec2(.25,.1328125)+.4).r,fz=ss(1.6,5.,gz);
      vec3 il=textureLod(uB,vec2(u.x,max(u.y,uG.x+.035)),5.5).rgb;il*=il;
      float dd=mix((d-.5)*2.*mix(.6,1.,ss(.2,.5,dy))+(d2-.5)*.9,(d2-.5)*1.7+(d-.5)*.6,fz);
      cw=il*clamp(1.+dd*uGn.x,.62,1.6);}
    c=mix(c,cw,f);}
  /* 星のまたたき */
  float st=ss(.02,.14,dot(c,vec3(.33))-dot(textureLod(uB,u,3.).rgb*textureLod(uB,u,3.).rgb,vec3(.33)));c*=mix(1.,.45+1.1*vn(u*vec2(210.,373.)+vec2(uT*1.9,-uT*1.4)),st*(1.-ss(-.06,-.01,dy)));
  /* すぐそばを流れていく、うすい雲（速い）。ときどきだけ通る。白い灯りが光ると、いっしょに照らされる */
  float we=ss(.42,.72,vn(vec2(uT*.045,7.3)))*uWs.y,wv=0.;
  if(we>.003){float n1=fbm3(vec2(s.x*1.3-uT*uWs.x,s.y*2.4+uT*.03)),n2=fbm3(vec2(s.x*.6-uT*uWs.x*.55+9.,s.y*1.1));wv=ss(.50,.80,n1*.6+n2*.5)*we*mix(.3,1.,ss(-.12,.12,dy));c=mix(c,uWc*(1.+uFl.z*uWs.z),wv*.8);}
  /* 機体（翼は先のほうほど、ゆっくりしなる） */
  float wsp=clamp((.76-u.y)/.5,0.,1.);vec2 ua=u-vec2(0.,uFx*wsp*wsp);
  vec4 k=texture(uA,ua);vec3 ac=k.rgb/max(k.a,.001);ac*=ac;
  vec2 tp=uFl.xy+vec2(0.,uFx*.6);float d=length((u-tp)*vec2(.5625,1.));
  ac*=1.+uFl.z*1.8*exp(-d*d*50.);
  /* 胴体の赤い灯り（ゆっくり点滅）：エンジンと翼のつけ根が、ふっと赤く照らされる */
  ac+=(ac+.006)*vec3(2.6,.22,.12)*uBc*ss(.25,1.,u.x)*ss(.40,.95,u.y);
  c=mix(c,mix(ac,uWc*(1.+uFl.z*uWs.z),wv*.35),k.a);
  /* 翼の先の白い灯り（2回ずつ光る） */
  c+=vec3(.9,.95,1.)*uFl.z*(exp(-d*d*90000.)*1.8+exp(-d*d*2500.)*.12+exp(-d*d*220.)*.02);
  /* 色つきの灯り（つきっぱなし、わずかにゆらぐ） */
  if(uFl.w>0.){vec2 rp=uRd+vec2(0.,uFx*.6);float dg=length((u-rp)*vec2(.5625,1.));c+=(uCity>.5?vec3(1.,.12,.08):vec3(.15,1.,.45))*uFl.w*(exp(-dg*dg*160000.)*.9+exp(-dg*dg*9000.)*.05);}
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.35;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
const PL3={R:{n:'planeR',w:'cloudN.webp',city:0,yh:.3745,K:1.27,tA:2.4,sp:.050,f0:.03,gn:[.95,1,1],tip:[.566,.366],rd:[.566,.366],cl:0,ws:[.55,.5,.25],wc:[.20,.24,.33],bc:.10,sf:.55},
           S:{n:'planeS',w:'cityA.webp',w2:'cityB.webp',city:1,yh:.356,K:1.27,tA:1.25,sp:.062,f0:.042,gn:[1.5,9.,2.2],tip:[.5714,.3668],rd:[.4537,.3698],cl:.35,ws:[.6,.34,1.6],wc:[.030,.024,.020],bc:.45,sf:1}};
let ANI;function aniso(tx){if(tx.an)return tx;tx.an=1;if(ANI===undefined)ANI=g.getExtension('EXT_texture_filter_anisotropic')||null;if(ANI){g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,tx.t);g.texParameterf(g.TEXTURE_2D,ANI.TEXTURE_MAX_ANISOTROPY_EXT,min(8,g.getParameter(ANI.MAX_TEXTURE_MAX_ANISOTROPY_EXT)))}return tx}
function plane3(Q,x,w,h,dpr,t,dt){const p=prog('pl3',PL3_FS),bg=tex(Q.n+'_bg.webp'),fg=tex(Q.n+'_fg.webp',0,null,1),w1=tex(Q.w,1),w2=Q.w2?tex(Q.w2,1):w1;if(!p||!bg||!fg||!w1||!w2)return false;aniso(w1);aniso(w2);
  const q=qual('plane3',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0,f=(t%2.9),fl=((f<.4?exp(-f*18):0)+(f>.2&&f<.7?exp(-(f-.2)*18)*.8:0))*Q.sf,fb=t%1.3,bc=Q.bc*(fb<.5?exp(-fb*7)*min(1,fb*30):0);
  const c=cover(bg.w,bg.h,w,h,.46,.5),z=.985;c[2]+=c[0]*(1-z)*.5;c[3]+=c[1]*(1-z)*.5;c[0]*=z;c[1]*=z;
  const P=128*Q.tA,d=t*Q.sp,sh=[(sin(t*.31)*.9+sin(t*1.27+1)*.35)/756,(sin(t*.23+2)*1.1+sin(t*1.63)*.4)/1344];
  to(null,W,H);blend(null);use(p,{uB:bg,uA:fg,uW:w1,uW2:w2,uC:c,uT:t,uCity:Q.city,uG:[Q.yh,Q.K,Q.tA,Q.f0],uV:[(d*.95)%P,(d*.32)%P],uSh:sh,uGn:Q.gn,uWs:[Q.ws[0],Q.ws[1],Q.ws[2],0],uWc:Q.wc,
    uFx:(sin(t*.83)*.0016+sin(t*2.1+1.3)*.0007),uBc:bc,uFl:[Q.tip[0],Q.tip[1],fl,Q.cl*(.9+.1*sin(t*3.))],uRd:Q.rd});quad();return out(x,W,H,w,h)}
/* ---- 写真の土台・その3（12/25夜）：窓ごし／雲は「高さのある雲」を1本ずつ光線でたどって立体に／街は水平線まで全部が流れる ----
   雲：真上から見た雲の絵を「高さ」として使う。視線を少しずつ進めて、雲の山にぶつかった所を描く＝手前の山が奥の山をかくす（本物と同じ見え方）。
   街：水平線まで地面の地図で描く（遠くは広い街の絵）。写真は、空と、水平線の色あいにだけ使う。 */
const PL4_FS=`in vec2 v;uniform sampler2D uB,uA,uW,uW2,uF;uniform vec4 uC,uFl,uG,uWs,uFr;uniform vec2 uV,uSh,uRd;uniform vec3 uWc,uGn,uFt;uniform float uT,uCity,uFx,uBc;out vec4 o;
vec3 B(vec2 u){vec3 c=texture(uB,u).rgb;return c*c;}
vec3 A1(vec2 t){vec3 c=texture(uW,t*vec2(1.,.53125),-.5).rgb;return c*c;}
vec3 rowc(float y){vec3 a=textureLod(uB,vec2(.14,y),5.).rgb,b=textureLod(uB,vec2(.42,y),5.).rgb,c=textureLod(uB,vec2(.68,y),5.).rgb,d=textureLod(uB,vec2(.90,y),5.).rgb;a=(a*a+b*b+c*c+d*d)*.25;return a;}
float HB(vec2 ta,float l){float a=textureLod(uW,ta*vec2(.25,.1328125),l).r;a=ss(.12,.86,a);return mix(a,1.-(1.-a)*(1.-a),.45);}
void main(){vec2 s=vec2(v.x,1.-v.y),fu=s*uC.xy+uC.zw,u=(fu-uFr.xy)/uFr.zw+uSh;vec3 c=B(u);float dy=u.y-uG.x;
  if(dy>.0008){float K=uG.y,gz=1./(dy*K);vec3 cw;
    if(uCity>.5){vec2 ta=(vec2((u.x-.5)*.5625/dy,gz)+uV)/uG.z,tb=ta*.25;
      vec3 a1=A1(ta),a2=A1(vec2(ta.y,-ta.x)+.37);float mk=ss(.40,.60,textureLod(uW2,tb*vec2(.5,.53125)+.21,4.5).g*uGn.z);
      vec3 bl=textureLod(uW2,tb*vec2(1.,.53125),3.5).rgb;float M=clamp(dot(bl*bl,vec3(.5,.35,.15))*uGn.y,.35,1.5);
      vec3 nr=mix(a1,a2,mk)*M*(1.+.5*ss(3.,9.,gz));
      vec3 fr=texture(uW2,tb*vec2(1.,.53125),-1.).rgb;fr*=fr;fr*=1.5+1.3*ss(6.,22.,gz);
      /* 遠くの街の「大きな形」（もっと広い範囲の明るい所・暗い所） */
      float big=textureLod(uW2,tb*vec2(.25,.1328125)+.63,2.5).r;fr*=mix(.45,1.7,ss(.10,.42,big));
      cw=mix(nr,fr,ss(5.,12.,gz))*uGn.x;
      cw*=.70+.60*vn(ta*128.+vec2(uT*2.3,-uT*1.6));
      /* もや：遠いほど、灯りがにじんで水平線の色にとけこむ */
      vec3 hz=rowc(uG.x+.012);float hf=ss(8.,55.,gz);cw=mix(cw,hz*(.5+dot(cw,vec3(2.2))),hf*.8);
    }else{float A=uGn.y,tA=uG.z;vec3 rd=vec3((u.x-.5)*.5625*K,-dy*K,1.);
      float t0=(1.-A)/(dy*K),t1=1./(dy*K),dt=(t1-t0)/40.,sl=dt*length(rd.xz),lod=max(log2(sl*663./(tA*4.))+2.5,0.);
      float t=t0+dt*(.5+.6*dth(gl_FragCoord.xy)),pt=t0,ph=A*.4,hh=0.;bool hit=false;
      for(int i=0;i<41;i++){vec3 p=vec3(0.,1.,0.)+rd*t;hh=A*HB((p.xz+uV)/tA,lod);float dl=p.y-hh;if(dl<0.){hit=true;break;}ph=dl;pt=t;t+=dt;}
      if(hit){float a=pt,b=t;for(int i=0;i<4;i++){float m=(a+b)*.5;vec3 q=vec3(0.,1.,0.)+rd*m;if(q.y<A*HB((q.xz+uV)/tA,lod))b=m;else a=m;}t=(a+b)*.5;}
      vec3 p=vec3(0.,1.,0.)+rd*t;vec2 ta=(p.xz+uV)/tA;float e=max(sl*.7,tA*4./663.*exp2(lod)*.6),h0=HB(ta,lod),hx=HB(ta+vec2(e/tA,0.),lod),hz2=HB(ta+vec2(0.,e/tA),lod);
      /* 細かい凹凸（小さいもこもこ）は、陰影にだけ足す */
      float l2=max(log2(sl*663./tA)-.5,0.),d0=textureLod(uW,ta*vec2(1.,.53125),l2).r,dx=textureLod(uW,(ta+vec2(.004,0.))*vec2(1.,.53125),l2).r,dz=textureLod(uW,(ta+vec2(0.,.004))*vec2(1.,.53125),l2).r;
      float kd=exp2(-l2*.6)*uGn.z;
      vec3 n=normalize(vec3(-(hx-h0)*A/e-(dx-d0)*kd,1.,-(hz2-h0)*A/e-(dz-d0)*kd));
      float hn=clamp(h0*1.15,0.,1.),far=1.-exp(-t*.11);
      vec3 il=rowc(max(u.y,uG.x+.004));
      /* 明かりは水平線の向こう（夜明けの空）から。谷は暗く、山の上は空の色をひろう。山の向こう側のへりが、ほんのり赤く光る */
      vec3 L=normalize(vec3(-.25,.22,1.));float nl=dot(n,L),ao=mix(.42,1.04,ss(.10,1.,hn*.92+(d0-.5)*1.5*min(kd,1.))),sh=ao*mix(.86,1.16,ss(-.6,.9,nl));
      vec3 sky=rowc(uG.x-.16),glow=rowc(uG.x-.006);
      cw=il*sh+sky*.10*n.y*hn*(1.-far)+glow*ss(.45,1.,hn)*max(nl,0.)*.16*uGn.x;
      cw=mix(cw,il*(.94+.10*hn),far*.55);
      gz=t;}
    c=mix(c,cw,ss(.0008,.010,dy));}
  /* 星のまたたき */
  float st=ss(.02,.14,dot(c,vec3(.33))-dot(textureLod(uB,u,3.).rgb*textureLod(uB,u,3.).rgb,vec3(.33)));c*=mix(1.,.45+1.1*vn(u*vec2(210.,373.)+vec2(uT*1.9,-uT*1.4)),st*(1.-ss(-.06,-.01,dy)));
  /* すぐそばを流れていく、うすい雲（速い）。ときどきだけ通る */
  float we=ss(.42,.72,vn(vec2(uT*.045,7.3)))*uWs.y,wv=0.;
  if(we>.003){float n1=fbm3(vec2(u.x*1.3-uT*uWs.x,u.y*2.4+uT*.03)),n2=fbm3(vec2(u.x*.6-uT*uWs.x*.55+9.,u.y*1.1));wv=ss(.50,.80,n1*.6+n2*.5)*we*mix(.3,1.,ss(-.12,.12,dy));c=mix(c,uWc*(1.+uFl.z*uWs.z),wv*.8);}
  /* 機体（翼は先のほうほど、ゆっくりしなる） */
  float wsp=clamp((.76-u.y)/.5,0.,1.);vec2 ua=u-vec2(0.,uFx*wsp*wsp);
  vec4 k=texture(uA,ua);vec3 ac=k.rgb/max(k.a,.001);ac*=ac;
  vec2 tp=uFl.xy+vec2(0.,uFx*.6);float d=length((u-tp)*vec2(.5625,1.));
  ac*=1.+uFl.z*1.8*exp(-d*d*50.);
  ac+=(ac+.006)*vec3(2.6,.22,.12)*uBc*ss(.25,1.,u.x)*ss(.40,.95,u.y);
  c=mix(c,mix(ac,uWc*(1.+uFl.z*uWs.z),wv*.35),k.a);
  c+=vec3(.9,.95,1.)*uFl.z*(exp(-d*d*90000.)*1.8+exp(-d*d*2500.)*.12+exp(-d*d*220.)*.02);
  if(uFl.w>0.){vec2 rp=uRd+vec2(0.,uFx*.6);float dg=length((u-rp)*vec2(.5625,1.));c+=(uCity>.5?vec3(1.,.12,.08):vec3(.15,1.,.45))*uFl.w*(exp(-dg*dg*160000.)*.9+exp(-dg*dg*9000.)*.05);}
  /* 窓：ガラスのくもり・こまかい傷・室内のうつりこみ → 窓わく（写真） */
  if(uFt.x>0.){vec4 f=texture(uF,fu);float ed=textureLod(uF,fu,4.).a;
    c+=uFt*(.010+.05*ed*ed)+uFt*.035*pow(vn(fu*vec2(330.,590.)),14.)*(.4+ed);
    c=mix(c,vec3(.0),ss(.25,.9,ed)*.35);
    vec3 fc=f.rgb/max(f.a,.001);fc*=fc;c=mix(c,fc*uFt*(1.+2.4*(1.-ed)*(1.-ed)+uFl.z*.2),f.a);}
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.35;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
const FRM={A:{im:'winA.webp',r:[.26,-.10,.86,.86],fx:.55,t:[[.085,.10,.135],[.050,.044,.042]]},B:{im:'winB.webp',r:[.15,.106,.70,.70],fx:.5,t:[[.075,.088,.12],[.045,.040,.038]]}};
const CL4={b:'R',gn:[1.,.19,5.],tA:.9,sp:.045},CT4={b:'S',gn:[1.5,9.,2.2]};
const PL4={T:Object.assign({fr:FRM.A},CL4),U:Object.assign({fr:FRM.A},CT4),V:Object.assign({fr:FRM.B},CL4),W:Object.assign({fr:FRM.B},CT4)};
function plane4(Z,x,w,h,dpr,t,dt){const Q=Object.assign({},PL3[Z.b],Z),F=Q.fr,p=prog('pl4',PL4_FS),bg=tex(Q.n+'_bg.webp'),fg=tex(Q.n+'_fg.webp',0,null,1),w1=tex(Q.w,1),w2=Q.w2?tex(Q.w2,1):w1,fr=F?tex(F.im,0,null,1):fg;if(!p||!bg||!fg||!w1||!w2||!fr)return false;aniso(w1);aniso(w2);
  const q=qual('plane4'+Q.city,dt,PHONE?1.5:min(dpr,2),.9),W=w*q|0,H=h*q|0,f=(t%2.9),fl=((f<.4?exp(-f*18):0)+(f>.2&&f<.7?exp(-(f-.2)*18)*.8:0))*Q.sf,fb=t%1.3,bc=Q.bc*(fb<.5?exp(-fb*7)*min(1,fb*30):0);
  const c=F?cover(fr.w,fr.h,w,h,F.fx,.5):cover(bg.w,bg.h,w,h,.46,.5),z=.985;if(!F){c[2]+=c[0]*(1-z)*.5;c[3]+=c[1]*(1-z)*.5;c[0]*=z;c[1]*=z}
  const P=128*Q.tA,d=t*Q.sp,sh=[(sin(t*.31)*.9+sin(t*1.27+1)*.35)/756,(sin(t*.23+2)*1.1+sin(t*1.63)*.4)/1344];
  to(null,W,H);blend(null);use(p,{uB:bg,uA:fg,uW:w1,uW2:w2,uF:fr,uFr:F?F.r:[-.0075,-.0075,1.015,1.015],uFt:F?F.t[Q.city]:[0,0,0],uC:c,uT:t,uCity:Q.city,uG:[Q.yh,Q.K,Q.tA,0],uV:[(d*.95)%P,(d*.32)%P],uSh:sh,uGn:Q.gn,uWs:[Q.ws[0],Q.ws[1],Q.ws[2],0],uWc:Q.wc,
    uFx:(sin(t*.83)*.0016+sin(t*2.1+1.3)*.0007),uBc:bc,uFl:[Q.tip[0],Q.tip[1],fl,Q.cl*(.9+.1*sin(t*3.))],uRd:Q.rd});quad();return out(x,W,H,w,h)}
/* ── 夜間飛行⑤（12/25夜・その4）：機体を「夜の明るさ」に直した写真／窓わくは写真／雲は「かさのある雲」を40回たどって描く（ふちが、ふわっと透ける） ── */
const PL5_FS=`in vec2 v;uniform sampler2D uB,uA,uW,uW2,uF,uH,uM;uniform vec4 uC,uFl,uG,uWs,uFr,uCs,uCp,uCy,uCz;uniform vec2 uV,uSh,uRd;uniform vec3 uWc,uGn,uFt,uCh,uCa,uCg,uAc,uGd,uFx3;uniform vec2 uNs;uniform vec4 uNg;uniform float uT,uCity,uFx,uBc,uMir;out vec4 o;
vec3 NG(vec3 c){return mix(c,vec3(dot(c,vec3(.3,.59,.11))),uNg.w)*uNg.rgb;}
vec3 B(vec2 u){vec3 c=texture(uB,u).rgb;return NG(c*c);}
vec3 A1(vec2 t){vec3 c=texture(uW,t*vec2(1.,.53125),-.5).rgb;return c*c;}
vec3 rowc(float y){vec3 a=textureLod(uB,vec2(.14,y),5.).rgb,b=textureLod(uB,vec2(.42,y),5.).rgb,c=textureLod(uB,vec2(.68,y),5.).rgb,d=textureLod(uB,vec2(.90,y),5.).rgb;a=(a*a+b*b+c*c+d*d)*.25;return NG(a);}
void main(){vec2 s=vec2(v.x,1.-v.y),fu=s*uC.xy+uC.zw,u=(fu-uFr.xy)/uFr.zw+uSh,um=vec2(mix(u.x,1.-u.x,uMir),u.y);vec3 c=B(um);float dy=u.y-uG.x,dq=dth(gl_FragCoord.xy),fw=fwidth(u.y);vec3 hz=rowc(uG.x+.012);
  if(dy>.0008){float K=uG.y,gz=1./(dy*K);vec3 gw,cu=vec3(1.),gb=vec3(-1.),il=rowc(max(u.y,uG.x+.004));
    if(uCity>.5&&uCy.x>.5){/* 夜景⑥（12/25 23:30「もっとリアルに。規則的すぎる」）：ふぞろいな街なみの絵（cityC・cityD）を使い、さらに
        (1)道をゆるく曲げる (2)町ごとに道の向きを変える（3通り。切りかわる所は、川や緑地の暗い帯にする） (3)暗い地区は弱い灯りが消えて、まばらに。明るい中心部との差を大きく
        ※ 向きを変える角度と、むらの絵（uH）の大きさは、どれも「128枚でちょうど元にもどる」値だけを使う（長く流しても、とぎれない） */
      vec2 ta=(vec2((u.x-.5)*.5625/dy,gz)+uV)/uG.z,tb=ta*.25;
      vec2 wp=ta+(vec2(textureLod(uM,ta*.03125+vec2(.57,.29),4.).g,textureLod(uM,ta*.03125+vec2(.11,.83),4.).g)-.5)*uCy.y;
      float f1=textureLod(uM,wp*.046875+vec2(.13,.71),3.5).g,f2=textureLod(uM,ta*.03125+vec2(.31,.07),3.).b,f3=textureLod(uM,ta*.015625+vec2(.2,.9),4.).r;
      vec3 a1=A1(wp),a2=A1(vec2(.75*wp.x-.5*wp.y,.5*wp.x+.75*wp.y)+vec2(.31,.67)),a3=A1(vec2(wp.x+.25*wp.y,wp.y-.25*wp.x)+vec2(.63,.19));
      vec3 nr=mix(mix(a1,a2,ss(.496,.504,f1)),a3,ss(.30,.36,f2));
      float rv=max((1.-ss(.004,.017,abs(f1-.5)))*ss(.50,.62,f3),1.-ss(.02,.06,abs(f2-.33)));
      vec3 bl=textureLod(uW2,tb*vec2(1.,.53125),3.5).rgb;bl*=bl;float M=clamp(dot(bl,vec3(.5,.35,.15))*uCz.x,uCy.z,1.6);
      nr=max(nr-uCz.w*(1.-ss(.25,.9,M)),0.)*M*(1.-.92*rv)*(1.+.5*ss(3.,9.,gz))*uCz.y;
      vec3 fa=texture(uW2,tb*vec2(1.,.53125),-1.).rgb,fb=texture(uW2,vec2(tb.x+tb.y,(tb.y-tb.x)*.53125)+vec2(.27,.61),-1.).rgb;
      vec3 fr=mix(fa*fa,fb*fb*1.25,ss(.30,.36,textureLod(uM,ta*.0078125+vec2(.7,.4),2.).b))*(1.5+1.3*ss(6.,22.,gz))*mix(.30,1.5,ss(.42,.64,f3))*uCz.z;
      gw=mix(nr,fr,ss(5.,12.,gz))*uGn.x;
      gw*=.70+.60*vn(ta*128.+vec2(uT*2.3,-uT*1.6));
      vec3 bc=textureLod(uW2,tb*vec2(1.,.53125),5.5).rgb;bc*=bc*1.3;cu=bc*uCy.w;gb=bc*uGn.x*2.3;
      float hf=ss(8.,55.,gz);gw=mix(gw,hz*(.5+dot(gw,vec3(2.2))),hf*.8);gb=mix(gb,hz*(.5+dot(gb,vec3(2.2))),hf*.8);
    }else if(uCity>.5){vec2 ta=(vec2((u.x-.5)*.5625/dy,gz)+uV)/uG.z,tb=ta*.25;
      vec3 a1=A1(ta),a2=A1(vec2(ta.y,-ta.x)+.37);float mk=ss(.40,.60,textureLod(uW2,tb*vec2(.5,.53125)+.21,4.5).g*uGn.z);
      vec3 bl=textureLod(uW2,tb*vec2(1.,.53125),3.5).rgb;float M=clamp(dot(bl*bl,vec3(.5,.35,.15))*uGn.y,.35,1.5);
      vec3 nr=mix(a1,a2,mk)*M*(1.+.5*ss(3.,9.,gz));
      vec3 fr=texture(uW2,tb*vec2(1.,.53125),-1.).rgb;fr*=fr;fr*=1.5+1.3*ss(6.,22.,gz);
      float big=textureLod(uW2,tb*vec2(.25,.1328125)+.63,2.5).r;fr*=mix(.45,1.7,ss(.10,.42,big));
      gw=mix(nr,fr,ss(5.,12.,gz))*uGn.x;
      gw*=.70+.60*vn(ta*128.+vec2(uT*2.3,-uT*1.6));
      float hf=ss(8.,55.,gz);gw=mix(gw,hz*(.5+dot(gw,vec3(2.2))),hf*.8);
    }else if(uGd.x>0.){/* 夜明け前の地上：まだ暗い大地に、町の灯りがぽつぽつ */
      float tg=(1.+uGd.y)/(dy*K);vec2 gp=(vec2((u.x-.5)*.5625*K,1.)*tg+uV)/uGd.x;
      vec3 L=texture(uW2,gp*vec2(1.,.53125),-.5).rgb;L*=L;L*=L;
      float tw=ss(.20,.50,textureLod(uW2,gp*vec2(.125,.06640625)+.37,3.).g);
      gw=il*.16+L*tw*uGd.z*(.7+.6*vn(gp*90.+vec2(uT*2.,-uT*1.3)));
      gw=mix(gw,hz*.45,ss(5.,36.,tg)*.85);
    }else gw=il*.2;
    vec3 cw=gw;
    if(uCs.y>0.){/* 雲：カメラの高さ＝1。雲は 高さ c0〜c0+A の層。層の中を40歩で進み、雲の中にいるぶんだけ、だんだん見えなくなる */
      float c0=uCs.x,A=uCs.y,tC=uCs.z;vec3 rd=vec3((u.x-.5)*.5625*K,-dy*K,1.);
      float ta=(1.-c0-A)/(dy*K),tb=(1.-c0)/(dy*K),dt=(tb-ta)/40.,lod=max(max(log2(dt*length(rd.xz)*2290./tC)+uCs.w,log2(tb/dy*fw*2290./tC)-1.5),0.);
      float t=ta+dt*(.5+dq),T=1.,hp=-1.;vec3 col=vec3(0.);
      vec3 amb=uCity>.5?uCa:il*uCa,glw=(uCity>.5?cu:rowc(uG.x-.006))*uCg,hzc=uCity>.5?hz*.55:il;
      for(int i=0;i<40;i++){vec2 q=(rd.xz*t+uV)/tC;q=vec2(2.*q.x-q.y,q.x+2.*q.y);float yy=1.-(t-ta)/(tb-ta),h=dot(textureLod(uH,q,lod).rgb,uCh);if(uCh.z>.5)h*=.25+.9*ss(.30,.62,textureLod(uH,q*.125+vec2(.31,.57),max(lod-3.,6.)).r);h+=uCp.z;float d=h-yy;
        if(d>0.){float a=1.-exp(-min(d/uCp.y,1.)*uCp.x),hs=hp<-.5?0.:clamp((hp-h)*uCp.w,-1.,1.);
          vec3 ci=amb*mix(uGn.z,1.,ss(0.,.85,yy))*(1.+.25*hs)+glw*(uCy.x>.5?exp(-max(h,0.)*9.):exp(-d*7.)*ss(.2,.9,yy));
          ci=mix(ci,hzc,(1.-exp(-t*uGn.y)));
          col+=T*a*ci;T*=1.-a;if(T<.02)break;}
        hp=h;t+=dt;}
      cw=col+T*(gb.x<0.?gw:mix(gb,gw,ss(.35,.95,T)));}
    c=mix(c,cw,ss(.0008,.010,dy));}
  /* 星のまたたき（写真の星） */
  float st=ss(.02,.14,dot(c,vec3(.33))-dot(textureLod(uB,um,3.).rgb*textureLod(uB,um,3.).rgb,vec3(.33)));c*=mix(1.,.45+1.1*vn(u*vec2(210.,373.)+vec2(uT*1.9,-uT*1.4)),st*(1.-ss(-.06,-.01,dy)));
  /* 夜の街：空をちゃんと夜の暗さに。水平線のすぐ上だけ、街の明かりのもやを残す。星を足す */
  if(uNs.x>0.&&dy<.012){float sk=ss(.012,-.012,dy),hi=ss(-.015,-.16,dy),l0=dot(c,vec3(.3,.59,.11));
    c*=mix(vec3(1.),mix(vec3(.60,.62,.70),vec3(uNs.x*.75,uNs.x*.88,uNs.x*1.25),hi),sk);
    vec2 g=um*vec2(108.,192.),gi=floor(g),gf=g-gi;vec4 h=H4(gi+17.);float sv=step(.962,h.z)*ss(.26,.03,length(gf-(.25+.5*h.xy)))*(.12+.88*h.w*h.w*h.w);
    sv*=.60+.40*sin(uT*(1.3+h.x*2.6)+h.y*40.);c+=vec3(.78,.86,1.)*sv*uNs.y*hi*(1.-ss(.004,.03,l0*uNs.x));}
  /* すぐそばを流れていく、うすい雲（速い）。ときどきだけ通る */
  float we=ss(.42,.72,vn(vec2(uT*.045,7.3)))*uWs.y,wv=0.;
  if(we>.003){float n1=fbm3(vec2(u.x*1.3-uT*uWs.x,u.y*2.4+uT*.03)),n2=fbm3(vec2(u.x*.6-uT*uWs.x*.55+9.,u.y*1.1));wv=ss(.50,.80,n1*.6+n2*.5)*we*mix(.3,1.,ss(-.12,.12,dy));c=mix(c,uWc*(1.+uFl.z*uWs.z),wv*.8);}
  /* 機体（夜の明るさ。翼は先のほうほど、ゆっくりしなる） */
  float wsp=clamp((.76-u.y)/.5,0.,1.);vec2 ua=um-vec2(0.,uFx*wsp*wsp);
  vec4 k=texture(uA,ua)*step(0.,ua.x)*step(ua.x,1.)*step(ua.y,1.);vec3 ac=k.rgb/max(k.a,.001);ac*=ac;ac=mix(ac,vec3(dot(ac,vec3(.3,.59,.11))),uNg.w*.8)*uAc;
  vec2 tp=uFl.xy+vec2(0.,uFx*.6);float d=length((um-tp)*vec2(.5625,1.));
  ac*=1.+uFl.z*2.4*exp(-d*d*50.);
  ac+=(ac+.004)*vec3(2.6,.22,.12)*uBc*ss(.25,1.,um.x)*ss(.40,.95,um.y);
  c=mix(c,mix(ac,uWc*(1.+uFl.z*uWs.z),wv*.35),k.a);
  c+=vec3(.9,.95,1.)*uFl.z*(exp(-d*d*90000.)*1.8+exp(-d*d*2500.)*.12+exp(-d*d*220.)*.02);
  if(uFl.w>0.){vec2 rp=uRd+vec2(0.,uFx*.6);float dg=length((um-rp)*vec2(.5625,1.));c+=(uCity>.5||uMir>.5?vec3(1.,.12,.08):vec3(.15,1.,.45))*uFl.w*(exp(-dg*dg*160000.)*.9+exp(-dg*dg*9000.)*.05);}
  /* 窓ガラスごしの、うすい「かすみ」（明るい所の光が、全体にうっすら回る。機体の黒が浮かないように） */
  vec3 g6=textureLod(uB,um,6.).rgb;c+=NG(g6*g6)*uFx3.x;
  /* 窓：ガラスのくもり・こまかい傷 → 窓わく（写真）。わくの内側のふちは、外の光でほんのり照らされる */
  if(uFt.x>0.){vec4 f=texture(uF,fu);float ed=textureLod(uF,fu,4.).a,rv=1.-textureLod(uF,fu,6.).a;
    c+=uFt*(.010+.05*ed*ed)+uFt*.035*pow(vn(fu*vec2(330.,590.)),14.)*(.4+ed);
    c=mix(c,vec3(.0),ss(.25,.9,ed)*.35);
    vec3 so=uCity>.5?hz*.5+rowc(uG.x+.2)*.5:rowc(uG.x-.03);
    vec3 fc=f.rgb/max(f.a,.001);fc*=fc;c=mix(c,fc*(uFt*(1.+.5*rv)+so*uFx3.y*rv*rv*4.+vec3(.9,.95,1.)*uFl.z*.05*rv*rv),f.a);}
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.35;
  /* 写真のざらつき（暗い所ほど目立つ） */
  float gn=fract(sin(dot(gl_FragCoord.xy+fract(uT*.731)*vec2(61.,37.),vec2(12.9898,78.233)))*43758.5453)-.5;
  o=vec4(sqrt(max(c,0.))+gn*uFx3.z*(1.-.6*ss(0.,.45,dot(c,vec3(.3,.6,.1))))+dq/255.,1.);}`;
const FRM5={C:{im:'winC.webp',r:[.275,-.03,.94,.94],fx:.62,t:[[.15,.17,.21],[.19,.165,.15]],rv:[.9,.5]},
  /* D：窓がぜんぶ見える写真。z＝窓に寄る倍率、ct＝窓のまん中 */
  D:{im:'winD.webp',r:[.2525,.25,.518,.518],z:1.26,ct:[.5115,.497],t:[[.25,.28,.36],[.32,.285,.26]],rv:[1.5,.8]}};
/* 雲の作り：ch＝高さの絵のどの色を使うか（赤＝雲海のこぶ・緑＝こまかいでこぼこ・青＝ちぎれ雲）  c0,A＝雲の層の底と厚み  tC＝絵1枚の広さ  lb＝ぼかし  kd,soft＝濃さ・ふちのやわらかさ */
const CLD5={
  sea:{ch:[1,.22,0],off:-.11,c0:0,A:.085,tC:1.6,lb:-.3,kd:1.1,soft:.22,sl:5,sp:.034,hz:.10,lo:.38},
  puff:{ch:[1,.30,0],off:-.15,c0:0,A:.30,tC:3.2,lb:-.3,kd:.9,soft:.20,sl:4,sp:.085,hz:.075,lo:.32},
  broken:{ch:[0,.24,1],off:-.12,c0:0,A:.22,tC:3.6,lb:-.3,kd:.9,soft:.26,sl:4,sp:.06,hz:.085,lo:.36,gd:[4,1.4,2.4]},
  flat:{ch:[1,.10,0],off:-.05,c0:0,A:.05,tC:3.2,lb:2.4,kd:1.3,soft:.30,sl:3,sp:.05,hz:.11,lo:.62}};
const PD5={b:'R',fg:'planeR2',ac:[.50,.52,.58],ca:[.86,.87,.92],cg:[.26,.24,.22],P:64,fx3:[.035,1,.030]},NT5={b:'S',fg:'planeS2',ac:[.62,.60,.62],gn:[1.5,9.,2.2],fx3:[.05,1,.034]};
const PL5={X1:Object.assign({fr:FRM5.C,cd:CLD5.sea},PD5),X2:Object.assign({fr:FRM5.C,cd:CLD5.puff},PD5),X3:Object.assign({fr:FRM5.C,cd:CLD5.broken},PD5),X4:Object.assign({fr:FRM5.C,cd:CLD5.flat},PD5),
  Y1:Object.assign({fr:FRM5.C},NT5),Z1:Object.assign({fr:FRM5.D,cd:CLD5.sea},PD5),Z2:Object.assign({fr:FRM5.D},NT5),Y2:Object.assign({fr:FRM5.C,cd:{ch:[0,.34,1],off:-.17,c0:.40,A:.09,tC:3.2,lb:.2,kd:.45,soft:.5,sl:3,sp:0,hz:.04,lo:.55},ca:[.011,.013,.019],cg:[.26,.12,.045]},NT5)};
/* ⑤（12/25 22:25の指摘）：窓わく（左のふちが見える＝後ろ寄りを見ている）に合わせて、外の景色を左右反対に。エンジンは前側（吸いこみ口）がこちらを向き、景色は前→後ろへ流れて遠ざかる。
   夜明け前は機体を前の明るさ（planeR）に戻す。夜の街は機体を暗いまま、空もちゃんと夜に（ns＝[空の暗さ,星]）。④（X・Y・Z）は比べる用にそのまま残す */
FRM5.C2=Object.assign({},FRM5.C,{r:[-.0145,-.02,.90,.90]});
const PD6=Object.assign({},PD5,{fg:'planeR',ac:[1,1,1],mir:1,fx3:[.03,1,.026]}),NT6=Object.assign({},NT5,{mir:1,ns:[.20,.55]});
Object.assign(PL5,{H1:Object.assign({fr:FRM5.C2,cd:CLD5.sea},PD6),H2:Object.assign({fr:FRM5.C2,cd:CLD5.puff},PD6),H3:Object.assign({fr:FRM5.C2,cd:CLD5.broken},PD6),H4:Object.assign({fr:FRM5.C2,cd:CLD5.flat},PD6),
  N1:Object.assign({fr:FRM5.C2},NT6),N2:Object.assign({fr:FRM5.C2},PL5.Y2,NT6,{fr:FRM5.C2}),K1:Object.assign({fr:FRM5.D,cd:CLD5.sea},PD6),K2:Object.assign({fr:FRM5.D},NT6)});
const NS6=Object.assign({},PD6,{fg:'planeR2',ac:[.50,.56,.72],ng:[.070,.098,.170,.82],ns:[1,1.],sf:1,cl:.30,ft:1,wc:[.014,.019,.030],ca:[2.3,2.4,2.7],cg:[.10,.10,.12],fx3:[.03,1,.034]});
Object.assign(PL5,{M1:Object.assign({fr:FRM5.C2,cd:CLD5.sea},NS6),M2:Object.assign({fr:FRM5.D,cd:CLD5.sea},NS6)});
const NC6=Object.assign({},NS6,{city:1,w:'cityA.webp',w2:'cityB.webp',tA:1.25,P:160,sp:.062,gn:[1.5,9.,2.2],ws:[.6,.30,1.6]});
Object.assign(PL5,{M3:Object.assign({fr:FRM5.C2},NC6),M4:Object.assign({fr:FRM5.D},NC6)});
/* ⑥（12/25 23:30「夜⑤夜景に雲を足して。夜景をもっとリアルに、規則的すぎる」）：街の絵を、ふぞろいな街なみ（cityC＝近く・cityD＝遠く）に入れかえ、描き方も変えた（上の「夜景⑥」）。
   cy＝[⑥の描き方を使う, 道の曲げぐあい, 暗い地区の明るさの下限, 雲の下あかりの強さ]  cz＝[地区の明るさの目もり, 近くの明るさ, 遠くの明るさ, 暗い地区で消える灯りの量]
   雲は街と飛行機のあいだ（c0＝雲の底の高さ。飛行機＝1）。街の上を流れ、ふちは下の街のあかりでほんのり光る。雲の多い時と、晴れて街がよく見える時が、ゆっくり入れかわる。
   t0＝はじまりの位置（開いてすぐ雲が見える所から始める）。J1＝雲あり  J3＝雲なし。M3（夜⑤ 夜景）は比べる用にそのまま残す */
const NC7=Object.assign({},NC6,{w:'cityC.webp',w2:'cityD.webp',ht:'cloudS.webp',t0:60,cy:[1,.5,.10,9.],cz:[12.,1.7,.85,.022],ca:[.014,.017,.027],cg:[.17,.115,.07]});
/* 雲の絵は夜用（cloudS：ふちがちぎれた形）。tC は「160÷(8の倍数×√5)」だけを使う（雲の多い所・少ない所の むら が、長く流してもとぎれないように）：48→1.4907 32→2.2361 24→2.9814 */
const CLD7={broken:{ch:[0,.20,1],off:-.07,c0:.38,A:.13,tC:1.4907,lb:-.2,kd:.55,soft:.50,sl:4,sp:0,hz:.05,lo:.50}};
Object.assign(PL5,{J1:Object.assign({fr:FRM5.C2,cd:CLD7.broken},NC7),J3:Object.assign({fr:FRM5.C2},NC7)});
function plane5(Z,x,w,h,dpr,t,dt){const Q=Object.assign({},PL3[Z.b],Z),F=Q.fr,L=Q.cd,p=prog('pl5',PL5_FS),bg=tex(Q.n+'_bg.webp'),fg=tex(Q.fg+'_fg.webp',0,null,1),w1=tex(Q.city?Q.w:'cityB.webp',1),w2=tex(Q.city?Q.w2:'cityB.webp',1),cm=tex('cloudH.webp',1),ch=Q.ht?tex(Q.ht,1):cm,fr=tex(F.im,0,null,1);if(!p||!bg||!fg||!w1||!w2||!fr||!ch||!cm)return false;aniso(w1);aniso(w2);
  const q=qual('plane5'+Q.city+(L?1:0),dt,PHONE?1.5:min(dpr,2),.9),W=w*q|0,H=h*q|0,f=(t%2.9),fl=((f<.4?exp(-f*18):0)+(f>.2&&f<.7?exp(-(f-.2)*18)*.8:0))*Q.sf,fb=t%1.3,bc=Q.bc*(fb<.5?exp(-fb*7)*min(1,fb*30):0);
  const c=cover(fr.w,fr.h,w,h,F.fx,.5);if(F.z){c[0]/=F.z;c[1]/=F.z;c[2]=clamp(F.ct[0]-c[0]*.5,0,1-c[0]);c[3]=clamp(F.ct[1]-c[1]*.5,0,1-c[1])}const P=Q.P||128*Q.tA,d=(t+(Q.t0||0))*((L&&L.sp)||Q.sp),sh=[(sin(t*.31)*.9+sin(t*1.27+1)*.35)/756,(sin(t*.23+2)*1.1+sin(t*1.63)*.4)/1344];
  to(null,W,H);blend(null);use(p,{uB:bg,uA:fg,uW:w1,uW2:w2,uH:ch,uM:cm,uF:fr,uFr:F.r,uFt:F.t[Q.ft!=null?Q.ft:Q.city],uFx3:[Q.fx3[0],F.rv[Q.ft!=null?Q.ft:Q.city]*Q.fx3[1],Q.fx3[2]],uC:c,uT:t,uCity:Q.city,uG:[Q.yh,Q.K,Q.tA,0],uV:Q.mir?[(d*.91)%P,-((d*.42)%P)]:[(d*.95)%P,(d*.32)%P],uSh:sh,
    uGn:[Q.gn[0],L?L.hz:0,L?L.lo:.4],uCs:L?[L.c0,L.A,P/max(1,Math.round(P/(L.tC*2.2360680))),L.lb]:[0,0,1,0],uCp:L?[L.kd,L.soft,L.off,L.sl]:[1,1,0,0],uCh:L?L.ch:[1,0,0],uCa:Q.ca||[1,1,1],uCg:Q.cg||[0,0,0],uGd:L&&L.gd?L.gd:[0,0,0],uAc:Q.ac,uMir:Q.mir?1:0,uNs:Q.ns||[0,0],uNg:Q.ng||[1,1,1,0],
    uCy:Q.cy||[0,0,0,0],uCz:Q.cz||[0,0,0,0],uWs:[Q.mir?-Q.ws[0]:Q.ws[0],Q.ws[1],Q.ws[2],0],uWc:Q.wc,uFx:(sin(t*.83)*.0016+sin(t*2.1+1.3)*.0007),uBc:bc,uFl:[Q.tip[0],Q.tip[1],fl,Q.cl*(.9+.1*sin(t*3.))],uRd:Q.rd});quad();return out(x,W,H,w,h)}
SC.plane={draw(x,w,h,dpr,t,dt){if(PL5[opt.plane])return plane5(PL5[opt.plane],x,w,h,dpr,t,dt);if(PL4[opt.plane])return plane4(PL4[opt.plane],x,w,h,dpr,t,dt);if(PL3[opt.plane])return plane3(PL3[opt.plane],x,w,h,dpr,t,dt);if(PL2[opt.plane])return plane2(PL2[opt.plane],x,w,h,dpr,t,dt);const Q=WING[opt.plane]||WING.A,p=prog('plane',PLANE_FS),im=tex(Q.im,0,null,1);if(!p||!im)return false;const q=qual('plane',dt,PHONE?2:min(dpr,2),1.2),W=w*q|0,H=h*q|0,m=min(w,h)*.05,wx=m,wy=m*1.4,ww=w-m*2,wh=h-m*2.8,rad=min(ww,wh)*.42;
  /* 窓の中に収まるように写真を置く */const A=cover(im.w,im.h,ww,wh),z=Q.z[0],sx=A[0]/z*w/ww,sy=A[1]/z*h/wh,ox=1-A[0]/z-sx*wx/w,oy=1-A[1]/z+Q.z[1]-sy*wy/h;
  const f=(t%2.6),fl=(f<.5?exp(-f*16):0)+(f>.22&&f<.8?exp(-(f-.22)*16)*.8:0);
  to(null,W,H);blend(null);use(p,{uW:im,uC:[sx,sy,ox,oy],uRes:[W,H],uWin:[wx*q,wy*q,(wx+ww)*q,(wy+wh)*q],uRad:rad*q,uPx:q,uT:t,uTip:Q.tip,uRoot:Q.root,uDir:Q.dir,uGreen:Q.g,uFlash:fl,uBr:Q.br});quad();return out(x,W,H,w,h)}};
/* ---------- 焚き火 ----------
   薪と地面は写真（炎は写っていない）。地面と薪は、炎の強さに合わせて照らされ、おき火は息をするように明るさが変わる
   R1〜R6 もとのシーンと同じ構図・同じ炎の形のまま、薪と地面の質感だけを変えた6つ（もとの絵をGeminiで写真に）
   A 炎はいままでと同じ描き方（光の粒を重ねる） / B 炎も描き直し（温度を流れに乗せて運び、温度で色を決める） */
/* B の炎：温度を、上へいくほど速くなる流れで運ぶ（火の舌が自然に縦へのびてちぎれる）。湧く所は薪のすき間 */
const FHT=`in vec2 v;out vec4 o;uniform sampler2D uQ;uniform float uT,uDt,uA;
float psi(vec2 p){return vn(vec2(p.x*7.,p.y*4.2-uT*3.0))+.55*vn(vec2(p.x*15.+5.,p.y*9.-uT*5.2))+.34*vn(vec2(p.x*31.,p.y*17.-uT*8.4+3.))+.16*vn(vec2(p.x*60.,p.y*30.-uT*13.));}
void main(){vec2 p=v;float e=.004;float a=psi(p+vec2(0.,e)),b=psi(p-vec2(0.,e)),c=psi(p+vec2(e,0.)),d=psi(p-vec2(e,0.));vec2 cu=vec2(a-b,d-c)/(2.*e);
  vec2 u=vec2(0.,.60+1.18*p.y);u+=cu*vec2(.074,.036)*(.30+1.45*p.y);u.x+=(.5-p.x)*(1.15-.55*p.y);u.x+=(vn(vec2(uT*.55,p.y*1.6-uT*.5))-.5)*.34*p.y;
  vec4 q=texture(uQ,p-uDt*u);q.x=max(0.,q.x-uDt*(.80+1.85*q.x*q.x)*mix(2.10,1.25,uA));q.y=max(0.,q.y-uDt*.7*q.y);
  float s=0.;for(int i=0;i<11;i++){float f=float(i);vec2 r=N4(vec2(f*3.7+.5,9.5)).xy;float yi=.030+.325*fract(f*.618+.13);float sp=.225*(1.-yi/.56);float xi=.5+(fract(f*.381+.2)*2.-1.)*sp+(vn(vec2(uT*.7+f*7.,f*3.))-.5)*.05;
    float on=ss(.30,.62,vn(vec2(uT*1.5+f*13.,f)))*(.55+.75*vn(vec2(uT*4.6+f*5.,f+4.)));vec2 w=vec2(.021+.024*r.x,.020+.016*r.y)*mix(.85,1.15,uA);vec2 k=(p-vec2(xi,yi))/w;s+=exp(-dot(k,k))*on;}
  s*=.10+1.7*ss(.25,.80,vn(vec2(p.x*46.+uT*3.,p.y*26.-uT*9.)));q.x=min(q.x+uDt*s*15.,1.42);q.y=min(q.y+uDt*s*4.,1.5);float ed=ss(0.,.05,p.x)*ss(1.,.95,p.x)*ss(1.,.93,p.y);q.xy*=ed;o=q;}`;
/* 写真の上に重ねる */
const FCMP=`in vec2 v;uniform sampler2D uP,uH;uniform vec4 uC,uBx,uL;uniform vec2 uRes;uniform float uT,uFl,uA,uF;uniform vec2 uG;out vec4 o;
float seg(vec2 p,vec2 a,vec2 b,float r0,float r1){vec2 d=b-a;float k=clamp(dot(p-a,d)/dot(d,d),0.,1.);return ss(6.,-3.,length(p-a-d*k)-mix(r0,r1,k));}
vec3 heat(float h){/* 温度→色（黒→深い赤→橙→黄→白っぽい黄） */vec3 c=vec3(1.55,.20,.018)*ss(.02,.36,h);c=mix(c,vec3(2.05,.60,.060),ss(.26,.62,h));c=mix(c,vec3(2.35,1.22,.22),ss(.58,.92,h));return mix(c,vec3(2.50,1.95,.92),ss(.88,1.30,h));}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec3 p=texture(uP,u).rgb;p*=p;vec2 q=u*vec2(756.,1344.);
  /* おき火：息をするように、場所ごとに明るくなったり暗くなったり */
  float hot=ss(.08,.42,p.r-1.35*max(p.g,p.b));float br=.62+.85*vn(q*.016+vec2(uT*.22,-uT*.13))+.30*(vn(q*.07+vec2(0.,uT*.5))-.5);p=mix(p,p*vec3(1.75,1.55,1.05)*br+vec3(.10,.035,.0)*p.r,hot);
  /* 炎に照らされる：近いほど強く、暖かい色 */
  vec2 d=(q-uL.xy)/vec2(1.,.62);float r=length(d);float li=(1./(1.+pow(r/190.,2.))*2.9+.30*exp(-r/420.))*uFl*(.55+.6*uA);float sh=1.;/* 薪の影が、地面でかすかにゆれる */sh-=.22*ss(160.,420.,r)*vn(vec2(atan(d.y,d.x)*4.+.5*sin(uT*2.3),uT*1.7));
  vec3 c=p*(vec3(.36,.30,.28)*uG.x+vec3(2.35,1.42,.70)*uG.y*li*sh*(1.-.55*hot));
  /* 炎 */
  vec2 f=(u-uBx.xy)/uBx.zw;f.y=1.-f.y;if(uF>.5&&f.x>0.&&f.x<1.&&f.y>0.&&f.y<1.){float ed=ss(0.,.08,f.x)*ss(1.,.92,f.x)*ss(1.,.80,f.y);vec2 h=texture(uH,f).xy;float hh=h.x*ed;
    /* 手前の薪は、炎の前にある */
    float lg=max(seg(q,vec2(352.,654.),vec2(232.,985.),40.,56.),seg(q,vec2(418.,724.),vec2(498.,1000.),32.,44.));float back=max(seg(q,vec2(330.,590.),vec2(118.,898.),30.,46.),seg(q,vec2(414.,600.),vec2(648.,900.),36.,40.));float oc=1.-.985*lg*ss(600.,720.,q.y);oc*=1.-.40*back*(1.-lg)*ss(620.,800.,q.y);
    float de=ss(.03,.40,hh);vec3 fc=heat(hh)*de*oc;c=c*(1.-.45*de*oc)+fc*.86;
    c+=vec3(.060,.050,.045)*h.y*.05*ed*(1.-de);}
  /* 炎のまわりの、空気の明るみ */
  c+=vec3(1.,.36,.09)*exp(-length((q-uL.zw)/vec2(1.,1.55))/118.)*.21*uFl*(.5+.6*uA);
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.5;c=aces(c*.96);o=vec4(pow(max(c,0.),vec3(1./2.12))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* 火の粉：舞い上がる小さな点 */
const SPK_VS=`#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec4 a;layout(location=2) in vec4 b;uniform vec2 uWH;out vec2 q;flat out vec4 c;void main(){q=p;c=b;vec2 d=a.zw;float L=length(d);vec2 t=L>.01?d/L:vec2(0.,1.),n=vec2(-t.y,t.x);vec2 s=(a.xy+n*p.x*b.w*2.6+t*p.y*(b.w*2.6+L*.018))/uWH;gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.);}`;
const SPK_FS=`in vec2 q;flat in vec4 c;out vec4 o;void main(){float d=length(q);float a=exp(-d*d*9.)*1.2+.22*exp(-d*3.2);a*=ss(1.,.7,d);o=vec4(c.rgb*a,0.);}`;
/* 粒の炎の1粒（いままでの光の粒と同じ、まん中が明るくふちが消える形） */
const FPT_FS=`in vec2 q;flat in vec4 c;out vec4 o;void main(){float d=length(q);float a=d<.2?mix(1.,.7,d/.2):d<.5?mix(.7,.16,(d-.2)/.3):mix(.16,0.,sat((d-.5)/.5));o=vec4(c.rgb*a,0.);}`;
SC.fire={draw(x,w,h,dpr,t,dt,o){const pq=prog('fht',FHT),pc=prog('fcmp',FCMP),ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']),rv=/^R[1-6]$/.test(opt.fire)?opt.fire:null,im=tex(rv?'fire'+rv+'.webp':'fire.webp');if(!pq||!pc||!ps||!im)return false;
  const A=clamp((o.a==null?.55:o.a),0,1),AA=A/.55,B=opt.fire==='B'&&HF;blend(null);
  const H_=[fbo('fh0',256,344,{hf:1}),fbo('fh1',256,344,{hf:1})];if(B){this.h|=0;const step=k=>{to(H_[1-this.h]);use(pq,{uQ:H_[this.h],uT:t-k/60,uDt:1/60,uA:AA});quad();this.h=1-this.h};if(H_[0].fresh){H_[0].fresh=false;for(let i=70;i>0;i--)step(i)}this.ac=(this.ac||0)+min(dt,.05);let n=0;while(this.ac>=1/60&&n<3){this.ac-=1/60;step(this.ac*60);n++}if(this.ac>.1)this.ac=0}
  const q=qual('fire',dt,PHONE?1.7:min(dpr,2),1),W=w*q|0,H=h*q|0,T=cover(im.w,im.h,w,h),fk=flick(t*.8),fl=.92+(fk.f-1)*1.15;
  to(null,W,H);use(pc,{uP:im,uH:H_[this.h|0],uC:T,uBx:[.05,.100,.90,.640],uRes:[W,H],uT:t,uFl:fl,uA:AA,uF:B?1:0,uL:rv?[392,1004,390,850]:[378,900,378,760],uG:rv?[1.75,.40]:[1,1]});quad();
  /* 火の粉 */
  const E=this.e||(this.e=[]),k=w/390,cx=((rv?.515:.5)-T[2])/T[0]*w,cy=(.60-T[3])/T[1]*h;if(R()<dt*5.5*AA&&E.length<60){const big=R()<.12;E.push({x:cx+(R()-.5)*70*k,y:cy+(R()-.3)*50*k,vx:(R()-.5)*26*k,vy:-(46+R()*88)*k,l:0,L:1.4+R()*2.9,s:(big?1.25:.62)+R()*.45,p:R()*9})}
  const I=this.i||(this.i=new Float32Array(80*8));let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.l+=dt;if(e.l>e.L){E.splice(i,1);continue}const a=e.l/e.L;e.vx+=((sin(t*1.7+e.p)+sin(t*3.1+e.p*2.3+e.y*.02)*.8)*34*k-e.vx*.7)*dt;e.vy+=(-20*k-e.vy*.42)*dt;e.x+=e.vx*dt;e.y+=e.vy*dt;const b=(1-a)*(1-a)*(.55+.45*sin(t*11+e.p*7))*1.5;I.set([e.x,e.y,e.vx,e.vy,1.5*b,mix(.75,.22,a)*b,mix(.24,.02,a)*b,e.s*k],n*8);n++}
  blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);
  /* A：光の粒の炎。湧く所は薪のすき間、量と速さはいままでと同じ */
  if(!B){const Q=this.q||(this.q=[]),J=this.j||(this.j=new Float32Array(1500*8)),sc=min(w*.9,h*.55)*.98*(.45+.55*AA),by=((rv?.668:.672)-T[3])/T[1]*h,F1=[[1.,.784,.431],[1.,.667,.275],[.980,.471,.157],[.863,.275,.078],[.549,.118,.039]];
    const m=min(40,Math.round(dt*(rv?460:560)*AA+R()-.5));for(let i=0;i<m&&Q.length<1500;i++){const u=(R()+R()+R())/3-.5;Q.push(rv?{x:cx+u*sc*.46,y:by+sc*.02,vx:-u*sc*.17+(R()-.5)*sc*.02,vy:-(sc*(.5+R()*.45))*(.75+.25*AA),l:0,L:(.95+R()*.7)*(.55+.45*AA),s:sc*(.08+R()*.08)}:{x:cx+u*sc*.66,y:by-R()*sc*.16,vx:-u*sc*.20+(R()-.5)*sc*.05,vy:-(sc*(.62+R()*.62))*(.75+.25*AA),l:0,L:(.95+R()*.7)*(.55+.45*AA),s:sc*(.08+R()*.085)})}
    let c=0;for(let i=Q.length-1;i>=0;i--){const p=Q[i];p.l+=dt;if(p.l>=p.L){Q[i]=Q[Q.length-1];Q.pop();continue}const a=p.l/p.L;p.vx+=(cx-p.x)*dt*.8+sin(t*1.6+p.y*.02)*sc*.004;p.x+=p.vx*dt;p.y+=p.vy*dt*(1-a*.3);const g0=min(4,a*5),i0=floor(g0),i1=min(4,i0+1),fr=g0-i0,sz=p.s*(.75+.5*min(1,a*4))*(1-a*.75),al=min(1,a*4)*(1-a)*(rv?.25:.15),C0=F1[i0],C1=F1[i1];J.set([p.x,p.y,0,0,mix(C0[0],C1[0],fr)*al,mix(C0[1],C1[1],fr)*al,mix(C0[2],C1[2],fr)*al,sz/2.6],c*8);c++}
    const pp=prog('fpt',FPT_FS,SPK_VS,['p','a','b']);if(pp){use(pp,{uWH:[w,h]});instDraw(pp,J,c)}}
  blend(null);return out(x,W,H,w,h)}};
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
/* ---------- 準備中だった6シーンの作り直し（2026-12-25） ----------
   どれも土台は写真（Geminiで作った素材）。動く所だけを計算する
   ・水は、写真の水面を流れの向きへ送る（2枚を交互に重ねるので継ぎ目が出ない）＋さざ波＋きらめき
   ・マスク（_m.webp）：赤=水 緑=ゆれる物（草・カーテン） 青=空（星のまたたき・雲）
   ・炎は、焚き火と同じ光の粒。まわりの明るさも炎に合わせてゆれる */
const LIVE_FS=`in vec2 v;uniform sampler2D uP,uM;uniform vec4 uC,uFire,uWat,uWg,uSky,uMet,uFog;uniform vec3 uGc,uFc;uniform vec2 uRes,uSw;uniform float uT,uFl,uExp,uMk,uHasM,uEmb,uVg;out vec4 o;
vec3 P(vec2 u){vec3 c=texture(uP,u).rgb;return c*c;}
float lm(vec3 c){return dot(c,vec3(.3,.59,.11));}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec3 m=uHasM>.5?texture(uM,u).rgb:vec3(0.);vec2 q=u;
  /* ゆれる物：下へいくほど大きく、ゆっくり */
  q.x+=uSw.x*m.g*(sin(uT*uSw.y+u.y*9.+3.*vn(vec2(u.y*3.,uT*.21)))+.45*sin(uT*uSw.y*2.3+u.y*21.+u.x*5.));
  /* 雲：ゆっくり形を変えながら流れる */
  q+=m.b*(vec2(sin(uT*uSky.z)*uSky.y,0.)+uSky.w*(vec2(fbm3(u*4.+vec2(uT*.010,0.)),fbm3(u*4.+vec2(7.,-uT*.012)))-.44));
  vec3 c;float wm=m.r;
  if(wm>.01&&uWat.z+uWat.w>0.){vec2 w=u*vec2(60.,110.)*uWg.y;
    vec2 rp=vec2(vn(w*vec2(.5,.34)+vec2(uT*.22,uT*.55))-.5,vn(w*vec2(.42,.4)+vec2(5.-uT*.18,uT*.62))-.5)+.5*vec2(vn(w*1.3+vec2(-uT*.4,uT*1.1))-.5,vn(w*1.1+vec2(uT*.35,uT*1.2))-.5);
    vec2 r=rp*uWat.w*wm;float ph=uT/uWg.x+vn(u*vec2(5.,7.))*.9,a=fract(ph),b=fract(ph+.5),wa=1.-abs(2.*a-1.);vec2 dr=uWat.xy*uWat.z*wm;
    vec3 A=P(q+r-dr*(a-.5)),B=P(q+r-dr*(b-.5));c=mix(B,A,ss(0.,1.,wa));
    /* きらめき：写真で明るい所ほど、よく光る */
    vec2 gp=u*vec2(420.,900.)*uWg.w;float gl=vn(gp+uWat.xy*uT*2.6)*vn(gp*vec2(.62,1.43)+vec2(9.,0.)+uWat.xy*uT*1.9);gl=ss(uWg.z,uWg.z+.22,gl);
    float g2=vn(gp*2.2+vec2(4.,uT*4.2));c+=uGc*gl*(.4+.9*g2)*wm*ss(.03,.38,lm(c));}
  else c=P(q);
  /* 星のまたたき：明るい点だけが、1つずつ強くなったり弱くなったり */
  if(uSky.x>0.){float st=ss(.045,.30,lm(c)-lm(textureLod(uP,q,3.).rgb*textureLod(uP,q,3.).rgb));float tw=.50+1.0*vn(u*vec2(210.,373.)+vec2(uT*1.9,-uT*1.4))*(.6+.8*vn(u*vec2(97.,171.)+vec2(-uT*.9,uT*.7)));c*=mix(1.,tw,st*m.b*uSky.x);}
  /* 流れ星：頭が明るく、尾がすっと消える */
  if(uMk>0.){vec2 a=uMet.xy,b=uMet.zw,d=b-a;float k=clamp(uMk,0.,1.),hk=k*1.2,tk=max(0.,hk-.20);vec2 h=a+d*hk,tl=a+d*tk,e=h-tl;vec2 pa=(u-tl)*vec2(.5625,1.),ea=e*vec2(.5625,1.);float tt=clamp(dot(pa,ea)/max(dot(ea,ea),1e-6),0.,1.);float ds=length(pa-ea*tt);
    float br=ss(0.,.05,k);/* 途中で消えない：画面の外へ出るまで光ったまま */c+=vec3(.86,.93,1.)*br*(exp(-ds*ds*8000000.)*pow(tt,1.6)*1.7+exp(-ds*ds*1800000.)*pow(tt,3.)*.16+exp(-dot(pa-ea,pa-ea)*4500000.)*1.3)*ss(.0,.25,m.b+step(u.y,.60));}
  /* もや */
  if(uFog.z>0.){float bd=exp(-pow((u.y-uFog.x)/uFog.y,2.));float f=fbm(u*vec2(3.,9.)+vec2(uT*uFog.w,uT*uFog.w*.3));c=mix(c,uFc,uFog.z*bd*ss(.35,.75,f));}
  /* 炎の明かり：近いほど強くゆれる。おき火は息をするように */
  if(uFire.w>0.){float d=length((u-uFire.xy)*vec2(.5625,1.))/uFire.z,li=1./(1.+d*d*d);c*=1.+uFire.w*li*(uFl-1.)*1.6;c+=vec3(1.,.42,.10)*li*li*.012*uFire.w*uFl*(1.-uEmb*.5);
    float hot=ss(.06,.36,c.r-1.35*max(c.g,c.b));vec2 hq=u*vec2(756.,1344.);float br=.70+.75*vn(hq*.016+vec2(uT*.22,-uT*.13))+.28*(vn(hq*.07+vec2(0.,uT*.5))-.5);c=mix(c,c*vec3(1.7,1.5,1.05)*br,hot*uEmb*ss(1.8,.6,d));}
  c*=uExp;vec2 vg=s-.5;c*=1.-dot(vg,vg)*uVg;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
const LIVE_WAT=LIVE_FS.slice(LIVE_FS.indexOf('if(wm>.01&&'),LIVE_FS.indexOf('else c=P(q);')+12);
/* 川の動き（12/25 作り直し）：岩をよけて流れる向きの地図（_f）にそって動かす
   ・底の石が見える所は写真を動かさず、水面のゆらぎと光だけが流れる ・白い泡と波だけが、流れの向きへ短く送られる（3枚を順に重ねて、つなぎ目を消す） */
const RIV_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM,uF2;uniform vec4 uR;').replace('q+=m.b*(','q+=0.*(').replace(LIVE_WAT,`if(wm>.01){vec3 fm=texture(uF2,u).rgb;vec2 dn=fm.rg*2.-1.;dn/=max(length(dn),.2);vec2 D=dn*vec2(1.7778,1.)*fm.b*uR.x,pq=u*vec2(756.,1344.),pd=D*vec2(756.,1344.);
    float jt=vn(u*vec2(9.,13.))*.8,sn=0.,n1=0.;vec3 A=vec3(0.);vec2 wv=vec2(0.);
    for(int i=0;i<3;i++){float ph=uT/uR.y+jt+float(i)/3.,f=fract(ph),k=floor(ph),w=(1.-abs(2.*f-1.))/1.5;vec2 ofs=vec2(H4(vec2(k*3.1+float(i),7.)).xy)*40.;
      A+=w*P(q-D*(f-.5)*uR.y*uR.z);
      /* 流れの向きに細長い、水面のすじ */
      vec2 g=pq-pd*(f-.5)*uR.y;float a=0.;for(int s=0;s<4;s++){a+=vn((g+dn*(float(s)-1.5)*7.)*.115+ofs);}n1+=w*a*.25;wv+=w*(vec2(vn(g*.06+ofs),vn(g*.06+ofs.yx+9.))-.5);}
    vec3 B=P(q+wv*vec2(.0052,.0036)*(.4+fm.b));c=mix(B,A,m.b*step(.01,uR.z));
    /* すじの山が明るく、谷が暗い。きらめきは、写真でもともと光っている所だけ */
    float st=(n1-.5)*2.;float L0=lm(c);c*=1.+st*.62*wm*(.35+.65*ss(.01,.10,L0))*(1.-.6*m.b);float gl=ss(.56,.80,n1)*ss(.45,.75,vn(pq*.21+vec2(0.,uT*3.1)));c+=vec3(.50,.60,.76)*gl*uR.w*wm*ss(.02,.16,L0);
    c=mix(P(q),c,wm);}
  else c=P(q);`);
function live(k,Q,x,w,h,dpr,t,dt,U){const p=prog(Q.fs?Q.fs[0]:'live',Q.fs?Q.fs[1]:LIVE_FS),im=tex(Q.im+'.webp'),mk=Q.m?tex((Q.mk||Q.im+'_m')+'.webp'):null;if(!p||!im||(Q.m&&!mk))return null;const q=qual(k,dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0,T=cover(im.w,im.h,w,h,Q.fx,Q.fy);
  to(null,W,H);blend(null);use(p,Object.assign({uP:im,uM:mk||noiseTex(),uHasM:mk?1:0,uC:T,uRes:[W,H],uT:t,uFl:1,uExp:Q.ex||1,uMk:0,uEmb:0,uVg:Q.vg==null?.4:Q.vg,uFire:[0,0,1,0],uWat:Q.wat||[0,0,0,0],uWg:Q.wg||[6,1,.3,1],uGc:Q.gc||[0,0,0],uSky:Q.sky||[0,0,0,0],uMet:[0,0,0,0],uFog:Q.fog||[0,0,0,0],uFc:Q.fc||[0,0,0],uSw:Q.sw||[0,0]},U||{}));quad();
  return {W,H,T,X:u=>(u-T[2])/T[0]*w,Y:u=>(u-T[3])/T[1]*h,ih:h/T[1]}}
/* 光の粒の炎（焚き火と同じ描き方）。cx,by：根もと sc：大きさ */
function fpart(S,key,cx,by,sc,AA,t,dt,w,h,wd,rt){const Q=S[key]||(S[key]=[]),J=S[key+'j']||(S[key+'j']=new Float32Array(900*8)),F1=[[1.,.784,.431],[1.,.667,.275],[.980,.471,.157],[.863,.275,.078],[.549,.118,.039]];wd=wd||.46;
  const m=min(30,Math.round(dt*(rt||380)*AA+R()-.5));for(let i=0;i<m&&Q.length<900;i++){const u=(R()+R()+R())/3-.5;Q.push({x:cx+u*sc*wd,y:by+sc*.02-(rt?R()*sc*.16*(1-abs(u)*1.4):0),vx:-u*sc*.17+(R()-.5)*sc*.02,vy:-(sc*(.5+R()*.45))*(.75+.25*AA),l:0,L:(.95+R()*.7)*(.55+.45*AA),s:sc*(.08+R()*.08)})}
  let c=0;for(let i=Q.length-1;i>=0;i--){const p=Q[i];p.l+=dt;if(p.l>=p.L){Q[i]=Q[Q.length-1];Q.pop();continue}const a=p.l/p.L;p.vx+=(cx-p.x)*dt*.8+sin(t*1.6+p.y*.02)*sc*.004;p.x+=p.vx*dt;p.y+=p.vy*dt*(1-a*.3);const g0=min(4,a*5),i0=floor(g0),i1=min(4,i0+1),fr=g0-i0,sz=p.s*(.75+.5*min(1,a*4))*(1-a*.75),al=min(1,a*4)*(1-a)*.28,C0=F1[i0],C1=F1[i1];J.set([p.x,p.y,0,0,mix(C0[0],C1[0],fr)*al,mix(C0[1],C1[1],fr)*al,mix(C0[2],C1[2],fr)*al,sz/2.6],c*8);c++}
  const pp=prog('fpt',FPT_FS,SPK_VS,['p','a','b']);if(pp){blend('add');use(pp,{uWH:[w,h]});instDraw(pp,J,c);blend(null)}}
/* 火の粉 */
function sparks(S,key,cx,cy,k,AA,t,dt,w,h,rate){const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(!ps)return;const E=S[key]||(S[key]=[]),I=S[key+'i']||(S[key+'i']=new Float32Array(60*8));if(R()<dt*rate*AA&&E.length<50){const big=R()<.12;E.push({x:cx+(R()-.5)*60*k,y:cy+(R()-.3)*40*k,vx:(R()-.5)*26*k,vy:-(40+R()*80)*k,l:0,L:1.2+R()*2.6,s:(big?1.2:.6)+R()*.4,p:R()*9})}
  let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.l+=dt;if(e.l>e.L){E.splice(i,1);continue}const a=e.l/e.L;e.vx+=((sin(t*1.7+e.p)+sin(t*3.1+e.p*2.3+e.y*.02)*.8)*34*k-e.vx*.7)*dt;e.vy+=(-20*k-e.vy*.42)*dt;e.x+=e.vx*dt;e.y+=e.vy*dt;const b=(1-a)*(1-a)*(.55+.45*sin(t*11+e.p*7))*1.5;I.set([e.x,e.y,e.vx,e.vy,1.5*b,mix(.75,.22,a)*b,mix(.24,.02,a)*b,e.s*k],n*8);n++}
  blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);blend(null)}
/* ホタル：ゆっくりただよい、息をするように光る */
function flies(S,L,box,n,t,dt,w,h){const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(!ps)return;const F=S.fl||(S.fl=Array.from({length:n},()=>({x:R(),y:R(),p:R()*9,f:.25+R()*.3,a:R()*TAU,s:.9+R()*.6}))),I=S.fli||(S.fli=new Float32Array(n*8)),k=w/390;let c=0;
  for(const f of F){f.a+=(vn1(t*.11+f.p*3)-.5)*dt*2.2;f.x+=cos(f.a)*dt*.012;f.y+=sin(f.a)*dt*.008+sin(t*.5+f.p)*dt*.004;if(f.x<0||f.x>1)f.a=PI-f.a;if(f.y<0||f.y>1)f.a=-f.a;f.x=clamp(f.x,0,1);f.y=clamp(f.y,0,1);
    const b=pow(max(0,sin(t*f.f+f.p)),3)*1.25;if(b<.01)continue;I.set([L.X(mix(box[0],box[2],f.x)),L.Y(mix(box[1],box[3],f.y)),0,0,.62*b,.95*b,.30*b,f.s*1.5*k],c*8);c++}
  blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,c);blend(null)}
function vn1(x){const i=floor(x),f=x-i,s=f*f*(3-2*f),q=z=>{const y=sin(z*127.1)*43758.5453;return y-floor(y)};return mix(q(i),q(i+1),s)}

/* ===== 流れ星：天の川の湖 ===== */
SC.meteor={draw(x,w,h,dpr,t,dt,o){const S=this;if(S.nx==null){S.nx=t+2.5;S.mk=0}
  if(!S.on&&t>=S.nx){/* 空の端から端まで、まっすぐ突っきる（写真の上で、画面の外から外へ） */S.on=1;S.t0=t;const rt=R()<.5,top=R()<.45,y0=top?-.04:.02+R()*.30,x0=top?.1+R()*.8:(rt?1.12:-.12),x1=rt?-.12:1.12,y1=Math.min(.60,Math.max(y0+.10,.18+R()*.42));S.me=[x0,y0,top?(x0<.5?1.12:-.12):x1,y1];S.du=1.5+R()*.8}
  if(S.on){S.mk=(t-S.t0)/S.du;if(S.mk>=1){S.on=0;S.mk=0;S.nx=t+4+R()*9}}
  const L=live('meteor',{im:'meteor',m:1,wat:[0,1,.0,.0030],wg:[7,1.4,.50,1.5],gc:[.22,.27,.36],sky:[1,0,0,0],sw:[.0022,.7],vg:.35},x,w,h,dpr,t,dt,{uMet:S.me||[0,0,0,0],uMk:S.on?max(S.mk,.001):0});if(!L)return false;return out(x,L.W,L.H,w,h)}};
/* ===== 暖炉 ===== */
/* A 石づくり（12/25朝） B れんが C まきストーブ D 大きな石（ひくい目線）  f:炎の根もと fire:明かりの中心 s:大きさ wd:幅 */
const HRT={A:{im:'hearth',ex:.92,vg:.55,fy:.62,li:[.497,.655,.34],fl:[[.497,.628,.150,.70]]},B:{im:'hearthB',ex:1.25,vg:.5,fy:.62,li:[.508,.70,.34],fl:[[.53,.632,.150,.8],[.45,.655,.115,.8],[.61,.655,.105,.8]]},C:{im:'hearthC',ex:1.1,vg:.5,fy:.62,li:[.5,.66,.28],fl:[[.50,.642,.095,1.1],[.40,.655,.075,1.1],[.60,.650,.080,1.1]]},D:{im:'hearthD',ex:.92,vg:.5,fy:.55,li:[.49,.635,.36],fl:[[.47,.612,.185,.8],[.36,.625,.130,.8],[.60,.618,.140,.8]]}};
SC.hearth={draw(x,w,h,dpr,t,dt,o){const S=this,Q=HRT[opt.hearth]||HRT.A,A=clamp((o.a==null?.55:o.a),0,1),AA=A/.55,fk=flick(t*.8),fl=.92+(fk.f-1)*1.15;if(S.v!==Q){S.v=Q;S.q0=S.q1=S.q2=S.e=null}
  const L=live('hearth',Q,x,w,h,dpr,t,dt,{uFire:[Q.li[0],Q.li[1],Q.li[2],.62*(.5+.5*AA)],uFl:fl,uEmb:1});if(!L)return false;
  Q.fl.forEach((f,i)=>fpart(S,'q'+i,L.X(f[0])+sin(t*(.7+i*.23)+i*2)*L.ih*.004,L.Y(f[1]),L.ih*f[2]*(Q.fl.length>1?1.22:1)*(.6+.4*AA)*(1+.13*sin(t*(.9+i*.31)+i*4)),AA,t,dt,w,h,f[3],Q.fl.length>1?240:380));sparks(S,'e',L.X(Q.fl[0][0]),L.Y(Q.fl[0][1]),w/390*.7,AA,t,dt,w,h,1.6);return out(x,L.W,L.H,w,h)}};
/* ===== 川辺の焚き火 ===== */
/* 川の動きの案 A さらさら（泡もすじも流れる） B きらめき（写真は動かさず、光だけが流れる） C ゆったり / O 前の動き */
const RVM={A:[.024,.95,1,1],B:[.026,1.0,0,1.3],C:[.011,1.7,1,.7]};
SC.riverfire={draw(x,w,h,dpr,t,dt,o){const S=this,Rv=RVM[opt.riverfire],ff=Rv?tex('riverfire_f.webp'):null,A=clamp((o.a==null?.55:o.a),0,1),AA=A/.55,fk=flick(t*.8),fl=.92+(fk.f-1)*1.15;
  if(Rv&&!ff)return false;const L=live('riverfire',{im:'riverfire',m:1,mk:Rv?'riverfire2_m':0,fs:Rv?['riv',RIV_FS]:0,wat:[-.42,.91,.026,.0040],wg:[3.4,1.6,.42,1.3],gc:[.30,.36,.46],sw:[.0016,.9],fog:[.385,.05,.20,.018],fc:[.05,.075,.10],vg:.45},x,w,h,dpr,t,dt,Object.assign({uFire:[.708,.735,.20,.55*(.5+.5*AA)],uFl:fl,uEmb:1},Rv?{uF2:ff,uR:Rv}:{}));if(!L)return false;
  flies(S,L,[.04,.30,.62,.60],9,t,dt,w,h);const cx=L.X(.704),by=L.Y(.728),sc=L.ih*.115*(.6+.4*AA);fpart(S,'q',cx,by,sc,AA,t,dt,w,h,.5);sparks(S,'e',cx,L.Y(.70),w/390*.75,AA,t,dt,w,h,2.4);return out(x,L.W,L.H,w,h)}};
/* ===== 海辺の部屋 ===== */
SC.searoom={draw(x,w,h,dpr,t,dt,o){const p3=prog('cflame',CFLM_FS),fk=flick(t*.9),fl=.90+(fk.f-1)*.9;
  const L=live('searoom',{im:'searoom',m:1,wat:[0,1,.010,.0022],wg:[5.5,2.2,.40,2.4],gc:[.55,.64,.80],sky:[0,.012,.021,.010],sw:[.0045,.55],vg:.42},x,w,h,dpr,t,dt,{uFire:[.704,.705,.085,.30],uFl:fl,uEmb:0});if(!L||!p3)return false;
  const W=L.W,H=L.H,ax=(.7045-L.T[2])/L.T[0],ay=(.6935-L.T[3])/L.T[1],fw=.043/L.T[0],/* 太さは前の約2.3倍 */fh=.019*.5625/L.T[1]*2.3;rectDraw(p3,W,H,ax-fw*1.3,ay-fh*1.95,ax+fw*1.3,ay+fh*.45,{uT:t,uFl:fk.f},'over');return out(x,W,H,w,h)}};
/* ===== クジラの海 =====
   水面のゆらぎ・光のすじ・ただよう粒は計算。クジラは写真を切りぬいたもので、ひれと尾をゆっくり動かし、水の色になじませる */
const DEEP_FS=`in vec2 v;uniform sampler2D uP,uW;uniform vec4 uC,uWh;uniform vec2 uRes,uWs;uniform float uT,uWa;out vec4 o;
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;
  /* 水面：上ほど大きくゆらぐ */
  float tp=ss(.42,.0,u.y);vec2 q=u+tp*.014*(vec2(fbm3(u*vec2(7.,11.)+vec2(uT*.16,uT*.10)),fbm3(u*vec2(7.,11.)+vec2(5.-uT*.13,uT*.12)))-.44);vec3 c=texture(uP,q).rgb;c*=c;
  /* クジラ */
  vec2 w=(u-uWh.xy)*vec2(.5625,1.);float cs=cos(uWh.w),sn=sin(uWh.w);w=vec2(cs*w.x+sn*w.y,-sn*w.x+cs*w.y)/uWh.z;
  if(abs(w.x)<.62&&abs(w.y)<.62){vec2 l=w;float ax=abs(l.x);
    /* 胸びれ：付け根から先へ、ゆっくり上下（奥行きの動きを、たたむ形で見せる） */
    float fn=ss(.16,.50,ax)*ss(.30,-.05,l.y)*ss(-.20,.02,l.y);float fp=sin(uT*.55);l.x=sign(l.x)*(ax+fn*(ax-.16)*.10*fp);l.y+=fn*(ax-.16)*.20*fp;
    /* 尾：左右にゆっくり、S字に */
    float tl=ss(-.05,-.50,l.y);l.x+=tl*tl*.045*sin(uT*.8+l.y*5.);
    vec2 tu=l*vec2(uWs.x,1.)+.5;vec4 k=texture(uW,tu);float a=k.a*step(0.,tu.x)*step(tu.x,1.)*step(0.,tu.y)*step(tu.y,1.);
    if(a>.003){vec3 wc=k.rgb/max(k.a,.001);wc*=wc;/* 下から見上げているので、ほとんど影。腹のもようが、まわりの水の色でかすかに見えるだけ */float lw=dot(wc,vec3(.3,.59,.11));vec3 bg=c;vec3 dp=textureLod(uP,q,5.).rgb;dp*=dp;wc=dp*(.10+.55*lw)+vec3(.0,.006,.012);float cau=fbm3(l*9.+vec2(uT*.2,uT*.13));wc*=.85+.3*cau;
      /* ふちは水にとける */float ed=ss(.0,.75,a);c=mix(bg,mix(wc,bg,uWs.y),ed*uWa);}}
  /* 光のすじ：太陽から放射状に、ゆっくり入れかわる */
  vec2 d=(u-vec2(.53,-.10))*vec2(.5625,1.);float an=atan(d.x,d.y),rr=length(d);float ry=vn(vec2(an*26.+uT*.035,uT*.10))*.6+vn(vec2(an*61.-uT*.05,3.+uT*.16))*.4;ry=ss(.42,.86,ry);
  c*=1.+ry*.55*ss(1.25,.15,rr)*ss(.02,.25,rr);c+=vec3(.10,.26,.34)*ry*.10*ss(1.1,.2,rr);
  /* ただよう粒 */
  vec2 p=vec2(s.x*uRes.x/uRes.y,s.y);float pt=0.;for(int L=0;L<3;L++){float l=float(L),sc=22.+l*17.;vec2 g=p*sc+vec2(uT*(.05+.02*l),-uT*(.035+.02*l))+l*17.;vec2 i=floor(g),f=g-i;vec4 r=H4(i+l*31.);pt+=step(.80,r.z)*ss(.085-.02*l,.0,length(f-(.2+.6*r.xy)))*(.25+.75*vn(vec2(uT*.4+r.x*9.,r.y*7.)))*(.5-.12*l);}
  c+=vec3(.55,.80,.95)*pt*.20*(.35+ss(.9,.1,u.y));
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.42;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* U（12/25昼〜の標準）：海の底に寝て、真上を見上げる。水面は、まん中の丸い窓に見える。クジラは、その窓の下を横ぎる */
const DEEPU_FS=DEEP_FS.replace('float tp=ss(.42,.0,u.y);','float rc=length((u-vec2(.5,.5))*vec2(.5625,1.)),tp=ss(.24,.04,rc);')
 .replace('vec2 d=(u-vec2(.53,-.10))*vec2(.5625,1.);float an=atan(d.x,d.y),rr=length(d);float ry=vn(vec2(an*26.+uT*.035,uT*.10))*.6+vn(vec2(an*61.-uT*.05,3.+uT*.16))*.4;','vec2 d=(u-vec2(.5,.5))*vec2(.5625,1.);float rr=length(d);vec2 dq=d/max(rr,.001);float ry=vn(dq*10.+vec2(uT*.05,uT*.09))*.6+vn(dq*23.+vec2(7.-uT*.08,uT*.13))*.4;')
 .replace('ss(1.25,.15,rr)*ss(.02,.25,rr)','ss(.62,.12,rr)*ss(.05,.20,rr)').replace('ss(1.1,.2,rr)','ss(.55,.14,rr)*ss(.03,.16,rr)').replace('(.35+ss(.9,.1,u.y))','(.3+ss(.55,.1,rc))')
 .replace('wc=dp*(.10+.55*lw)+vec3(.0,.006,.012);','wc=dp*(.035+.30*lw)+vec3(.0,.004,.008);/* 逆光なので、ほぼ黒い影 */').replace('void main(){vec2 s=','void main(){float wk=0.;vec2 s=').replace('ed*uWa);}}','ed*uWa);wk=ed*uWa;}}').replace('ry=ss(.42,.86,ry);','ry=ss(.42,.86,ry)*(1.-.6*wk);');
/* W（12/25夜）：アニメふうの海。下から見上げて、大きなクジラの影が ななめに横ぎる。エイの影、小さな魚の群れ、光のすじ。（オリジナルの絵。人は入れない） */
const DEEPW_FS=`in vec2 v;uniform sampler2D uP,uW,uM;uniform vec4 uC,uWh,uMt;uniform vec2 uRes,uWs;uniform float uT,uWa,uMa;out vec4 o;
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;
  /* 水面（上のほう）：ゆらゆら。下へいくほど静か */
  float tp=ss(.58,.0,u.y);vec2 q=u+tp*.013*(vec2(fbm3(u*vec2(6.,10.)+vec2(uT*.15,uT*.09)),fbm3(u*vec2(6.,10.)+vec2(5.-uT*.12,uT*.11)))-.44);vec3 c=texture(uP,q).rgb;c*=c;
  /* 水面のきらめき：明るい所が、ちらちら */
  float lum=dot(c,vec3(.3,.59,.11)),sh=fbm3(u*vec2(9.,16.)+vec2(uT*.35,-uT*.22));c*=1.+tp*ss(.22,.65,lum)*(sh-.45)*1.2;
  /* 深いほうは、もっと暗い紺へ */
  float dp=ss(.28,1.,u.y);c*=mix(vec3(1.),vec3(.34,.46,.70),dp);c=mix(c,vec3(.002,.014,.040),dp*dp*.5);
  vec3 bg=c;float occ=0.;
  /* エイ（影絵）：ひれを、ゆっくり羽ばたく */
  if(uMa>0.){vec2 m=(u-uMt.xy)*vec2(.5625,1.);float cs=cos(uMt.w),sn=sin(uMt.w);m=vec2(cs*m.x+sn*m.y,-sn*m.x+cs*m.y)/uMt.z;
    if(abs(m.x)<.62&&abs(m.y)<.62){float ax=abs(m.x),wg=ss(.06,.42,ax),fp=sin(uT*1.05);m.x=sign(m.x)*ax*(1.+.20*fp*wg);m.y+=wg*ax*.16*fp;
      vec2 tm=m*vec2(1.25,1.)+.5;vec4 k=texture(uM,tm);float a=k.a*step(0.,tm.x)*step(tm.x,1.)*step(0.,tm.y)*step(tm.y,1.);
      if(a>.003){float bl=k.r/max(k.a,.001);vec3 mc=mix(vec3(.004,.020,.042),bg*.30,.25+.25*bl);float e=ss(0.,.8,a)*uMa;c=mix(c,mix(mc,bg,.18),e);occ=max(occ,e);}}}
  /* クジラ（大きな影）：胸びれと尾を、ゆっくり動かす */
  vec2 w=(u-uWh.xy)*vec2(.5625,1.);float cs=cos(uWh.w),sn=sin(uWh.w);w=vec2(cs*w.x+sn*w.y,-sn*w.x+cs*w.y)/uWh.z;
  if(uWa>0.&&abs(w.x)<.62&&abs(w.y)<.62){vec2 l=w;float ax=abs(l.x);
    float fn=ss(.16,.50,ax)*ss(.30,-.05,l.y)*ss(-.20,.02,l.y),fp=sin(uT*.42);l.x=sign(l.x)*(ax+fn*(ax-.16)*.10*fp);l.y+=fn*(ax-.16)*.20*fp;
    float tl=ss(-.05,-.50,l.y);l.x+=tl*tl*.040*sin(uT*.6+l.y*5.);
    vec2 tu=l*vec2(uWs.x,1.)+.5;vec4 k=texture(uW,tu);float a=k.a*step(0.,tu.x)*step(tu.x,1.)*step(0.,tu.y)*step(tu.y,1.);
    if(a>.003){vec3 wc=k.rgb/max(k.a,.001);wc*=wc;float lw=dot(wc,vec3(.3,.59,.11));
      /* ほぼ影。腹のすじが、水の色でかすかに見える。ふちは、まわりの光がまわりこんで少し明るい */
      vec3 sil=vec3(.002,.012,.030)+bg*(.025+.17*lw);float rim=1.-ss(.0,.9,textureLod(uW,tu,3.5).a);sil+=bg*rim*.20;
      float cau=fbm3(l*8.+vec2(uT*.18,uT*.11));sil*=.85+.3*cau;
      float e=ss(.0,.7,a)*uWa;c=mix(c,mix(sil,bg,uWs.y),e);occ=max(occ,e);}}
  /* 光のすじ：水面から、ななめ下へ。ゆっくり入れかわる。生きものの影のところは弱く */
  vec2 d=(u-vec2(.66,-.30))*vec2(.5625,1.);float an=atan(d.x,d.y),rr=length(d);
  float ry=vn(vec2(an*24.+uT*.030,uT*.08))*.6+vn(vec2(an*58.-uT*.045,3.+uT*.13))*.4;ry=ss(.45,.86,ry);
  c+=vec3(.20,.50,.56)*ry*ss(1.55,.30,rr)*ss(.18,.42,rr)*.20*(1.-.75*occ);
  /* ただよう粒 */
  vec2 p=vec2(s.x*uRes.x/uRes.y,s.y);float pt=0.;for(int L=0;L<3;L++){float l=float(L),sc=20.+l*16.;vec2 g=p*sc+vec2(uT*(.05+.02*l),-uT*(.035+.02*l))+l*17.;vec2 i=floor(g),f=g-i;vec4 r=H4(i+l*31.);pt+=step(.80,r.z)*ss(.085-.02*l,.0,length(f-(.2+.6*r.xy)))*(.25+.75*vn(vec2(uT*.4+r.x*9.,r.y*7.)))*(.5-.12*l);}
  c+=vec3(.55,.85,.95)*pt*.16*(.4+ss(.9,.1,u.y));
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.40;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* 小さな魚（影絵）：1ぴきずつ小さな四角に描く。頭は右（進む向きに回す）。尾を左右にふる */
const FSH_VS=`#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec4 a;layout(location=2) in vec4 b;uniform vec2 uWH;out vec2 q;flat out vec4 c;void main(){q=p;c=b;float cs=cos(a.w),sn=sin(a.w);vec2 d=vec2(p.x,p.y*.5)*a.z;vec2 s=(a.xy+vec2(cs*d.x-sn*d.y,sn*d.x+cs*d.y))/uWH;gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.);}`;
const FSH_FS=`in vec2 q;flat in vec4 c;uniform vec3 uCol,uCol2;out vec4 o;void main(){vec2 f=vec2(q.x,q.y*.5);f.y+=sin(c.x+f.x*2.4)*.085*(.95-f.x)*.5;
  float body=1.-length((f-vec2(.20,0.))/vec2(.64,.20)),tl=f.x<-.36?min((-.36-f.x)*.60+.03-abs(f.y),(f.x+.97)*3.):-1.;
  float a=max(ss(0.,.16,body),ss(0.,.06,tl))*c.y;o=vec4(mix(uCol,uCol2,c.z)*a,a);}`;
function fishSchool(I,n0,t,seed,N,sz,T,spread,alpha,w,h){const cyc=floor(t/T),k=(t-cyc*T)/T,r=rng(seed+cyc*131),L=r()<.5,x0=L?-.45:1.45,x1=L?1.45:-.45,y0=.22+r()*.5,y1=.15+r()*.6,cx=.5+(r()-.5)*.3,cy=(y0+y1)/2+(r()-.5)*.45;
  const B=(a,b,c)=>(1-k)*(1-k)*a+2*(1-k)*k*b+k*k*c,D=(a,b,c)=>2*(1-k)*(b-a)+2*k*(c-b),px=B(x0,cx,x1)*w,py=B(y0,cy,y1)*h,ang=atan2(D(y0,cy,y1)*h,D(x0,cx,x1)*w),ca=cos(ang),sa=sin(ang),fr=rng(seed*7+3),sp=spread*h;
  for(let i=0;i<N;i++){const u1=fr(),u2=fr(),u3=fr(),u4=fr(),g=(u1+fr()+fr())/3-.5,lx=g*sp*3.4+sin(t*.55+u3*TAU)*sp*.10,ly=((u2+fr())/2-.5)*sp*1.15+sin(t*.8+u4*TAU)*sp*.09,j=(n0+i)*8;
    I[j]=px+ca*lx-sa*ly;I[j+1]=py+sa*lx+ca*ly;I[j+2]=sz*(.75+.5*u4)*h/844;I[j+3]=ang+sin(t*1.2+u3*9)*.10+(u2-.5)*.10;I[j+4]=t*(7+u4*4)+u3*TAU;I[j+5]=alpha*(.75+.25*u1);I[j+6]=u3*.5;I[j+7]=0}return n0+N}
function deepW(S,x,w,h,dpr,t,dt){const p=prog('deepW',DEEPW_FS),pf=prog('fsh',FSH_FS,FSH_VS,['p','a','b']),im=tex('deepW.webp'),wh=tex('whale.webp',0,null,1),mn=tex('manta.webp',0,null,1);if(!p||!pf||!im||!wh||!mn)return false;
  /* クジラ：画面より大きいくらいの影が、90秒ほどかけて ななめに横ぎる。しばらく間をおいて、別の向きでまた来る */
  if(S.w0==null||t>S.w1){const first=S.w0==null,r=rng((S.wn=(S.wn||0)+1)*7919+29),L=r()<.5,up=r()<.75,sc=.92+r()*.26,yA=up?.95+r()*.25:.05-r()*.25,yB=up?.05-r()*.25:.95+r()*.25,R=.75+sc*.5;
    S.wa=[L?.5-R/.5625*.62:.5+R/.5625*.62,yA+(up?.35:-.35)*sc];S.wb=[L?.5+R/.5625*.62:.5-R/.5625*.62,yB-(up?.35:-.35)*sc];S.wsc=sc;S.w0=first?t-26:t+14+r()*22;S.wd=86+r()*24;S.w1=S.w0+S.wd}
  const k=clamp((t-S.w0)/S.wd,0,1),px=mix(S.wa[0],S.wb[0],k),py=mix(S.wa[1],S.wb[1],k)+.008*sin(t*.19),dx=(S.wb[0]-S.wa[0])*.5625,dy=S.wb[1]-S.wa[1],ang=atan2(dx,-dy)+.04*sin(t*.15);
  /* エイ：上のほうを、50秒ほどで すべるように通る */
  const MT=74,mc=floor((t+31)/MT),mk=((t+31)-mc*MT)/MT,mr=rng(mc*977+5),mL=mr()<.5,my0=.16+mr()*.30,my1=.12+mr()*.38,msc=.17+mr()*.08,mkk=clamp(mk/.72,0,1),mx=mix(mL?-.35:1.35,mL?1.35:-.35,mkk),my=mix(my0,my1,mkk)+.012*sin(t*.5),mang=atan2((mL?1:-1)*1.7*.5625,-(my1-my0))+.06*sin(t*.31);
  const q=qual('deepW',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0;to(null,W,H);blend(null);
  use(p,{uP:im,uW:wh,uM:mn,uC:cover(im.w,im.h,w,h),uRes:[W,H],uT:t,uWh:[px,py,S.wsc,ang],uWs:[wh.h/wh.w,.04],uWa:t<S.w0?0:1,uMt:[mx,my,msc,mang],uMa:mk<.72?1:0});quad();
  /* 魚の群れ：近くの群れ（大きめ）と、遠くの群れ（小さく、うすい） */
  const I=S.fi||(S.fi=new Float32Array(8*200));let n=0;n=fishSchool(I,n,t+9,11,70,7.5,52,.10,.92,w,h);n=fishSchool(I,n,t+31,23,90,3.6,67,.085,.55,w,h);
  blend('over');use(pf,{uWH:[w,h],uCol:[.004,.020,.040],uCol2:[.012,.070,.105]});instDraw(pf,I,n);blend(null);return out(x,W,H,w,h)}
SC.deep={draw(x,w,h,dpr,t,dt){if(opt.deep==='W')return deepW(this,x,w,h,dpr,t,dt);const S=this,UP=opt.deep!=='A',p=UP?prog('deepU',DEEPU_FS):prog('deep',DEEP_FS),im=tex(UP?'deepU.webp':'deep.webp'),wh=tex('whale.webp',0,null,1);if(!p||!im||!wh)return false;
  /* クジラの通り道：70秒ほどかけて画面を横ぎり、しばらく間をおいて、別の向き・大きさでまた来る */
  if(S.t0==null||t>S.t1){const first=S.t0==null,r=rng((S.n=(S.n||0)+1)*7919+13),L=r()<.5,sc=.30+r()*.26,y0=.52+r()*.30,y1=.16+r()*.34;S.a=[L?-.45:1.45,y0];S.b=[L?1.45:-.45,y1];S.sc=sc;if(UP){/* どの向きからでも来て、まん中の光の近くを通る */const an=(L?0:PI)+(r()-.5)*1.7,cx=.5+(r()-.5)*.22,cy=.5+(r()-.5)*.14,R=.80;S.sc=.30+r()*.20;S.a=[cx-cos(an)*R/.5625,cy-sin(an)*R];S.b=[cx+cos(an)*R/.5625,cy+sin(an)*R]}S.t0=first?t-22:t+5+r()*9;S.du=64+r()*22;S.t1=S.t0+S.du}
  const k=clamp((t-S.t0)/S.du,0,1),px=mix(S.a[0],S.b[0],k),py=mix(S.a[1],S.b[1],k)+(UP?.008:.02)*sin(t*.21),dx=(S.b[0]-S.a[0])*.5625,dy=S.b[1]-S.a[1],ang=atan2(dx,-dy)+.05*sin(t*.17);
  const q=qual('deep',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0;to(null,W,H);blend(null);use(p,{uP:im,uW:wh,uC:cover(im.w,im.h,w,h),uRes:[W,H],uT:t,uWh:[px,py,S.sc,ang],uWs:[wh.h/wh.w,UP?.05+(.5-S.sc)*.4:.10+(.56-S.sc)*.75],uWa:t<S.t0?0:1});quad();return out(x,W,H,w,h)}};
/* ===== 夜の電車 =====
   車内は写真。窓の外は、海の写真を「遠くはほとんど動かず、手前ほど速く」流す。ときどき電柱と線路わきの灯りが横ぎる */
const TRAIN_FS=`in vec2 v;uniform sampler2D uP,uS;uniform vec4 uC,uWn;uniform vec2 uRes;uniform float uT,uX,uPole,uLamp;uniform vec3 uTint,uGlow;out vec4 o;
vec3 S(vec2 u){vec3 c=texture(uS,u).rgb;return c*c;}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec4 k=texture(uP,u);vec3 in_=k.rgb/max(k.a,.001);in_*=in_;vec3 c=vec3(0.);
  if(k.a<.995){vec2 g=(u-uWn.xy)/uWn.zw;/* ゆれ：車体が小さく上下する */g.y+=.004*sin(uT*2.1)+.003*(vn(vec2(uT*3.1,2.))-.5);
    float near=pow(clamp((g.y-.60)/.40,0.,1.),1.7),sp=mix(.0035,1.9,near);vec2 cu=vec2(g.x*.62+.19+uX*sp,g.y*.94+.03);
    /* 手前は流れてぶれる */
    float bl=near*.05;vec3 a=vec3(0.);for(int i=0;i<7;i++){float f=(float(i)-3.)/3.;a+=S(cu+vec2(f*bl,0.));}c=a/7.;
    /* 町の灯りは、ちらちらまたたく */
    float tw=.75+.5*vn(vec2(cu.x*300.,uT*2.4));c*=mix(1.,tw,ss(.10,.5,max(c.r-c.b,0.)*6.)*(1.-near));
    /* 海のきらめき */
    float sea=ss(.50,.56,g.y)*(1.-near);vec2 gp=cu*vec2(900.,520.);float gl=vn(gp+vec2(uT*.9,uT*2.2))*vn(gp*vec2(.6,1.4)+vec2(7.,uT*1.6));c+=vec3(.75,.84,1.)*ss(.34,.56,gl)*sea*ss(.006,.07,dot(c,vec3(.33)))*.9;
    c*=1.35;
    /* 電柱：近いので、ぼけた黒い帯が一瞬で通る */
    float px=1.25-uPole*1.5;c*=1.-.86*ss(.085,.0,abs(g.x-px))*step(0.,uPole);
    /* 線路わきの灯り */
    float lx=1.3-uLamp*1.6;float ld=length((g-vec2(lx,.60))*vec2(1.,1.6));c+=vec3(1.,.72,.40)*(exp(-ld*ld*40.)*.9+exp(-ld*7.)*.10)*step(0.,uLamp);
    /* ガラス：車内の明かりがうっすら映る・ふちの汚れ */
    vec2 e=min(g,1.-g);c+=uTint*vec3(.10,.10,.10)*(.35+.65*ss(.0,.9,g.y))*(.8+.4*vn(g*vec2(3.,2.)));c*=.90+.10*ss(0.,.06,min(e.x,e.y));}
  /* 車内：夜の暗さに。灯りが通ると、窓のまわりがかすかに明るむ */
  float lampI=step(0.,uLamp)*exp(-pow((uLamp-.5)*2.6,2.));vec3 it=in_*uTint*(1.+.03*sin(uT*.9)+.45*lampI*ss(.9,.2,length((u-vec2(.5,.47))*vec2(1.,.8))));/* 暗い所に、ほんのり色をのせる（夜の空気の色） */it+=uGlow*(1.-ss(0.,.25,dot(it,vec3(.33))))*(.6+.4*s.y);
  c=mix(c,it,k.a);vec2 vg=s-.5;c*=1.-dot(vg,vg)*.6;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* 車内の候補：A 古い緑の座席（12/24） B 木の窓わくと紺の座席（あたたかい灯り） C 通勤電車（青い夜の色） D 特急の窓ぎわ（読書灯とコーヒー） */
const TRN={A:{f:'trainin',wn:[.168,.308,.662,.321],ti:[.44,.40,.30],gl:[0,0,0],fy:.42},B:{f:'trainB',wn:[.083,.216,.691,.342],ti:[.62,.50,.36],gl:[.010,.004,.0],fy:.40},C:{f:'trainC',wn:[.209,.331,.745,.213],ti:[.40,.50,.66],gl:[.012,.002,.016],fy:.45},D:{f:'trainD',wn:[.115,.295,.664,.317],ti:[.60,.60,.70],gl:[.002,.004,.014],fy:.42}};
SC.train={draw(x,w,h,dpr,t,dt){const S=this,Q=TRN[opt.train]||TRN.A,p=prog('train',TRAIN_FS),im=tex(Q.f+'.webp',0,null,1),sc=tex('coast.webp',2);if(!p||!im||!sc)return false;
  if(S.x==null){S.x=0;S.pn=t+1.2;S.ln=t+6;S.pp=-1;S.lp=-1}S.x+=dt*.020;
  if(S.pp<0&&t>=S.pn){S.pp=0}if(S.pp>=0){S.pp+=dt/.34;if(S.pp>1){S.pp=-1;S.pn=t+1.5+R()*.5+(R()<.15?2.5:0)}}
  if(S.lp<0&&t>=S.ln){S.lp=0}if(S.lp>=0){S.lp+=dt/.9;if(S.lp>1){S.lp=-1;S.ln=t+7+R()*12}}
  const q=qual('train',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0;to(null,W,H);blend(null);use(p,{uP:im,uS:sc,uC:cover(im.w,im.h,w,h,.5,Q.fy),uRes:[W,H],uT:t,uWn:Q.wn,uX:S.x,uPole:S.pp,uLamp:S.lp,uTint:Q.ti,uGlow:Q.gl});quad();return out(x,W,H,w,h)}};
/* ---------- 新しいシーン（2026-12-26 採用：夜の風鈴の縁側・テントの中のランタン・ししおどしの庭・鍾乳洞） ----------
   土台は写真（Gemini）。動く所だけを計算する（j_live.js の live() を使う） */
/* ===== 夜の風鈴の縁側 =====
   風鈴は、つるしてある所を軸に、ふりこのように小さくゆれる。短冊（たんざく）は、その下でもっと大きくゆれ、ときどき向きが変わって細く見える。
   写真を「回して読む」だけなので、うしろの夜空はそのまま。uPd＝[軸x,軸y,風鈴の角度,短冊の角度] uP2＝[短冊の軸x,軸y,細く見える割合,0] */
const ENG_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uPd,uP2;').replace('  vec3 c;float wm=m.r;',`  {vec2 px=vec2(756.,1344.);float hw=mix(.014,.080,ss(.168,.196,u.y)),k1=(1.-ss(hw*.62,hw,abs(u.x-uPd.x)))*ss(.430,.398,u.y);
    if(k1>0.){float a1=uPd.z*k1;vec2 d=(q-uPd.xy)*px;q=uPd.xy+vec2(cos(a1)*d.x-sin(a1)*d.y,sin(a1)*d.x+cos(a1)*d.y)/px;
      float k2=k1*ss(.284,.298,q.y),a2=uPd.w*k2;d=(q-uP2.xy)*px;d=vec2(cos(a2)*d.x-sin(a2)*d.y,sin(a2)*d.x+cos(a2)*d.y);d.x/=mix(1.,uP2.z,k2);q=uP2.xy+d/px;}}
  vec3 c;float wm=m.r;`);
/* 雨・雪（バリエーション用）：写真の上に、細い雨のすじ／小さい雪の粒を重ねる。uWx＝[1=雨 2=雪, 強さ, ななめに流れる量, 1=全面（0ならマスクの赤い所だけ）] */
const WX_FN=`uniform vec4 uWx;
float rainL(vec2 p,float sc,float sp,float sd){p.x+=p.y*uWx.z;float cx=floor(p.x*sc);vec4 hc=H4(vec2(cx,sd));float gy=p.y*sc*.11-uT*sp*(.8+.4*hc.y)+hc.x*9.,f=fract(gy);vec4 h=H4(vec2(cx,floor(gy))+sd*17.);float fx=fract(p.x*sc);
  return step(h.z,.55)*(1.-ss(0.,.09,abs(fx-.2-.6*h.x)))*ss(0.,.2,f)*(1.-ss(.3,.62,f))*(.45+.55*h.w);}
float snowL(vec2 p,float sc,float sp,float sd){vec2 g=p*sc;g.y-=uT*sp;g.x+=uWx.z*g.y+sin(uT*.5+g.y*1.1+sd)*.22;vec2 id=floor(g),f=g-id;vec4 h=H4(id+sd*31.);float r=.045+.065*h.z;return step(h.w,.62)*(1.-ss(r*.35,r,length(f-(.22+.56*h.xy))))*(.45+.55*h.z);}
`,WX_MAIN=`  if(uWx.x>.5){vec2 wp=u*vec2(7.56,13.44);float ar=mix(m.r,1.,uWx.w),wk=0.;
    if(uWx.x<1.5)wk=rainL(wp,7.,9.,1.)+.6*rainL(wp+3.3,11.,7.,2.);else wk=snowL(wp,2.6,1.8,1.)+.7*snowL(wp+1.7,4.4,1.6,2.)+.5*snowL(wp+5.1,7.,1.5,3.);
    c+=(uWx.x<1.5?vec3(.42,.50,.62):vec3(.80,.86,.95))*wk*ar*uWx.y;}
`,wx=fs=>fs.replace('void main(){',WX_FN+'void main(){').replace('  /* もや */',WX_MAIN+'  /* もや */');
const ENGW_FS=wx(ENG_FS),LIVEW_FS=wx(LIVE_FS);
/* 風鈴のアップ（バリエーションZ）：ガラスは写真を回してゆらし、短冊は切りぬいた絵（engawaZ_t）を、ふりこ＋ねじれで動かす。uPd＝[軸x,軸y,ガラスの角度,0] uTz＝[短冊の軸x,軸y,角度,細く見える割合] */
const ENGZ_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM,uA;uniform vec4 uPd,uTz;').replace('  vec3 c;float wm=m.r;',`  {vec2 px=vec2(756.,1344.);float hw=.014+.130*ss(.205,.228,u.y)*(1.-ss(.352,.376,u.y)),k1=(1.-ss(hw*.62,hw,abs(u.x-uPd.x)))*(1.-ss(.425,.447,u.y));
    if(k1>0.){float a1=uPd.z*k1;vec2 d=(q-uPd.xy)*px;q=uPd.xy+vec2(cos(a1)*d.x-sin(a1)*d.y,sin(a1)*d.x+cos(a1)*d.y)/px;}}
  vec3 c;float wm=m.r;`).replace('  /* もや */',`  {vec2 px=vec2(756.,1344.),d=(u-uTz.xy)*px;float ca=cos(uTz.z),sa=sin(uTz.z);d=vec2(ca*d.x-sa*d.y,sa*d.x+ca*d.y);d.x/=uTz.w;vec2 ua=vec2(.5007,.4345)+d/px;
    vec4 k=texture(uA,ua)*step(0.,ua.x)*step(ua.x,1.)*step(0.,ua.y)*step(ua.y,1.);vec3 ac=k.rgb/max(k.a,.001);c=mix(c,ac*ac*mix(.72,1.,uTz.w),k.a);}
  /* もや */`);
/* 軒先から落ちるしずく（雨の夜）：樋（とい）の下の決まった所から、ぽたぽた落ちる */
const DRP=[[225,402],[280,384],[345,357],[425,326],[530,286],[645,240]];
function drips(S,L,t,dt,w,h){const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(!ps)return;const E=S.e||(S.e=[]),I=S.ei||(S.ei=new Float32Array(40*8)),k=L.ih/1344;
  for(const d of DRP)if(R()<dt*1.5&&E.length<36)E.push({x:d[0]+(R()-.5)*3,y:d[1],vy:20,g:d[1]+430+R()*120});
  let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.vy+=2600*dt;e.y+=e.vy*dt;if(e.y>e.g){E.splice(i,1);continue}I.set([L.X(e.x/756),L.Y(e.y/1344),0,e.vy*k,.30,.36,.46,.5*w/390],n*8);n++}
  if(n){blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);blend(null)}}
function engZ(S,x,w,h,dpr,t,dt){const gs=.22+.78*vn1(t*.11+3.7),a1=.012*gs*sin(t*2.1)+.005*sin(t*.8+1.),a2=gs*(.16*sin(t*2.6+.8)+.06*sin(t*4.7+2.)),tw=cos(gs*1.15*sin(t*1.2+2.2)),fk=flick(t*.45),fl=.96+(fk.f-1)*.5,tz=tex('engawaZ_t.webp',0,null,1);if(!tz)return false;
  const L=live('engawa',{im:'engawaZ',m:1,fs:['engz',ENGZ_FS],sw:[.0026*(.5+gs),.7],vg:.42},x,w,h,dpr,t,dt,{uA:tz,uPd:[.5,-.02,a1,0],uTz:[.5007+sin(a1)*611/756,.4345,a2,tw],uFire:[.305,.52,.10,.22],uFl:fl,uEmb:0});if(!L)return false;
  flies(S,L,[.04,.44,.96,.70],5,t,dt,w,h);return out(x,L.W,L.H,w,h)}
/* バリエーション：N=夏の夜（ホタル） R=雨の夜 M=月見の秋 Z=風鈴のアップ。R・Mは、もとの絵から天気・季節だけ変えた写真（物の位置は同じ） */
const ENGV={N:{im:'engawa',sky:.8,fly:7},R:{im:'engawaR',wx:[1,.25,.05,0],drip:1},M:{im:'engawaM',sky:.7}};
SC.engawa={draw(x,w,h,dpr,t,dt,o){const S=this,V=opt.engawa;if(S.v!==V){S.v=V;S.fl=S.fli=S.e=S.ei=null}if(V==='Z')return engZ(S,x,w,h,dpr,t,dt);
  const Q=ENGV[V]||ENGV.N,gs=.22+.78*vn1(t*.11+3.7),/* 風の強さ：ゆっくり強くなったり弱くなったり */a1=.020*gs*sin(t*2.3)+.008*sin(t*.83+1.),a2=gs*(.19*sin(t*2.9+.8)+.07*sin(t*5.1+2.)),tw=cos(gs*1.05*sin(t*1.3+2.2)),fk=flick(t*.45),fl=.96+(fk.f-1)*.5;
  const L=live('engawa',{im:Q.im,m:1,fs:Q.wx?['engw',ENGW_FS]:['eng',ENG_FS],sky:[Q.sky||0,0,0,0],sw:[.0030*(.5+gs),.8],vg:.42},x,w,h,dpr,t,dt,Object.assign({uPd:[.5,.021,a1,a2],uP2:[.505,.294,tw,0],uFire:[.377,.604,.10,.24],uFl:fl,uEmb:0},Q.wx?{uWx:Q.wx}:{}));if(!L)return false;
  if(Q.fly)flies(S,L,[.20,.53,.98,.76],Q.fly,t,dt,w,h);if(Q.drip)drips(S,L,t,dt,w,h);return out(x,L.W,L.H,w,h)}};
/* ===== テントの中のランタン ===== ランタンの火がゆれて、布の明るさも一緒にゆれる。布にうつる枝の影は、風でゆっくり動く。入口の星がまたたく */
/* ふりこ（どのシーンでも使える形）：uPd＝[軸x,軸y,角度,下の物の角度] uP2＝[下の物の軸x,軸y,細く見える割合,0] uPg＝[広がりはじめy,広がりおわりy,下の消えはじめy,消えおわりy] uPh＝[細い所の幅,広い所の幅,下の物のはじまりy0,y1] */
const PEN_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uPd,uP2,uPg,uPh;').replace('  vec3 c;float wm=m.r;',`  {vec2 px=vec2(756.,1344.);float hw=mix(uPh.x,uPh.y,ss(uPg.x,uPg.y,u.y)),k1=(1.-ss(hw*.62,hw,abs(u.x-uPd.x)))*(1.-ss(uPg.z,uPg.w,u.y));
    if(k1>0.){float a1=uPd.z*k1;vec2 d=(q-uPd.xy)*px;q=uPd.xy+vec2(cos(a1)*d.x-sin(a1)*d.y,sin(a1)*d.x+cos(a1)*d.y)/px;
      float k2=k1*ss(uPh.z,uPh.w,q.y),a2=uPd.w*k2;d=(q-uP2.xy)*px;d=vec2(cos(a2)*d.x-sin(a2)*d.y,sin(a2)*d.x+cos(a2)*d.y);d.x/=mix(1.,uP2.z,k2);q=uP2.xy+d/px;}}
  vec3 c;float wm=m.r;`);
/* バリエーションL：入口から見る湖と星空。つるしたランタンが小さくゆれ、火がゆらぐ。星がまたたき、湖にさざ波 */
function tentL(S,x,w,h,dpr,t,dt){const fk=flick(t*.8),fl=.94+(fk.f-1)*.8,gs=.3+.7*vn1(t*.09+1.3),a1=.010*gs*sin(t*1.7)+.004*sin(t*.7+1.);
  const L=live('tent',{im:'tentL',m:1,fs:['pen',PEN_FS],sky:[.9,0,0,0],wat:[0,1,0,.0016],wg:[6,1.2,.52,1.2],gc:[.16,.20,.30],vg:.45},x,w,h,dpr,t,dt,{uPd:[.5,.100,a1,0],uP2:[.5,.3,1,0],uPg:[.108,.135,.335,.352],uPh:[.012,.092,2.,3.],uFire:[.5,.262,.34,.34],uFl:fl,uEmb:0});if(!L)return false;return out(x,L.W,L.H,w,h)}
/* バリエーション：N=星の夜 S=雪の夜 R=雨の夜 L=湖と星空。S・Rは、もとの絵から天気だけ変えた写真（物の位置は同じ）。雪・雨は、入口の外（マスクの赤）にだけ降る */
const TENV={N:{im:'tent',sky:.9,sw:.0042},S:{im:'tentS',sw:.0030,wx:[2,.55,.10,0]},R:{im:'tentR',sw:0,wx:[1,.26,.06,0]}};
SC.tent={draw(x,w,h,dpr,t,dt,o){const S=this,V=opt.tent;if(V==='L')return tentL(S,x,w,h,dpr,t,dt);const Q=TENV[V]||TENV.N,fk=flick(t*.8),fl=.93+(fk.f-1)*.9,gs=.3+.7*vn1(t*.09+1.3);
  const L=live('tent',{im:Q.im,m:1,fx:.62,fs:Q.wx?['livew',LIVEW_FS]:null,sky:[Q.sky||0,0,0,0],sw:[Q.sw*gs,.45],vg:.45},x,w,h,dpr,t,dt,Object.assign({uFire:[.812,.680,.30,.36],uFl:fl,uEmb:0},Q.wx?{uWx:Q.wx}:{}));if(!L)return false;return out(x,L.W,L.H,w,h)}};
/* ===== ししおどしの庭 =====
   竹の筒は、写真から切りぬいた絵（shishi_arm）。水がたまると口のほうがゆっくり下がり、水をこぼして、すばやく戻って石を打つ（約13秒に1回）。
   うしろの絵は「筒を消した写真」。手前の柱はマスクの青で、筒より前に残す。池はさざ波と、月のうつりこみのゆらぎ。uAr＝[軸x,軸y,角度,0] uSt＝水のすじ（はじまりx,y,おわりx,y） */
const SHI_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM,uA;uniform vec4 uAr,uSt;').replace('  /* もや */',`  {vec2 px=vec2(756.,1344.),pa=(u-uSt.xy)*px,ba=(uSt.zw-uSt.xy)*px;float hh=clamp(dot(pa,ba)/dot(ba,ba),0.,1.),ds=length(pa-ba*hh);c*=1.+(1.-ss(2.5,6.,ds))*1.2*(vn(vec2(hh*24.-uT*6.,3.))-.45);
    vec2 d=(u-uAr.xy)*px;float ca=cos(uAr.z),sa=sin(uAr.z);vec2 ua=uAr.xy+vec2(ca*d.x-sa*d.y,sa*d.x+ca*d.y)/px;vec4 k=texture(uA,ua)*step(0.,ua.x)*step(ua.x,1.)*step(0.,ua.y)*step(ua.y,1.);vec3 ac=k.rgb/max(k.a,.001);c=mix(c,ac*ac,k.a*(1.-m.b));}
  /* もや */`);
/* バリエーション：N=夏の夜（ホタル） A=紅葉の秋 W=雪の夜 D=朝もや。A・Wは、もとの絵から季節だけ変えた写真（物の位置は同じ）。Dは朝の光の筒を切りぬきなおした */
const SHIW_FS=wx(SHI_FS),SHIV={N:{im:'shishi',arm:'shishi_arm',pv:[.492,.4755],fire:.24,fly:5,gc:[.30,.36,.46]},A:{im:'shishiA',arm:'shishi_arm',pv:[.492,.4755],fire:.24,gc:[.30,.36,.46]},W:{im:'shishiW',arm:'shishi_arm',pv:[.492,.4755],fire:.24,gc:[.34,.40,.50],wx:[2,.42,.05,1]},D:{im:'shishiD',arm:'shishiD_arm',pv:[.492,.480],fire:0,gc:[.40,.46,.42],fog:[.22,.11,.20,.012],fc:[.50,.58,.54]}};
SC.shishi={draw(x,w,h,dpr,t,dt,o){const S=this,Q=SHIV[opt.shishi]||SHIV.N,T=13,ta=(t+3.5)%T,TM=.74,e2=k=>k<.5?2*k*k:1-2*(1-k)*(1-k);let th=0;
  if(ta>9.6&&ta<=10.5)th=TM*e2((ta-9.6)/.9);else if(ta>10.5&&ta<=11.6)th=TM*(1+.012*sin((ta-10.5)*9));else if(ta>11.6&&ta<=12)th=TM*(1-pow((ta-11.6)/.4,2.2));else if(ta>12&&ta<12.6)th=.032*exp(-(ta-12)*8)*abs(sin((ta-12)*21));
  const fk=flick(t*.45),fl=.96+(fk.f-1)*.5,gs=.3+.7*vn1(t*.1+5.1),ar=tex(Q.arm+'.webp',0,null,1);if(!ar)return false;if(S.v!==Q){S.v=Q;S.fl=S.fli=null}
  const L=live('shishi',{im:Q.im,m:1,fs:Q.wx?['shiw',SHIW_FS]:['shi',SHI_FS],wat:[0,1,0,.0030],wg:[6,1.3,.46,1.4],gc:Q.gc,sw:[.0028*(.5+gs),.7],fog:Q.fog,fc:Q.fc,vg:.45},x,w,h,dpr,t,dt,Object.assign({uA:ar,uAr:[Q.pv[0],Q.pv[1],th,0],uSt:[.2405,.2915,.283,.381],uFire:[.843,.266,.13,Q.fire],uFl:fl,uEmb:0},Q.wx?{uWx:Q.wx}:{}));if(!L)return false;
  /* 口からこぼれる水（かたむいている間だけ） */
  const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(ps){const E=S.e||(S.e=[]),I=S.ei||(S.ei=new Float32Array(70*8)),k=L.ih/1344,c=cos(th),s=sin(th),px0=Q.pv[0]*756,py0=Q.pv[1]*1344,dx=(150-372),dy=(497-639),mx=L.X((px0+c*dx+s*dy)/756),my=L.Y((py0-s*dx+c*dy)/1344);
    if(ta>10.15&&ta<11.5&&E.length<60){const n=min(4,Math.round(dt*70+R()-.5));for(let i=0;i<n;i++)E.push({x:mx+(R()-.5)*10*k,y:my+(R()-.5)*8*k,vx:(-30-R()*40)*k,vy:(20+R()*50)*k,l:0,L:.55+R()*.35})}
    let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.l+=dt;if(e.l>e.L){E.splice(i,1);continue}e.vy+=900*k*dt;e.x+=e.vx*dt;e.y+=e.vy*dt;const b=(1-e.l/e.L)*.5;I.set([e.x,e.y,e.vx,e.vy,.50*b,.60*b,.72*b,.8*w/390],n*8);n++}
    if(n){blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);blend(null)}}
  if(Q.fly)flies(S,L,[.08,.05,.92,.30],Q.fly,t,dt,w,h);return out(x,L.W,L.H,w,h)}};
/* ===== 鍾乳洞 =====
   青い水面に、天井からしずくが落ちて、輪が広がる（4か所。7〜11秒に1回ずつ、ばらばらに）。奥の水面に、うすいもや。uD0〜3＝[落ちる所x,y,落ちてからの秒数,落ちている途中の進みぐあい（なければ−1）] */
const CAVE_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uD0,uD1,uD2,uD3;').replace('  vec3 c;float wm=m.r;',`  float rg=0.,dr=0.;{vec2 px=vec2(756.,1344.);vec4 D[4]=vec4[4](uD0,uD1,uD2,uD3);
    for(int i=0;i<4;i++){vec4 d=D[i];float ps=mix(.30,.62,ss(.56,1.,d.y));vec2 e=(u-d.xy)*px*vec2(1.,1./ps);float rr=length(e),rad=d.z*46.+2.,wv=sin((rr-rad)*.22)*exp(-pow((rr-rad)/26.,2.))*exp(-d.z*.55)*ss(0.,.12,d.z);
      q+=normalize(e+1e-4)/px*wv*7.*m.r;rg+=wv*m.r;
      if(d.w>=0.){float fy=mix(d.y-.27,d.y,d.w*d.w),dx=abs(u.x-d.x)*756.,dyy=(fy-u.y)*1344.;dr+=(1.-ss(.5,1.5,dx))*ss(22.,0.,dyy)*step(0.,dyy);}}}
  vec3 c;float wm=m.r;`).replace('  /* 星のまたたき',`  c+=vec3(.50,.80,.90)*(max(rg,0.)*.10*(.3+lm(c)*4.)+dr*.30);
  /* 星のまたたき`);
/* バリエーション用：あかりを2つ足す（uL1,uL2＝[x,y,広がり,ゆらぎの量]）、光のすじのゆらぎ（uSh.x＝強さ。マスクの青い所） */
const CAVE2_FS=CAVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uL1,uL2,uSh;').replace('  /* もや */',`  {vec2 as=vec2(.5625,1.);float d1=length((u-uL1.xy)*as)/uL1.z,d2=length((u-uL2.xy)*as)/uL2.z;c*=1.+uL1.w/(1.+d1*d1*d1)+uL2.w/(1.+d2*d2*d2);
    if(uSh.x>0.){float f=fbm(u*vec2(9.,2.4)+vec2(uT*.025,-uT*.10));c*=1.+uSh.x*m.b*(f-.5)*2.;}}
  /* もや */`);
/* バリエーション：N=青い水 G=土ボタル（天井の青い光がまたたく） L=ランタンの灯り（3つの火がばらばらにゆらぐ） S=光のさす地底湖（光のすじがゆらぎ、たれた草がゆれる）。G・Lは、もとの絵から明かりだけ変えた写真 */
const CAVE_D=[[.50,.735,7.3,0],[.30,.80,9.1,3.2],[.68,.70,11.4,6.5],[.46,.89,8.2,5.1]],CAVE_DS=[[.60,.722,8.3,0],[.50,.705,10.1,3.2],[.69,.742,12.4,6.5],[.44,.80,9.2,5.1]];
const CAVV={N:{im:'cave',fog:[.567,.028,.24,.010],fc:[.10,.21,.25],gc:[.20,.34,.38]},G:{im:'caveG',sky:.75,fog:[.567,.028,.12,.010],fc:[.06,.14,.18],gc:[.16,.30,.36]},L:{im:'caveL',two:1,lan:1,gc:[.42,.30,.16]},S:{im:'caveS',two:1,D:CAVE_DS,sh:.20,sw:.0022,fog:[.655,.030,.16,.010],fc:[.30,.42,.40],gc:[.26,.40,.36]}};
SC.cave={draw(x,w,h,dpr,t,dt,o){const Q=CAVV[opt.cave]||CAVV.N,U={};(Q.D||CAVE_D).forEach((d,i)=>{const ta=(t+d[3])%d[2];U['uD'+i]=[d[0],d[1],ta,ta>d[2]-.55?(ta-(d[2]-.55))/.55:-1]});
  if(Q.two){const f1=flick(t*.8).f,f2=flick(t*.8+11.3).f,f3=flick(t*.8+23.7).f;U.uL1=Q.lan?[.844,.612,.22,(f2-1)*.55]:[0,0,1,0];U.uL2=Q.lan?[.608,.560,.11,(f3-1)*.5]:[0,0,1,0];U.uSh=[Q.sh||0,0,0,0];if(Q.lan){U.uFire=[.185,.608,.22,.30];U.uFl=.95+(f1-1)*.9;U.uEmb=0}}
  const L=live('cave',{im:Q.im,m:1,fs:Q.two?['cave2',CAVE2_FS]:['cave',CAVE_FS],wat:[0,1,0,.0024],wg:[7,1.2,.50,1.3],gc:Q.gc,sky:[Q.sky||0,0,0,0],sw:Q.sw?[Q.sw,.6]:[0,0],fog:Q.fog,fc:Q.fc,vg:.48},x,w,h,dpr,t,dt,U);if(!L)return false;return out(x,L.W,L.H,w,h)}};
/* ---------- 外から使う入口 ---------- */
const opt={plane:'A',drive:'A',sunrise:'A',tide:'A',moon:'A',fire:'R1',aurora:'N',train:'A',koi:'N'};
window.SCN3={opt,SC,img,has:id=>!!SC[id],/* true=描けた／false=まだ準備中／null=いままでの描き方にまかせる */draw(x,id,w,h,dpr,t,dt,o){const s=SC[id];if(!s||!gl())return null;if(g.isContextLost())return false;const r=s.draw(x,w,h,dpr,t,dt,o||{});return r===null?null:!!r}};
})();
