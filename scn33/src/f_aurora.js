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
