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
