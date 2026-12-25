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
SC.plane={draw(x,w,h,dpr,t,dt){if(PL2[opt.plane])return plane2(PL2[opt.plane],x,w,h,dpr,t,dt);const Q=WING[opt.plane]||WING.A,p=prog('plane',PLANE_FS),im=tex(Q.im,0,null,1);if(!p||!im)return false;const q=qual('plane',dt,PHONE?2:min(dpr,2),1.2),W=w*q|0,H=h*q|0,m=min(w,h)*.05,wx=m,wy=m*1.4,ww=w-m*2,wh=h-m*2.8,rad=min(ww,wh)*.42;
  /* 窓の中に収まるように写真を置く */const A=cover(im.w,im.h,ww,wh),z=Q.z[0],sx=A[0]/z*w/ww,sy=A[1]/z*h/wh,ox=1-A[0]/z-sx*wx/w,oy=1-A[1]/z+Q.z[1]-sy*wy/h;
  const f=(t%2.6),fl=(f<.5?exp(-f*16):0)+(f>.22&&f<.8?exp(-(f-.22)*16)*.8:0);
  to(null,W,H);blend(null);use(p,{uW:im,uC:[sx,sy,ox,oy],uRes:[W,H],uWin:[wx*q,wy*q,(wx+ww)*q,(wy+wh)*q],uRad:rad*q,uPx:q,uT:t,uTip:Q.tip,uRoot:Q.root,uDir:Q.dir,uGreen:Q.g,uFlash:fl,uBr:Q.br});quad();return out(x,W,H,w,h)}};
