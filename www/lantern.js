/* =====================================================================
   TOURO：灯ろう流しの湖（夜）
   - 山にかこまれた夜の湖。灯ろうがゆっくり沖へ流れていく
   - 水面：鏡面反射（反射用カメラで別に描く）＋さざ波の法線＋灯ろうのまわりの波紋と光だまり＋月のきらめき
   - 空：星（2層）・うすい天の川・月と暈・すじ雲・地平線のなごりの夕焼け
   - 山：フラクタルノイズの地形＋針葉樹のシルエット（インスタンス）＋霧で遠いほど青紫に
   - 粒子：遠くの灯ろう・ホタル・灯ろうのまわりの光のにじみ（Points）
   - 手前の葦、水に浮かぶ落ち葉、低くたなびく霧
   - HDRで描いてブルーム → ACESトーンマップ → 周辺減光・粒状感
   ===================================================================== */
const TOURO=(()=>{
const T=window.THREE;if(!T)return {make:()=>null,ok:()=>false};
const {sin,cos,sqrt,min,max,abs,PI,floor,exp,pow}=Math,TAU=PI*2;
const clamp=(x,a,b)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t,sst=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
const rng=seed=>{let s=seed>>>0;return()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^(s>>>15),1|s);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}};
let REN=null,HDR=false;
function getR(){if(REN!==null)return REN;try{const c=document.createElement('canvas');REN=new T.WebGLRenderer({canvas:c,antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  if(!REN.capabilities.isWebGL2){REN=false;return REN}const g=REN.getContext();HDR=!!(g.getExtension('EXT_color_buffer_float')||g.getExtension('EXT_color_buffer_half_float'));REN.setPixelRatio(1);REN.autoClear=false}catch(e){REN=false}return REN}

/* ---------- JS側ノイズ（地形） ---------- */
function h2(x,y){let h=Math.imul(x,374761393)+Math.imul(y,668265263);h=Math.imul(h^(h>>>13),1274126177);h^=h>>>16;return (h>>>0)/4294967296}
function vn2(x,y){const xi=floor(x),yi=floor(y),xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf);
  return mix(mix(h2(xi,yi),h2(xi+1,yi),u),mix(h2(xi,yi+1),h2(xi+1,yi+1),u),v)}
function fb2(x,y,o){let s=0,a=.5,n=0;for(let i=0;i<o;i++){s+=a*vn2(x,y);n+=a;const X=x*1.6+y*1.2,Y=-x*1.2+y*1.6;x=X+3.1;y=Y+1.7;a*=.5}return s/n}
/* 湖の形：手前は細く、奥ほど広い。z=-95あたりが向こう岸 */
function shore(x,z){const hw=4.2+.2*max(0,-z)+6*(fb2(z*.03,7.3,3)-.5);const side=abs(x)-hw;const far=-z-95+14*(fb2(x*.02,2.1,3)-.5);return max(side,far)}
function H(x,z){const e=shore(x,z);if(e<-1)return -.6;
  const m=sst(-1,26,e),big=fb2(x*.011+5,z*.011,5),rid=1-abs(fb2(x*.02+9,z*.02+4,4)*2-1);
  let h=m*(1.5+7*big+4*rid*rid)*(1+1.2*sst(-60,-10,z));
  /* 奥の高い山なみ */
  const fm=sst(-125,-200,z);h+=fm*(7+24*fb2(x*.006+1,z*.006,5)+8*rid);
  /* 森のでこぼこ */
  h+=m*.8*fb2(x*.35,z*.35,3);
  return h-.6*(1-m)}

const NOISE=`
float h21(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),u.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),u.x),u.y);}
float fbm(vec2 p){float s=0.,a=.5;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<5;i++){s+=a*vn(p);p=m*p+3.1;a*=.5;}return s;}
`;
const COMMON=`
uniform float uTime,uClip;uniform vec3 uCam,uMoon,uFog;
vec3 fogIt(vec3 c,vec3 w){float d=length(w-uCam);float f=1.-exp(-d*.0068);f*=.78+.22*exp(-max(w.y,0.)*.06);return mix(c,uFog,clamp(f,0.,1.));}
`;

/* ---------- 空 ---------- */
const SKY_VS=`varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;gl_Position.z=gl_Position.w*.99999;}`;
const SKY_FS=NOISE+COMMON+`varying vec3 vW;
vec3 sky(vec3 d){float y=max(d.y,0.);
  vec3 zen=vec3(.0035,.006,.02),mid=vec3(.018,.017,.05),hor=vec3(.085,.052,.11);
  vec3 c=mix(hor,mid,smoothstep(0.,.16,y));c=mix(c,zen,smoothstep(.12,.75,y));
  /* なごりの夕焼け：月と反対の右奥、地平線すれすれ */
  float az=.5+.5*dot(normalize(d.xz+1e-4),normalize(vec2(.75,-1.)));
  c+=vec3(.30,.10,.12)*exp(-y*11.)*pow(az,3.)*.55+vec3(.10,.05,.12)*exp(-y*5.)*az*.25;
  /* 天の川 */
  vec3 ax=normalize(vec3(.55,.35,.75));float b=dot(d,ax);float mw=exp(-b*b*22.)*smoothstep(.02,.3,y);
  vec2 mp=vec2(atan(d.x,d.z)*3.,d.y*6.);c+=vec3(.05,.045,.08)*mw*(.35+fbm(mp*2.)*1.1)*.9;
  /* 星 */
  for(int L=0;L<2;L++){float sc=L==0?210.:520.;vec3 sd=d*sc;vec3 ci=floor(sd);float h=h31(ci);float th=L==0?.985:.96;
    if(h>th){vec3 o=vec3(h31(ci+7.1),h31(ci+3.3),h31(ci+9.7))-.5;float r=length(fract(sd)-.5-o*.5);
      float br=(h-th)/(1.-th);float tw=.6+.4*sin(uTime*(1.5+h*4.)+h*80.);
      vec3 sc2=mix(vec3(1.,.85,.7),vec3(.75,.85,1.),h31(ci+1.9));
      c+=sc2*smoothstep(.32,0.,r)*(L==0?2.2:.9)*br*tw*smoothstep(.0,.25,y)*(1.+mw*1.5);}}
  /* すじ雲 */
  vec2 cp=d.xz/(d.y+.12)*1.3+vec2(uTime*.004,0.);float cl=fbm(cp*vec2(.6,2.4)+vec2(3.,1.));
  float ca=smoothstep(.52,.86,cl)*smoothstep(.02,.12,y)*(1.-smoothstep(.35,.7,y))*.85;
  float am=length(d-uMoon);
  vec3 cc=vec3(.012,.012,.026)+vec3(.20,.20,.25)*exp(-am*4.5)*.6+vec3(.18,.07,.09)*exp(-y*9.)*az*.6;
  c=mix(c,cc,ca);
  /* 月と暈 */
  float disc=smoothstep(.0215,.0195,am);vec3 mu=cross(uMoon,vec3(0,1,0));vec3 mv=cross(mu,uMoon);vec2 ml=vec2(dot(d-uMoon,mu),dot(d-uMoon,mv))/.021;
  float mare=fbm(ml*2.2+4.)*.55+fbm(ml*6.)*.2;vec3 mc=vec3(1.,.95,.84)*(1.25-mare*.75)*(1.-.25*dot(ml,ml));
  c=mix(c,mc*3.2,disc*(1.-ca*.8));
  c+=vec3(.75,.78,.85)*(exp(-am*am*1400.)*.22+exp(-am*18.)*.07+exp(-am*4.)*.02)*(1.-ca*.5);
  return c;}
void main(){vec3 d=normalize(vW-uCam);vec3 c=sky(d);
  /* 地平線のもや */
  c=mix(c,uFog,exp(-max(d.y,0.)*28.)*.85);
  gl_FragColor=vec4(c,1.);}`;

/* ---------- 地形・木 ---------- */
const TER_VS=`varying vec3 vW,vN;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
const TER_FS=NOISE+COMMON+`varying vec3 vW,vN;
void main(){if(uClip>.5&&vW.y<-.02)discard;vec3 n=normalize(vN);
  float tex=fbm(vW.xz*.6);vec3 alb=mix(vec3(.020,.030,.028),vec3(.035,.035,.040),smoothstep(.3,.8,tex));
  alb=mix(alb,vec3(.05,.05,.06),smoothstep(25.,55.,vW.y));
  vec3 L=vec3(.15,.16,.23)*max(dot(n,uMoon),0.)+vec3(.012,.014,.03)*(.5+.5*n.y);
  vec3 c=alb*L*6.;
  /* 岸辺：灯ろうの光がほのかに */
  c+=vec3(.10,.04,.012)*exp(-max(vW.y,0.)*1.5)*.06;
  gl_FragColor=vec4(fogIt(c,vW),1.);}`;
const TREE_VS=`varying vec3 vW,vN;varying float vH;void main(){vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vW=w.xyz;vH=position.y;vN=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
const TREE_FS=NOISE+COMMON+`varying vec3 vW,vN;varying float vH;
void main(){if(uClip>.5&&vW.y<-.02)discard;vec3 n=normalize(vN);
  vec3 c=vec3(.010,.016,.015)*(.6+.4*vH)+vec3(.035,.04,.06)*pow(max(dot(n,uMoon),0.),2.)*.6;
  gl_FragColor=vec4(fogIt(c,vW),1.);}`;

/* ---------- 灯ろう ---------- */
const LAN_VS=`attribute float aS;attribute vec3 aC;varying vec3 vP,vW,vN,vC;varying float vS;
void main(){vP=position;vN=normal;vS=aS;vC=aC;vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const LAN_FS=NOISE+COMMON+`varying vec3 vP,vW,vN,vC;varying float vS;
void main(){if(uClip>.5&&vW.y<-.01)discard;
  vec3 a=abs(vP);vec3 c;
  float fl=.82+.10*sin(uTime*7.3+vS*40.)+.08*sin(uTime*13.1+vS*17.)+.06*vn(vec2(uTime*5.,vS*99.));
  if(vP.y<.035){ /* 木の台 */
    c=vec3(.06,.03,.015)*(.25+.75*smoothstep(-.03,.035,vP.y))*fl*1.4;}
  else{
    float yy=(vP.y-.035)/.42; /* 0..1 */
    vec2 uv=(abs(vN.y)>.5)?vP.xz/.18:vec2((abs(vN.x)>abs(vN.z)?vP.z:vP.x)/.18,yy*2.-1.);
    float edge=1.-max(abs(uv.x),abs(uv.y));
    float frame=smoothstep(.07,.05,edge);
    if(vN.y>.5){ /* 上は開いていて、中の灯りが見える */
      c=vC*(1.3+.8*exp(-dot(uv,uv)*2.))*fl;c=mix(c,vec3(.05,.025,.012),frame);}
    else if(vN.y<-.5){c=vec3(.04,.02,.01);}
    else{
      float fib=fbm(uv*vec2(9.,3.)+vS*20.)*.25;
      float glow=(1.55-.75*yy)*(1.+.35*exp(-uv.x*uv.x*3.))*(.92+fib);
      vec3 pc=vC*glow*.85*fl;
      /* 墨の文字っぽいかすれ（2面だけ） */
      float side=step(.5,fract(vS*7.+(abs(vN.x)>abs(vN.z)?.5:0.)));
      float ink=side*smoothstep(.62,.7,fbm(vec2(uv.x*2.2+vS*31.,uv.y*1.1)*3.))*smoothstep(.55,.3,abs(uv.x))*smoothstep(.85,.55,abs(uv.y));
      pc*=1.-ink*.0;pc*=1.-.35*smoothstep(.55,.95,abs(uv.x));pc+=vC*1.1*exp(-(uv.x*uv.x*5.+pow(uv.y+.75,2.)*9.))*fl;
      c=mix(pc,vec3(.045,.022,.01)*fl,frame);}
  }
  gl_FragColor=vec4(fogIt(c,vW),1.);}`;

/* ---------- 水面 ---------- */
const N_LAN=34;
const WAT_VS=`uniform mat4 uTexM;varying vec4 vR;varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vR=uTexM*w;gl_Position=projectionMatrix*viewMatrix*w;}`;
const WAT_FS=NOISE+COMMON+`uniform sampler2D tRef;uniform vec4 uLan[${N_LAN}];uniform vec3 uLanC[${N_LAN}];varying vec4 vR;varying vec3 vW;
float Hh(vec2 q){float t=uTime;
  return vn(q*.55+vec2(t*.06,t*.03))*.55+vn(q*1.3-vec2(t*.09,-t*.05))*.28+vn(q*3.1+vec2(-t*.16,t*.12))*.13+vn(q*7.4+t*.25)*.06+vn(q*15.+vec2(t*.4,-t*.3))*.03;}
void main(){vec3 p=vW;float d=length(p-uCam);
  vec2 q=p.xz*vec2(1.,1.6);float e=.03+d*.002;
  float gx=(Hh(q+vec2(e,0.))-Hh(q-vec2(e,0.)))/(2.*e),gz=(Hh(q+vec2(0.,e))-Hh(q-vec2(0.,e)))/(2.*e);
  float s=.085/(1.+d*.045);vec2 g=vec2(gx,gz)*s;
  vec3 glowC=vec3(0.);
  for(int i=0;i<${N_LAN};i++){vec4 L=uLan[i];vec2 dv=p.xz-L.xz;float r=length(dv);if(r>3.5)continue;
    float ring=sin(r*24.-uTime*2.1+L.w*30.)*exp(-r*1.9)*smoothstep(.2,.35,r)*.05;g+=dv/max(r,1e-3)*ring;
    glowC+=uLanC[i]*(exp(-r*r*9.)*.45+exp(-r*1.8)*.05);}
  vec3 n=normalize(vec3(-g.x,1.,-g.y));
  vec3 v=normalize(uCam-p);float ct=max(dot(n,v),0.);
  float F=mix(.30,1.,pow(1.-ct,4.));
  vec4 rc=vR;rc.xy+=n.xz*vec2(.5,1.)*.11*rc.w/(1.+d*.03);
  vec3 refl=texture2DProj(tRef,rc).rgb;
  vec3 deep=vec3(.002,.004,.008);
  vec3 c=mix(deep,refl,F);
  /* 灯ろうの光が水面にひろがる */
  c+=glowC*(.35+.65*(1.-F));
  /* 月のきらめき */
  vec3 rd=reflect(-v,n);float sp=pow(max(dot(rd,uMoon),0.),2600.);float spk=smoothstep(.55,.9,vn(p.xz*vec2(9.,3.)+uTime*vec2(.8,-.5)));c+=vec3(1.,.95,.85)*sp*(1.+spk*5.)*smoothstep(.0,.2,1.-ct);
  gl_FragColor=vec4(fogIt(c,vW),1.);}`;

/* ---------- 霧・葉・葦・粒子 ---------- */
const MIST_FS=NOISE+COMMON+`varying vec3 vW;void main(){float d=length(vW-uCam);
  float m=fbm(vW.xz*vec2(.035,.07)+vec2(uTime*.012,uTime*.004));m=smoothstep(.35,.85,m);
  float a=m*smoothstep(6.,22.,d)*(1.-smoothstep(90.,160.,d))*.38;
  gl_FragColor=vec4(uFog*1.25+vec3(.01,.008,.012),a);}`;
const MIST_VS=`varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const LEAF_VS=`attribute float aS;varying vec2 vU;varying vec3 vW;varying float vS;void main(){vU=uv;vS=aS;vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const LEAF_FS=NOISE+COMMON+`uniform vec4 uLan[${N_LAN}];uniform vec3 uLanC[${N_LAN}];varying vec2 vU;varying vec3 vW;varying float vS;
void main(){if(uClip>.5)discard;vec2 p=vU*2.-1.;float w=.55*(1.-p.y*p.y);if(abs(p.x)>w*(1.+.15*sin(p.y*9.)))discard;
  vec3 g=vec3(0.);for(int i=0;i<${N_LAN};i++){vec2 dv=vW.xz-uLan[i].xz;g+=uLanC[i]*exp(-dot(dv,dv)*5.);}
  vec3 alb=mix(vec3(.35,.10,.04),vec3(.45,.28,.06),fract(vS*13.));alb*=.8+.2*smoothstep(.04,0.,abs(p.x));
  vec3 c=alb*(g*.9+vec3(.004,.005,.01));gl_FragColor=vec4(fogIt(c,vW),1.);}`;
const REED_VS=`attribute float aS;uniform float uTime;varying float vY;varying vec3 vW;void main(){vec3 p=position;vY=uv.y;
  float b=p.y*p.y;p.x+=b*(.10*sin(uTime*.7+aS*6.)+.05*sin(uTime*1.9+aS*11.))+b*.9*(aS-.5);p.z+=b*.05*sin(uTime*.5+aS*3.);
  p.x*=1.-uv.y*.85;vec4 w=modelMatrix*instanceMatrix*vec4(p,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const REED_FS=COMMON+`varying float vY;varying vec3 vW;void main(){if(uClip>.5&&vW.y<-.01)discard;vec3 c=vec3(.004,.004,.006)+vec3(.05,.02,.008)*vY*.25;gl_FragColor=vec4(c,1.);}`;
const PT_VS=`attribute vec4 aC;uniform float uPx;varying vec4 vC;varying float vD;uniform vec3 uCam;void main(){vC=aC;vec4 mv=viewMatrix*modelMatrix*vec4(position,1.);vD=length((modelMatrix*vec4(position,1.)).xyz-uCam);
  float sz=aC.a;gl_PointSize=clamp(sz*uPx/-mv.z,1.5,uPx*.25);vC.rgb*=smoothstep(1.5,5.,-mv.z);gl_Position=projectionMatrix*mv;}`;
const PT_FS=`uniform vec3 uFog;varying vec4 vC;varying float vD;void main(){vec2 p=gl_PointCoord*2.-1.;float r=dot(p,p);if(r>1.)discard;
  float a=exp(-r*4.5);float f=exp(-vD*.008);gl_FragColor=vec4(vC.rgb*a*f,1.);}`;

const FS_VS=`varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const BRIGHT_FS=`uniform sampler2D tS;uniform vec2 uTx;varying vec2 vUv;void main(){vec3 c=vec3(0.);
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)c+=texture2D(tS,vUv+vec2(i,j)*uTx).rgb;c/=9.;
  float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*max(l-.85,0.)/max(l,1e-3),1.);}`;
const BLUR_FS=`uniform sampler2D tS;uniform vec2 uDir;varying vec2 vUv;void main(){vec3 c=texture2D(tS,vUv).rgb*.227;
  c+=(texture2D(tS,vUv+uDir*1.385).rgb+texture2D(tS,vUv-uDir*1.385).rgb)*.316;c+=(texture2D(tS,vUv+uDir*3.23).rgb+texture2D(tS,vUv-uDir*3.23).rgb)*.07;gl_FragColor=vec4(c,1.);}`;
const POST_FS=`uniform sampler2D tS,tA,tB;uniform float uExpo,uTime;uniform vec2 uRes;varying vec2 vUv;
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec3 c=texture2D(tS,vUv).rgb;c+=texture2D(tA,vUv).rgb*.55+texture2D(tB,vUv).rgb*.75;
  c*=uExpo;c=aces(c);
  vec2 q=vUv-.5;q.x*=uRes.x/uRes.y;c*=1.-.42*smoothstep(.25,.95,length(q*vec2(1.,.8)));
  c=pow(c,vec3(1./2.2));
  c+=(hh(vUv*uRes+fract(uTime)*91.)-.5)*.022;
  gl_FragColor=vec4(c,1.);}`;

function makeTouro(){const r=getR();if(!r)return null;
  const tt=HDR?T.HalfFloatType:T.UnsignedByteType;const R=rng(20261206);
  const G={uTime:{value:0},uClip:{value:0},uCam:{value:new T.Vector3()},uMoon:{value:new T.Vector3(-.13,.36,-1).normalize()},uFog:{value:new T.Vector3(.060,.042,.085)}};
  const sm=(vs,fs,u,o)=>new T.ShaderMaterial(Object.assign({vertexShader:vs,fragmentShader:fs,uniforms:Object.assign({},G,u||{})},o||{}));
  const scene=new T.Scene();
  /* 空 */
  const sky=new T.Mesh(new T.SphereGeometry(400,48,24),sm(SKY_VS,SKY_FS,{},{side:T.BackSide,depthWrite:false}));sky.renderOrder=-10;sky.frustumCulled=false;scene.add(sky);
  /* 地形 */
  const tg=new T.PlaneGeometry(560,360,280,180);tg.rotateX(-PI/2);tg.translate(0,0,-150);
  {const P=tg.attributes.position;for(let i=0;i<P.count;i++){const x=P.getX(i),z=P.getZ(i);P.setY(i,H(x,z))}tg.computeVertexNormals()}
  scene.add(new T.Mesh(tg,sm(TER_VS,TER_FS)));
  /* 木 */
  const cone=(()=>{const parts=[[.5,.55,.30],[.40,.48,.55],[.28,.40,.78]];const pos=[],nor=[],idx=[];let off=0;
    for(const [rr,hh,yy] of parts){const g=new T.ConeGeometry(rr,hh,8,1);g.translate(0,yy-hh*.3+hh*.5-.15,0);const P=g.attributes.position,N=g.attributes.normal;
      for(let i=0;i<P.count;i++){pos.push(P.getX(i),P.getY(i),P.getZ(i));nor.push(N.getX(i),N.getY(i),N.getZ(i))}for(let i=0;i<g.index.count;i++)idx.push(g.index.getX(i)+off);off+=P.count}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setIndex(idx);return g})();const NT=2600;const trees=new T.InstancedMesh(cone,sm(TREE_VS,TREE_FS),NT);
  {const m=new T.Matrix4(),q=new T.Quaternion(),s=new T.Vector3(),p=new T.Vector3();let k=0,guard=0;
   while(k<NT&&guard++<60000){const x=(R()-.5)*300,z=-6-R()*160;const e=shore(x,z);if(e<.3||e>40)continue;const y=H(x,z);if(y<.1)continue;
     const hh=(1.8+R()*3.2)*(1+.6*sst(20,0,e));s.set(hh*.42,hh,hh*.42);p.set(x,y-.2,z);q.setFromAxisAngle(new T.Vector3(0,1,0),R()*TAU);m.compose(p,q,s);trees.setMatrixAt(k++,m)}
   trees.count=k}
  scene.add(trees);
  /* 灯ろう */
  const lanG=new T.BoxGeometry(.36,.42,.36);lanG.translate(0,.035+.21,0);const baseG=new T.BoxGeometry(.46,.07,.46);
  const both=[lanG,baseG];const mg=new T.BufferGeometry();{ /* 2つをまとめる */
    const pos=[],nor=[],idx=[];let off=0;for(const g of both){const gi=g.index?g:g;const P=g.attributes.position,N=g.attributes.normal;for(let i=0;i<P.count;i++){pos.push(P.getX(i),P.getY(i),P.getZ(i));nor.push(N.getX(i),N.getY(i),N.getZ(i))}
      for(let i=0;i<g.index.count;i++)idx.push(g.index.getX(i)+off);off+=P.count}
    mg.setAttribute('position',new T.Float32BufferAttribute(pos,3));mg.setAttribute('normal',new T.Float32BufferAttribute(nor,3));mg.setIndex(idx)}
  const NL=N_LAN;const aS=new Float32Array(NL),aC=new Float32Array(NL*3);
  const PAL=[[1,.40,.10],[1,.33,.08],[1,.48,.16],[1,.28,.13],[1,.42,.20],[.95,.52,.22]];
  const L=[];for(let i=0;i<NL;i++){const c=PAL[i%PAL.length];aS[i]=R();aC.set(c,i*3);L.push({x:0,z:0,y:0,rot:R()*TAU,sp:.07+R()*.05,ph:R()*TAU,s:.85+R()*.3,c})}
  mg.setAttribute('aS',new T.InstancedBufferAttribute(aS,1));mg.setAttribute('aC',new T.InstancedBufferAttribute(aC,3));
  const lan=new T.InstancedMesh(mg,sm(LAN_VS,LAN_FS),NL);lan.frustumCulled=false;scene.add(lan);
  const spawn=(o,init)=>{o.z=init?3.9-R()*58:3.9+R()*.4;const w=1.2+max(0,-o.z)*.16;o.x0=(R()-.5)*2*w;o.x=o.x0;o.ph=R()*TAU;o.sp=.07+R()*.05};
  for(const o of L)spawn(o,true);
  /* 水面 */
  const refRT=new T.WebGLRenderTarget(4,4,{type:tt,depthBuffer:true});
  const lanU=[],lanC=[];for(let i=0;i<NL;i++){lanU.push(new T.Vector4());lanC.push(new T.Vector3())}
  const texM=new T.Matrix4();
  const wat=new T.Mesh(new T.PlaneGeometry(700,700,1,1),sm(WAT_VS,WAT_FS,{tRef:{value:refRT.texture},uTexM:{value:texM},uLan:{value:lanU},uLanC:{value:lanC}}));
  wat.geometry.rotateX(-PI/2);wat.position.z=-150;scene.add(wat);
  /* 霧 */
  const mist=new T.Mesh(new T.PlaneGeometry(500,300),sm(MIST_VS,MIST_FS,{},{transparent:true,depthWrite:false}));mist.geometry.rotateX(-PI/2);mist.position.set(0,.55,-110);mist.renderOrder=5;scene.add(mist);
  const mist2=mist.clone();mist2.position.set(0,1.6,-130);mist2.scale.set(1.2,1,1.2);scene.add(mist2);
  /* 落ち葉 */
  const NLf=26,leafG=new T.PlaneGeometry(.13,.22);leafG.rotateX(-PI/2);const lfS=new Float32Array(NLf);for(let i=0;i<NLf;i++)lfS[i]=R();leafG.setAttribute('aS',new T.InstancedBufferAttribute(lfS,1));
  const leaves=new T.InstancedMesh(leafG,sm(LEAF_VS,LEAF_FS,{uLan:{value:lanU},uLanC:{value:lanC}},{side:T.DoubleSide}),NLf);leaves.frustumCulled=false;scene.add(leaves);
  const LF=[];for(let i=0;i<NLf;i++)LF.push({x:(R()-.5)*7,z:4-R()*26,r:R()*TAU,w:(R()-.5)*.3,sp:.03+R()*.03});
  /* 葦 */
  const reedG=new T.PlaneGeometry(.042,1,1,8);reedG.translate(0,.5,0);const NR=64;const rS=new Float32Array(NR);for(let i=0;i<NR;i++)rS[i]=R();reedG.setAttribute('aS',new T.InstancedBufferAttribute(rS,1));
  const reeds=new T.InstancedMesh(reedG,sm(REED_VS,REED_FS,{},{side:T.DoubleSide}),NR);reeds.frustumCulled=false;
  {const m=new T.Matrix4(),q=new T.Quaternion(),s=new T.Vector3(),p=new T.Vector3();for(let i=0;i<NR;i++){const left=i<46;
    const x=left?-1.75+R()*.8:1.15+R()*.5,z=left?.6+R()*1.8:1.3+R()*1.2,hh=left?.6+R()*.9:.35+R()*.5;
    p.set(x,-.05,z);q.setFromAxisAngle(new T.Vector3(0,1,0),R()*PI);s.set(1+R(),hh,1);m.compose(p,q,s);reeds.setMatrixAt(i,m)}}
  scene.add(reeds);
  /* 粒子：遠くの灯ろう・ホタル・灯ろうのにじみ */
  const ptM=sm(PT_VS,PT_FS,{uPx:{value:800}},{transparent:true,depthWrite:false,blending:T.AdditiveBlending});
  const mkPts=n=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('aC',new T.BufferAttribute(new Float32Array(n*4),4));const p=new T.Points(g,ptM);p.frustumCulled=false;p.renderOrder=8;scene.add(p);return p};
  const NF=170,far=mkPts(NF),FL=[];for(let i=0;i<NF;i++){const z=-50-R()*42;FL.push({z,x:(R()-.5)*2*(3+(-z)*.16)*.85,ph:R()*TAU,c:PAL[i%PAL.length]})}
  const NV=34,vil=mkPts(NV);{const P=vil.geometry.attributes.position,C=vil.geometry.attributes.aC;let k=0,g=0;while(k<NV&&g++<5000){const x=(R()-.5)*150,z=-60-R()*45;const e=shore(x,z);if(e<.5||e>6)continue;
    P.setXYZ(k,x,H(x,z)+.4,z);const w=R();C.setXYZW(k,1.6+w,.9+w*.5,.45,.35+R()*.25);k++}vil.geometry.setDrawRange(0,k)}
  const NH=60,ffy=mkPts(NH),FY=[];for(let i=0;i<NH;i++){const left=R()<.6;FY.push({x:(left?-1:1)*(1.2+R()*5),y:.3+R()*1.8,z:2-R()*16,ph:R()*TAU,f:.5+R()*.8})}
  const halo=mkPts(NL);
  /* カメラ */
  const cam=new T.PerspectiveCamera(60,.5,.1,900);const rcam=new T.PerspectiveCamera(60,.5,.1,900);
  /* ポスト */
  let W0=0,H0=0;const sceneRT=new T.WebGLRenderTarget(4,4,{type:tt,depthBuffer:true});
  const mk=()=>new T.WebGLRenderTarget(4,4,{type:tt,depthBuffer:false});const a1=mk(),a2=mk(),b1=mk(),b2=mk();
  function resize(w,h){w=Math.max(2,Math.round(w));h=Math.max(2,Math.round(h));if(w===W0&&h===H0)return;W0=w;H0=h;
    const sz=r.getSize(new T.Vector2());if(sz.x<w||sz.y<h)r.setSize(Math.max(sz.x,w),Math.max(sz.y,h),false);
    sceneRT.setSize(w,h);refRT.setSize(Math.max(2,w>>1),Math.max(2,h>>1));
    a1.setSize(Math.max(2,w>>2),Math.max(2,h>>2));a2.setSize(Math.max(2,w>>2),Math.max(2,h>>2));b1.setSize(Math.max(2,w>>3),Math.max(2,h>>3));b2.setSize(Math.max(2,w>>3),Math.max(2,h>>3));
    const fv=w<h?58:40;for(const c of [cam,rcam]){c.aspect=w/h;c.fov=fv;c.updateProjectionMatrix()}ptM.uniforms.uPx.value=h/(2*Math.tan(fv*PI/360))}
  const fq=new T.Mesh(new T.PlaneGeometry(2,2));const fsc=new T.Scene();fsc.add(fq);const fcam=new T.Camera();fq.frustumCulled=false;
  const sm2=(fs,u)=>new T.ShaderMaterial({vertexShader:FS_VS,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false});
  const brU={tS:{value:null},uTx:{value:new T.Vector2()}},brM=sm2(BRIGHT_FS,brU);const blU={tS:{value:null},uDir:{value:new T.Vector2()}},blM=sm2(BLUR_FS,blU);
  const poU={tS:{value:null},tA:{value:null},tB:{value:null},uExpo:{value:1.15},uTime:{value:0},uRes:{value:new T.Vector2()}},poM=sm2(POST_FS,poU);
  const pass=(m,rt)=>{fq.material=m;r.setRenderTarget(rt);r.render(fsc,fcam)};
  const blur=(A,B,n)=>{for(let k=0;k<n;k++){blU.tS.value=A.texture;blU.uDir.value.set(1/A.width,0);pass(blM,B);blU.tS.value=B.texture;blU.uDir.value.set(0,1/A.height);pass(blM,A)}};
  const M=new T.Matrix4(),Q=new T.Quaternion(),S=new T.Vector3(),P=new T.Vector3(),E=new T.Euler(),tgt=new T.Vector3();
  function stepLan(t,dt){for(let i=0;i<NL;i++){const o=L[i];o.z-=o.sp*dt;if(o.z<-56)spawn(o,false);
      o.x=o.x0+.5*sin(t*.05+o.ph)+(-o.z)*.012*sin(o.ph*3.);o.y=.012*sin(t*1.1+o.ph*5.);o.rot+=dt*.03*(o.ph>PI?1:-1);
      E.set(.035*sin(t*.9+o.ph),o.rot,.035*sin(t*.77+o.ph*2.));Q.setFromEuler(E);S.setScalar(o.s);P.set(o.x,o.y-.02,o.z);M.compose(P,Q,S);lan.setMatrixAt(i,M);
      const fl=.85+.15*sin(t*7.3+aS[i]*40.);const fade=sst(-56,-44,o.z)*1.;lanU[i].set(o.x,0,o.z,aS[i]);lanC[i].set(o.c[0]*fl*fade,o.c[1]*fl*fade,o.c[2]*fl*fade).multiplyScalar(.85)}
    lan.instanceMatrix.needsUpdate=true;
    {const Pp=halo.geometry.attributes.position,C=halo.geometry.attributes.aC;for(let i=0;i<NL;i++){const o=L[i];Pp.setXYZ(i,o.x,.3,o.z);C.setXYZW(i,o.c[0]*.13,o.c[1]*.10,o.c[2]*.10,1.5)}Pp.needsUpdate=C.needsUpdate=true}
    {const Pp=far.geometry.attributes.position,C=far.geometry.attributes.aC;for(let i=0;i<NF;i++){const o=FL[i];o.z-=dt*.05;if(o.z<-93)o.z=-50;
      const fl=.8+.2*sin(t*6.+o.ph*9.);Pp.setXYZ(i,o.x+.4*sin(t*.04+o.ph),.18,o.z);const f=sst(-93,-86,o.z)*sst(-50,-55,o.z);C.setXYZW(i,o.c[0]*2.6*fl*f,o.c[1]*2.6*fl*f,o.c[2]*2.6*fl*f,.28)}Pp.needsUpdate=C.needsUpdate=true}
    {const Pp=ffy.geometry.attributes.position,C=ffy.geometry.attributes.aC;for(let i=0;i<NH;i++){const o=FY[i];
      const x=o.x+.6*sin(t*.23*o.f+o.ph)+.2*sin(t*.9*o.f+o.ph*2.),y=o.y+.3*sin(t*.31*o.f+o.ph*3.),z=o.z+.6*sin(t*.19*o.f+o.ph*4.);
      const bl=pow(max(0,sin(t*o.f*1.3+o.ph*7.)),6.);Pp.setXYZ(i,x,y,z);C.setXYZW(i,.75*bl*4.,1.*bl*4.,.32*bl*4.,.05)}Pp.needsUpdate=C.needsUpdate=true}
    for(let i=0;i<NLf;i++){const o=LF[i];o.z-=o.sp*dt;if(o.z<-24){o.z=5;o.x=(R()-.5)*7}o.r+=o.w*dt;
      E.set(0,o.r,0);Q.setFromEuler(E);S.setScalar(1);P.set(o.x+.3*sin(t*.07+i),.006,o.z);M.compose(P,Q,S);leaves.setMatrixAt(i,M)}leaves.instanceMatrix.needsUpdate=true}
  let pre=false;
  return {draw(x,w,h,dpr,t,dt,scale){const s=min(dpr,2)*(scale||1);resize(w*s,h*s);dt=min(Math.max(dt,0),.05);
    if(!pre){pre=true;stepLan(t,.01)}
    stepLan(t,dt);G.uTime.value=t;poU.uTime.value=t;poU.uRes.value.set(W0,H0);
    /* カメラ：水面すれすれから、ゆっくり見わたす */
    const yaw=.06*sin(t*.021),cy=1.05+.06*sin(t*.13)+.03*sin(t*.31);
    cam.position.set(.25*sin(t*.017),cy,4.6);tgt.set(cam.position.x+sin(yaw)*30,cy+(w<h?.7:.05)-30*.035,cam.position.z-cos(yaw)*30);cam.lookAt(tgt);cam.updateMatrixWorld();
    /* 反射：水面(y=0)で折り返したカメラ */
    rcam.position.set(cam.position.x,-cam.position.y,cam.position.z);rcam.up.set(0,-1,0);rcam.lookAt(tgt.x,-tgt.y,tgt.z);rcam.updateMatrixWorld();rcam.matrixWorldInverse.copy(rcam.matrixWorld).invert();
    texM.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);texM.multiply(rcam.projectionMatrix);texM.multiply(rcam.matrixWorldInverse);
    wat.visible=false;mist.visible=mist2.visible=false;halo.visible=false;G.uClip.value=1;G.uCam.value.copy(rcam.position);
    r.setRenderTarget(refRT);r.setClearColor(0,1);r.clear();r.render(scene,rcam);
    wat.visible=true;mist.visible=mist2.visible=true;halo.visible=true;G.uClip.value=0;G.uCam.value.copy(cam.position);
    r.setRenderTarget(sceneRT);r.clear();r.render(scene,cam);
    brU.tS.value=sceneRT.texture;brU.uTx.value.set(1/W0,1/H0);pass(brM,a1);blur(a1,a2,2);
    blU.tS.value=a1.texture;blU.uDir.value.set(0,0);pass(blM,b1);blur(b1,b2,3);
    poU.tS.value=sceneRT.texture;poU.tA.value=a1.texture;poU.tB.value=b1.texture;r.setRenderTarget(null);r.setViewport(0,0,W0,H0);fq.material=poM;r.render(fsc,fcam);
    x.drawImage(r.domElement,0,r.domElement.height-H0,W0,H0,0,0,w,h);return true}}}
return {make:()=>makeTouro(),ok:()=>!!getR(),hdr:()=>HDR}})();
