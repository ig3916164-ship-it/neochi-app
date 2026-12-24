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
