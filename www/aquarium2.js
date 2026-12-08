/* =====================================================================
   AQUA2：水族館の大水槽（写真に合わせて作り直し）
   - 水中から少し見上げる。上には、波打つ水面を下から見た明るい天井（真上はスネルの窓で白く、遠くは鏡のよう）
   - 水は遠いほど青く沈み、赤から先に光を失う。水面に近いほど明るい
   - 光の筋：水面の明るい所から下へ。魚や岩にさえぎられて影の筋もできる（画面の上の光源へ向けてぼかす）
   - 岩：ごつごつした形に、藻の緑と岩の灰色。上の面ほど明るく、光の網目（コースティクス）がゆれる
   - 魚：イワシの大群（GPUで渦を巻く）、黄色い線のブリ系、縞のある魚、本物の3Dモデルの魚、サメ
     3Dモデルは Microsoft の Barramundi Fish（glTF Sample Assets、CC0：商用利用可）
   ===================================================================== */
const AQUA2=(()=>{
const T=window.THREE;if(!T)return {make:()=>null,ok:()=>false};
const {sin,cos,sqrt,min,max,abs,PI,hypot,floor,exp,pow,atan2}=Math,TAU=PI*2;
const clamp=(x,a,b)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t;
const rng=seed=>{let s=seed>>>0;return()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^(s>>>15),1|s);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}};
let REN=null,HDR=false;
function getR(){if(REN!==null)return REN;try{const c=document.createElement('canvas');REN=new T.WebGLRenderer({canvas:c,antialias:false,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  if(!REN.capabilities.isWebGL2){REN=false;return REN}const g=REN.getContext();HDR=!!(g.getExtension('EXT_color_buffer_float')||g.getExtension('EXT_color_buffer_half_float'));REN.setPixelRatio(1)}catch(e){REN=false}return REN}

/* ---------- JS側のノイズ（岩の形） ---------- */
function h3(x,y,z){let h=Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(z,1274126177);h=Math.imul(h^(h>>>13),1274126177);h^=h>>>16;return (h>>>0)/4294967296}
function vn3(x,y,z){const xi=floor(x),yi=floor(y),zi=floor(z),xf=x-xi,yf=y-yi,zf=z-zi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf),w=zf*zf*(3-2*zf);const c=(a,b,d)=>h3(xi+a,yi+b,zi+d);
  return mix(mix(mix(c(0,0,0),c(1,0,0),u),mix(c(0,1,0),c(1,1,0),u),v),mix(mix(c(0,0,1),c(1,0,1),u),mix(c(0,1,1),c(1,1,1),u),v),w)}
function fb3(x,y,z,o){let s=0,a=.5,f=1;for(let i=0;i<o;i++){s+=a*vn3(x*f,y*f,z*f);f*=2.03;a*=.5}return s/(1-pow(.5,o))}
/* ごつごつした岩：球を伸ばして、ノイズで押し出す。底は平ら */
function rockGeo(seed,sx,sy,sz,rough){const g=new T.SphereGeometry(1,64,40);const p=g.attributes.position,n=p.count,d=new Float32Array(n);
  for(let i=0;i<n;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const l=hypot(x,y,z)||1;x/=l;y/=l;z/=l;
    const f=fb3(x*1.3+seed,y*1.3+seed*.7,z*1.3,4),r=1-abs(fb3(x*3.6+seed*2,y*3.6,z*3.6+seed,3)*2-1),k=fb3(x*9+seed,y*9,z*9,2);
    let s=1+(f-.5)*rough*1.6+(r-.5)*.30*rough+(k-.5)*.10*rough;d[i]=s-1;
    let X=x*s*sx,Y=y*s*sy,Z=z*s*sz;if(Y<-sy*.55)Y=-sy*.55+(Y+sy*.55)*.12;p.setXYZ(i,X,Y,Z)}
  g.setAttribute('aD',new T.BufferAttribute(d,1));g.computeVertexNormals();return g}
/* ---------- 魚の体（頭 s=0 → 尾 s=1）。断面の楕円をつないだ筒＋薄いひれ ----------
   P.h(s),P.w(s),P.yc(s)：高さ・幅の半分、中心の高さ。e：断面のふくらみ */
function fishGeo(P){const pos=[],sA=[],ly=[],idx=[],M=P.M||16,N=P.N||12,se=P.sEnd||.86,e=P.e||2.4;
  const ring=s=>{const h=P.h(s),w=P.w(s),yc=P.yc?P.yc(s):0,b=pos.length/3;for(let j=0;j<N;j++){const a=j/N*TAU,c=cos(a),si=sin(a);
      pos.push(.5-s,yc+h*Math.sign(si)*pow(abs(si),2/e),w*Math.sign(c)*pow(abs(c),2/e));sA.push(s);ly.push(Math.sign(si)*pow(abs(si),2/e))}return b};
  pos.push(.5,P.yc?P.yc(0):0,0);sA.push(0);ly.push(0);const tip=0;let prev=-1;
  for(let i=1;i<=M;i++){const s=pow(i/M,1.25)*se;const b=ring(s);
    for(let j=0;j<N;j++){const j2=(j+1)%N;if(prev<0)idx.push(tip,b+j2,b+j);else idx.push(prev+j,prev+j2,b+j2,prev+j,b+j2,b+j)}prev=b}
  const endC=pos.length/3;pos.push(.5-se,P.yc?P.yc(se):0,0);sA.push(se);ly.push(0);for(let j=0;j<N;j++)idx.push(prev+j,prev+(j+1)%N,endC);
  /* ひれ：多角形（s, y, z）の扇。ly=2 をひれの印にする */
  const fin=pts=>{const b=pos.length/3;pts.forEach(q=>{pos.push(.5-q[0],q[1],q[2]||0);sA.push(clamp(q[0],0,1));ly.push(2)});for(let k=1;k<pts.length-1;k++)idx.push(b,b+k,b+k+1)};
  (P.fins||[]).forEach(f=>fin(f));
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('aS',new T.Float32BufferAttribute(sA,1));g.setAttribute('aLy',new T.Float32BufferAttribute(ly,1));g.setIndex(idx);g.computeVertexNormals();return g}
const sm=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)};
/* 体の形：頭は丸く、いちばん太い所から尾の付け根へ細くなる */
const bodyShape=(hmax,wmax,smax,se,hp)=>({h:s=>hmax*(s<smax?sqrt(sm(0,smax,s)*.92+.08)*sm(-.02,smax*.9,s+.02):mix(1,hp,pow((s-smax)/(se-smax),1.3))),w:s=>wmax*(s<smax?sqrt(sm(0,smax,s)*.9+.1)*sm(-.03,smax,s+.03):mix(1,.35,pow((s-smax)/(se-smax),1.1)))});
function sardineGeo(){const B=bodyShape(.085,.05,.32,.84,.22);return fishGeo({M:9,N:8,sEnd:.84,h:B.h,w:B.w,
  fins:[[[.84,.022],[1.0,.11],[.93,0],[1.0,-.10],[.84,-.022]],[[.40,.08],[.47,.13],[.55,.07]]]})}
function jackGeo(){const B=bodyShape(.12,.06,.34,.86,.16);return fishGeo({M:15,N:12,sEnd:.86,h:B.h,w:B.w,
  fins:[[[.86,.02],[1.02,.15],[.94,0],[1.02,-.14],[.86,-.02]],[[.36,.115],[.42,.19],[.52,.11]],[[.56,.09],[.82,.035],[.82,.03],[.58,.06]],[[.56,-.09],[.80,-.03],[.80,-.025],[.60,-.07]],[[.24,-.02,.055],[.36,-.07,.13],[.33,-.05,.05]],[[.24,-.02,-.055],[.36,-.07,-.13],[.33,-.05,-.05]]]})}
function breamGeo(){const B=bodyShape(.21,.065,.38,.84,.14);return fishGeo({M:15,N:12,sEnd:.84,h:B.h,w:B.w,yc:s=>.02*sm(.1,.5,s),
  fins:[[[.84,.025],[1.0,.16],[.95,0],[1.0,-.15],[.84,-.025]],[[.26,.19],[.33,.27],[.62,.20],[.78,.12],[.78,.08],[.30,.16]],[[.52,-.16],[.62,-.22],[.78,-.10],[.78,-.07],[.55,-.13]],[[.26,-.06,.06],[.38,-.12,.15],[.34,-.08,.06]],[[.26,-.06,-.06],[.38,-.12,-.15],[.34,-.08,-.06]]]})}
/* サメ：とがった鼻、高い第1背びれ、大きな胸びれ、上が長い尾びれ */
function sharkGeo(){const h=s=>.085*(s<.3?sqrt(sm(0,.3,s)*.94+.06)*sm(-.04,.26,s+.03):mix(1,.22,pow((s-.3)/.56,1.15))),w=s=>.075*(s<.3?sqrt(sm(0,.3,s)*.9+.1)*sm(-.04,.26,s+.03):mix(1,.28,pow((s-.3)/.56,1.05))),yc=s=>-.012*sm(0,.15,s)+.006*sm(.6,.86,s);
  return fishGeo({M:22,N:14,sEnd:.86,e:2.1,h,w,yc,
    fins:[[[.86,.022],[.94,.07],[1.06,.16],[1.0,.08],[.93,.0],[.98,-.07],[.89,-.03],[.86,-.018]],
      [[.33,.07],[.38,.17],[.42,.17],[.47,.065]],[[.70,.035],[.73,.075],[.76,.075],[.78,.03]],
      [[.22,-.05,.05],[.36,-.11,.21],[.38,-.10,.19],[.32,-.05,.05]],[[.22,-.05,-.05],[.36,-.11,-.21],[.38,-.10,-.19],[.32,-.05,-.05]],
      [[.58,-.05,.03],[.66,-.08,.07],[.66,-.05,.03]],[[.58,-.05,-.03],[.66,-.08,-.07],[.66,-.05,-.03]],[[.72,-.035],[.76,-.065],[.79,-.03]]]})}

/* ---------- シェーダーの共通部分：水の色・光・光の網目・霧 ---------- */
const NOISE3=`
float hs3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
  return mix(mix(mix(hs3(i),hs3(i+vec3(1,0,0)),f.x),mix(hs3(i+vec3(0,1,0)),hs3(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs3(i+vec3(0,0,1)),hs3(i+vec3(1,0,1)),f.x),mix(hs3(i+vec3(0,1,1)),hs3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm3(vec3 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*vn3(p);p=p*2.02+vec3(1.7,9.2,3.3);a*=.5;}return s/.9375;}
float fbm3s(vec3 p){float s=0.,a=.5;for(int i=0;i<3;i++){s+=a*vn3(p);p=p*2.02+vec3(1.7,9.2,3.3);a*=.5;}return s/.875;}
`;
const WATER=NOISE3+`
uniform float uTime,uSY;uniform vec3 uSun,uSig,uSigL;uniform sampler2D tCaus;
/* 水の色：下や遠くは濃い紺、上へ向くほど明るい青。光の来る向きは少し白っぽく */
vec3 waterCol(vec3 d){float y=d.y;
  vec3 c=mix(vec3(.0008,.008,.05),vec3(.004,.072,.32),smoothstep(-.6,.12,y));
  c=mix(c,vec3(.03,.30,.86),smoothstep(-.10,.70,y));
  c+=vec3(.04,.15,.30)*pow(max(dot(d,uSun),0.),5.);
  return c;}
/* 背景用：水のにごりのむら（濃い所と薄い所）を足した色 */
vec3 waterColBG(vec3 d){return waterCol(d)*(.72+.56*fbm3(vec3(d.x*2.2,d.y*2.6,d.z*2.2)+vec3(uTime*.006,0.,0.)));}
vec3 downLight(vec3 p){return vec3(1.)*1.7*exp(-uSigL*max(uSY-p.y,0.));}
float causAt(vec3 p){vec2 q=p.xz+uSun.xz/uSun.y*(uSY-p.y);return texture2D(tCaus,q*.12).r*.6+texture2D(tCaus,q*.27+vec2(.37,.11)).r*.4;}
vec3 fogIt(vec3 col,vec3 wp){vec3 v=wp-cameraPosition;float d=length(v);vec3 Tr=exp(-uSig*d);return col*Tr+waterCol(v/d)*(1.-Tr);}
`;
/* 光の網目（タイル状にくり返せる模様）を毎フレーム作る */
const CAUS_FS=`uniform float uTime;varying vec2 vUv;
void main(){vec2 p=mod(vUv*6.2831853,6.2831853)-250.;vec2 i=p;float c=1.,inten=.005;
  for(int n=0;n<5;n++){float t=uTime*(1.-(3.5/float(n+1)));i=p+vec2(cos(t-i.x)+sin(t+i.y),sin(t-i.y)+cos(t+i.x));c+=1./length(vec2(p.x/(sin(i.x+t)/inten),p.y/(cos(i.y+t)/inten)));}
  c/=5.;c=1.17-pow(c,1.4);float v=pow(abs(c),8.);gl_FragColor=vec4(vec3(min(v,2.)),1.);}`;
/* 背景：水と、下から見た水面 */
const BG_VS=`varying vec2 vNdc;void main(){vNdc=position.xy;gl_Position=vec4(position.xy,1.,1.);}`;
const BG_FS=WATER+`uniform mat4 uInvVP;uniform vec3 uSunAir;varying vec2 vNdc;
/* 波：向きと長さのちがう波を重ねる（高さの傾きを式でそのまま出す） */
vec3 waveN(vec2 x,float t){vec2 g=vec2(0.);
  vec4 W[7];W[0]=vec4(.80,.60,1.3,.020);W[1]=vec4(-.45,.89,2.1,.015);W[2]=vec4(.20,-.98,3.4,.010);W[3]=vec4(-.93,-.37,5.5,.007);W[4]=vec4(.62,-.78,8.8,.0045);W[5]=vec4(.99,.12,14.,.0030);W[6]=vec4(-.30,.95,23.,.0019);
  for(int i=0;i<7;i++){vec2 dd=W[i].xy;float k=W[i].z;float ph=dot(dd,x)*k+t*sqrt(9.8*k)*.55+float(i)*1.7;g+=dd*k*W[i].w*cos(ph)/.055*.11;}
  return normalize(vec3(-g.x,1.,-g.y));}
void main(){vec4 a=uInvVP*vec4(vNdc,-1.,1.),b=uInvVP*vec4(vNdc,1.,1.);a/=a.w;b/=b.w;vec3 d=normalize(b.xyz-a.xyz);
  vec3 bg=waterColBG(d);
  if(d.y>.02){float ts=(uSY-cameraPosition.y)/d.y;
    if(ts<160.){vec3 P=cameraPosition+d*ts;vec3 N=waveN(P.xz,uTime);
      /* 細かい波：光の網目の模様を高さとみなして、面の向きをさらに乱す */
      vec2 cq=P.xz*.42+vec2(uTime*.01,0.);float e=1./256.;float c0=texture2D(tCaus,cq).r,cx=texture2D(tCaus,cq+vec2(e,0.)).r,cy=texture2D(tCaus,cq+vec2(0.,e)).r;
      float fade=1./(1.+ts*.04);N=normalize(N+vec3(-(cx-c0),0.,-(cy-c0))*2.2*fade);vec3 nf=-N;
      vec3 rr=refract(d,nf,1.333);vec3 rf=reflect(d,nf);
      /* 鏡のように映る側：水面近くの明るい水 */
      vec3 sc=waterCol(rf)*1.25+vec3(.01,.05,.12);
      if(dot(rr,rr)>.001){float ci=abs(dot(d,nf));float ct=sqrt(max(0.,1.-1.777*(1.-ci*ci)));float F=.02+.98*pow(1.-ct,5.);
        /* 水面の外：明るい天井の光と、きらめき */
        vec3 sky=vec3(.34,.68,1.)*(.85+.75*rr.y)+vec3(1.,.98,.92)*(pow(max(dot(rr,uSunAir),0.),300.)*40.+pow(max(dot(rr,uSunAir),0.),30.)*1.2);
        sc=mix(sky,sc,F);}
      /* 水面の裏側に見える、明るい網目と暗いすじ */
      float cn=texture2D(tCaus,P.xz*.30+vec2(uTime*.004,0.)).r*.6+texture2D(tCaus,P.xz*.71+vec2(.3,.7)).r*.4;
      sc*=.55+1.1*cn;sc*=.85+.3*fbm3(vec3(P.xz*.35,uTime*.05));
      vec3 Tr=exp(-uSig*ts*.80);bg=sc*Tr+bg*(1.-Tr);}}
  gl_FragColor=vec4(bg,1.);}`;
/* 岩 */
const ROCK_VS=`attribute float aD;varying vec3 vW;varying vec3 vN;varying float vD;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);vD=aD;gl_Position=projectionMatrix*viewMatrix*w;}`;
const ROCK_FS=WATER+`uniform float uShade;varying vec3 vW;varying vec3 vN;varying float vD;
vec3 bumpN(vec3 N,vec3 p,float h){vec3 dpx=dFdx(p),dpy=dFdy(p);float dhx=dFdx(h),dhy=dFdy(h);vec3 r1=cross(dpy,N),r2=cross(N,dpx);float det=dot(dpx,r1);vec3 gr=sign(det)*(dhx*r1+dhy*r2);return normalize(abs(det)*N-gr);}
void main(){vec3 n=normalize(vN);float g=fbm3s(vW*.45),g2=fbm3(vW*1.7+7.),g3=fbm3s(vW*5.+3.);n=bumpN(n,vW,g2*.30+g3*.07);
  vec3 stone=mix(vec3(.30,.28,.23),vec3(.56,.52,.40),g2);vec3 alg=mix(vec3(.16,.24,.10),vec3(.42,.48,.22),g);
  float am=smoothstep(.20,.80,n.y*.55+g*.9-.15);vec3 alb=mix(stone,alg,am)*(.80+.40*g3);
  alb*=.45+.7*smoothstep(-.22,.12,vD);
  vec3 L=downLight(vW);float dif=max(dot(n,uSun),0.);float cs=causAt(vW);
  vec3 amb=waterCol(n)*.75+vec3(.008,.02,.035);
  vec3 col=alb*(L*vec3(1.18,1.,.82)*dif*(.35+1.5*cs)*1.3+amb)*uShade;
  gl_FragColor=vec4(fogIt(col,vW),1.);}`;
/* 魚：インスタンスごとに 位置・向き・大きさ・泳ぎの位相 を受け取り、頭から尾へ波を伝えてくねらせる */
const FISH_HEAD=`attribute float aS;attribute float aLy;
uniform float uTime,uWave,uAmp;uniform vec3 uBall,uBallR;
varying vec3 vW;varying vec3 vN;varying float vS;varying float vLy;varying vec2 vUv;varying float vSeed;`;
const SWIM=`
void swimPlace(vec3 P0,vec3 F,float L,float ph,float bend,float amp,inout vec3 p,inout vec3 n){
  float s=aS;float A=amp*(.025+.11*s*s);float ww=sin(ph-s*uWave);float lat=A*ww+bend*s*s*.30;p.z+=lat;
  float sl=-(A*cos(ph-s*uWave)*(-uWave)+bend*2.*s*.30);n=normalize(vec3(n.x+sl*n.z,n.y,n.z));
  F=normalize(F);vec3 r=normalize(cross(F,vec3(0.,1.,0.)));vec3 u=cross(r,F);
  vec3 wp=P0+(F*p.x+u*p.y+r*p.z)*L;vW=wp;vN=normalize(F*n.x+u*n.y+r*n.z);}`;
const FISH_VS=FISH_HEAD+SWIM+`attribute vec4 iP;attribute vec4 iD;attribute vec4 iM;
void main(){vec3 p=position,n=normal;vS=aS;vLy=aLy;vSeed=iM.z;
#ifdef UVS
  vUv=uv;
#endif
  swimPlace(iP.xyz,iD.xyz,iP.w,iD.w,iM.x,iM.y,p,n);gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`;
/* イワシ：位置はすべてGPUで計算。大きな渦（ボール）と、そこから出入りする帯 */
const SARD_VS=FISH_HEAD+SWIM+`attribute vec4 iA;attribute vec4 iB;
void main(){vec3 p=position,n=normal;vS=aS;vLy=aLy;vSeed=iB.x;float t=uTime,sd=iB.x;vec3 P,F;
  if(iB.z<.5){float yN=iA.z;float rr=iA.x*sqrt(max(1.-yN*yN,0.))*uBallR.x;float om=iA.w/max(rr,.7);float th=iA.y+om*t;
    rr*=1.+.16*sin(th*2.+t*.25+sd*3.)+.10*sin(th*3.-t*.31+yN*4.);float wob=sin(t*.6+sd*40.)*.30+sin(th*1.5+t*.2)*.45*yN;
    P=uBall+vec3(cos(th)*rr+sin(yN*2.5+t*.13)*.6,yN*uBallR.y+wob,sin(th)*rr*uBallR.z/uBallR.x);
    F=vec3(-sin(th),.10*cos(t*.8+sd*30.),cos(th)*uBallR.z/uBallR.x);}
  else{float u=fract(iA.y+t*iA.w*.010);float a=u*6.2831853;
    vec3 e1=normalize(vec3(1.,.42,-.25)),e2=normalize(vec3(.15,.55,.82));vec3 C=uBall+vec3(-1.8,1.6,.8);
    float R1=5.5,R2=2.7;vec3 off=vec3(iA.x-.5,iA.z-.5,fract(sd*17.3)-.5)*vec3(1.3,.9,1.3)*(.6+.8*sin(a*2.+sd*5.)*sin(a*2.+sd*5.));
    P=C+e1*cos(a)*R1+e2*sin(a)*R2+off;F=-e1*sin(a)*R1+e2*cos(a)*R2;}
  float ph=t*(9.+iB.w*4.)+sd*60.;swimPlace(P,F,iB.y,ph,0.,1.,p,n);gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.);}`;
const FISH_FS=WATER+`uniform vec3 uBack,uSide,uBelly,uFin,uStripe;uniform float uSilver,uKind,uEnv,uSheen;
#ifdef TEX
uniform sampler2D tCol,tNrm;
#endif
varying vec3 vW;varying vec3 vN;varying float vS;varying float vLy;varying vec2 vUv;varying float vSeed;
vec3 perturb(vec3 N,vec3 p,vec2 uv,vec3 m){vec3 q0=dFdx(p),q1=dFdy(p);vec2 st0=dFdx(uv),st1=dFdy(uv);vec3 q1p=cross(q1,N),q0p=cross(N,q0);vec3 Tt=q1p*st0.x+q0p*st1.x,B=q1p*st0.y+q0p*st1.y;float det=max(dot(Tt,Tt),dot(B,B));float sc=det==0.?0.:inversesqrt(det);return normalize(Tt*(m.x*sc)+B*(m.y*sc)+N*m.z);}
void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 V=normalize(cameraPosition-vW);
  vec3 alb;float fin=step(1.5,vLy);float silv=uSilver*(1.-fin);
#ifdef TEX
  alb=pow(texture2D(tCol,vUv).rgb,vec3(2.2))*.85;vec3 m=texture2D(tNrm,vUv).rgb*2.-1.;N=perturb(N,vW,vUv,m);
#else
  float y=clamp(vLy,-1.,1.);alb=mix(uBelly,uSide,smoothstep(-.75,-.05,y));alb=mix(alb,uBack,smoothstep(.15,.70,y));
  if(uKind>.5&&uKind<1.5){alb=mix(alb,uStripe,(1.-smoothstep(.06,.16,abs(y-.10)))*smoothstep(.10,.18,vS)*(1.-smoothstep(.78,.88,vS)));}
  if(uKind>1.5&&uKind<2.5){float bands=smoothstep(.35,.0,abs(fract(vS*7.5+.15)-.5)-.12)*smoothstep(.12,.2,vS)*(1.-smoothstep(.72,.82,vS));alb=mix(alb,uBack*.35,bands*.85);}
  alb=mix(alb,uFin,fin);
#endif
  vec3 L=downLight(vW);float dif=max(dot(N,uSun),0.)*.95+.05;float cs=causAt(vW);
  vec3 amb=waterCol(N)*.55+vec3(.004,.012,.025);
  vec3 col=alb*(L*dif*(.45+.9*cs)+amb);
  /* 銀色のうろこ：まわりの水を鏡のように映す。上を向いた面は水面の明るさを映してきらっと光る */
  vec3 R=reflect(-V,N);float F=.08+.92*pow(1.-max(dot(N,V),0.),4.);
  vec3 env=(waterCol(R)*1.1+L*(.12+.70*pow(max(R.y,0.),2.))*.70)*uEnv+L*pow(max(dot(R,uSun),0.),30.)*2.2;
  col=mix(col,env*mix(vec3(1.),alb*1.6+.25,.35),silv*(.35+.65*F));
  vec3 Hh=normalize(uSun+V);col+=L*pow(max(dot(N,Hh),0.),6.)*uSheen*(.3+silv);
  if(fin>.5)col*=.85;
  gl_FragColor=vec4(fogIt(col,vW),1.);}`;
/* 浮遊物（マリンスノー） */
const SNOW_VS=`attribute float aS;uniform float uTime;uniform vec3 uBox;uniform float uPx;varying float vA;
void main(){vec3 p=position;p.y+=uTime*(.03+.04*aS)*-1.;p.x+=sin(uTime*.2+aS*30.)*.3;vec3 c=cameraPosition;vec3 rel=mod(p-c+uBox*.5,uBox)-uBox*.5;vec3 w=c+rel;
  vec4 mv=viewMatrix*vec4(w,1.);gl_Position=projectionMatrix*mv;float dz=-mv.z;gl_PointSize=clamp(uPx*(.04+.05*aS)/max(dz,.1),1.,6.);vA=clamp(1.-dz/16.,0.,1.)*smoothstep(.3,1.5,dz);}`;
const SNOW_FS=`varying float vA;void main(){vec2 q=gl_PointCoord-.5;float r=dot(q,q);if(r>.25)discard;gl_FragColor=vec4(vec3(.55,.75,.85)*vA*.18*(1.-r*4.),1.);}`;
/* 仕上げ：光の筋のもと → 光源へ向けてぼかす → 明るい所のにじみ → 色の調整 */
const FS_VS='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const SRC_FS=`uniform sampler2D tS,tD;varying vec2 vUv;void main(){float d=texture2D(tD,vUv).r;vec3 c=texture2D(tS,vUv).rgb;float l=dot(c,vec3(.15,.55,.30));
  float s=d>.9999?max(l-.40,0.)*smoothstep(.30,.85,vUv.y):0.;gl_FragColor=vec4(s,s,s,1.);}`;
const RAY_FS=`uniform sampler2D tSrc;uniform vec2 uL;varying vec2 vUv;void main(){vec2 dl=(vUv-uL)*(1./56.)*.55;vec2 uv=vUv;float il=0.,dc=1.;
  for(int i=0;i<56;i++){uv-=dl;il+=texture2D(tSrc,uv).r*dc;dc*=.975;}gl_FragColor=vec4(vec3(il/56.*2.2),1.);}`;
const BRIGHT_FS='uniform sampler2D tS;uniform vec2 uTx;varying vec2 vUv;void main(){vec3 c=(texture2D(tS,vUv+uTx*vec2(-1,-1)).rgb+texture2D(tS,vUv+uTx*vec2(1,-1)).rgb+texture2D(tS,vUv+uTx*vec2(-1,1)).rgb+texture2D(tS,vUv+uTx*vec2(1,1)).rgb)*.25;float l=dot(c,vec3(.3,.5,.2));gl_FragColor=vec4(c*smoothstep(.9,2.2,l),1.);}';
const BLUR_FS='uniform sampler2D tS;uniform vec2 uDir;varying vec2 vUv;void main(){vec3 c=texture2D(tS,vUv).rgb*.227;c+=(texture2D(tS,vUv+uDir*1.385).rgb+texture2D(tS,vUv-uDir*1.385).rgb)*.316;c+=(texture2D(tS,vUv+uDir*3.231).rgb+texture2D(tS,vUv-uDir*3.231).rgb)*.07;gl_FragColor=vec4(c,1.);}';
const POST_FS=`uniform sampler2D tS,tR,tB;uniform float uExpo;varying vec2 vUv;
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec3 c=texture2D(tS,vUv).rgb;float r=texture2D(tR,vUv).r;vec3 b=texture2D(tB,vUv).rgb;
  c+=vec3(.40,.75,1.)*r*.75*(.45+.55*smoothstep(.0,.8,vUv.y));c+=b*.30;
  c*=uExpo;c=aces(c);float lu=dot(c,vec3(.2126,.7152,.0722));c=max(mix(vec3(lu),c,1.28),0.);c=pow(c,vec3(1./2.2));
  vec2 v=vUv-.5;c*=1.-dot(v*vec2(1.2,.85),v*vec2(1.2,.85))*.65;
  gl_FragColor=vec4(c,1.);}`;

let BARRA=null,BARRA_ST=0;
function loadBarra(base){if(BARRA_ST)return;BARRA_ST=1;
  /* 頂点データは script（base64）で読み込み、ArrayBuffer に戻す */
  const go=()=>{try{const bin=atob(window.__BARRA_B64);const u8=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u8[i]=bin.charCodeAt(i);const buf=u8.buffer;
    const h=new Uint32Array(buf,0,2),nv=h[0],ni=h[1];let o=8;
    const f=k=>{const a=new Float32Array(buf,o,k);o+=k*4;return a};const pos=f(nv*3),nor=f(nv*3),uv=f(nv*2),s=f(nv);const idx=new Uint16Array(buf,o,ni);
    const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('normal',new T.BufferAttribute(nor,3));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setAttribute('aS',new T.BufferAttribute(s,1));
    g.setAttribute('aLy',new T.BufferAttribute(new Float32Array(nv),1));g.setIndex(new T.BufferAttribute(idx,1));
    const tl=new T.TextureLoader();const tex=u=>{const t=tl.load(base+u);t.flipY=false;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.anisotropy=4;return t};
    BARRA={geo:g,col:tex('barra_col.jpg'),nrm:tex('barra_nrm.jpg')};BARRA_ST=2}catch(e){BARRA_ST=3}};
  if(window.__BARRA_B64){go();return}
  const sc=document.createElement('script');sc.src=base+'barra.js';sc.onload=go;sc.onerror=()=>{BARRA_ST=3};document.head.appendChild(sc)}

function makeAquarium(opt){const r=getR();if(!r)return null;opt=opt||{};const base=opt.base||'fish/';loadBarra(base);
  const rnd=rng(5150),rr=(a,b)=>a+(b-a)*rnd();
  const SY=6.5,sun=new T.Vector3(-.15,1,-.10).normalize(),sunAir=new T.Vector3(-.20,1,-.12).normalize();
  const tt=HDR?T.HalfFloatType:T.UnsignedByteType;
  let W0=0,H0=0;const sceneRT=new T.WebGLRenderTarget(4,4,{type:tt,depthBuffer:true});sceneRT.depthTexture=new T.DepthTexture(4,4);sceneRT.depthTexture.type=T.UnsignedIntType;
  const mk=()=>new T.WebGLRenderTarget(4,4,{type:tt,depthBuffer:false});const srcRT=mk(),rayRT=mk(),b1=mk(),b2=mk();
  const causRT=new T.WebGLRenderTarget(256,256,{type:T.UnsignedByteType,depthBuffer:false,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping});causRT.texture.wrapS=causRT.texture.wrapT=T.RepeatWrapping;
  function resize(w,h){w=Math.max(2,Math.round(w));h=Math.max(2,Math.round(h));if(w===W0&&h===H0)return;W0=w;H0=h;
    const sz=r.getSize(new T.Vector2());if(sz.x<w||sz.y<h)r.setSize(Math.max(sz.x,w),Math.max(sz.y,h),false);
    sceneRT.setSize(w,h);const q=Math.max(2,w>>2),qh=Math.max(2,h>>2);srcRT.setSize(q,qh);rayRT.setSize(q,qh);b1.setSize(q,qh);b2.setSize(q,qh);
    cam.aspect=w/h;cam.fov=w<h?76:52;cam.updateProjectionMatrix()}
  const cam=new T.PerspectiveCamera(66,.5,.2,200);
  const scene=new T.Scene();
  /* 共通の uniform（水の色・光） */
  const WU={uTime:{value:0},uSY:{value:SY},uSun:{value:sun},uSig:{value:new T.Vector3(.11,.048,.030)},uSigL:{value:new T.Vector3(.085,.036,.026)},tCaus:{value:causRT.texture}};
  const U=o=>Object.assign({},WU,o);
  /* 背景 */
  const bgU=U({uInvVP:{value:new T.Matrix4()},uSunAir:{value:sunAir}});
  const bg=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({vertexShader:BG_VS,fragmentShader:BG_FS,uniforms:bgU,depthTest:false,depthWrite:false}));bg.frustumCulled=false;bg.renderOrder=-10;scene.add(bg);
  /* 岩：右の崖、手前下の岩、中央の柱、左の暗い壁、奥の岩 */
  const rockU=(sh)=>U({uShade:{value:sh}});
  [[11,2.4,4.2,3.2,.55,[5.0,-3.6,-13],1],[23,2.6,3.0,2.4,.6,[-.6,-6.4,-10.5],1],[37,1.8,2.0,1.8,.6,[2.8,-7.0,-8.5],1],[41,1.8,6.5,2.6,.5,[-4.6,-2.5,-8],.5],[53,6.0,3.5,3.5,.5,[1.0,-7.5,-22],1],[61,2.6,2.4,2.4,.6,[-3.5,-7.5,-15],.8],[71,2.0,4.0,2.4,.55,[6.5,.5,-17],.9]].forEach(([sd,sx,sy,sz,ro,p,sh])=>{
    const m=new T.Mesh(rockGeo(sd,sx,sy,sz,ro),new T.ShaderMaterial({vertexShader:ROCK_VS,fragmentShader:ROCK_FS,uniforms:rockU(sh)}));m.position.set(p[0],p[1],p[2]);m.rotation.y=sd*.37;scene.add(m)});
  const floor=new T.Mesh(new T.PlaneGeometry(120,120,1,1),new T.ShaderMaterial({vertexShader:ROCK_VS.replace('attribute float aD;','').replace('vD=aD;','vD=.0;'),fragmentShader:ROCK_FS,uniforms:rockU(.8)}));floor.rotation.x=-PI/2;floor.position.y=-9;scene.add(floor);
  /* イワシの群れ */
  const NB=2600,NS=1100,NT=NB+NS;const sg=sardineGeo();const sgeo=new T.InstancedBufferGeometry();sgeo.index=sg.index;['position','normal','aS','aLy'].forEach(k=>sgeo.setAttribute(k,sg.attributes[k]));
  const iA=new Float32Array(NT*4),iB=new Float32Array(NT*4);
  for(let i=0;i<NT;i++){const ball=i<NB;iA[i*4]=ball?.22+.78*sqrt(rnd()):rnd();iA[i*4+1]=ball?rnd()*TAU:rnd();iA[i*4+2]=ball?(rnd()*2-1)*.92:rnd();iA[i*4+3]=ball?rr(1.0,1.6)*(1):rr(.9,1.3);
    iB[i*4]=rnd();iB[i*4+1]=rr(.20,.28);iB[i*4+2]=ball?0:1;iB[i*4+3]=rnd()}
  sgeo.setAttribute('iA',new T.InstancedBufferAttribute(iA,4));sgeo.setAttribute('iB',new T.InstancedBufferAttribute(iB,4));sgeo.instanceCount=NT;
  const fishU=o=>U(Object.assign({uWave:{value:6.},uAmp:{value:1},uBall:{value:new T.Vector3(.6,1.0,-12)},uBallR:{value:new T.Vector3(2.7,1.9,2.4)},uBack:{value:new T.Color()},uSide:{value:new T.Color()},uBelly:{value:new T.Color()},uFin:{value:new T.Color()},uStripe:{value:new T.Color()},uSilver:{value:.8},uKind:{value:0},uEnv:{value:1},uSheen:{value:.22}},o));
  const col=(r,g,b)=>new T.Color(r,g,b);
  const sU=fishU({uWave:{value:7.},uBack:{value:col(.035,.08,.15)},uSide:{value:col(.50,.56,.62)},uBelly:{value:col(.80,.82,.85)},uFin:{value:col(.30,.36,.42)},uSilver:{value:.88},uEnv:{value:1.75},uSheen:{value:.55}});
  const sard=new T.Mesh(sgeo,new T.ShaderMaterial({vertexShader:SARD_VS,fragmentShader:FISH_FS,uniforms:sU,side:T.DoubleSide}));sard.frustumCulled=false;scene.add(sard);
  /* CPUで動かす魚（ブリ系・縞の魚・3Dモデルの魚・サメ） */
  function inst(geo,n,mat,uvs){const g=new T.InstancedBufferGeometry();g.index=geo.index;['position','normal','aS','aLy'].concat(uvs?['uv']:[]).forEach(k=>g.setAttribute(k,geo.attributes[k]));
    const P=new Float32Array(n*4),D=new Float32Array(n*4),Mi=new Float32Array(n*4);const aP=new T.InstancedBufferAttribute(P,4),aD=new T.InstancedBufferAttribute(D,4),aM=new T.InstancedBufferAttribute(Mi,4);
    aP.setUsage(T.DynamicDrawUsage);aD.setUsage(T.DynamicDrawUsage);aM.setUsage(T.DynamicDrawUsage);g.setAttribute('iP',aP);g.setAttribute('iD',aD);g.setAttribute('iM',aM);g.instanceCount=n;
    const m=new T.Mesh(g,mat);m.frustumCulled=false;scene.add(m);return {P,D,Mi,aP,aD,aM,m}}
  const jU=fishU({uWave:{value:5.5},uBack:{value:col(.05,.09,.11)},uSide:{value:col(.22,.25,.26)},uBelly:{value:col(.42,.42,.40)},uFin:{value:col(.26,.24,.14)},uStripe:{value:col(.62,.46,.06)},uSilver:{value:.42},uKind:{value:1}});
  const bU=fishU({uWave:{value:5.},uBack:{value:col(.10,.11,.12)},uSide:{value:col(.30,.31,.31)},uBelly:{value:col(.42,.42,.40)},uFin:{value:col(.12,.13,.14)},uSilver:{value:.25},uKind:{value:2}});
  const kU=fishU({uWave:{value:4.2},uBack:{value:col(.07,.08,.09)},uSide:{value:col(.12,.13,.14)},uBelly:{value:col(.26,.26,.24)},uFin:{value:col(.08,.09,.10)},uSilver:{value:.05},uKind:{value:3},uEnv:{value:.6},uSheen:{value:.10}});
  const fm=(u,d)=>new T.ShaderMaterial({vertexShader:FISH_VS,fragmentShader:FISH_FS,uniforms:u,side:T.DoubleSide,defines:d||{}});
  const NJ=34,NBr=8,NK=3,NBa=10;
  const J=inst(jackGeo(),NJ,fm(jU)),Br=inst(breamGeo(),NBr,fm(bU)),K=inst(sharkGeo(),NK,fm(kU));let Ba=null;const baU=fishU({uWave:{value:5.},uSilver:{value:.22},tCol:{value:null},tNrm:{value:null}});
  /* 自由に泳ぐ魚：ときどき目的地を変えて、ゆるやかに向きを変える */
  const BOX={x0:-4,x1:4,y0:-2.8,y1:4.8,z0:-14.5,z1:-5.5};
  const newT=f=>{f.tx=rr(BOX.x0,BOX.x1);f.ty=rr(BOX.y0,BOX.y1);f.tz=rr(BOX.z0,BOX.z1)};
  const wand=(n,L0,L1,sp0,sp1)=>Array.from({length:n},()=>{const f={x:rr(BOX.x0,BOX.x1),y:rr(BOX.y0,BOX.y1),z:rr(BOX.z0,BOX.z1),L:rr(L0,L1),sp:rr(sp0,sp1),ph:rr(0,TAU),bend:0,h:rr(0,TAU),vy:0};newT(f);return f});
  const jF=wand(NJ,.6,.9,.7,1.1),brF=wand(NBr,.5,.7,.4,.7),baF=wand(NBa,.75,1.05,.35,.6);
  function stepW(F,o,dt){F.forEach((f,i)=>{let dx=f.tx-f.x,dy=f.ty-f.y,dz=f.tz-f.z;const d=hypot(dx,dy,dz);if(d<1.5||rnd()<dt*.04)newT(f);
      const th=atan2(dz,dx);let dh=atan2(sin(th-f.h),cos(th-f.h));const mt=.55*dt;dh=clamp(dh,-mt,mt);f.h+=dh;f.bend+=(clamp(dh/max(dt,1e-3)*1.4,-.9,.9)-f.bend)*min(1,dt*3);
      f.vy+=((dy/max(d,1))*f.sp*.35-f.vy)*min(1,dt*.8);const vx=cos(f.h)*f.sp,vz=sin(f.h)*f.sp;f.x+=vx*dt;f.y+=f.vy*dt;f.z+=vz*dt;f.ph+=dt*(6+f.sp/f.L*3.5);
      const i4=i*4;o.P[i4]=f.x;o.P[i4+1]=f.y;o.P[i4+2]=f.z;o.P[i4+3]=f.L;o.D[i4]=vx;o.D[i4+1]=f.vy;o.D[i4+2]=vz;o.D[i4+3]=f.ph;o.Mi[i4]=f.bend;o.Mi[i4+1]=.8;o.Mi[i4+2]=i*.137%1});
    o.aP.needsUpdate=o.aD.needsUpdate=o.aM.needsUpdate=true}
  /* サメ：高さのちがう大きな楕円をゆっくり回る */
  const shk=[{a0:2.2,rx:4.6,rz:3.2,cx:.2,cz:-9.5,y:3.6,w:.06,L:2.0},{a0:4.4,rx:5.0,rz:3.0,cx:-.4,cz:-11,y:.9,w:-.05,L:1.7},{a0:.4,rx:4.4,rz:3.8,cx:.6,cz:-12,y:-1.5,w:.045,L:2.2}].map(k=>Object.assign(k,{ph:rr(0,TAU)}));
  function stepK(dt,t){shk.forEach((k,i)=>{const a=k.a0+t*k.w,x=k.cx+cos(a)*k.rx,z=k.cz+sin(a)*k.rz,y=k.y+.5*sin(t*.05+i*2);
      const dx=-sin(a)*k.rx*Math.sign(k.w),dz=cos(a)*k.rz*Math.sign(k.w),dl=hypot(dx,dz);k.ph+=dt*2.0;const curv=k.rx*k.rz/pow(dl,3);
      const i4=i*4;K.P[i4]=x;K.P[i4+1]=y;K.P[i4+2]=z;K.P[i4+3]=k.L;K.D[i4]=dx/dl;K.D[i4+1]=.02*cos(t*.05+i*2);K.D[i4+2]=dz/dl;K.D[i4+3]=k.ph;K.Mi[i4]=clamp(curv*k.L*1.2,0,.6)*Math.sign(k.w);K.Mi[i4+1]=.7;K.Mi[i4+2]=i*.3});
    K.aP.needsUpdate=K.aD.needsUpdate=K.aM.needsUpdate=true}
  /* マリンスノー */
  const NSn=450,sp=new Float32Array(NSn*3),ss=new Float32Array(NSn);for(let i=0;i<NSn;i++){sp[i*3]=rr(-10,10);sp[i*3+1]=rr(-10,10);sp[i*3+2]=rr(-10,10);ss[i]=rnd()}
  const sng=new T.BufferGeometry();sng.setAttribute('position',new T.BufferAttribute(sp,3));sng.setAttribute('aS',new T.BufferAttribute(ss,1));
  const snU={uTime:{value:0},uBox:{value:new T.Vector3(16,14,22)},uPx:{value:800}};const snow=new T.Points(sng,new T.ShaderMaterial({vertexShader:SNOW_VS,fragmentShader:SNOW_FS,uniforms:snU,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));snow.frustumCulled=false;snow.renderOrder=5;scene.add(snow);
  /* 画面全体に描く処理 */
  const fq=new T.Mesh(new T.PlaneGeometry(2,2));const fsc=new T.Scene();fsc.add(fq);const fcam=new T.Camera();fq.frustumCulled=false;
  const sm2=(fs,u)=>new T.ShaderMaterial({vertexShader:FS_VS,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false});
  const cU={uTime:{value:0}},causM=sm2(CAUS_FS,cU);
  const srcU={tS:{value:null},tD:{value:null}},srcM=sm2(SRC_FS,srcU);const rayU={tSrc:{value:null},uL:{value:new T.Vector2(.5,2)}},rayM=sm2(RAY_FS,rayU);
  const brU={tS:{value:null},uTx:{value:new T.Vector2()}},brM=sm2(BRIGHT_FS,brU);const blU={tS:{value:null},uDir:{value:new T.Vector2()}},blM=sm2(BLUR_FS,blU);
  const poU={tS:{value:null},tR:{value:null},tB:{value:null},uExpo:{value:1.0}},poM=sm2(POST_FS,poU);
  const pass=(m,rt)=>{fq.material=m;r.setRenderTarget(rt);r.render(fsc,fcam)};
  const tmpV=new T.Vector3(),VP=new T.Matrix4();
  let pre=false;
  return {draw(x,w,h,dpr,t,dt,scale){const s=min(dpr,2)*(scale||1);resize(w*s,h*s);dt=min(Math.max(dt,0),.05);
    if(BARRA_ST===2&&!Ba){baU.tCol.value=BARRA.col;baU.tNrm.value=BARRA.nrm;Ba=inst(BARRA.geo,NBa,fm(baU,{TEX:1,UVS:1}),true)}
    if(!pre){pre=true;for(let i=0;i<60;i++){stepW(jF,J,.1);stepW(brF,Br,.1)}}
    WU.uTime.value=t;snU.uTime.value=t;snU.uPx.value=H0*1.2;
    stepW(jF,J,dt);stepW(brF,Br,dt);if(Ba)stepW(baF,Ba,dt);stepK(dt,t);
    /* カメラ：水中から少し見上げて、ゆっくり見回す */
    const yaw=sin(t*.031)*.05,pit=.30+sin(t*.023)*.025;cam.position.set(sin(t*.017)*.5,-1+sin(t*.021)*.3,0);
    tmpV.set(cam.position.x+sin(yaw)*cos(pit),cam.position.y+sin(pit),cam.position.z-cos(yaw)*cos(pit));cam.lookAt(tmpV);cam.updateMatrixWorld();
    VP.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);bgU.uInvVP.value.copy(VP).invert();
    cU.uTime.value=t*.45;pass(causM,causRT);
    r.setRenderTarget(sceneRT);r.setClearColor(0x000000,1);r.clear();r.render(scene,cam);
    /* 光の筋：光源（ほぼ真上）が画面のどこにあたるか */
    tmpV.copy(cam.position).addScaledVector(sun,200).project(cam);rayU.uL.value.set(tmpV.x*.5+.5,tmpV.y*.5+.5);
    srcU.tS.value=sceneRT.texture;srcU.tD.value=sceneRT.depthTexture;pass(srcM,srcRT);rayU.tSrc.value=srcRT.texture;pass(rayM,rayRT);
    brU.tS.value=sceneRT.texture;brU.uTx.value.set(1/W0,1/H0);pass(brM,b1);
    for(let k=0;k<2;k++){blU.tS.value=b1.texture;blU.uDir.value.set(1/b1.width,0);pass(blM,b2);blU.tS.value=b2.texture;blU.uDir.value.set(0,1/b1.height);pass(blM,b1)}
    poU.tS.value=sceneRT.texture;poU.tR.value=rayRT.texture;poU.tB.value=b1.texture;r.setRenderTarget(null);r.setViewport(0,0,W0,H0);fq.material=poM;r.render(fsc,fcam);
    x.drawImage(r.domElement,0,r.domElement.height-H0,W0,H0,0,0,w,h);return true}}}
return {make:o=>makeAquarium(o),ok:()=>!!getR(),hdr:()=>HDR}})();
