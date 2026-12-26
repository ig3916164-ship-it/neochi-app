/* =====================================================================
   AQUA3D：上から見た水の中を立体で描く（金魚すくい・鯉の池）
   - 魚は断面の輪郭をつないだ立体。頭から尾へ伝わる波でくねらせる
   - 光の網目：水面の波で光が集まる所を計算した模様を、太陽の向きに沿って底と魚に落とす
   - 水は深いほど赤から先に光を吸う。影は太陽から見た深さで判定する
   - 最後に水面のゆらぎで屈折させ、空や木の映り込みと日のきらめきを足す
   ===================================================================== */
const AQUA3D=(()=>{
const T=window.THREE;if(!T)return {make:()=>null};
const {sin,cos,sqrt,min,max,abs,PI,hypot,floor,exp,pow,atan2}=Math,TAU=PI*2;
const clamp=(x,a,b)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t,sstep=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const rng=seed=>{let s=seed>>>0;return()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^(s>>>15),1|s);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}};
let REN=null,HDR=false;
function getR(){if(REN!==null)return REN;try{const c=document.createElement('canvas');REN=new T.WebGLRenderer({canvas:c,antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  if(!REN.capabilities.isWebGL2){REN=false;return REN}const g=REN.getContext();HDR=!!(g.getExtension('EXT_color_buffer_float')||g.getExtension('EXT_color_buffer_half_float'));REN.setPixelRatio(1)}catch(e){REN=false}return REN}

/* ---------- 輪郭の補間（なめらかな曲線） ---------- */
function spline(xs,ys,s){let i=0;while(i<xs.length-2&&s>xs[i+1])i++;const t=clamp((s-xs[i])/(xs[i+1]-xs[i]),0,1),p0=ys[max(i-1,0)],p1=ys[i],p2=ys[i+1],p3=ys[min(i+2,ys.length-1)],t2=t*t,t3=t2*t;
  return .5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t2+(3*p1-p0-3*p2+p3)*t3)}
/* 閉じた形の面の向きをそろえる（体積の符号で判定） */
function orient(idx,pos){let v=0;for(let i=0;i<idx.length;i+=3){const a=idx[i]*3,b=idx[i+1]*3,c=idx[i+2]*3;v+=pos[a]*(pos[b+1]*pos[c+2]-pos[b+2]*pos[c+1])-pos[a+1]*(pos[b]*pos[c+2]-pos[b+2]*pos[c])+pos[a+2]*(pos[b]*pos[c+1]-pos[b+1]*pos[c])}
  if(v<0)for(let i=0;i<idx.length;i+=3){const t=idx[i+1];idx[i+1]=idx[i+2];idx[i+2]=t}}

/* 魚の体形（頭0→尾の付け根1）：背の高さ・腹の深さ・半分の幅 */
const PROF={
  kingyo:{S:[0,.04,.1,.2,.32,.45,.58,.7,.82,.92,1],T:[0,.052,.088,.12,.138,.135,.12,.097,.07,.05,.044],B:[0,-.046,-.084,-.116,-.132,-.126,-.106,-.083,-.058,-.044,-.04],W:[0,.052,.082,.106,.116,.111,.096,.074,.05,.032,.024]},
  iwashi:{S:[0,.05,.12,.22,.34,.46,.58,.7,.82,.92,1],T:[0,.03,.05,.068,.078,.08,.075,.064,.047,.031,.023],B:[0,-.03,-.052,-.072,-.082,-.081,-.072,-.057,-.039,-.026,-.02],W:[0,.018,.027,.033,.036,.036,.032,.026,.019,.013,.01]},
  same:{S:[0,.04,.1,.2,.32,.45,.58,.7,.82,.92,1],T:[0,.022,.04,.058,.07,.074,.07,.058,.042,.028,.02],B:[0,-.026,-.044,-.058,-.066,-.068,-.062,-.05,-.035,-.024,-.017],W:[0,.026,.046,.062,.072,.074,.068,.055,.038,.024,.016]},
  koi:{S:[0,.015,.04,.1,.2,.32,.45,.58,.7,.82,.92,1],T:[0,.03,.046,.07,.09,.10,.10,.092,.077,.058,.043,.036],B:[0,-.028,-.043,-.066,-.086,-.096,-.094,-.083,-.066,-.048,-.035,-.031],W:[0,.036,.056,.079,.094,.101,.099,.09,.073,.052,.035,.027]}};
const XOF=s=>.5-.8*s;
function bodyGeo(P,NS,pw){const NA=18,pos=[],inf=[],idx=[];
  for(let i=0;i<NS;i++){const s=pow(i/(NS-1),pw),tp=spline(P.S,P.T,s),bt=spline(P.S,P.B,s),wd=spline(P.S,P.W,s),cy=(tp+bt)/2,ry=(tp-bt)/2;
    for(let k=0;k<NA;k++){const a=k/NA*TAU,ca=cos(a);pos.push(XOF(s),cy+ry*sin(a),wd*Math.sign(ca)*pow(abs(ca),.8));inf.push(s,.5+.5*sin(a),ca>=0?1:-1)}}
  for(let i=0;i<NS-1;i++)for(let k=0;k<NA;k++){const a=i*NA+k,b=i*NA+(k+1)%NA;idx.push(a,b,a+NA,b,b+NA,a+NA)}
  const nose=pos.length/3;pos.push(.503,(P.T[0]+P.B[0])/2,0);inf.push(0,.5,1);const tl=nose+1;pos.push(XOF(1)-.003,(P.T[P.T.length-1]+P.B[P.B.length-1])/2,0);inf.push(1,.5,1);
  const o=(NS-1)*NA;for(let k=0;k<NA;k++){idx.push(nose,(k+1)%NA,k);idx.push(tl,o+k,o+(k+1)%NA)}
  orient(idx,pos);const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(pos),3));g.setAttribute('aInfo',new T.BufferAttribute(new Float32Array(inf),3));g.setIndex(idx);g.computeVertexNormals();return g}
/* ひれ：根元の点から先端の点へ、すじを並べて扇を張る。part 1尾 2背 3しり 4胸 5腹 */
function finGeo(P,kind){const pos=[],inf=[],root=[],idx=[];
  const fan=(part,R,Tp,nl,pv)=>{const o=pos.length/3,nr=R.length;for(let r=0;r<nr;r++)for(let l=0;l<=nl;l++){const t=l/nl;pos.push(mix(R[r][0],Tp[r][0],t),mix(R[r][1],Tp[r][1],t),mix(R[r][2],Tp[r][2],t));inf.push(r/(nr-1),t,part);const q=pv||R[r];root.push(q[0],q[1],q[2])}
    for(let r=0;r<nr-1;r++)for(let l=0;l<nl;l++){const a=o+r*(nl+1)+l,b=a+nl+1;idx.push(a,b,a+1,a+1,b,b+1)}};
  const rays=(n,f)=>{const R=[],Tp=[];for(let i=0;i<n;i++){const q=i/(n-1),[ro,d,L]=f(q),dl=hypot(d[0],d[1],d[2]);R.push(ro);Tp.push([ro[0]+d[0]/dl*L,ro[1]+d[1]/dl*L,ro[2]+d[2]/dl*L])}return [R,Tp]};
  const Tt=s=>spline(P.S,P.T,s),Bb=s=>spline(P.S,P.B,s),Ww=s=>spline(P.S,P.W,s),xt=XOF(1)+.01;let R,Tp;
  /* ひげ：細い帯（上から見て幅が出るよう、横向きに張る） */
  const ribbon=(part,ro,d,L,wd)=>{const dl=hypot(d[0],d[1],d[2]),u=[d[0]/dl,d[1]/dl,d[2]/dl],hl=hypot(u[0],u[2])||1,wv=[-u[2]/hl*wd,0,u[0]/hl*wd];
    fan(part,[ro,[ro[0]+wv[0],ro[1],ro[2]+wv[2]]],[[ro[0]+u[0]*L,ro[1]+u[1]*L,ro[2]+u[2]*L],[ro[0]+u[0]*L+wv[0]*.3,ro[1]+u[1]*L,ro[2]+u[2]*L+wv[2]*.3]],5,ro)};
  if(kind==='iwashi'){
    [R,Tp]=rays(11,q=>{const th=mix(-.78,.78,q);return[[xt,mix(-.012,.012,q),0],[-cos(th),sin(th)*1.1,0],.2*(.45+.6*pow(abs(2*q-1),1.6))]});fan(1,R,Tp,4);
    [R,Tp]=rays(6,q=>{const s=mix(.4,.56,q);return[[XOF(s),Tt(s)-.003,0],[-.45-.4*q,1,0],mix(.075,.025,q)]});fan(2,R,Tp,2);
    [R,Tp]=rays(5,q=>{const s=mix(.72,.82,q);return[[XOF(s),Bb(s)+.003,0],[-.6,-1,0],.04]});fan(3,R,Tp,2);
    for(const sg of[-1,1]){const pv=[XOF(.2),Bb(.2)*.45,sg*Ww(.2)*.9];[R,Tp]=rays(5,q=>[[pv[0]-q*.012,pv[1]-q*.006,pv[2]],[-1,-.15-.2*q,sg*.35],.085*(1-.3*q)]);fan(4,R,Tp,2,pv)}
  }else if(kind==='same'){
    /* 尾：上の葉が長い（異尾） */
    [R,Tp]=rays(12,q=>{const th=mix(-.62,1.0,q),up=th>.12;return[[xt+(up?0:.01),mix(-.012,.016,q),0],[-cos(th),sin(th),0],up?.3*(.55+.45*pow((th-.12)/.88,.7)):.15*(.6+.4*(.12-th)/.74)]});fan(1,R,Tp,5);
    [R,Tp]=rays(9,q=>{const s=mix(.33,.5,q);return[[XOF(s),Tt(s)-.004,0],[-.5-.7*q,1,0],mix(.15,.03,q)]});fan(2,R,Tp,3);
    [R,Tp]=rays(5,q=>{const s=mix(.78,.84,q);return[[XOF(s),Tt(s)-.002,0],[-.7,1,0],.045]});fan(2,R,Tp,2);
    [R,Tp]=rays(5,q=>{const s=mix(.76,.83,q);return[[XOF(s),Bb(s)+.002,0],[-.7,-1,0],.04]});fan(3,R,Tp,2);
    for(const sg of[-1,1]){const pv=[XOF(.27),Bb(.27)*.6,sg*Ww(.27)*.75];[R,Tp]=rays(8,q=>[[pv[0]-q*.06,pv[1],pv[2]],[-.45-.7*q,-.3,sg*1],.24*(1-.6*q)]);fan(4,R,Tp,3,pv);
      const pp=[XOF(.62),Bb(.62)+.006,sg*.02];[R,Tp]=rays(4,q=>[[pp[0]-q*.02,pp[1],pp[2]],[-.8,-.5,sg*.4],.06]);fan(5,R,Tp,2,pp)}
  }else if(kind==='sil'){
    /* 横から見る金魚（和金・コメット）：尾は上下に分かれた大きな二股、背びれは高め */
    [R,Tp]=rays(15,q=>{const th=mix(-1.0,1.0,q),fk=1-.5*Math.exp(-th*th/.05);return[[xt,mix(-.028,.028,q),0],[-cos(th*.8),sin(th),0],.40*fk*(.72+.4*abs(th))]});fan(1,R,Tp,7);
    [R,Tp]=rays(9,q=>{const s=mix(.24,.62,q);return[[XOF(s),Tt(s)-.004,0],[-.42-.55*q,1-.38*q,0],mix(.17,.05,q)]});fan(2,R,Tp,3);
    [R,Tp]=rays(5,q=>{const s=mix(.66,.8,q);return[[XOF(s),Bb(s)+.004,0],[-.65,-1,0],mix(.11,.06,q)]});fan(3,R,Tp,2);
    for(const sg of[-1,1]){const pv=[XOF(.22),Bb(.22)+.03,sg*Ww(.22)*.85];[R,Tp]=rays(6,q=>[[pv[0]+(q-.5)*.02,pv[1],pv[2]],[-.62-.3*q,-.38,sg*(.45-.2*q)],.135*(1-.25*abs(2*q-1))]);fan(4,R,Tp,3,pv);
      const pp=[XOF(.46),Bb(.46)+.012,sg*.02];[R,Tp]=rays(4,q=>[[pp[0]-q*.015,pp[1],pp[2]],[-.7,-.65,sg*.22],.10]);fan(5,R,Tp,2,pp)}
  }else if(kind==='kingyo'){
    /* 尾：左右に開いた二枚の扇（上から見ると広がって見える） */
    for(const sg of[-1,1]){[R,Tp]=rays(9,q=>{const th=mix(.08,1.0,q);return[[xt,mix(-.02,.03,q),sg*.004],[-cos(th),-.12-.18*q,sg*sin(th)*.95],.34*(.62+.45*pow(q,.9))]});fan(1,R,Tp,6)}
    [R,Tp]=rays(7,q=>{const s=mix(.3,.58,q);return[[XOF(s),Tt(s)-.004,0],[-.5-.4*q,1-.3*q,0],mix(.13,.05,q)]});fan(2,R,Tp,3);
    for(const sg of[-1,1]){const pv=[XOF(.22),Bb(.22)+.03,sg*Ww(.22)*.85];[R,Tp]=rays(6,q=>[[pv[0]+(q-.5)*.02,pv[1],pv[2]],[-.55-.35*q,-.25,sg*(.85-.4*q)],.12*(1-.25*abs(2*q-1))]);fan(4,R,Tp,3,pv);
      const pp=[XOF(.46),Bb(.46)+.012,sg*.02];[R,Tp]=rays(4,q=>[[pp[0]-q*.015,pp[1],pp[2]],[-.7,-.55,sg*.35],.08]);fan(5,R,Tp,2,pp)}
    for(const sg of[-1,1]){[R,Tp]=rays(4,q=>{const s=mix(.7,.82,q);return[[XOF(s),Bb(s)+.004,sg*.006],[-.6,-1,sg*.4],.07]});fan(3,R,Tp,2)}
  }else{
    /* 尾：ゆるい二股。左右に少し開いて上からも透けて見える */
    for(const sg of[-1,1]){[R,Tp]=rays(9,q=>{const th=mix(.06,.8,q);return[[xt,mix(-.012,.018,q),sg*.003],[-cos(th),-.06,sg*sin(th)*.6],.25*(.5+.55*pow(q,1.3))]});fan(1,R,Tp,6)}
    /* 背びれ（少し片側に倒して、上から細い帯に見せる） */
    [R,Tp]=rays(12,q=>{const s=mix(.3,.72,q);return[[XOF(s),Tt(s)-.004,0],[-.55-.35*q,1-.4*q,0],mix(.1,.045,q)]});fan(2,R,Tp,3);
    for(const sg of[-1,1]){
      /* 胸びれ：大きな丸いうちわ形 */
      const pv=[XOF(.2),Bb(.2)+.04,sg*Ww(.2)*.86];[R,Tp]=rays(11,q=>[[pv[0]+(q-.5)*.03,pv[1],pv[2]],[-.2-.8*q,-.16,sg*(1-.62*q)],.175*(1-.38*pow(abs(2*q-.9),2))]);fan(4,R,Tp,5,pv);
      /* 腹びれ */
      const pp=[XOF(.47),Bb(.47)+.012,sg*.024];[R,Tp]=rays(6,q=>[[pp[0]-q*.022,pp[1],pp[2]],[-.7,-.45,sg*.5],.09*(1-.25*q)]);fan(5,R,Tp,2,pp);
      /* ひげ：口の両わきに長短2本ずつ */
      ribbon(6,[.488,-.022,sg*.024],[.4,-.5,sg*.8],.034,.005);ribbon(6,[.497,-.008,sg*.016],[.7,-.3,sg*.6],.018,.004)}
    [R,Tp]=rays(5,q=>{const s=mix(.72,.84,q);return[[XOF(s),Bb(s)+.004,0],[-.6,-1,0],.06]});fan(3,R,Tp,2);
  }
  const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(pos),3));g.setAttribute('aInfo',new T.BufferAttribute(new Float32Array(inf),3));g.setAttribute('aRoot',new T.BufferAttribute(new Float32Array(root),3));g.setIndex(idx);g.computeVertexNormals();return g}

/* ---------- 写真の魚 ----------
   上から撮った魚の写真（1匹ずつ帯に並べた画像）を、細かい網目の板にはり、泳ぐ波で網目ごとくねらせる。
   体のまるみは、体の幅から面の向きを作って光を当てる。胸びれは付け根から先だけがゆれ、尾びれは体よりおくれてなびく */
const PH={koi:{src:'sc3/koi.webp',n:8,ar:.4,v0:.0585,v1:.9400,len:1.05,SW:[0,.03,.08,.16,.26,.36,.48,.60,.72,.82,1],WW:[.004,.040,.062,.084,.097,.099,.092,.076,.054,.034,.022]},
  kingyo:{src:'sc3/kingyo.webp',n:6,ar:.5,v0:.0250,v1:.9750,len:1.06,SW:[0,.03,.08,.16,.26,.36,.48,.60,.70,.80,1],WW:[.004,.040,.064,.084,.092,.089,.074,.054,.036,.026,.020]}};
const PHT={};function phTex(k){if(PHT[k])return PHT[k];const c=document.createElement('canvas');c.width=c.height=2;const t=new T.CanvasTexture(c);t.ok=false;t.flipY=false;t.premultiplyAlpha=false;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;const im=new Image();im.onload=()=>{t.image=im;t.dispose();t.ok=true;t.needsUpdate=true};im.src=(window.SCN_BASE||'')+PH[k].src;return PHT[k]=t}
function phGeo(k){const H=PH[k],NS=40,NA=14,pos=[],inf=[],idx=[],hw=H.len/(H.v1-H.v0)*H.ar/2;
  for(let i=0;i<=NS;i++){const s=i/NS*1.02-.01,x=.5-s*H.len,W=spline(H.SW,H.WW,clamp(s,0,1));for(let j=0;j<=NA;j++){const q=j/NA*2-1,z=q*hw;pos.push(x,0,z);inf.push(H.v0+(H.v1-H.v0)*s,.5+q*.5,W)}}
  for(let i=0;i<NS;i++)for(let j=0;j<NA;j++){const a=i*(NA+1)+j,b=a+1,c=a+NA+1;idx.push(a,b,c,b,c+1,c)}
  const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(pos),3));g.setAttribute('aInfo',new T.BufferAttribute(new Float32Array(inf),3));g.setIndex(idx);return g}
/* ---------- 共通のGLSL ---------- */
const NOISE=`
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){float t=clamp((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t);}
float h31(vec3 p){p=fract(p*vec3(.1031,.11369,.13787));p+=dot(p,p.yzx+19.19);return fract((p.x+p.y)*p.z);}
float h21(vec2 p){return h31(vec3(p,1.7));}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm3(vec3 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn3(p);p=p*2.07+vec3(13.1,7.7,3.3);a*=.5;}return s/.9375;}
`;
const LIGHT=NOISE+`
uniform vec3 uSun;uniform vec3 uSunCol;uniform float uWD;uniform vec3 uKD;uniform vec3 uWCol;uniform vec3 uAmbUp;uniform vec3 uAmbDn;uniform float uTime;
uniform sampler2D tShadow;uniform mat4 uShadowM;uniform float uShTx;uniform float uBias;
uniform sampler2D tCaus;uniform float uCausTile;uniform float uCausK;uniform float uFocus;
float shadowAt(vec3 p){vec4 c=uShadowM*vec4(p,1.);if(c.x<0.||c.x>1.||c.y<0.||c.y>1.)return 1.;float s=0.;
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)s+=step(c.z-uBias,texture2D(tShadow,c.xy+vec2(float(x),float(y))*uShTx).r);return s/9.;}
vec3 causAt(vec3 p){float d=max(uWD-p.y,0.);vec2 q=p.xz+uSun.xz*(d/uSun.y);vec2 uv=q/uCausTile;float f=ss(0.,uFocus,d);
  float pa=log2(max(max(length(dFdx(uv)),length(dFdy(uv)))*512.,1e-4));float lod=max(mix(4.,.4,f),pa+.3);float ab=.007*f;
  vec3 c=min(vec3(textureLod(tCaus,uv+vec2(ab,0.),lod).r,textureLod(tCaus,uv,lod).r,textureLod(tCaus,uv-vec2(ab*.7,ab),lod).r)*8.,vec3(3.2));
  float big=.6+.5*min(textureLod(tCaus,uv*.23+vec2(.31,.17),3.5).r*8.,2.);
  return mix(vec3(1.),(.3+.62*c)*big,f*uCausK);}
vec3 sunAt(vec3 p){return uSunCol*exp(-uKD*max(uWD-p.y,0.)/max(uSun.y,.2));}
vec3 ambAt(vec3 p,vec3 n){return mix(uAmbDn,uAmbUp,n.y*.5+.5)*exp(-uKD*max(uWD-p.y,0.)*.5);}
vec3 waterPath(vec3 c,vec3 p){float d=max(uWD-p.y,0.);vec3 tr=exp(-uKD*d*1.15);return c*tr+uWCol*(1.-tr);}
`;
const FISH_VS=NOISE+`
attribute vec4 iPos;attribute vec4 iDir;attribute vec4 iMisc;attribute vec4 iAux;attribute vec3 aInfo;
#ifdef FIN
attribute vec3 aRoot;
#endif
uniform float uTime;
varying vec3 vW;varying vec3 vN;varying vec3 vO;varying vec3 vInfo;varying vec4 vM;
#ifdef KINGYO
float lat(float x){float s=(.5-x)/.8;float sp=iMisc.w;float amp=(.006+.085*s*s)*(.35+.75*sp);return amp*sin(iDir.w-s*5.6)+iMisc.z*.30*s*s;}
#else
/* 鯉：尾に向かって大きくなる波。iMisc.w＝尾を振る強さ（すべる時は小さい）。曲がる時は頭の通った道に体が沿う */
float lat(float x){float s=(.5-x)/.8;float E=iMisc.w;float amp=(.006+.068*s*s)*(.12+.88*E);return amp*sin(iDir.w-s*5.0)+iMisc.z*.32*s*s;}
#endif
void main(){vec3 l=position;vec3 n=normal;
#ifdef FIN
  float part=aInfo.z;
  #ifdef KINGYO
  if(part>3.5&&part<4.5){vec3 pv=aRoot;vec3 r=l-pv;float a=(.18+.32*sin(uTime*(3.+iMisc.x*2.)+iMisc.x*40.))*sign(pv.z);float c=cos(a),s_=sin(a);r=vec3(r.x,c*r.y-s_*r.z,s_*r.y+c*r.z);l=pv+r;}
  if(part<1.5){float s=(.5-l.x)/.8;l.z+=sin(iDir.w-s*5.6-aInfo.y*1.4)*.035*aInfo.y*(.4+.7*iMisc.w);l.y+=sin(iDir.w*.5+aInfo.x*3.)*.01*aInfo.y;}
  #else
  /* 胸びれ：速く泳ぐ時は後ろにたたみ、ゆっくりの時はゆったり漕ぐ */
  if(part>3.5&&part<4.5){vec3 pv=aRoot;vec3 r=l-pv;float sg=sign(pv.z);float fo=iAux.z*.85*sg;float c0=cos(fo),s0=sin(fo);r=vec3(r.x*c0-r.z*s0,r.y,r.x*s0+r.z*c0);
    float a=(.1+iAux.y*sin(uTime*(5.+iMisc.x*1.6)+iMisc.x*40.+sg*.6))*sg;float c=cos(a),s_=sin(a);r=vec3(r.x,c*r.y-s_*r.z,s_*r.y+c*r.z);l=pv+r;}
  if(part<1.5){float s=(.5-l.x)/.8;l.z+=sin(iDir.w-s*5.0-aInfo.y*1.2)*.03*aInfo.y*(.25+.75*iMisc.w);l.y+=sin(iDir.w*.5+aInfo.x*3.)*.008*aInfo.y;}
  if(part>1.5&&part<2.5){vec3 r=l-aRoot;l.z+=r.y*(iAux.w+.06*sin(iDir.w*.5));}
  if(part>5.5){float k=aInfo.y*aInfo.y;l+=vec3(0.,-.006*k*(.5+.5*sin(uTime*1.3+iMisc.x*9.)),.006*k*sin(uTime*1.1+iMisc.x*20.+aRoot.z*50.));}
  #endif
#else
  #ifdef KINGYO
  /* 目のふくらみ：上から見ると頭の左右に黒い目が少し出っぱる（出目金は大きく） */
  {float big=step(1.5,iMisc.y);float e=exp(-((l.x-.42)*(l.x-.42)+(l.y-.038)*(l.y-.038))/mix(.0009,.0014,big));l.z+=sign(l.z)*mix(.024,.038,big)*e;l.y+=.008*e;}
  #else
  {float e=exp(-((l.x-.396)*(l.x-.396)+(l.y-.016)*(l.y-.016))/.00028);l.z+=sign(l.z)*.007*e;}
  #endif
#endif
  float sl=(lat(l.x+.01)-lat(l.x-.01))/.02;l.z+=lat(l.x);n=normalize(vec3(n.x-sl*n.z,n.y,n.z));
  vec3 F=normalize(iDir.xyz);vec3 S=normalize(cross(F,vec3(0.,1.,0.)));vec3 U=cross(S,F);
  float roll=iMisc.z*.22;vec3 S2=S*cos(roll)+U*sin(roll),U2=U*cos(roll)-S*sin(roll);
  vec3 w=iPos.xyz+iPos.w*(F*l.x+U2*l.y+S2*l.z);
  vW=w;vN=F*n.x+U2*n.y+S2*n.z;vO=position;vInfo=aInfo;vM=iMisc;
  gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`;
const PHF_VS=NOISE+`
attribute vec4 iPos;attribute vec4 iDir;attribute vec4 iMisc;attribute vec4 iAux;attribute vec3 aInfo;uniform float uTime;uniform float uCells;
varying vec3 vW;varying vec2 vU;varying vec3 vF;varying vec3 vS;varying vec3 vL;varying vec2 vM;
#ifdef KINGYO
float lat(float x){float s=(.5-x)/.8;float sp=iMisc.w;float amp=(.004+.070*s*s)*(.35+.75*sp);return amp*sin(iDir.w-s*5.0)+iMisc.z*.26*s*s;}
#else
float lat(float x){float s=(.5-x)/.8;float E=iMisc.w;float amp=(.004+.058*s*s)*(.14+.86*E);return amp*sin(iDir.w-s*4.6)+iMisc.z*.30*s*s;}
#endif
void main(){vec3 l=position;float W=aInfo.z;float az=abs(l.z);float sg=sign(l.z);float s=(.5-l.x)/.8;
  /* 胸びれ・腹びれ：体の外へ出ている部分だけ、付け根を中心に前後へゆったり漕ぐ */
  float fin=max(0.,az-W*.92);float pec=ss(.10,.20,s)*ss(.62,.40,s);
  #ifdef KINGYO
  float pd=.20+.75*(.5+.5*sin(uTime*(4.2+iMisc.x*2.2)+iMisc.x*40.+sg*.5));float pl=.16;
  #else
  float pd=iAux.y*2.4*sin(uTime*(3.2+iMisc.x*1.2)+iMisc.x*40.+sg*.6)+iAux.z*.9;float pl=.10;
  #endif
  l.x-=fin*pec*(pd*.85);l.z-=sg*fin*pec*(.10+.30*max(pd,0.));l.y-=fin*pec*(.35+.2*pd);
  /* 尾びれ：体の波より少しおくれて、先ほど大きく */
  float tl=ss(.86,1.34,s);l.z+=sin(iDir.w-s*4.6-tl*1.5)*pl*tl*tl*(.30+.70*iMisc.w);l.z*=1.-.16*tl*(.5+.5*sin(iDir.w*2.));
  float sl=(lat(l.x+.01)-lat(l.x-.01))/.02;float zz=l.z;l.z+=lat(l.x);l.x+=zz*sl*.9;
  vec3 F=normalize(iDir.xyz);vec3 S=normalize(cross(F,vec3(0.,1.,0.)));vec3 U=cross(S,F);float roll=iMisc.z*.22;vec3 S2=S*cos(roll)+U*sin(roll),U2=U*cos(roll)-S*sin(roll);
  float dome=az<W?.10*sqrt(max(0.,1.-az*az/(W*W))):0.;vec3 w=iPos.xyz+iPos.w*(F*l.x+U2*(l.y+dome*.6)+S2*l.z);
  vec3 Fb=normalize(F+S2*sl),Sb=normalize(S2-F*sl);vF=Fb;vS=Sb;vW=w;vL=vec3(s,l.z,W);vU=vec2((iMisc.y+aInfo.y)/uCells,aInfo.x);vM=vec2(iMisc.x,zz);gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`;
const PHF_FS=LIGHT+`uniform sampler2D tFish;uniform float uSat;varying vec3 vW;varying vec2 vU;varying vec3 vF;varying vec3 vS;varying vec3 vL;varying vec2 vM;
void main(){vec4 t=texture2D(tFish,vU);if(t.a<.02)discard;vec3 a=t.rgb*t.rgb;a=mix(vec3(dot(a,vec3(.3,.55,.15))),a,uSat);
  float q=clamp(vM.y/max(vL.z,.004),-1.4,1.4);float body=ss(1.12,.94,abs(q))*ss(1.02,.90,vL.x);float qq=clamp(q,-1.,1.);vec3 n=normalize(mix(vec3(0.,1.,0.),vS*qq*.92+vec3(0.,1.,0.)*sqrt(max(.03,1.-qq*qq*.85)),body));
  vec3 V=normalize(cameraPosition-vW);vec3 E=sunAt(vW)*shadowAt(vW+vec3(0.,.35,0.)+uSun*.35)*causAt(vW);vec3 amb=ambAt(vW,n);vec3 c=a*(E*sat(dot(n,uSun)*.72+.28)+amb*1.20);
  /* ひれは、うしろの光が透ける */c+=a*(1.-body)*(E*.22+amb*.35);
  float nh=sat(dot(n,normalize(V+uSun)));float sc=.7+.6*vn3(vec3(vL.x*70.,q*9.,vM.x*31.));
  #ifdef KINGYO
  c+=E*(pow(nh,24.)*.05+pow(nh,170.)*.22*sc*step(.45,sc))*body;
  #else
  c+=E*(pow(nh,30.)*.16+pow(nh,170.)*1.1*sc)*body;
  #endif
  
  float nk=sat(dot(n,normalize(V+vec3(0.,1.,0.))));c+=uAmbUp*exp(-uKD*max(uWD-vW.y,0.)*.6)*(pow(nk,20.)*.05+pow(nk,110.)*.24*sc)*body;
  gl_FragColor=vec4(waterPath(c,vW),t.a);}`;
const PHD_FS='uniform sampler2D tFish;varying vec2 vU;void main(){if(texture2D(tFish,vU).a<.45)discard;gl_FragColor=vec4(1.);}';
const FISH_FS=LIGHT+`
varying vec3 vW;varying vec3 vN;varying vec3 vO;varying vec3 vInfo;varying vec4 vM;
/* 鯉の模様。模様は体の立体座標で作る（背中の継ぎ目で模様が切れない） */
float sumi(vec2 cid,vec2 f,float seed,float side,float dens){return step(1.-dens,h21(cid+vec2(side*17.3,seed*31.7)))*ss(.36,.22,length(f*vec2(1.,1.15)));}
vec3 koiPal(float ty,float s,float vn,float side,float seed,vec3 o,vec2 cid0,vec2 f0,out float gloss,out float net){
  vec2 g=vec2(s*22.,vn*8.);g.y+=floor(g.x)*.5;vec2 cid=floor(g),f=fract(g)-.5;
  vec3 W=vec3(.95,.93,.88),Rd=vec3(.82,.11,.035),Bk=vec3(.03,.03,.035),Or=vec3(.95,.40,.07);
  vec3 q=vec3(o.x*5.,o.z*9.+o.y*5.,seed*17.);float pat=fbm3(q),pat2=fbm3(q*1.7+vec3(4.,9.,1.));
  float back=ss(.25,.5,vn);vec3 c;gloss=.55;net=.12;
  if(ty<.5){c=mix(W,Rd,ss(.50,.54,pat)*back);}                                                         /* 紅白 */
  else if(ty<1.5){c=mix(W,Rd*1.05,ss(.065,.05,length(vec2(o.x-.40,o.z*.9)))*ss(.45,.65,vn));}            /* 丹頂 */
  else if(ty<2.5){c=mix(Bk,Rd,ss(.52,.56,pat)*back);c=mix(c,W,ss(.6,.64,pat2)*back*.9);}                  /* 昭和 */
  else if(ty<3.5){c=vec3(.98,.74,.24);gloss=1.;net=.2;}                                                 /* 山吹 */
  else if(ty<4.5){c=mix(W,Rd,ss(.52,.56,pat)*back);c=mix(c,Bk,sumi(cid,f,seed,side,.14)*ss(.5,.65,pat2)*back*ss(.18,.3,s));} /* 三色 */
  else if(ty<5.5){c=vec3(.92,.92,.88);gloss=1.;net=.1;}                                                 /* プラチナ */
  else if(ty<6.5){c=mix(vec3(.85,.32,.10),vec3(.36,.45,.56),ss(.35,.55,vn));net=.45;gloss=.5;}          /* 浅黄 */
  else if(ty<7.5){c=mix(Or,vec3(.86,.22,.04),ss(.22,.12,s)*.8);c=mix(c,vec3(.98,.93,.85),ss(.60,.64,pat2)*back*ss(.2,.3,s)*.95);
    c=mix(c,Bk,sumi(cid,f,seed,side,.24)*ss(.48,.6,fbm3(q*.8+3.))*back*ss(.18,.25,s));net=.2;gloss=.75;}  /* 写真1右：オレンジに白と黒点 */
  else if(ty<8.5){c=mix(W,vec3(.95,.48,.12),ss(.27,.17,s)*ss(.22,.48,vn));c=mix(c,vec3(.97,.70,.45),ss(.86,1.,s)*.35);
    c=mix(c,Bk,sumi(cid,f,seed,side,.3)*ss(.6,.75,vn)*ss(.24,.32,s)*ss(.88,.78,s));net=.1;}                /* 写真1左：白、頭がオレンジ、背に黒点 */
  else{c=vec3(.98,.46,.10);gloss=1.;net=.15;}                                                           /* オレンジの光りもの */
  return c;}
void main(){vec3 V=normalize(cameraPosition-vW);vec3 n=normalize(vN);float seed=vM.x,ty=vM.y;
#ifdef FIN
  if(dot(n,V)<0.)n=-n;float fu=vInfo.x,fv=vInfo.y,part=vInfo.z;
  vec3 tint;float a;
  #ifdef KINGYO
  tint=ty<1.5?mix(vec3(.78,.13,.02),vec3(.9,.32,.08),fv):vec3(.05,.045,.045);a=ty<1.5?.7:.8;
  if(ty>.5&&ty<1.5)tint=mix(tint,vec3(1.,.95,.9),ss(.4,.8,fv)*.7);
  #else
  /* 鯉のひれ：半透明の白。オレンジ系の鯉は付け根に色がつく。昭和は胸びれの付け根が黒 */
  vec3 base=ty<1.5?vec3(1.,.86,.82):ty<2.5?vec3(.03):ty<3.5?vec3(1.,.78,.3):ty<4.5?vec3(1.,.86,.82):ty<5.5?vec3(.92,.92,.9):ty<6.5?vec3(.95,.45,.15):ty<7.5?vec3(.98,.48,.12):ty<8.5?vec3(.98,.72,.5):vec3(.98,.5,.12);
  tint=mix(base,vec3(.97,.96,.93),ss(.08,.7,fv));
  if(ty>1.5&&ty<2.5)tint=mix(vec3(.9,.9,.88),vec3(.04),ss(.5,.15,fv)*(part>3.5&&part<4.5?1.:.35));
  a=.72;if(part>5.5)tint=vec3(.93,.72,.58);
  #endif
  float ray=pow(.5+.5*cos(fu*6.2831*(part<1.5?9.:5.)),5.);
  #ifdef KINGYO
  a*=(1.-.45*fv*fv)*(.7+.3*ray)*ss(1.,.85,fv+.12*vn3(vec3(fu*9.,fv*3.,seed*30.)));a=min(a*1.25,.92);
  #else
  a*=(1.-.5*fv*fv)*(.72+.28*ray)*ss(1.,.72,fv+.22*vn3(vec3(fu*7.,fv*2.,seed*30.)));a=min(a*1.2,.9);if(part>5.5)a=.9;
  #endif
  tint=mix(tint,tint*1.25+.04,ray*.35);
  vec3 E=sunAt(vW)*shadowAt(vW+uSun*.4)*causAt(vW);vec3 c=tint*(E*.5+ambAt(vW,n)*1.45);
  c+=E*pow(sat(dot(n,normalize(V+uSun))),40.)*.15;
  gl_FragColor=vec4(waterPath(c,vW),a);
#else
  float s=vInfo.x,vn=vInfo.y,side=vInfo.z;
  #ifdef KINGYO
  vec2 sc=vec2(s*44.,vn*15.);
  #else
  vec2 sc=vec2(s*40.,vn*14.);
  #endif
  sc.y+=floor(sc.x)*.5;vec2 cid=floor(sc);vec2 f=fract(sc)-.5;
  float edge=ss(.25,.5,length(f*vec2(1.2,1.)));float rs=h21(cid+seed*31.);
  vec3 alb;float gloss=.6,net=.12;
  #ifdef KINGYO
  if(ty<1.5){alb=mix(vec3(.62,.045,.008),vec3(.80,.14,.012),ss(.25,.8,vn3(vec3(s*3.,vn*2.,seed*9.))));alb=mix(alb,alb*vec3(.75,.6,.6),ss(.6,.95,vn)*.5);
    alb=mix(alb,vec3(.95,.55,.25),ss(.35,.05,vn));
    if(ty>.5){float wp=fbm3(vec3(s*3.2,(vn-.5)*side*2.8+vn,seed*20.));alb=mix(alb,vec3(.98,.95,.90),ss(.5,.56,wp));}
    gloss=.8;net=.14;}
  else{alb=mix(vec3(.03,.026,.025),vec3(.11,.085,.06),ss(.45,.1,vn));gloss=.6;net=.2;}
  #else
  alb=koiPal(ty,s,vn,side,seed,vO,cid,f,gloss,net);
  #endif
  /* 目 */
  #ifdef KINGYO
  float eR=ty>1.5?.047:.035;vec2 ec=vec2(.42,.038);
  float er=length(vec2(vO.x-ec.x,vO.y-ec.y))/eR;float eye=ss(1.05,.7,er)*step(.01,abs(vO.z));
  /* 写真の金魚：上から見ると目は黒っぽく、ふちだけ少し琥珀色 */
  vec3 iris=ty>1.5?vec3(.10,.08,.05):vec3(.22,.12,.03);alb=mix(alb,mix(vec3(.008,.006,.005),iris,ss(.55,.9,er)),eye);gloss=mix(gloss,1.5,eye);net*=1.-eye;
  /* 口先は黄みがかったオレンジ */
  if(ty<1.5){alb=mix(alb,vec3(.92,.42,.06),ss(.15,.03,s)*.45*(1.-eye));alb=mix(alb,vec3(.95,.62,.30),ss(.03,.0,s)*.4);}
  #else
  /* 鯉の目：黒いひとみ、こがね色の虹彩、白っぽいふち。口先は淡い肌色。頭にはうろこがない */
  float er=length(vec2(vO.x-.396,vO.y-.016))/.024;float eye=ss(1.,.85,er)*step(.01,abs(vO.z));
  vec3 ecol=mix(vec3(.012),vec3(.55,.40,.16),ss(.42,.58,er));ecol=mix(ecol,vec3(.86,.83,.76),ss(.76,.9,er));
  alb=mix(alb,ecol,eye);gloss=mix(gloss,1.4,eye);alb=mix(alb,vec3(.96,.74,.60),ss(.035,.0,s)*.55);net*=ss(.17,.22,s);
  #endif
  float px=max(length(fwidth(sc.x)),length(fwidth(sc.y)));float vis=ss(.45,.18,px);
  net*=(1.-eye)*vis;alb*=1.-net*edge;alb*=.93+.14*rs*(1.-eye)*vis;
  /* えらぶた */
  alb*=1.-.18*ss(.018,0.,abs(s-.2-.025*sin(vn*3.14)))*ss(.15,.35,vn)*ss(.85,.6,vn)*(1.-eye);
  vec3 E=sunAt(vW)*shadowAt(vW+n*.25)*causAt(vW);vec3 amb=ambAt(vW,n);
  vec3 c=alb*(E*sat(dot(n,uSun)*.8+.2)+amb*1.15);
  vec3 H=normalize(V+uSun);float nh=sat(dot(n,H));
  float sh=mix(1.,(.75+.5*rs)*(1.-edge*.5),vis);
  c+=E*(pow(nh,24.)*.25+pow(nh,160.)*1.6*sh)*gloss;
  #ifndef KINGYO
  /* 空の光のつや：日かげの池でも、ぬれた背中がしっとり光る */
  float nk=sat(dot(n,normalize(V+vec3(0.,1.,0.))));c+=uAmbUp*exp(-uKD*max(uWD-vW.y,0.)*.6)*(pow(nk,18.)*.1+pow(nk,90.)*.35*sh)*gloss;
  #endif
  c+=vec3(.6,.75,.8)*pow(1.-sat(dot(n,V)),3.)*.06*uSunCol.g;
  gl_FragColor=vec4(waterPath(c,vW),1.);
#endif
}`;
const DEPTH_FS='void main(){gl_FragColor=vec4(1.);}';
/* 底（金魚：明るい水槽の底／鯉：泥） */
const FLOOR_VS='varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}';
const FLOOR_FS=LIGHT+`
varying vec3 vW;uniform float uKind;
void main(){vec3 n=vec3(0.,1.,0.);vec3 alb;
  if(uKind<.5){float g=vn3(vW*1.7),g2=vn3(vW*7.+3.),g3=fbm3(vW*.12);alb=mix(vec3(.40,.44,.45),vec3(.50,.53,.53),g)*(.92+.12*g2);alb*=.88+.2*g3;
    alb=mix(alb,alb*.82,ss(.6,.75,vn3(vW*.5+7.))*.5);}
  else{float g=fbm3(vW*.15);alb=mix(vec3(.03,.03,.025),vec3(.06,.055,.04),g);}
  vec3 E=sunAt(vW)*shadowAt(vW)*causAt(vW);vec3 c=alb*(E*sat(dot(n,uSun))+ambAt(vW,n));
  gl_FragColor=vec4(waterPath(c,vW),1.);}`;
/* 小石（インスタンス） */
const PEB_VS='attribute vec3 iCol;varying vec3 vW;varying vec3 vN;varying vec3 vC;void main(){mat4 M=modelMatrix*instanceMatrix;vec4 w=M*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(M)*normal);vC=iCol;gl_Position=projectionMatrix*viewMatrix*w;}';
const PEB_FS=LIGHT+`
varying vec3 vW;varying vec3 vN;varying vec3 vC;
void main(){vec3 n=normalize(vN);vec3 V=normalize(cameraPosition-vW);vec3 alb=vC*(.78+.4*vn3(vW*.9));
  alb=mix(alb,vec3(.18,.22,.10),ss(.6,.95,n.y)*ss(.5,.8,fbm3(vW*.35))*.3);
  vec3 E=sunAt(vW)*shadowAt(vW+n*.4)*causAt(vW);vec3 c=alb*(E*sat(dot(n,uSun))+ambAt(vW,n));
  c+=E*pow(sat(dot(n,normalize(V+uSun))),50.)*.12;gl_FragColor=vec4(waterPath(c,vW),1.);}`;
/* 光の網目：水面の波の高さの2階微分から、光が集まる度合いを出す（タイルして使う） */
const CAUS_FS=`uniform float uTime;varying vec2 vUv;const float TAU=6.2831853;
void main(){vec2 p=vUv;float t=uTime*.7;p+=.025*vec2(sin(TAU*(p.y*2.+.05*t)),cos(TAU*(p.x*2.-.04*t)));
  float hxx=0.,hyy=0.,hxy=0.;
  #define W(kx,ky,a,w,ph) {float c=a*cos(TAU*(kx*p.x+ky*p.y)+w*t+ph);hxx+=kx*kx*c;hyy+=ky*ky*c;hxy+=kx*ky*c;}
  W(2.,1.,1.,.8,.3) W(-1.,2.,.95,1.,2.1) W(1.,-3.,.6,-1.2,4.) W(3.,2.,.55,1.3,1.1) W(-3.,1.,.5,-1.1,5.5)
  W(4.,-2.,.32,1.7,.6) W(-2.,-4.,.3,-1.6,3.3) W(5.,1.,.22,2.,2.7) W(1.,5.,.2,-1.9,.2) W(-4.,4.,.18,2.2,4.8)
  float D=.075;float J=(1.-D*hxx)*(1.-D*hyy)-D*D*hxy*hxy;float I=min(1./(abs(J)+.09),8.);
  gl_FragColor=vec4(vec3(I/8.),1.);}`;
/* 水面の波紋（高さと速さを持つ網目） */
const RIP_FS=`uniform sampler2D tS;uniform vec2 uPx;uniform float uDamp;uniform vec4 uD[8];uniform int uN;uniform float uAsp;varying vec2 vUv;
void main(){vec4 c=texture2D(tS,vUv);float a=(texture2D(tS,vUv+vec2(uPx.x,0.)).r+texture2D(tS,vUv-vec2(uPx.x,0.)).r+texture2D(tS,vUv+vec2(0.,uPx.y)).r+texture2D(tS,vUv-vec2(0.,uPx.y)).r)*.25;
  c.g+=(a-c.r)*2.;c.g*=uDamp;c.r+=c.g;c.r*=.997;for(int i=0;i<8;i++){if(i>=uN)break;vec4 d=uD[i];float r=length((vUv-d.xy)*vec2(uAsp,1.))/d.z;if(r<1.)c.r-=(cos(r*3.14159)*.5+.5)*d.w;}gl_FragColor=c;}`;
/* 水面：屈折・映り込み・日のきらめき */
const SURF_FS=NOISE+`
uniform sampler2D tUnder;uniform sampler2D tRip;uniform mat4 uInvVP;uniform vec3 uCam;uniform float uTime;uniform float uWD;uniform vec4 uRipB;uniform vec2 uRipPx;
uniform vec3 uSun;uniform vec3 uSunCol;uniform float uEnv;uniform float uRefr;uniform float uGlint;uniform float uWave;uniform float uRipK;uniform float uWaveS;uniform float uF0;varying vec2 vUv;
float wh(vec2 p){p*=uWaveS;float t=uTime,h=0.;h+=.035*sin(dot(p,vec2(.9,.4))*.8+t*1.2);h+=.03*sin(dot(p,vec2(-.5,1.1))*1.0-t*1.4+1.7);
  h+=.03*(vn3(vec3(p*.9,t*.45))-.5)+.018*(vn3(vec3(p*2.1+7.,t*.7))-.5)+.008*(vn3(vec3(p*4.3-3.,t*1.1))-.5);return h*uWave;}
float rp(vec2 uv){return texture2D(tRip,uv).r;}
vec3 env(vec3 R){
  if(uEnv<.5){vec3 sky=mix(vec3(.75,.80,.82),vec3(1.05,1.07,1.08),ss(.2,1.,R.y));return sky*1.1;}
  /* 鯉の池：見上げた木々のすき間に青空（写真2）。少しぼけた映り込み */
  vec2 q=R.xz/(R.y+.25)*6.;float tt=uTime*.012;
  /* 葉のかたまり＋細かい葉の縁と小さなすき間（雲に見えないよう、縁をやや締める） */
  float c=fbm3(vec3(q*.9,1.3+tt))*.48+fbm3(vec3(q*3.1+5.,4.+tt*2.))*.3+fbm3(vec3(q*9.,7.))*.14+fbm3(vec3(q*24.,3.))*.08;
  float canopy=ss(.475,.51,c+.08*ss(.2,-.6,R.z));
  vec3 sky=mix(vec3(1.25,2.15,4.5),vec3(1.6,2.45,4.5),ss(.3,.9,R.y+.3*fbm3(vec3(q*.4,9.))));
  vec3 leaf=mix(vec3(.010,.016,.010),vec3(.035,.055,.03),fbm3(vec3(q*6.,2.)));
  return mix(sky,leaf,canopy);}
void main(){vec4 a=uInvVP*vec4(vUv*2.-1.,-1.,1.);vec4 b=uInvVP*vec4(vUv*2.-1.,1.,1.);a/=a.w;b/=b.w;vec3 rd=normalize(b.xyz-a.xyz);
  float tt=(uWD-uCam.y)/rd.y;vec3 P=uCam+rd*tt;vec2 pz=P.xz;float e=.12;
  float e2=e/uWaveS;float h0=wh(pz),hx=wh(pz+vec2(e2,0.)),hz=wh(pz+vec2(0.,e2));
  vec2 ruv=(pz-uRipB.xy)/uRipB.zw;float rx=rp(ruv+vec2(uRipPx.x,0.))-rp(ruv-vec2(uRipPx.x,0.)),rz=rp(ruv+vec2(0.,uRipPx.y))-rp(ruv-vec2(0.,uRipPx.y));
  vec3 n=normalize(vec3(-(hx-h0)/e2-rx*uRipK,1.,-(hz-h0)/e2-rz*uRipK));
  vec2 off=vec2(n.x,n.z)*uRefr;vec3 under=texture2D(tUnder,clamp(vUv+off,.001,.999)).rgb;
  vec3 R=reflect(rd,n);float fr=uF0+(1.-uF0)*pow(1.-sat(dot(-rd,n)),5.);
  vec3 c=mix(under,env(R),fr);
  float g=sat(dot(R,uSun));c+=uSunCol*(pow(g,350.)*2.4+pow(g,90.)*.06)*uGlint;
  gl_FragColor=vec4(c,1.);}`;
/* もみじと松葉（水面に浮かぶ）。iX＝(落ちてくる高さ, 種類 0もみじ/1松葉, 乱数, 反り) */
const LEAF_VS=`attribute vec4 iL;attribute vec4 iC;attribute vec4 iX;uniform float uWD;uniform float uTime;varying vec2 vP;varying vec3 vC;varying vec3 vW;varying vec3 vX;
void main(){vec2 p=position.xy;float s=iL.z,a=iL.w;vec2 r=vec2(p.x*cos(a)-p.y*sin(a),p.x*sin(a)+p.y*cos(a))*s;
  float fall=iX.x;vec3 w=vec3(iL.x+r.x,uWD+.2+fall*30.+sin(uTime*.8+iL.x*.3)*.03,iL.y+r.y);
  w.y+=(p.x*p.x+p.y*p.y)*s*.06*iX.w;vP=p;vC=iC.rgb;vW=w;vX=iX.yzw;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`;
/* イロハモミジ：7つの細い裂片（先がとがる・細かいぎざぎざ）＋細長い葉柄 */
const LEAF_MASK=`
float lobe(vec2 p,float an,float L,float Wd,float aa,inout float vein){vec2 d=vec2(sin(an),cos(an));float al=dot(p,d),ac=abs(p.x*d.y-p.y*d.x);float t=clamp(al/L,0.,1.);
  float hw=Wd*pow(t,.35)*pow(1.-t,.85)*(1.+.16*(abs(fract(al*26.)-.5)*2.-.5));float m=ss(hw+aa,hw-aa,ac)*ss(-.02,.03,al)*ss(L+aa,L-aa,al);
  if(m>.5)vein=min(vein,ac);return m;}
float leafMask(vec2 p,float aa,out float vein){p.y-=.06;vein=1.;float m=ss(.23+aa,.23-aa,length(p-vec2(0.,.03)));
  m=max(m,lobe(p,0.,.94,.27,aa,vein));m=max(m,lobe(p,.74,.9,.26,aa,vein));m=max(m,lobe(p,-.74,.9,.26,aa,vein));
  m=max(m,lobe(p,1.5,.74,.23,aa,vein));m=max(m,lobe(p,-1.5,.74,.23,aa,vein));m=max(m,lobe(p,2.25,.44,.17,aa,vein));m=max(m,lobe(p,-2.25,.44,.17,aa,vein));
  float st=ss(.02+aa,.02-aa,abs(p.x-.05*p.y*p.y))*ss(.05,0.,p.y)*ss(-1.0,-.95,p.y);return max(m,st);}
float needle(vec2 p,vec2 b,float an,float L,float aa){vec2 d=vec2(sin(an),cos(an));float al=dot(p-b,d),ac=abs((p.x-b.x)*d.y-(p.y-b.y)*d.x);float hw=.013*(1.-.4*clamp(al/L,0.,1.));
  return ss(hw+aa,hw-aa,ac)*ss(0.,.02,al)*ss(L,L-.04,al);}
float needleMask(vec2 p,float aa,float r){vec2 b=vec2(0.,-.92);float g=.05+.08*r;return max(max(needle(p,b,g,1.82,aa),needle(p,b,-g,1.78,aa)),ss(.05+aa,.05-aa,length(p-b-vec2(0.,.03))));}`;
const LEAF_FS=NOISE+LEAF_MASK+`uniform vec3 uSun;uniform vec3 uSunCol;uniform vec3 uAmbUp;varying vec2 vP;varying vec3 vC;varying vec3 vW;varying vec3 vX;
void main(){float aa=max(length(fwidth(vP))*.7,.004);float m,vein=1.;vec3 c;
  if(vX.x<.5){m=leafMask(vP,aa,vein);if(m<.02)discard;float r=length(vP-vec2(0.,.06));
    c=vC*(.82+.3*vn3(vec3(vP*5.,vX.y*9.)));c=mix(c,c*vec3(.75,.55,.85),ss(.35,0.,r)*.45);c=mix(c,c*vec3(1.15,1.05,.9)+.03,ss(.4,.9,r)*.35);
    c*=1.-.25*ss(.018,.0,vein)*ss(.85,.15,r);
    vec2 ps=vP-vec2(0.,.06);if(ps.y<-.15&&abs(ps.x-.05*ps.y*ps.y)<.035)c=mix(vC*.6,vec3(.55,.14,.08),.5);}
  else{m=needleMask(vP,aa,vX.y);if(m<.02)discard;c=mix(vec3(.22,.13,.06),mix(vec3(.55,.38,.16),vec3(.46,.36,.22),vX.y),ss(-.85,-.6,vP.y));}
  float d=.35+.65*uSun.y;vec3 col=c*(uSunCol*d*.45+uAmbUp*1.25);
  gl_FragColor=vec4(col,m);}`;
const LEAF_DFS=NOISE+LEAF_MASK+'varying vec2 vP;varying vec3 vX;void main(){float v;float m=vX.x<.5?leafMask(vP,.01,v):needleMask(vP,.01,vX.y);if(m<.5)discard;gl_FragColor=vec4(1.);}';
/* 画面全体の仕上げ */
const FS_VS='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const BRIGHT_FS='uniform sampler2D tS;uniform vec2 uTx;varying vec2 vUv;void main(){vec3 c=(texture2D(tS,vUv+uTx*vec2(-1,-1)).rgb+texture2D(tS,vUv+uTx*vec2(1,-1)).rgb+texture2D(tS,vUv+uTx*vec2(-1,1)).rgb+texture2D(tS,vUv+uTx).rgb)*.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(1.5,3.5,l),1.);}';
const BLUR_FS='uniform sampler2D tS;uniform vec2 uDir;varying vec2 vUv;void main(){vec3 c=texture2D(tS,vUv).rgb*.227;c+=(texture2D(tS,vUv+uDir*1.38).rgb+texture2D(tS,vUv-uDir*1.38).rgb)*.316;c+=(texture2D(tS,vUv+uDir*3.23).rgb+texture2D(tS,vUv-uDir*3.23).rgb)*.07;gl_FragColor=vec4(c,1.);}';
const POST_FS=`uniform sampler2D tS;uniform sampler2D tB;uniform float uExpo;uniform vec3 uGrade;uniform float uCon;varying vec2 vUv;
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){vec3 c=texture2D(tS,vUv).rgb+texture2D(tB,vUv).rgb*.25;c*=uExpo*uGrade;vec2 q=(vUv-.5)*vec2(1.,.8);c*=1.-.45*smoothstep(.3,.95,length(q)*1.3);
  c=pow(aces(c),vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),uCon);c+=(ign(gl_FragCoord.xy)-.5)/255.;gl_FragColor=vec4(c,1.);}`;

/* ===================================================================== 水槽をつくる */
function make(kind){const r=getR();if(!r)return null;const KOI=kind==='koi';const rnd=rng(KOI?7331:4242),rr=(a,b)=>a+(b-a)*rnd();
  const C=KOI?{WD:50,vmin:150,tilt:.07,fov:34,caTile:70,focus:30,causK:.3,KD:[.032,.031,.034],WCol:[.004,.0042,.004],ambUp:[.47,.46,.43],ambDn:[.02,.02,.018],sunCol:[1.1,1.05,.95],glintUV:[1.08,-.06],env:1,refr:.025,wave:.32,expo:.95,grade:[1.0,1.0,1.0],n:12,len:[40,60],y:[35,47],speed:[3.5,7],bias:.002}
                 :{WD:12,vmin:72,tilt:.16,fov:34,caTile:48,focus:8,causK:.9,KD:[.012,.0045,.0035],WCol:[.16,.22,.24],ambUp:[.20,.23,.24],ambDn:[.10,.10,.09],sunCol:[1.35,1.3,1.2],glintUV:[.14,.14],env:0,refr:.022,wave:1.1,expo:.72,grade:[1.02,1.0,.98],n:90,len:[6,10.5],y:[1.8,8.5],speed:[3,9],bias:.0025};
  if(window.__vmin)C.vmin=window.__vmin;const scene=new T.Scene();scene.background=new T.Color(0,0,0);const cam=new T.PerspectiveCamera(C.fov,1,1,2000);cam.up.set(0,0,-1);
  const U={uSun:{value:new T.Vector3(0,1,0)},uSunCol:{value:new T.Vector3(...C.sunCol)},uWD:{value:C.WD},uKD:{value:new T.Vector3(...C.KD)},uWCol:{value:new T.Vector3(...C.WCol)},uAmbUp:{value:new T.Vector3(...C.ambUp)},uAmbDn:{value:new T.Vector3(...C.ambDn)},uTime:{value:0},
    tShadow:{value:null},uShadowM:{value:new T.Matrix4()},uShTx:{value:1/1024},uBias:{value:C.bias},tCaus:{value:null},uCausTile:{value:C.caTile},uCausK:{value:C.causK},uFocus:{value:C.focus}};
  const casters=[];const addCaster=(m,d)=>{m.layers.enable(1);casters.push({m,main:m.material,d})};
  /* 底 */
  const fl=new T.Mesh(new T.PlaneGeometry(4000,4000),new T.ShaderMaterial({uniforms:Object.assign({uKind:{value:KOI?1:0}},U),vertexShader:FLOOR_VS,fragmentShader:FLOOR_FS}));fl.rotation.x=-PI/2;scene.add(fl);
  /* 魚 */
  const NF=C.n,fT=phTex(kind),fg=phGeo(kind);const iPos=new Float32Array(NF*4),iDir=new Float32Array(NF*4),iMisc=new Float32Array(NF*4),iAux=new Float32Array(NF*4);
  const aPos=new T.InstancedBufferAttribute(iPos,4).setUsage(T.DynamicDrawUsage),aDir=new T.InstancedBufferAttribute(iDir,4).setUsage(T.DynamicDrawUsage),aMisc=new T.InstancedBufferAttribute(iMisc,4).setUsage(T.DynamicDrawUsage),aAux=new T.InstancedBufferAttribute(iAux,4).setUsage(T.DynamicDrawUsage);
  for(const g of[fg]){g.setAttribute('iPos',aPos);g.setAttribute('iDir',aDir);g.setAttribute('iMisc',aMisc);g.setAttribute('iAux',aAux);g.instanceCount=NF}
  const defs=KOI?{}:{KINGYO:''};
  const fU=Object.assign({tFish:{value:fT},uCells:{value:PH[kind].n},uSat:{value:KOI?1.06:1.12}},U);
  const fishM=new T.ShaderMaterial({uniforms:fU,vertexShader:PHF_VS,fragmentShader:PHF_FS,defines:defs,side:T.DoubleSide,transparent:true,depthWrite:false,depthTest:true});
  const depM=new T.ShaderMaterial({uniforms:fU,vertexShader:PHF_VS,fragmentShader:PHD_FS,defines:defs,side:T.DoubleSide});
  const body=new T.Mesh(fg,fishM);body.frustumCulled=false;body.renderOrder=2;scene.add(body);addCaster(body,depM);
  /* 小石（鯉） */
  let peb=null;
  /* もみじ */
  const NL=190;let leafG=null,leafM=null,iL=null,iC=null,iX=null,aL=null,aC=null,aX=null,leaves=[];
  if(KOI){leafG=new T.InstancedBufferGeometry();const pg=new T.PlaneGeometry(2,2);leafG.setAttribute('position',pg.attributes.position);leafG.setIndex(pg.index);
    iL=new Float32Array(NL*4);iC=new Float32Array(NL*4);iX=new Float32Array(NL*4);aL=new T.InstancedBufferAttribute(iL,4).setUsage(T.DynamicDrawUsage);aC=new T.InstancedBufferAttribute(iC,4).setUsage(T.DynamicDrawUsage);aX=new T.InstancedBufferAttribute(iX,4).setUsage(T.DynamicDrawUsage);
    leafG.setAttribute('iL',aL);leafG.setAttribute('iC',aC);leafG.setAttribute('iX',aX);leafG.instanceCount=0;
    leafM=new T.ShaderMaterial({uniforms:U,vertexShader:LEAF_VS,fragmentShader:LEAF_FS,side:T.DoubleSide,depthTest:false,depthWrite:false,transparent:true});
    const ld=new T.ShaderMaterial({uniforms:U,vertexShader:LEAF_VS,fragmentShader:LEAF_DFS,side:T.DoubleSide});
    var leafMesh=new T.Mesh(leafG,ld);leafMesh.frustumCulled=false;leafMesh.layers.set(1);scene.add(leafMesh);
    var leafScene=new T.Scene();var leafVis=new T.Mesh(leafG,leafM);leafVis.frustumCulled=false;leafScene.add(leafVis)}
  /* 画面全体の処理 */
  const fsS=new T.Scene(),fsC=new T.OrthographicCamera(-1,1,1,-1,0,1),fsM=new T.Mesh(new T.PlaneGeometry(2,2));fsM.frustumCulled=false;fsS.add(fsM);
  const fsMat=(fs,u)=>new T.ShaderMaterial({vertexShader:FS_VS,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false});
  const pass=(m,t)=>{fsM.material=m;r.setRenderTarget(t);r.render(fsS,fsC)};
  const causRT=new T.WebGLRenderTarget(512,512,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,depthBuffer:false});U.tCaus.value=causRT.texture;
  const causM=fsMat(CAUS_FS,{uTime:U.uTime});
  const SH=1024,shRT=new T.WebGLRenderTarget(SH,SH,{depthTexture:new T.DepthTexture(SH,SH,T.UnsignedIntType)});U.tShadow.value=shRT.depthTexture;
  const shCam=new T.OrthographicCamera(-1,1,1,-1,1,4000);shCam.up.set(0,0,-1);shCam.layers.set(1);
  const FT=HDR?T.HalfFloatType:T.UnsignedByteType;
  let underRT=null,compRT=null,b1=null,b2=null,W0=0,H0=0;
  const surfU={tUnder:{value:null},tRip:{value:null},uInvVP:{value:new T.Matrix4()},uCam:{value:new T.Vector3()},uTime:U.uTime,uWD:U.uWD,uRipB:{value:new T.Vector4()},uRipPx:{value:new T.Vector2()},uSun:U.uSun,uSunCol:U.uSunCol,uEnv:{value:C.env},uRefr:{value:C.refr},uGlint:{value:KOI?0.:1},uWave:{value:C.wave},uRipK:{value:KOI?30:22},uWaveS:{value:KOI?.1:.5},uF0:{value:KOI?.045:.02}};
  const surfM=fsMat(SURF_FS,surfU);
  const brU={tS:{value:null},uTx:{value:new T.Vector2()}},brM=fsMat(BRIGHT_FS,brU);const blU={tS:{value:null},uDir:{value:new T.Vector2()}},blM=fsMat(BLUR_FS,blU);
  const poU={tS:{value:null},tB:{value:null},uExpo:{value:C.expo},uGrade:{value:new T.Vector3(...C.grade)},uCon:{value:0}},poM=fsMat(POST_FS,poU);
  /* 波紋 */
  const RW=192;let RH=192,ripA=null,ripB=null;const ripU={tS:{value:null},uPx:{value:new T.Vector2()},uDamp:{value:.986},uD:{value:Array.from({length:8},()=>new T.Vector4())},uN:{value:0},uAsp:{value:1}},ripM=fsMat(RIP_FS,ripU);const drops=[];
  let bounds={x0:-10,x1:10,z0:-10,z1:10},sb={x0:-10,x1:10,z0:-10,z1:10};
  const boundsAt=(y)=>{let x0=-1e9,x1=1e9,z0=-1e9,z1=1e9;const v=new T.Vector3(),o=cam.position;
    for(const[sx,sy]of[[-1,-1],[1,-1],[-1,1],[1,1]]){v.set(sx,sy,.5).unproject(cam);const d=v.sub(o).normalize();const t=(y-o.y)/d.y;const px=o.x+d.x*t,pz=o.z+d.z*t;if(sx<0)x0=max(x0,px);else x1=min(x1,px);if(sy>0)z0=max(z0,pz);else z1=min(z1,pz)}return{x0,x1,z0,z1}};
  function resize(w,h){const W=max(2,w|0),H=max(2,h|0);if(W===W0&&H===H0)return;W0=W;H0=H;{const cv=r.domElement;if(cv.width<W||cv.height<H)r.setSize(max(cv.width,W),max(cv.height,H),false)}
    const asp=W/H;cam.aspect=asp;const tv=Math.tan(C.fov*PI/360),th=tv*asp;const camH=C.WD+C.vmin/2/min(tv,th);cam.position.set(0,camH,camH*C.tilt);cam.lookAt(0,0,0);cam.updateProjectionMatrix();cam.updateMatrixWorld();
    bounds=boundsAt((C.y[0]+C.y[1])/2);sb=boundsAt(C.WD);
    /* 光の向き：きらめきを置きたい画面位置で、水面の反射が太陽に向くようにする */
    const v=new T.Vector3(C.glintUV[0]*2-1,1-C.glintUV[1]*2,.5).unproject(cam);const d=v.sub(cam.position).normalize();const t=(C.WD-cam.position.y)/d.y;const Pp=cam.position.clone().addScaledVector(d,t);
    const Rv=new T.Vector3(d.x,-d.y,d.z).normalize();U.uSun.value.copy(Rv.lerp(new T.Vector3(0,1,0),.04).normalize());
    const cx=(sb.x0+sb.x1)/2,cz=(sb.z0+sb.z1)/2,ext=max(sb.x1-sb.x0,sb.z1-sb.z0)*.62;shCam.left=-ext;shCam.right=ext;shCam.top=ext;shCam.bottom=-ext;shCam.near=1;shCam.far=4000;shCam.position.set(cx,0,cz).addScaledVector(U.uSun.value,900);shCam.lookAt(cx,0,cz);shCam.updateProjectionMatrix();shCam.updateMatrixWorld();
    U.uShadowM.value.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(shCam.projectionMatrix).multiply(shCam.matrixWorldInverse);
    for(const t of[underRT,compRT,b1,b2,ripA,ripB])if(t){if(t.depthTexture)t.depthTexture.dispose();t.dispose()}
    underRT=new T.WebGLRenderTarget(W,H,{type:FT,depthBuffer:true});compRT=new T.WebGLRenderTarget(W,H,{type:FT,depthBuffer:false});
    b1=new T.WebGLRenderTarget(max(1,W>>2),max(1,H>>2),{type:FT,depthBuffer:false});b2=new T.WebGLRenderTarget(max(1,W>>2),max(1,H>>2),{type:FT,depthBuffer:false});
    RH=max(32,Math.round(RW*(sb.z1-sb.z0)/(sb.x1-sb.x0)));const ro={type:HDR?T.HalfFloatType:T.FloatType,depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter};ripA=new T.WebGLRenderTarget(RW,RH,ro);ripB=new T.WebGLRenderTarget(RW,RH,ro);
    surfU.uRipB.value.set(sb.x0,sb.z0,sb.x1-sb.x0,sb.z1-sb.z0);surfU.uRipPx.value.set(1/RW,1/RH);ripU.uPx.value.set(1/RW,1/RH);ripU.uAsp.value=(sb.x1-sb.x0)/(sb.z1-sb.z0);
    if(!fish.length)initFish();if(KOI&&!leaves.length)initLeaves()}
  function buildPebbles(){const N=2600,g=new T.SphereGeometry(1,9,7);g.scale(1,.5,1);const m=new T.InstancedMesh(g,new T.ShaderMaterial({uniforms:U,vertexShader:PEB_VS,fragmentShader:PEB_FS}),N);const col=new Float32Array(N*3);
    const M=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler(),v=new T.Vector3(),sc=new T.Vector3();const x0=sb.x0-15,x1=sb.x1+15,z0=sb.z0-15,z1=sb.z1+15;
    for(let i=0;i<N;i++){const rad=pow(rnd(),1.6)*4.5+1.6;v.set(rr(x0,x1),rad*.15,rr(z0,z1));e.set(rr(-.2,.2),rr(0,TAU),rr(-.2,.2));q.setFromEuler(e);sc.set(rad*rr(.8,1.25),rad,rad*rr(.75,1.2));M.compose(v,q,sc);m.setMatrixAt(i,M);
      const k=rnd(),b=rr(.45,.9);let c=k<.35?[.36,.35,.32]:k<.6?[.42,.33,.22]:k<.8?[.55,.52,.46]:k<.92?[.30,.32,.24]:[.22,.15,.12];col.set([c[0]*b,c[1]*b,c[2]*b],i*3)}
    g.setAttribute('iCol',new T.InstancedBufferAttribute(col,3));m.frustumCulled=false;scene.add(m);addCaster(m,new T.ShaderMaterial({vertexShader:'void main(){gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.);}',fragmentShader:DEPTH_FS}));peb=m}
  /* ---------- 群れ ---------- */
  const fish=[];const ord=[];
  function upload(){if(ord.length!==NF){ord.length=0;for(let i=0;i<NF;i++)ord.push(i)}for(let i=1;i<NF;i++){const v=ord[i];let j=i-1;while(j>=0&&fish[ord[j]].y>fish[v].y){ord[j+1]=ord[j];j--}ord[j+1]=v}
    for(let i=0;i<NF;i++){const f=fish[ord[i]],i4=i*4;iPos[i4]=f.x;iPos[i4+1]=f.y;iPos[i4+2]=f.z;iPos[i4+3]=f.L;iDir[i4]=f.dx;iDir[i4+1]=0;iDir[i4+2]=f.dz;iDir[i4+3]=f.ph;iMisc[i4]=f.seed;iMisc[i4+1]=f.ty;iMisc[i4+2]=f.bend;iMisc[i4+3]=KOI?f.E:f.sp;iAux[i4]=0;iAux[i4+1]=f.pad;iAux[i4+2]=f.fold;iAux[i4+3]=f.lean}
    aPos.needsUpdate=aDir.needsUpdate=aMisc.needsUpdate=aAux.needsUpdate=true}
  function initFish(){for(let i=0;i<NF;i++){let ty;if(KOI)ty=[0,1,6,0,3,2,4,5,1,7,0,2][i%12];else{const k=rnd();ty=k<.40?0:k<.62?2:k<.80?4:k<.90?1:k<.95?5:3}/* 鯉：0紅白 1三色 2山吹 3丹頂 4昭和 5浅黄 6オレンジ 7白写り ／ 金魚：0朱 1更紗 2濃い赤 3黒 4橙 5白に赤 */
      const L=rr(C.len[0],C.len[1])*(ty===3&&!KOI?.9:1);const a=rr(0,TAU);
      fish.push({x:rr(bounds.x0,bounds.x1),z:rr(bounds.z0,bounds.z1),y:rr(C.y[0],C.y[1]),vx:cos(a)*3,vz:sin(a)*3,dx:cos(a),dz:sin(a),ph:rnd()*TAU,bend:0,L,ty,seed:rnd(),ty_:rr(C.y[0],C.y[1]),dart:0,wa:a,sp:0,
        h:a,w:0,v:KOI?L*rr(.08,.15):rr(3,6),vb:KOI?L*rr(.12,.24):rr(C.speed[0],C.speed[1]),E:.1,mode:0,mt:0,pause:0,pad:.2,fold:0,lean:(rnd()<.5?-1:1)*rr(.15,.32)});}}
  /* 鯉の泳ぎ（12/25 作り直し）：本物の池の鯉は、あまり動かない。
     ・ふだんは体長の0.1〜0.25倍/秒でゆっくり進み、長くゆるい弧をえがく（曲がり方は10秒くらいかけて少しずつ変わる）
     ・よく止まる。止まっている間は、胸びれだけで浮かび、惰性でわずかに流れる
     ・それぞれ「居場所」があり、そのまわりをうろうろする。居場所は1分ほどかけてゆっくり移る
     ・画面の外へ出ていくのは、たまに（1匹ずつ、数分に1回くらい）。しばらくすると戻ってくる */
  function stepKoi(dt,t){const b=bounds,BW=b.x1-b.x0,BH=b.z1-b.z0,RR=min(BW,BH)*.15;
    for(let i=0;i<NF;i++){const f=fish[i];
      if(f.hx==null){f.hx=rr(b.x0+BW*.26,b.x1-BW*.26);f.hz=rr(b.z0+BH*.14,b.z1-BH*.14);f.ht=rr(20,70);f.kt=0;f.kap=0;f.ex=0;f.exn=rr(70,320)}
      f.ht-=dt;if(f.ht<=0){f.ht=rr(45,110);f.hx=clamp(f.hx+rr(-.30,.30)*BW,b.x0+BW*.26,b.x1-BW*.26);f.hz=clamp(f.hz+rr(-.30,.30)*BH,b.z0+BH*.14,b.z1-BH*.14)}
      f.kt-=dt;if(f.kt<=0){f.kt=rr(7,18);f.kap=rnd()<.3?0:(rnd()<.5?-1:1)*rr(.012,.075)}
      /* たまの遠出：ほかの鯉が出ていない時だけ */
      if(f.ex>0){f.ex-=dt;if(f.ex<=0)f.exn=rr(150,420)}else{f.exn-=dt;if(f.exn<=0){let busy=0;for(let j=0;j<NF;j++)if(fish[j].ex>0)busy++;if(busy<1){f.ex=rr(22,36);const a=rr(0,TAU);f.ox=(b.x0+b.x1)/2+cos(a)*(BW*.5+f.L*1.6);f.oz=(b.z0+b.z1)/2+sin(a)*(BH*.5+f.L*1.6)}else f.exn=rr(20,60)}}
      /* 行き先：居場所のまわりの1点へ、ゆっくり向かう。着いたら、次の行き先を思いつくまで、そこで漂う */
      const away=f.ex>8;f.tt=(f.tt||0)-dt;if(f.tx==null||f.tt<=0){f.tt=rr(10,28);const a=rr(0,TAU),q=Math.sqrt(rnd());f.tx=clamp(f.hx+cos(a)*q*BW*.30,b.x0+f.L*.55,b.x1-f.L*.55);f.tz=clamp(f.hz+sin(a)*q*BH*.24,b.z0+f.L*.6,b.z1-f.L*.6)}
      const tx=(away?f.ox:f.tx)-f.x,tz=(away?f.oz:f.tz)-f.z,td=hypot(tx,tz)+1e-3;let gx=tx/td,gz=tz/td;const near=clamp(td/(f.L*1.3),0,1);
      /* 画面のふち：遠出の時のほかは、鼻先が出る前に内へ向きを変える */
      let out=0;if(!(f.ex>0)){const la=f.L*.6+f.v*4,px=f.x+f.dx*la,pz=f.z+f.dz*la,m=f.L*.2,k=6/f.L;
        if(px<b.x0+m){gx+=(b.x0+m-px)*k;out=1}if(px>b.x1-m){gx-=(px-b.x1+m)*k;out=1}if(pz<b.z0+m){gz+=(b.z0+m-pz)*k;out=1}if(pz>b.z1-m){gz-=(pz-b.z1+m)*k;out=1}}
      /* ほかの鯉：ぶつかる前にそっとよける。重なる時は深さを変える */
      for(let j=0;j<NF;j++){if(j===i)continue;const g=fish[j],dx=g.x-f.x,dz=g.z-f.z,d=hypot(dx,dz)+1e-3,dy=abs(g.y-f.y),md=(f.L+g.L)*.40;
        if(d<md&&dy<14){const w=(1-d/md)*.55;gx-=dx/d*w;gz-=dz/d*w;if(f.y<g.y)f.ty_=min(f.ty_,g.y-12)}}
      /* 曲がる速さ：ゆるい弧（kap）＋行きたい向きへの小さな修正。小回りはしない */
      const hd=atan2(gz,gx),dh=atan2(sin(hd-f.h),cos(hd-f.h)),wm=clamp(1.3*f.v/f.L,.17,.30),wt=clamp((f.kap*(out?0:.8)+dh*.45)*(.25+.75*near),-wm,wm);/* 着いたあとは、向きもほとんど変えない */
      f.w+=clamp(wt-f.w,-.40*dt,.40*dt);f.h+=f.w*dt;f.dx=cos(f.h);f.dz=sin(f.h);
      /* 速さ：よく止まって漂う。動く時は、尾をゆっくりふって→すべる */
      if(f.pause>0)f.pause-=dt;else if(!away&&!out&&rnd()<dt*.012)f.pause=rr(4,9);
      const vt=(f.pause>0?f.L*.02:f.L*.02+f.vb*(.78+.3*sin(t*.05+f.seed*9))*near*(abs(dh)>1.3?.3:1))*(away?1.25:1);
      if(!f.mode&&f.v<vt*.72){f.mode=1;f.mt=rr(1.4,3.2)}
      if(f.mode){f.mt-=dt;if(f.mt<=0||f.v>vt*1.3)f.mode=0}
      f.E+=((f.mode?.5:.05)-f.E)*min(1,dt*(f.mode?1.2:.8));
      const drag=.20;f.v+=(drag*vt*2.9*f.E-drag*f.v)*dt;f.v=max(0,f.v-abs(f.w)*f.v*.3*dt);
      f.x+=f.dx*f.v*dt;f.z+=f.dz*f.v*dt;
      f.ph+=TAU*(.10+1.1*f.v/f.L+.30*f.E)*pow(55/f.L,.2)*dt;
      f.bend+=(clamp(.7*f.w/max(f.v,f.L*.12)*f.L,-.6,.6)-f.bend)*min(1,dt*2.0);
      if(rnd()<dt*.03)f.ty_=rr(C.y[0],C.y[1]);f.y+=(f.ty_-f.y)*min(1,dt*.10);
      /* 胸びれ：ゆっくりの時に漕ぐ。速い時はたたむ */
      f.pad+=(clamp(1-f.v/f.L/.22,0,1)*(1-f.E*.7)*.32+abs(f.w)*.25-f.pad)*min(1,dt*1.5);f.fold+=(clamp((f.v/f.L-.3)/.35,0,1)*f.E*.9-f.fold)*min(1,dt*2);
      if(C.WD-f.y<8&&rnd()<dt*.3*(.3+f.E))drops.push([f.x+f.dx*f.L*.42,f.z+f.dz*f.L*.42,.016,.0018])}
    upload()}
  function stepFish(dt,t){const m=KOI?.9:.7;const bx0=bounds.x0,bx1=bounds.x1,bz0=bounds.z0,bz1=bounds.z1;
    const gx=(bx0+bx1)/2+(bx1-bx0)*.3*sin(t*.05),gz=(bz0+bz1)/2+(bz1-bz0)*.32*sin(t*.037+1);
    for(let i=0;i<NF;i++){const f=fish[i];let fx=0,fz=0,cx=0,cz=0,ax=0,az=0,nn=0;
      for(let j=0;j<NF;j++){if(j===i)continue;const g=fish[j],dx=g.x-f.x,dz=g.z-f.z,d2=dx*dx+dz*dz,md=(f.L+g.L)*.5;
        if(d2<md*md&&d2>1e-6){const d=sqrt(d2),k=(1-d/md)/d*(KOI?6:9);fx-=dx*k;fz-=dz*k}
        if(d2<(f.L*3)*(f.L*3)){cx+=dx;cz+=dz;ax+=g.vx;az+=g.vz;nn++}}
      if(nn){fx+=cx/nn*(KOI?.06:.02);fz+=cz/nn*(KOI?.06:.02);fx+=(ax/nn-f.vx)*(KOI?.25:.08);fz+=(az/nn-f.vz)*(KOI?.25:.08)}
      f.wa+=(sin(t*.31+f.seed*40)*.6+sin(t*.83+f.seed*17)*.4)*dt*(KOI?.5:1.6);const wf=KOI?2.:4.;fx+=cos(f.wa)*wf;fz+=sin(f.wa)*wf;
      if(KOI){fx+=(gx-f.x)*.012;fz+=(gz-f.z)*.012}
      const mg=f.L*m,kb=KOI?.8:2.5;if(f.x<bx0+mg)fx+=(bx0+mg-f.x)*kb;if(f.x>bx1-mg)fx-=(f.x-bx1+mg)*kb;if(f.z<bz0+mg)fz+=(bz0+mg-f.z)*kb;if(f.z>bz1-mg)fz-=(f.z-bz1+mg)*kb;
      f.vx+=fx*dt;f.vz+=fz*dt;
      if(f.dart>0)f.dart-=dt;else if(rnd()<dt*(KOI?.02:.06))f.dart=rr(.4,1.1);
      const base=mix(C.speed[0],C.speed[1],.5+.5*sin(t*(KOI?.13:.4)+f.seed*50));const want=base*(f.dart>0?(KOI?1.6:2.6):1);
      let sp=hypot(f.vx,f.vz)||1e-3;const ns=sp+(want-sp)*min(1,dt*(f.dart>0?4:1.2));f.vx*=ns/sp;f.vz*=ns/sp;sp=ns;
      /* 向き：急に曲がりすぎない */
      const ha=atan2(f.dz,f.dx),va=atan2(f.vz,f.vx);let dd=va-ha;dd=atan2(sin(dd),cos(dd));const mt=(KOI?.9:3.2)*dt*(f.dart>0?2:1);const na=ha+clamp(dd,-mt,mt);
      const yawR=(na-ha)/max(dt,1e-3);f.dx=cos(na);f.dz=sin(na);f.vx=f.dx*sp;f.vz=f.dz*sp;f.bend+=(clamp(-yawR*(KOI?.9:.35),-1,1)-f.bend)*min(1,dt*4);
      f.x+=f.vx*dt;f.z+=f.vz*dt;if(rnd()<dt*.12)f.ty_=rr(C.y[0],C.y[1]);f.y+=(f.ty_-f.y)*min(1,dt*.3);
      f.ph+=dt*((KOI?3.2:7)+sp/f.L*(KOI?9:6));f.sp=clamp(sp/(C.speed[1]*1.2),0,1.3);
      
      if(f.y>C.WD-(KOI?16:5)&&rnd()<dt*(KOI?.35:.5))drops.push([f.x+f.dx*f.L*.45,f.z+f.dz*f.L*.45,KOI?.018:.012,KOI?.0025:.0015])}
    upload()}
  const LCOL=[[.80,.22,.42],[.62,.06,.12],[.50,.24,.45],[.42,.25,.42],[.92,.42,.22],[.85,.22,.08],[.74,.16,.30],[.92,.72,.18]],LW=[.22,.16,.17,.1,.12,.11,.08,.04];
  const pickC=()=>{let k=rnd(),i=0;while(i<LW.length-1&&(k-=LW[i])>0)i++;const c=LCOL[i],j=rr(.88,1.1);return[c[0]*j,c[1]*j,c[2]*j]};
  const newLeaf=(x,z,fall)=>{const nd=rnd()<.07;return{x,z,s:nd?rr(4.5,6.5):rr(2.6,4.0),a:rr(0,TAU),va:rr(-.05,.05),vx:0,vz:0,c:nd?[0,0,0]:pickC(),type:nd?1:0,r:rnd(),curl:rr(.2,1),fall,landed:!fall}};
  function initLeaves(){const W=sb.x1-sb.x0,H=sb.z1-sb.z0,cl=[];for(let k=0;k<6;k++)cl.push([sb.x0+rr(.1,.9)*W,sb.z0+rr(.05,.95)*H,rr(8,16)]);
    for(let i=0;i<NL-12;i++){let x,z;if(rnd()<.62){const c=cl[floor(rnd()*cl.length)],a=rr(0,TAU),d=c[2]*sqrt(-2*Math.log(max(rnd(),1e-4)))*.7;x=c[0]+cos(a)*d;z=c[1]+sin(a)*d}else{x=sb.x0-10+rnd()*(W+20);z=sb.z0-10+rnd()*(H+20)}
      leaves.push(newLeaf(x,z,0))}}
  let nextFall=4;
  function stepLeaves(dt,t){if(!KOI)return;const W=sb.x1-sb.x0+30,H=sb.z1-sb.z0+30,cx=.45,cz=.22;
    nextFall-=dt;if(nextFall<=0){nextFall=rr(7,14);const l=newLeaf(rr(sb.x0,sb.x1),rr(sb.z0,sb.z1),1);l.type=0;l.s=rr(2.4,3.6);l.c=pickC();if(leaves.length<NL)leaves.push(l);else{const i=floor(rnd()*leaves.length);if(!leaves[i].fall)leaves[i]=l}}
    for(const l of leaves){if(l.fall>0){l.fall=max(0,l.fall-dt*.4);l.a+=dt*1.6;l.x+=sin(t*2.1+l.r*9)*dt*7;if(l.fall===0&&!l.landed){l.landed=true;drops.push([l.x,l.z,.022,.005])}continue}
      for(const f of fish){if(C.WD-f.y>9)continue;const hx=f.x+f.dx*f.L*.2,hz=f.z+f.dz*f.L*.2,dx=l.x-hx,dz=l.z-hz,d=hypot(dx,dz)+1e-3,R=f.L*.34;
        if(d<R){const k=(1-d/R)*dt*(1-(C.WD-f.y)/9)*3;l.vx+=(dx/d*.7+f.dx*.5)*f.v*k;l.vz+=(dz/d*.7+f.dz*.5)*f.v*k;l.va+=(rnd()-.5)*k*.5}}
      l.vx+=(cx-l.vx)*min(1,dt*.35);l.vz+=(cz-l.vz)*min(1,dt*.35);l.va*=1-min(1,dt*.2);
      l.x+=l.vx*dt;l.z+=l.vz*dt;l.a+=l.va*dt;
      if(l.x>sb.x1+15)l.x-=W;if(l.x<sb.x0-15)l.x+=W;if(l.z>sb.z1+15)l.z-=H;if(l.z<sb.z0-15)l.z+=H}
    leaves.forEach((l,i)=>{iL.set([l.x,l.z,l.s,l.a],i*4);iC.set([l.c[0],l.c[1],l.c[2],0],i*4);iX.set([l.fall*l.fall,l.type,l.r,l.curl],i*4)});leafG.instanceCount=leaves.length;aL.needsUpdate=aC.needsUpdate=aX.needsUpdate=true}
  let pre=false,acc=0,cur=0;
  return {draw(x,w,h,dpr,t,dt,scale){if(!fT.ok)return false;const s=min(dpr,2)*(scale||1);resize(w*s,h*s);
    if(!pre){pre=true;for(let i=0;i<180;i++){if(KOI)stepKoi(1/30,i/30);else stepFish(1/30,i/30)}}
    U.uTime.value=t;if(KOI)stepKoi(dt,t);else stepFish(dt,t);stepLeaves(dt,t);
    if(rnd()<dt*(KOI?.05:.4))drops.push([rr(sb.x0,sb.x1),rr(sb.z0,sb.z1),KOI?.012:.01,KOI?.0012:.0012]);
    pass(causM,causRT);
    for(const c of casters)c.m.material=c.d;r.setRenderTarget(shRT);r.clear();r.render(scene,shCam);for(const c of casters)c.m.material=c.main;
    r.setRenderTarget(underRT);r.render(scene,cam);
    /* 波紋 */
    acc+=min(dt,.1);let n=0;while(acc>1/60&&n<3){acc-=1/60;n++;const ds=drops.splice(0,8);ds.forEach((d,i)=>ripU.uD.value[i].set((d[0]-sb.x0)/(sb.x1-sb.x0),(d[1]-sb.z0)/(sb.z1-sb.z0),d[2]*(KOI?1:1.6),d[3]));ripU.uN.value=ds.length;
      ripU.tS.value=(cur?ripB:ripA).texture;pass(ripM,cur?ripA:ripB);cur=1-cur}if(drops.length>20)drops.length=20;
    surfU.tRip.value=(cur?ripB:ripA).texture;surfU.tUnder.value=underRT.texture;
    const vp=new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);surfU.uInvVP.value.copy(vp).invert();surfU.uCam.value.copy(cam.position);
    pass(surfM,compRT);
    if(KOI&&leaves.length){r.setRenderTarget(compRT);r.autoClear=false;r.render(leafScene,cam);r.autoClear=true}
    brU.tS.value=compRT.texture;brU.uTx.value.set(1/compRT.width,1/compRT.height);pass(brM,b1);
    for(let k=0;k<2;k++){blU.tS.value=b1.texture;blU.uDir.value.set(1/b1.width,0);pass(blM,b2);blU.tS.value=b2.texture;blU.uDir.value.set(0,1/b1.height);pass(blM,b1)}
    poU.tS.value=compRT.texture;poU.tB.value=b1.texture;r.setViewport(0,0,W0,H0);pass(poM,null);
    x.drawImage(r.domElement,0,r.domElement.height-H0,W0,H0,0,0,w,h);return true},U,surfU,poU,fish,bounds:()=>bounds,sim(dt,n,t0){for(let i=0;i<n;i++){if(KOI)stepKoi(dt,t0+i*dt);else stepFish(dt,t0+i*dt)}}}}

/* =====================================================================
   水族館：大水槽を横から見る（写真4）
   - 水は距離で青く沈む。日の光は水面の波で束になり、光の筋として水中に差す
     （視線に沿って数十点で光を足し合わせる：水面の光の網目を太陽の向きにたどって明るさを決める）
   - 水面は下から見上げる：真上の円（スネルの窓）だけ空が見え、外側は水中を映す鏡になる
   - 銀色のイワシの群れ（群れのルール：離れる・そろえる・集まる＋群れの目標を追う）、サメ2匹、底の砂と岩、浮遊物
   ===================================================================== */
const AQ_VS=NOISE+`
attribute vec4 iPos;attribute vec4 iDir;attribute vec4 iMisc;attribute vec3 aInfo;
#ifdef FIN
attribute vec3 aRoot;
#endif
uniform float uTime;varying vec3 vW;varying vec3 vN;varying vec3 vO;varying vec3 vInfo;varying vec4 vM;
float lat(float x){float s=(.5-x)/.8;
#ifdef SHARK
  return (.004+.05*s*s)*sin(iDir.w-s*3.6)+iMisc.z*.22*s*s;
#else
  return (.006+.075*s*s)*(.55+.6*iMisc.w)*sin(iDir.w-s*5.6)+iMisc.z*.3*s*s;
#endif
}
void main(){vec3 l=position;vec3 n=normal;
#ifdef FIN
  float part=aInfo.z;
  if(part>3.5&&part<4.5){vec3 pv=aRoot;vec3 r=l-pv;
  #ifdef SHARK
    float a=.06*sin(uTime*.5+iMisc.x*20.)*sign(pv.z);
  #else
    float a=(.25+.25*sin(uTime*4.+iMisc.x*40.))*sign(pv.z);
  #endif
    float c=cos(a),s_=sin(a);r=vec3(r.x,c*r.y-s_*r.z,s_*r.y+c*r.z);l=pv+r;}
#endif
  float sl=(lat(l.x+.01)-lat(l.x-.01))/.02;l.z+=lat(l.x);n=normalize(vec3(n.x-sl*n.z,n.y,n.z));
  vec3 F=normalize(iDir.xyz);vec3 S=normalize(cross(F,vec3(0.,1.,0.)));vec3 U=cross(S,F);
#ifdef SHARK
  float roll=iMisc.z*.2;
#else
  float roll=iMisc.z*.45+.14*sin(uTime*.8+iMisc.x*40.);
#endif
  vec3 S2=S*cos(roll)+U*sin(roll),U2=U*cos(roll)-S*sin(roll);
  vec3 w=iPos.xyz+iPos.w*(F*l.x+U2*l.y+S2*l.z);
  vW=w;vN=F*n.x+U2*n.y+S2*n.z;vO=position;vInfo=aInfo;vM=iMisc;
  gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`;
const AQ_LIGHT=NOISE+`
uniform vec3 uSunDir;uniform vec3 uSunCol;uniform float uSurfY;uniform vec3 uSig;uniform vec3 uKd;uniform vec3 uAmbUp;uniform vec3 uAmbDn;uniform sampler2D tCaus;uniform float uCausTile;uniform float uTime;
vec3 sunAt(vec3 p){return uSunCol*exp(-uKd*max(uSurfY-p.y,0.)/uSunDir.y);}
float causAt(vec3 p){float d=max(uSurfY-p.y,0.);vec2 q=(p.xz+uSunDir.xz/uSunDir.y*d)/uCausTile;
  float pa=log2(max(max(length(dFdx(q)),length(dFdy(q)))*512.,1e-4));float lod=max(clamp(log2(1.+d/90.),0.,5.),pa+.3);return mix(1.,min(textureLod(tCaus,q,lod).r*8.,3.),.75);}
vec3 ambAt(vec3 p,vec3 n){return mix(uAmbDn,uAmbUp,n.y*.5+.5)*exp(-uKd*max(uSurfY-p.y,0.)*.8);}
/* 水中から見たまわり：上ほど明るく、真上は空の窓 */
vec3 envUW(vec3 R,float d){float up=R.y;vec3 c=mix(vec3(.004,.022,.036),vec3(.05,.20,.27),ss(-.7,.25,up));c=mix(c,vec3(.35,.8,.95),ss(.4,.85,up));c+=vec3(1.6,2.2,2.4)*ss(.8,.95,up);return c*exp(-uKd*d*.6);}`;
const AQ_FS=AQ_LIGHT+`
varying vec3 vW;varying vec3 vN;varying vec3 vO;varying vec3 vInfo;varying vec4 vM;
void main(){vec3 V=normalize(cameraPosition-vW);vec3 n=normalize(vN);float seed=vM.x;float d=max(uSurfY-vW.y,0.);
  vec3 E=sunAt(vW)*causAt(vW);
#ifdef FIN
  if(dot(n,V)<0.)n=-n;float fu=vInfo.x,fv=vInfo.y;
  #ifdef SHARK
  vec3 alb=vec3(.16,.165,.17)*(1.-.35*ss(.6,1.,fv));vec3 c=alb*(E*sat(dot(n,uSunDir)*.6+.4)*.8+ambAt(vW,n));gl_FragColor=vec4(c,1.);
  #else
  float ray=pow(.5+.5*cos(fu*6.2831*7.),4.);vec3 c=vec3(.55,.68,.72)*(E*.25+ambAt(vW,n)*1.4)*(.8+.4*ray);
  gl_FragColor=vec4(c,.62*(1.-.45*fv)*ss(1.,.8,fv));
  #endif
#else
  float s=vInfo.x,vn=vInfo.y;vec3 amb=ambAt(vW,n);vec3 c;
  #ifdef SHARK
  vec3 alb=mix(vec3(.62,.63,.62),vec3(.15,.155,.16),ss(.38,.52,vn));alb*=.9+.16*fbm3(vW*.04+seed*9.);
  c=alb*(E*sat(dot(n,uSunDir)*.7+.3)+amb);c+=E*pow(sat(dot(n,normalize(V+uSunDir))),28.)*.06;
  float er=length(vec2(vO.x-.425,vO.y-.012))/.012;c=mix(c,vec3(.01),ss(1.,.7,er)*step(.01,abs(vO.z)));
  #else
  /* 銀の体：わき腹は鏡のように上の明るさを映す。向きが変わると、きらっと光る */
  vec3 R=reflect(-V,n);float back=ss(.6,.8,vn),belly=ss(.3,.12,vn);
  vec3 mir=envUW(normalize(R+vec3(0.,.35,0.)),d)*1.25+vec3(.62,.68,.7)*(E*.22+amb*.7);
  vec3 dors=vec3(.03,.075,.1)*(E*.5+amb*2.2);
  c=mix(mir,dors,back);c=mix(c,c*1.12+amb*.25,belly);
  float sp=sat(dot(R,uSunDir));c+=E*(pow(sp,40.)*1.2+pow(sp,300.)*7.)*(1.-back);
  c*=1.-.35*ss(.006,.0,abs(vn-.6-.03*sin(s*9.)))*step(.1,s);
  float er=length(vec2(vO.x-.448,vO.y-.006))/.018;float eye=ss(1.,.75,er)*step(.005,abs(vO.z));c=mix(c,mix(vec3(.005),vec3(.6,.62,.6)*(amb+E*.2),ss(.5,.7,er)),eye);
  #endif
  gl_FragColor=vec4(c,1.);
#endif
}`;
const AQ_FLOOR_FS=AQ_LIGHT+`varying vec3 vW;void main(){vec3 n=vec3(0.,1.,0.);
  float rip=sin(dot(vW.xz,vec2(.09,.035))+fbm3(vec3(vW.xz*.01,1.))*6.);n=normalize(vec3(cos(dot(vW.xz,vec2(.09,.035)))*.06,1.,0.));
  vec3 alb=mix(vec3(.26,.24,.20),vec3(.36,.34,.28),fbm3(vec3(vW.xz*.02,3.)))*(.9+.12*rip)*(.9+.15*vn3(vec3(vW.xz*.3,5.)));
  vec3 E=sunAt(vW)*mix(1.,causAt(vW),.6);gl_FragColor=vec4(alb*(E*sat(dot(n,uSunDir))+ambAt(vW,n)),1.);}`;
const AQ_ROCK_FS=AQ_LIGHT+`varying vec3 vW;varying vec3 vN;void main(){vec3 n=normalize(vN);float g=fbm3(vW*.03);
  vec3 alb=mix(vec3(.16,.15,.13),vec3(.30,.28,.23),g)*(.8+.3*vn3(vW*.15));alb=mix(alb,vec3(.18,.24,.14),ss(.5,.9,n.y)*ss(.45,.7,fbm3(vW*.05+3.))*.6);
  vec3 E=sunAt(vW)*mix(1.,causAt(vW),.4);gl_FragColor=vec4(alb*.8*(E*sat(dot(n,uSunDir)*.8+.2)+ambAt(vW,n)),1.);}`;
const AQ_ROCK_VS='varying vec3 vW;varying vec3 vN;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}';
/* 水の体積：視線ぞいに光を足す（光の筋）。半分の解像度で計算し、深さを見ながらなめらかに広げて粒々を消す */
const AQ_COMMON=NOISE+`
uniform sampler2D tDepth;uniform mat4 uInvVP;uniform vec3 uCam;uniform float uSurfY;uniform vec3 uSunDir;uniform vec3 uSunAir;uniform vec3 uSunCol;uniform vec3 uSig;uniform vec3 uKd;uniform vec3 uScat;uniform vec3 uAmbIn;uniform float uTime;varying vec2 vUv;
vec3 wpos(vec2 uv,float z){vec4 c=uInvVP*vec4(uv*2.-1.,z*2.-1.,1.);return c.xyz/c.w;}
void rayAt(vec2 uv,out vec3 rd,out float dist,out float ts,out float tEnd){float z=texture2D(tDepth,uv).r;vec3 far=wpos(uv,1.);rd=normalize(far-uCam);
  dist=z>=.99999?1e5:length(wpos(uv,z)-uCam);ts=rd.y>1e-3?(uSurfY-uCam.y)/rd.y:1e5;tEnd=min(min(dist,ts),3200.);}`;
const AQ_INS_FS=AQ_COMMON+`
uniform sampler2D tCaus;uniform float uShaftTile;uniform float uShaftK;uniform float uFrame;
float shaft(vec3 p){float d=max(uSurfY-p.y,0.);vec2 q=(p.xz+uSunDir.xz/uSunDir.y*d)/uShaftTile;float lod=clamp(2.+log2(1.+d/50.),0.,7.);
  float c=textureLod(tCaus,q,lod).r*8.;return mix(1.,pow(max(c,0.),1.6)*.8,uShaftK);}
void main(){vec3 rd;float dist,ts,tEnd;rayAt(vUv,rd,dist,ts,tEnd);
  float g=.62,mu=dot(rd,uSunDir);float ph=(1.-g*g)/pow(1.+g*g-2.*g*mu,1.5)*.25;
  vec3 T=vec3(1.),L=vec3(0.);float j=h21(gl_FragCoord.xy*.731+vec2(uFrame*17.31,uFrame*3.7)),tp=0.;float tM=min(tEnd,2000.);
  for(int i=0;i<32;i++){float a=(float(i)+j)/32.;float t=tM*a*a;float dt=t-tp;tp=t;vec3 p=uCam+rd*t;float d=max(uSurfY-p.y,0.);
    vec3 Li=uSunCol*exp(-uKd*d/uSunDir.y)*shaft(p)*ph+uAmbIn*exp(-uKd*d*.8);vec3 Ts=exp(-uSig*dt);L+=T*uScat*Li*(1.-Ts)/uSig;T*=Ts;}
  {float dt=tEnd-tp;vec3 p=uCam+rd*(tp+tEnd)*.5;float d=max(uSurfY-p.y,0.);vec3 Li=uSunCol*exp(-uKd*d/uSunDir.y)*ph+uAmbIn*exp(-uKd*d*.8);vec3 Ts=exp(-uSig*dt);L+=T*uScat*Li*(1.-Ts)/uSig;}
  gl_FragColor=vec4(L,tEnd);}`;
const AQ_COMP_FS=AQ_COMMON+`
uniform sampler2D tScene;uniform sampler2D tL;uniform vec2 uLRes;
float hw(vec2 q){float t=uTime;return 2.4*sin(dot(q,vec2(.021,.013))+t*.9)+1.8*sin(dot(q,vec2(-.017,.026))-t*1.1)+5.*(vn3(vec3(q*.025,t*.25))-.5)+2.2*(vn3(vec3(q*.07,t*.55))-.5);}
void main(){vec3 rd;float dist,ts,tEnd;rayAt(vUv,rd,dist,ts,tEnd);
  /* 光：まわり4x4を、深さの近いものだけ重みをつけて平均 */
  vec2 pp=vUv*uLRes-.5;vec2 b=floor(pp),fr=pp-b;vec3 L=vec3(0.);float W=0.;
  for(int y=-1;y<=2;y++)for(int x=-1;x<=2;x++){vec2 o=vec2(float(x),float(y));vec4 s=texture2D(tL,(b+o+.5)/uLRes);
    vec2 dd=o-fr;float wg=exp(-dot(dd,dd)*.55);float wz=1./(.02+abs(s.a-tEnd)/max(tEnd,1.));float w=wg*wz;L+=s.rgb*w;W+=w;}
  L/=max(W,1e-5);
  vec3 T=exp(-uSig*tEnd);vec3 bg=vec3(0.);
  if(dist<ts&&dist<1e4)bg=texture2D(tScene,vUv).rgb;
  else if(ts<1e4){vec3 P=uCam+rd*ts;vec2 q=P.xz;float e=3.;float h0=hw(q),hx=hw(q+vec2(e,0.)),hz=hw(q+vec2(0.,e));
    vec3 nu=normalize(vec3(-(hx-h0)/e,1.,-(hz-h0)/e));float ci=dot(rd,nu);float st2=(1.-ci*ci)*1.777;float win=ss(1.,.88,st2);
    /* 窓の外は水中を映す鏡（暗い青）。窓の中は明るい空と、太陽のきらめき */
    vec3 refl=uScat/uSig*uAmbIn*.55*exp(-uKd*uSurfY*.4);bg=refl*(1.+.6*ss(.2,.8,abs(hx-h0)/e));
    if(st2<1.){vec3 tr=refract(rd,-nu,1.333);float F=.02+.98*pow(1.-sat(dot(tr,nu)),5.);
      vec3 sky=vec3(1.4,1.9,2.3)*2.2+uSunCol*60.*pow(sat(dot(tr,uSunAir)),1400.)+uSunCol*1.5*pow(sat(dot(tr,uSunAir)),30.);bg=mix(bg,sky,(1.-F)*win);}}
  gl_FragColor=vec4(bg*T+L,1.);}`;
/* 浮遊物（小さな粒）：深さで隠れるものは描かない */
const AQ_SNOW_VS=`attribute float aS;uniform float uTime;uniform vec3 uBoxMin;uniform vec3 uBoxSize;uniform float uPx;varying float vA;varying float vD;
void main(){vec3 p=position;p+=vec3(sin(uTime*.07+aS*40.)*20.,-uTime*(1.+aS*2.),cos(uTime*.05+aS*30.)*20.);p=mod(p-uBoxMin,uBoxSize)+uBoxMin;
  vec4 mv=viewMatrix*vec4(p,1.);vD=-mv.z;gl_Position=projectionMatrix*mv;gl_PointSize=max(1.2,(1.5+aS*2.5)*uPx*120./vD);vA=.35+.65*fract(aS*7.3);}`;
const AQ_SNOW_FS=`uniform sampler2D tDepth;uniform vec2 uRes;uniform vec3 uSig;varying float vA;varying float vD;
void main(){vec2 c=gl_PointCoord-.5;float r=length(c);if(r>.5)discard;if(gl_FragCoord.z>texture2D(tDepth,gl_FragCoord.xy/uRes).r)discard;
  vec3 col=vec3(.55,.75,.8)*vA*exp(-uSig*vD)*smoothstep(.5,.15,r)*.55;gl_FragColor=vec4(col,1.);}`;
function makeAquarium(){const r=getR();if(!r)return null;const rnd=rng(9191),rr=(a,b)=>a+(b-a)*rnd();
  const SURF=500,sunDir=new T.Vector3(-.16,1,-.2).normalize(),sunAir=new T.Vector3(-.3,1.,-.38).normalize();
  const sig=new T.Vector3(.0034,.00115,.00095),scat=new T.Vector3(.00027,.00057,.00062),kd=new T.Vector3(.0062,.0029,.0026);
  const scene=new T.Scene();scene.background=new T.Color(0,0,0);const cam=new T.PerspectiveCamera(62,1,5,4000);cam.position.set(0,190,460);
  const U={uSunDir:{value:sunDir},uSunCol:{value:new T.Vector3(3.6,3.6,3.5)},uSurfY:{value:SURF},uSig:{value:sig},uKd:{value:kd},uAmbUp:{value:new T.Vector3(.55,.85,.95)},uAmbDn:{value:new T.Vector3(.03,.07,.09)},tCaus:{value:null},uCausTile:{value:95},uTime:{value:0}};
  /* 光の網目（金魚・鯉と同じ計算） */
  const fsS=new T.Scene(),fsC=new T.OrthographicCamera(-1,1,1,-1,0,1),fsM=new T.Mesh(new T.PlaneGeometry(2,2));fsM.frustumCulled=false;fsS.add(fsM);
  const fsMat=(fs,u)=>new T.ShaderMaterial({vertexShader:FS_VS,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false});
  const pass=(m,t)=>{fsM.material=m;r.setRenderTarget(t);r.render(fsS,fsC)};
  const causRT=new T.WebGLRenderTarget(512,512,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,depthBuffer:false});U.tCaus.value=causRT.texture;
  const causM=fsMat(CAUS_FS,{uTime:U.uTime});
  /* 底と岩 */
  const FLY=-160;const fl=new T.Mesh(new T.PlaneGeometry(8000,8000),new T.ShaderMaterial({uniforms:U,vertexShader:FLOOR_VS,fragmentShader:AQ_FLOOR_FS}));fl.rotation.x=-PI/2;fl.position.y=FLY;scene.add(fl);
  const rockM=new T.ShaderMaterial({uniforms:U,vertexShader:AQ_ROCK_VS,fragmentShader:AQ_ROCK_FS});
  for(const[x,z,sx,sy,sz]of[[-560,-700,200,120,160],[-260,-1050,280,170,200],[480,-850,240,140,190],[760,-500,150,90,130],[120,-1400,380,230,260],[-700,-1500,300,200,240]]){
    const g=new T.IcosahedronGeometry(1,4);const pa=g.attributes.position;const v=new T.Vector3();const sd=rnd()*50;
    for(let i=0;i<pa.count;i++){v.fromBufferAttribute(pa,i);const k=1+.28*sin(v.x*2.1+sd)*cos(v.y*1.7+sd*.7)+.14*sin(v.z*4.3+v.x*3.1+sd)+.07*sin(v.y*9.+v.z*7.+sd);v.multiplyScalar(k);pa.setXYZ(i,v.x,max(v.y,-.2),v.z)}
    g.computeVertexNormals();const m=new T.Mesh(g,rockM);m.position.set(x,FLY+sy*.25,z);m.scale.set(sx,sy,sz);m.rotation.y=rnd()*TAU;scene.add(m)}
  /* イワシの群れ */
  const NB=600,PI_=PROF.iwashi;const bg=bodyGeo(PI_,26,1),fg=finGeo(PI_,'iwashi');
  const iPos=new Float32Array(NB*4),iDir=new Float32Array(NB*4),iMisc=new Float32Array(NB*4);
  const aPos=new T.InstancedBufferAttribute(iPos,4).setUsage(T.DynamicDrawUsage),aDir=new T.InstancedBufferAttribute(iDir,4).setUsage(T.DynamicDrawUsage),aMisc=new T.InstancedBufferAttribute(iMisc,4).setUsage(T.DynamicDrawUsage);
  for(const g of[bg,fg]){g.setAttribute('iPos',aPos);g.setAttribute('iDir',aDir);g.setAttribute('iMisc',aMisc);g.instanceCount=NB}
  const fb=new T.Mesh(bg,new T.ShaderMaterial({uniforms:U,vertexShader:AQ_VS,fragmentShader:AQ_FS}));fb.frustumCulled=false;scene.add(fb);
  const ff=new T.Mesh(fg,new T.ShaderMaterial({uniforms:U,vertexShader:AQ_VS,fragmentShader:AQ_FS,defines:{FIN:''},side:T.DoubleSide,transparent:true,depthWrite:false}));ff.frustumCulled=false;ff.renderOrder=3;scene.add(ff);
  /* サメ */
  const NS=2,PS=PROF.same;const sbg=bodyGeo(PS,36,1.15),sfg=finGeo(PS,'same');const sPos=new Float32Array(NS*4),sDir=new Float32Array(NS*4),sMisc=new Float32Array(NS*4);
  const asP=new T.InstancedBufferAttribute(sPos,4).setUsage(T.DynamicDrawUsage),asD=new T.InstancedBufferAttribute(sDir,4).setUsage(T.DynamicDrawUsage),asM=new T.InstancedBufferAttribute(sMisc,4).setUsage(T.DynamicDrawUsage);
  for(const g of[sbg,sfg]){g.setAttribute('iPos',asP);g.setAttribute('iDir',asD);g.setAttribute('iMisc',asM);g.instanceCount=NS}
  const sb_=new T.Mesh(sbg,new T.ShaderMaterial({uniforms:U,vertexShader:AQ_VS,fragmentShader:AQ_FS,defines:{SHARK:''}}));sb_.frustumCulled=false;scene.add(sb_);
  const sf_=new T.Mesh(sfg,new T.ShaderMaterial({uniforms:U,vertexShader:AQ_VS,fragmentShader:AQ_FS,defines:{SHARK:'',FIN:''},side:T.DoubleSide}));sf_.frustumCulled=false;scene.add(sf_);
  /* 浮遊物 */
  const NP=700,pp=new Float32Array(NP*3),ps=new Float32Array(NP),boxMin=new T.Vector3(-450,10,-500),boxSize=new T.Vector3(900,SURF-20,960);
  for(let i=0;i<NP;i++){pp.set([boxMin.x+rnd()*boxSize.x,boxMin.y+rnd()*boxSize.y,boxMin.z+rnd()*boxSize.z],i*3);ps[i]=rnd()}
  const pg=new T.BufferGeometry();pg.setAttribute('position',new T.BufferAttribute(pp,3));pg.setAttribute('aS',new T.BufferAttribute(ps,1));
  const snowU={uTime:U.uTime,uBoxMin:{value:boxMin},uBoxSize:{value:boxSize},uPx:{value:1},tDepth:{value:null},uRes:{value:new T.Vector2()},uSig:{value:sig}};
  const snow=new T.Points(pg,new T.ShaderMaterial({uniforms:snowU,vertexShader:AQ_SNOW_VS,fragmentShader:AQ_SNOW_FS,transparent:true,depthTest:false,depthWrite:false,blending:T.AdditiveBlending}));snow.frustumCulled=false;const snowS=new T.Scene();snowS.add(snow);
  /* 画面の処理 */
  const FT=HDR?T.HalfFloatType:T.UnsignedByteType;let sceneRT=null,compRT=null,insRT=null,b1=null,b2=null,W0=0,H0=0,frame=0;
  const wU={tScene:{value:null},tDepth:{value:null},tL:{value:null},uLRes:{value:new T.Vector2()},uInvVP:{value:new T.Matrix4()},uCam:{value:new T.Vector3()},uSurfY:{value:SURF},uSunDir:{value:sunDir},uSunAir:{value:sunAir},uSunCol:U.uSunCol,uSig:{value:sig},uKd:{value:kd},uScat:{value:scat},uAmbIn:{value:new T.Vector3(.16,.24,.32)},
    tCaus:U.tCaus,uShaftTile:{value:170},uShaftK:{value:.85},uTime:U.uTime,uFrame:{value:0}},insM=fsMat(AQ_INS_FS,wU),wM=fsMat(AQ_COMP_FS,wU);
  const brU={tS:{value:null},uTx:{value:new T.Vector2()}},brM=fsMat(BRIGHT_FS,brU);const blU={tS:{value:null},uDir:{value:new T.Vector2()}},blM=fsMat(BLUR_FS,blU);
  const poU={tS:{value:null},tB:{value:null},uExpo:{value:.66},uGrade:{value:new T.Vector3(.88,1.0,1.08)},uCon:{value:.45}},poM=fsMat(POST_FS,poU);
  function resize(w,h){const W=max(2,w|0),H=max(2,h|0);if(W===W0&&H===H0)return;W0=W;H0=H;{const cv=r.domElement;if(cv.width<W||cv.height<H)r.setSize(max(cv.width,W),max(cv.height,H),false)}
    cam.aspect=W/H;cam.fov=W<H?64:48;cam.updateProjectionMatrix();
    for(const t of[sceneRT,compRT,insRT,b1,b2])if(t){if(t.depthTexture)t.depthTexture.dispose();t.dispose()}
    sceneRT=new T.WebGLRenderTarget(W,H,{type:FT,depthTexture:new T.DepthTexture(W,H,T.UnsignedIntType)});compRT=new T.WebGLRenderTarget(W,H,{type:FT,depthBuffer:false});
    const hw_=max(1,W>>1),hh_=max(1,H>>1);insRT=new T.WebGLRenderTarget(hw_,hh_,{type:HDR?T.HalfFloatType:T.FloatType,depthBuffer:false,minFilter:T.NearestFilter,magFilter:T.NearestFilter});wU.uLRes.value.set(hw_,hh_);
    b1=new T.WebGLRenderTarget(max(1,W>>2),max(1,H>>2),{type:FT,depthBuffer:false});b2=new T.WebGLRenderTarget(max(1,W>>2),max(1,H>>2),{type:FT,depthBuffer:false});
    snowU.uRes.value.set(W,H);snowU.uPx.value=H/844}
  /* ---------- 群れ ---------- */
  const fish=[];const tgt=new T.Vector3();
  const tgtAt=t=>{tgt.set(18*sin(t*.031),285+22*sin(t*.047),10+30*sin(t*.023));return tgt};const MR=t=>170+35*sin(t*.037);
  tgtAt(0);for(let i=0;i<NB;i++){const a=rnd()*TAU,R0=rr(140,200);fish.push({x:tgt.x+cos(a)*R0,y:tgt.y+rr(-60,60),z:tgt.z+sin(a)*R0,vx:-sin(a)*40,vy:0,vz:cos(a)*40,L:rr(22,31),seed:rnd(),ph:rnd()*TAU,bend:0,amp:.5,h:a+PI/2});
    iMisc[i*4]=fish[i].seed;iMisc[i*4+1]=0}
  const grid=new Map(),CS=60,fract_=v=>v-floor(v);
  function stepSchool(dt,t){tgtAt(t);grid.clear();for(let i=0;i<NB;i++){const f=fish[i],k=floor(f.x/CS)+','+floor(f.y/CS)+','+floor(f.z/CS);let c=grid.get(k);if(!c)grid.set(k,c=[]);c.push(i)}
    for(let i=0;i<NB;i++){const f=fish[i];let sx=0,sy=0,sz=0,ax=0,ay=0,az=0,cx=0,cy=0,cz=0,n=0;const gx=floor(f.x/CS),gy=floor(f.y/CS),gz=floor(f.z/CS);
      for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)for(let c=-1;c<=1;c++){const l=grid.get((gx+a)+','+(gy+b)+','+(gz+c));if(!l)continue;
        for(const j of l){if(j===i)continue;const g=fish[j],dx=g.x-f.x,dy=g.y-f.y,dz=g.z-f.z,d2=dx*dx+dy*dy+dz*dz;if(d2>3600)continue;
          if(d2<520){const k=1/(d2+20);sx-=dx*k;sy-=dy*k;sz-=dz*k}ax+=g.vx;ay+=g.vy;az+=g.vz;cx+=g.x;cy+=g.y;cz+=g.z;n++}}
      let fx=sx*900,fy=sy*900,fz=sz*900;if(n){fx+=(ax/n-f.vx)*1.6+(cx/n-f.x)*.35;fy+=(ay/n-f.vy)*1.6+(cy/n-f.y)*.35;fz+=(az/n-f.vz)*1.6+(cz/n-f.z)*.35}
      /* 渦：中心の軸のまわりを同じ向きに回る＋決まった半径・高さの帯に寄る */
      const rx=f.x-tgt.x,rz=f.z-tgt.z,rd=hypot(rx,rz)+1,R0=MR(t)*(.7+.6*f.seed),ux=-rz/rd,uz=rx/rd;
      fx+=(ux*44-f.vx)*.9+(-rx/rd)*(rd-R0)*.06;fz+=(uz*44-f.vz)*.9+(-rz/rd)*(rd-R0)*.06;fy+=(tgt.y+(fract_(f.seed*7.31)-.5)*250-f.y)*.05;
      if(f.y<FLY+80)fy+=(FLY+80-f.y)*.5;if(f.y>SURF-40)fy-=(f.y-SURF+40)*.5;
      f.vx+=fx*dt;f.vy+=fy*dt;f.vz+=fz*dt;f.vy*=1-min(1,dt*.9);
      let sp=hypot(f.vx,f.vy,f.vz)||1;const ns=clamp(sp,24,52);f.vx*=ns/sp;f.vy*=ns/sp;f.vz*=ns/sp;sp=ns;
      const h=atan2(f.vz,f.vx);let dh=atan2(sin(h-f.h),cos(h-f.h));const mt=2.4*dt;dh=clamp(dh,-mt,mt);const nh=f.h+dh;const hs=hypot(f.vx,f.vz);f.vx=cos(nh)*hs;f.vz=sin(nh)*hs;
      f.bend+=(clamp(dh/max(dt,1e-3)/sp*f.L*1.0,-.8,.8)-f.bend)*min(1,dt*5);f.h=nh;
      f.x+=f.vx*dt;f.y+=f.vy*dt;f.z+=f.vz*dt;f.ph+=dt*(11+sp/f.L*5);f.amp=clamp((sp-24)/28,0,1);
      const i4=i*4;iPos[i4]=f.x;iPos[i4+1]=f.y;iPos[i4+2]=f.z;iPos[i4+3]=f.L;iDir[i4]=f.vx;iDir[i4+1]=f.vy*.6;iDir[i4+2]=f.vz;iDir[i4+3]=f.ph;iMisc[i4+2]=f.bend;iMisc[i4+3]=f.amp}
    aPos.needsUpdate=aDir.needsUpdate=aMisc.needsUpdate=true}
  const sharks=[{a0:0,rx:600,rz:420,cx:0,cz:-300,y:395,w:.075,L:250,ph:0,seed:.3},{a0:2.9,rx:680,rz:460,cx:60,cz:-420,y:305,w:-.06,L:215,ph:1,seed:.7}];
  function stepSharks(dt,t){sharks.forEach((k,i)=>{const a=k.a0+t*k.w,x=k.cx+cos(a)*k.rx,z=k.cz+sin(a)*k.rz,y=k.y+28*sin(t*.07+i*2);
      const dx=-sin(a)*k.rx*Math.sign(k.w),dz=cos(a)*k.rz*Math.sign(k.w),dl=hypot(dx,dz);k.ph+=dt*2.2;
      const curv=k.rx*k.rz/pow(dl,3);const bend=clamp(curv*k.L*.9,0,.5)*Math.sign(k.w);
      const i4=i*4;sPos[i4]=x;sPos[i4+1]=y;sPos[i4+2]=z;sPos[i4+3]=k.L;sDir[i4]=dx/dl;sDir[i4+1]=.03*cos(t*.07+i*2);sDir[i4+2]=dz/dl;sDir[i4+3]=k.ph;sMisc[i4]=k.seed;sMisc[i4+1]=1;sMisc[i4+2]=bend;sMisc[i4+3]=.5});
    asP.needsUpdate=asD.needsUpdate=asM.needsUpdate=true}
  let pre=false;
  return {draw(x,w,h,dpr,t,dt,scale){const s=min(dpr,2)*(scale||1);resize(w*s,h*s);
    if(!pre){pre=true;for(let i=0;i<240;i++)stepSchool(1/30,i/30-8)}
    U.uTime.value=t;stepSchool(min(dt,.05),t);stepSharks(dt,t);frame++;
    cam.position.set(sin(t*.05)*14,215+sin(t*.07)*6,470);cam.lookAt(sin(t*.04)*10,282,0);cam.updateMatrixWorld();
    pass(causM,causRT);
    r.setRenderTarget(sceneRT);r.render(scene,cam);
    const vp=new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);wU.uInvVP.value.copy(vp).invert();wU.uCam.value.copy(cam.position);wU.tScene.value=sceneRT.texture;wU.tDepth.value=sceneRT.depthTexture;wU.uFrame.value=frame%64;
    wU.tL.value=null;pass(insM,insRT);wU.tL.value=insRT.texture;pass(wM,compRT);
    snowU.tDepth.value=sceneRT.depthTexture;r.setRenderTarget(compRT);r.autoClear=false;r.render(snowS,cam);r.autoClear=true;
    brU.tS.value=compRT.texture;brU.uTx.value.set(1/compRT.width,1/compRT.height);pass(brM,b1);
    for(let k=0;k<2;k++){blU.tS.value=b1.texture;blU.uDir.value.set(1/b1.width,0);pass(blM,b2);blU.tS.value=b2.texture;blU.uDir.value.set(0,1/b1.height);pass(blM,b1)}
    poU.tS.value=compRT.texture;poU.tB.value=b1.texture;r.setViewport(0,0,W0,H0);pass(poM,null);
    x.drawImage(r.domElement,0,r.domElement.height-H0,W0,H0,0,0,w,h);return true},U,wU,poU,fish}}

/* =====================================================================
   光の水底：金魚のシルエット（金魚すくいと同じ立体の金魚を、横から見る）
   - 体は暗い影。光の柱の中にいる時だけ、ふちと背中がうっすら光る
   - ひれは先ほど透けて、光の中では少しだけ赤みがさす
   - ゆっくり泳いで、ときどき止まってただよう。奥と手前を行き来するので大きさも変わる
   ===================================================================== */
const SIL_FS=NOISE+`
varying vec3 vW;varying vec3 vN;varying vec3 vO;varying vec3 vInfo;varying vec4 vM;
void main(){vec3 V=normalize(cameraPosition-vW);vec3 n=normalize(vN);if(dot(n,V)<0.)n=-n;
  float li=ss(1.55,.45,abs(vW.x-.03*vW.y))*(.42+.58*ss(-3.2,2.6,vW.y));
  float fr=pow(1.-abs(dot(n,V)),2.2);
  vec3 base=vec3(.006,.015,.019);
  vec3 col=base+vec3(.20,.52,.50)*fr*li*.62+vec3(.09,.21,.21)*max(n.y,0.)*li*.34;
  float a=1.;
#ifdef FIN
  float fv=vInfo.y;a=mix(.92,.30,ss(.1,1.,fv))*(.8+.2*fr);
  col=base*1.3+vec3(.15,.30,.28)*li*.30+vec3(.24,.10,.03)*li*.26*fv;
#endif
  gl_FragColor=vec4(col*a,a);}`;
let SIL=null;
function makeSil(){let r;try{const c=document.createElement('canvas');r=new T.WebGLRenderer({canvas:c,antialias:true,alpha:true,premultipliedAlpha:true,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setClearColor(0x000000,0)}catch(e){return null}
  const rnd=rng(2468),rr=(a,b)=>a+(b-a)*rnd();
  const P=PROF.kingyo,NF=9;const bg=bodyGeo(P,30,1),fg=finGeo(P,'sil');
  const iPos=new Float32Array(NF*4),iDir=new Float32Array(NF*4),iMisc=new Float32Array(NF*4),iAux=new Float32Array(NF*4);
  const mk=a=>new T.InstancedBufferAttribute(a,4).setUsage(T.DynamicDrawUsage);const aPos=mk(iPos),aDir=mk(iDir),aMisc=mk(iMisc),aAux=mk(iAux);
  for(const g of[bg,fg]){g.setAttribute('iPos',aPos);g.setAttribute('iDir',aDir);g.setAttribute('iMisc',aMisc);g.setAttribute('iAux',aAux);g.instanceCount=NF}
  const U={uTime:{value:0}};
  const bodyM=new T.ShaderMaterial({uniforms:U,vertexShader:FISH_VS,fragmentShader:SIL_FS,defines:{KINGYO:''},transparent:true,premultipliedAlpha:true});
  const finM=new T.ShaderMaterial({uniforms:U,vertexShader:FISH_VS,fragmentShader:SIL_FS,defines:{KINGYO:'',FIN:''},side:T.DoubleSide,transparent:true,premultipliedAlpha:true,depthWrite:false});
  const scene=new T.Scene();const mb=new T.Mesh(bg,bodyM),mf=new T.Mesh(fg,finM);mb.frustumCulled=mf.frustumCulled=false;mf.renderOrder=1;scene.add(mb);scene.add(mf);
  const cam=new T.PerspectiveCamera(40,.56,.5,40);cam.position.set(0,0,10);cam.lookAt(0,0,0);
  const B={x0:-1.5,x1:1.5,y0:-2.0,y1:1.65,z0:-2.8,z1:2.2};
  const fish=[];const newT=f=>{/* 横へ泳ぐことが多い（奥行きの移動は小さめ） */const side=f.x>0?-1:1;f.tx=side*rr(.3,1.5)*(rnd()<.75?1:1.2);f.ty=clamp(f.y+rr(-1.3,1.3),B.y0,B.y1);f.tz=clamp(f.z+rr(-.9,.9),B.z0,B.z1)};
  for(let i=0;i<NF;i++){const f={x:rr(B.x0,B.x1)*.8,y:rr(B.y0,B.y1),z:rr(B.z0,B.z1),h:rnd()<.5?rr(-.4,.4):PI+rr(-.4,.4),p:0,L:rr(.36,.48),sp:.1,vs:rr(.17,.30),ph:rr(0,TAU),bend:0,E:.5,seed:rnd(),rest:0};newT(f);fish.push(f);iMisc[i*4]=f.seed;iMisc[i*4+1]=0}
  function step(dt,t){for(let i=0;i<NF;i++){const f=fish[i];let dx=f.tx-f.x,dy=f.ty-f.y,dz=f.tz-f.z;const d=hypot(dx,dy,dz);if(d<.45||rnd()<dt*.04){newT(f);dx=f.tx-f.x;dy=f.ty-f.y;dz=f.tz-f.z}
      /* ぶつからないよう、近い仲間から少し離れる */
      for(let j=0;j<NF;j++){if(j===i)continue;const g=fish[j],ex=f.x-g.x,ey=f.y-g.y,ez=f.z-g.z,e2=ex*ex+ey*ey+ez*ez,md=(f.L+g.L)*.8;if(e2<md*md&&e2>1e-6){const k=(md-sqrt(e2))*2.5;dx+=ex*k;dy+=ey*k;dz+=ez*k}}
      if(f.rest>0)f.rest-=dt;else if(rnd()<dt*.035)f.rest=rr(1.5,4.5);
      const want=atan2(dz,dx);let dd=want-f.h;dd=atan2(sin(dd),cos(dd));const mt=.85*dt;const nh=f.h+clamp(dd*.9*dt*1.6,-mt,mt);const yawR=(nh-f.h)/max(dt,1e-3);f.h=nh;
      f.bend+=(clamp(-yawR*.55,-1,1)-f.bend)*min(1,dt*3);
      const pw=clamp(atan2(dy,hypot(dx,dz)),-.32,.32)*(f.rest>0?.3:1);f.p+=(pw-f.p)*min(1,dt*.9);
      const tsp=f.rest>0?.035:f.vs;f.sp+=(tsp-f.sp)*min(1,dt*.8);
      const ch=cos(f.h),sh=sin(f.h),cp=cos(f.p),spp=sin(f.p);f.x+=ch*cp*f.sp*dt;f.y+=spp*f.sp*dt;f.z+=sh*cp*f.sp*dt;
      f.E=clamp(f.sp/.26+abs(f.bend)*.5,.12,1.15);f.ph+=dt*(3.+f.E*6.);
      const i4=i*4;iPos[i4]=f.x;iPos[i4+1]=f.y+sin(t*.7+f.seed*30)*.012;iPos[i4+2]=f.z;iPos[i4+3]=f.L;iDir[i4]=ch*cp;iDir[i4+1]=spp;iDir[i4+2]=sh*cp;iDir[i4+3]=f.ph;iMisc[i4+2]=f.bend;iMisc[i4+3]=f.E}
    aPos.needsUpdate=aDir.needsUpdate=aMisc.needsUpdate=true}
  let W0=0,H0=0;
  return {draw(x,M,dpr,t,dt){const pr=Math.min(dpr,1.5),w=Math.max(2,Math.round(M.dw*pr)),h=Math.max(2,Math.round(M.dh*pr));
    if(w!==W0||h!==H0){W0=w;H0=h;r.setSize(w,h,false);cam.aspect=M.dw/M.dh;cam.updateProjectionMatrix()}
    step(Math.min(dt,.1),t);U.uTime.value=t;r.setRenderTarget(null);r.setViewport(0,0,w,h);r.clear();r.render(scene,cam);
    x.drawImage(r.domElement,0,0,w,h,M.ox,M.oy,M.dw,M.dh);return true}}}
const silDraw=(x,M,dpr,t,dt)=>{if(SIL===false)return false;if(!SIL){try{SIL=makeSil()||false}catch(e){console.log(e);SIL=false}if(!SIL)return false}try{return SIL.draw(x,M,dpr,t,dt)}catch(e){console.log(e);SIL=false;return false}};

return {make:k=>k==='aquarium'?makeAquarium():make(k),ok:()=>!!getR(),hdr:()=>HDR,sil:silDraw}})();
