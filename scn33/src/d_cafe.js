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
  const RW=352,RH=500;if(!this.S){this.S=new Rain({w:RW,h:RH,k:.42,max:6000,rate:300,slide:1.0,seed:23});this.S.warm(26);this.a=.4}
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
