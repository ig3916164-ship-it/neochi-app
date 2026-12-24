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
