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
