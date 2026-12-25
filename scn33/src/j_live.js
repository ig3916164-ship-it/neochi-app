/* ---------- 準備中だった6シーンの作り直し（2026-12-25） ----------
   どれも土台は写真（Geminiで作った素材）。動く所だけを計算する
   ・水は、写真の水面を流れの向きへ送る（2枚を交互に重ねるので継ぎ目が出ない）＋さざ波＋きらめき
   ・マスク（_m.webp）：赤=水 緑=ゆれる物（草・カーテン） 青=空（星のまたたき・雲）
   ・炎は、焚き火と同じ光の粒。まわりの明るさも炎に合わせてゆれる */
const LIVE_FS=`in vec2 v;uniform sampler2D uP,uM;uniform vec4 uC,uFire,uWat,uWg,uSky,uMet,uFog;uniform vec3 uGc,uFc;uniform vec2 uRes,uSw;uniform float uT,uFl,uExp,uMk,uHasM,uEmb,uVg;out vec4 o;
vec3 P(vec2 u){vec3 c=texture(uP,u).rgb;return c*c;}
float lm(vec3 c){return dot(c,vec3(.3,.59,.11));}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec3 m=uHasM>.5?texture(uM,u).rgb:vec3(0.);vec2 q=u;
  /* ゆれる物：下へいくほど大きく、ゆっくり */
  q.x+=uSw.x*m.g*(sin(uT*uSw.y+u.y*9.+3.*vn(vec2(u.y*3.,uT*.21)))+.45*sin(uT*uSw.y*2.3+u.y*21.+u.x*5.));
  /* 雲：ゆっくり形を変えながら流れる */
  q+=m.b*(vec2(sin(uT*uSky.z)*uSky.y,0.)+uSky.w*(vec2(fbm3(u*4.+vec2(uT*.010,0.)),fbm3(u*4.+vec2(7.,-uT*.012)))-.44));
  vec3 c;float wm=m.r;
  if(wm>.01&&uWat.z+uWat.w>0.){vec2 w=u*vec2(60.,110.)*uWg.y;
    vec2 rp=vec2(vn(w*vec2(.5,.34)+vec2(uT*.22,uT*.55))-.5,vn(w*vec2(.42,.4)+vec2(5.-uT*.18,uT*.62))-.5)+.5*vec2(vn(w*1.3+vec2(-uT*.4,uT*1.1))-.5,vn(w*1.1+vec2(uT*.35,uT*1.2))-.5);
    vec2 r=rp*uWat.w*wm;float ph=uT/uWg.x+vn(u*vec2(5.,7.))*.9,a=fract(ph),b=fract(ph+.5),wa=1.-abs(2.*a-1.);vec2 dr=uWat.xy*uWat.z*wm;
    vec3 A=P(q+r-dr*(a-.5)),B=P(q+r-dr*(b-.5));c=mix(B,A,ss(0.,1.,wa));
    /* きらめき：写真で明るい所ほど、よく光る */
    vec2 gp=u*vec2(420.,900.)*uWg.w;float gl=vn(gp+uWat.xy*uT*2.6)*vn(gp*vec2(.62,1.43)+vec2(9.,0.)+uWat.xy*uT*1.9);gl=ss(uWg.z,uWg.z+.22,gl);
    float g2=vn(gp*2.2+vec2(4.,uT*4.2));c+=uGc*gl*(.4+.9*g2)*wm*ss(.03,.38,lm(c));}
  else c=P(q);
  /* 星のまたたき：明るい点だけが、1つずつ強くなったり弱くなったり */
  if(uSky.x>0.){float st=ss(.045,.30,lm(c)-lm(textureLod(uP,q,3.).rgb*textureLod(uP,q,3.).rgb));float tw=.50+1.0*vn(u*vec2(210.,373.)+vec2(uT*1.9,-uT*1.4))*(.6+.8*vn(u*vec2(97.,171.)+vec2(-uT*.9,uT*.7)));c*=mix(1.,tw,st*m.b*uSky.x);}
  /* 流れ星：頭が明るく、尾がすっと消える */
  if(uMk>0.){vec2 a=uMet.xy,b=uMet.zw,d=b-a;float k=clamp(uMk,0.,1.),hk=k*1.2,tk=max(0.,hk-.20);vec2 h=a+d*hk,tl=a+d*tk,e=h-tl;vec2 pa=(u-tl)*vec2(.5625,1.),ea=e*vec2(.5625,1.);float tt=clamp(dot(pa,ea)/max(dot(ea,ea),1e-6),0.,1.);float ds=length(pa-ea*tt);
    float br=ss(0.,.05,k);/* 途中で消えない：画面の外へ出るまで光ったまま */c+=vec3(.86,.93,1.)*br*(exp(-ds*ds*8000000.)*pow(tt,1.6)*1.7+exp(-ds*ds*1800000.)*pow(tt,3.)*.16+exp(-dot(pa-ea,pa-ea)*4500000.)*1.3)*ss(.0,.25,m.b+step(u.y,.60));}
  /* もや */
  if(uFog.z>0.){float bd=exp(-pow((u.y-uFog.x)/uFog.y,2.));float f=fbm(u*vec2(3.,9.)+vec2(uT*uFog.w,uT*uFog.w*.3));c=mix(c,uFc,uFog.z*bd*ss(.35,.75,f));}
  /* 炎の明かり：近いほど強くゆれる。おき火は息をするように */
  if(uFire.w>0.){float d=length((u-uFire.xy)*vec2(.5625,1.))/uFire.z,li=1./(1.+d*d*d);c*=1.+uFire.w*li*(uFl-1.)*1.6;c+=vec3(1.,.42,.10)*li*li*.012*uFire.w*uFl*(1.-uEmb*.5);
    float hot=ss(.06,.36,c.r-1.35*max(c.g,c.b));vec2 hq=u*vec2(756.,1344.);float br=.70+.75*vn(hq*.016+vec2(uT*.22,-uT*.13))+.28*(vn(hq*.07+vec2(0.,uT*.5))-.5);c=mix(c,c*vec3(1.7,1.5,1.05)*br,hot*uEmb*ss(1.8,.6,d));}
  c*=uExp;vec2 vg=s-.5;c*=1.-dot(vg,vg)*uVg;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
const LIVE_WAT=LIVE_FS.slice(LIVE_FS.indexOf('if(wm>.01&&'),LIVE_FS.indexOf('else c=P(q);')+12);
/* 川の動き（12/25 作り直し）：岩をよけて流れる向きの地図（_f）にそって動かす
   ・底の石が見える所は写真を動かさず、水面のゆらぎと光だけが流れる ・白い泡と波だけが、流れの向きへ短く送られる（3枚を順に重ねて、つなぎ目を消す） */
const RIV_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM,uF2;uniform vec4 uR;').replace('q+=m.b*(','q+=0.*(').replace(LIVE_WAT,`if(wm>.01){vec3 fm=texture(uF2,u).rgb;vec2 dn=fm.rg*2.-1.;dn/=max(length(dn),.2);vec2 D=dn*vec2(1.7778,1.)*fm.b*uR.x,pq=u*vec2(756.,1344.),pd=D*vec2(756.,1344.);
    float jt=vn(u*vec2(9.,13.))*.8,sn=0.,n1=0.;vec3 A=vec3(0.);vec2 wv=vec2(0.);
    for(int i=0;i<3;i++){float ph=uT/uR.y+jt+float(i)/3.,f=fract(ph),k=floor(ph),w=(1.-abs(2.*f-1.))/1.5;vec2 ofs=vec2(H4(vec2(k*3.1+float(i),7.)).xy)*40.;
      A+=w*P(q-D*(f-.5)*uR.y*uR.z);
      /* 流れの向きに細長い、水面のすじ */
      vec2 g=pq-pd*(f-.5)*uR.y;float a=0.;for(int s=0;s<4;s++){a+=vn((g+dn*(float(s)-1.5)*7.)*.115+ofs);}n1+=w*a*.25;wv+=w*(vec2(vn(g*.06+ofs),vn(g*.06+ofs.yx+9.))-.5);}
    vec3 B=P(q+wv*vec2(.0052,.0036)*(.4+fm.b));c=mix(B,A,m.b*step(.01,uR.z));
    /* すじの山が明るく、谷が暗い。きらめきは、写真でもともと光っている所だけ */
    float st=(n1-.5)*2.;float L0=lm(c);c*=1.+st*.62*wm*(.35+.65*ss(.01,.10,L0))*(1.-.6*m.b);float gl=ss(.56,.80,n1)*ss(.45,.75,vn(pq*.21+vec2(0.,uT*3.1)));c+=vec3(.50,.60,.76)*gl*uR.w*wm*ss(.02,.16,L0);
    c=mix(P(q),c,wm);}
  else c=P(q);`);
function live(k,Q,x,w,h,dpr,t,dt,U){const p=prog(Q.fs?Q.fs[0]:'live',Q.fs?Q.fs[1]:LIVE_FS),im=tex(Q.im+'.webp'),mk=Q.m?tex((Q.mk||Q.im+'_m')+'.webp'):null;if(!p||!im||(Q.m&&!mk))return null;const q=qual(k,dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0,T=cover(im.w,im.h,w,h,Q.fx,Q.fy);
  to(null,W,H);blend(null);use(p,Object.assign({uP:im,uM:mk||noiseTex(),uHasM:mk?1:0,uC:T,uRes:[W,H],uT:t,uFl:1,uExp:Q.ex||1,uMk:0,uEmb:0,uVg:Q.vg==null?.4:Q.vg,uFire:[0,0,1,0],uWat:Q.wat||[0,0,0,0],uWg:Q.wg||[6,1,.3,1],uGc:Q.gc||[0,0,0],uSky:Q.sky||[0,0,0,0],uMet:[0,0,0,0],uFog:Q.fog||[0,0,0,0],uFc:Q.fc||[0,0,0],uSw:Q.sw||[0,0]},U||{}));quad();
  return {W,H,T,X:u=>(u-T[2])/T[0]*w,Y:u=>(u-T[3])/T[1]*h,ih:h/T[1]}}
/* 光の粒の炎（焚き火と同じ描き方）。cx,by：根もと sc：大きさ */
function fpart(S,key,cx,by,sc,AA,t,dt,w,h,wd,rt){const Q=S[key]||(S[key]=[]),J=S[key+'j']||(S[key+'j']=new Float32Array(900*8)),F1=[[1.,.784,.431],[1.,.667,.275],[.980,.471,.157],[.863,.275,.078],[.549,.118,.039]];wd=wd||.46;
  const m=min(30,Math.round(dt*(rt||380)*AA+R()-.5));for(let i=0;i<m&&Q.length<900;i++){const u=(R()+R()+R())/3-.5;Q.push({x:cx+u*sc*wd,y:by+sc*.02-(rt?R()*sc*.16*(1-abs(u)*1.4):0),vx:-u*sc*.17+(R()-.5)*sc*.02,vy:-(sc*(.5+R()*.45))*(.75+.25*AA),l:0,L:(.95+R()*.7)*(.55+.45*AA),s:sc*(.08+R()*.08)})}
  let c=0;for(let i=Q.length-1;i>=0;i--){const p=Q[i];p.l+=dt;if(p.l>=p.L){Q[i]=Q[Q.length-1];Q.pop();continue}const a=p.l/p.L;p.vx+=(cx-p.x)*dt*.8+sin(t*1.6+p.y*.02)*sc*.004;p.x+=p.vx*dt;p.y+=p.vy*dt*(1-a*.3);const g0=min(4,a*5),i0=floor(g0),i1=min(4,i0+1),fr=g0-i0,sz=p.s*(.75+.5*min(1,a*4))*(1-a*.75),al=min(1,a*4)*(1-a)*.28,C0=F1[i0],C1=F1[i1];J.set([p.x,p.y,0,0,mix(C0[0],C1[0],fr)*al,mix(C0[1],C1[1],fr)*al,mix(C0[2],C1[2],fr)*al,sz/2.6],c*8);c++}
  const pp=prog('fpt',FPT_FS,SPK_VS,['p','a','b']);if(pp){blend('add');use(pp,{uWH:[w,h]});instDraw(pp,J,c);blend(null)}}
/* 火の粉 */
function sparks(S,key,cx,cy,k,AA,t,dt,w,h,rate){const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(!ps)return;const E=S[key]||(S[key]=[]),I=S[key+'i']||(S[key+'i']=new Float32Array(60*8));if(R()<dt*rate*AA&&E.length<50){const big=R()<.12;E.push({x:cx+(R()-.5)*60*k,y:cy+(R()-.3)*40*k,vx:(R()-.5)*26*k,vy:-(40+R()*80)*k,l:0,L:1.2+R()*2.6,s:(big?1.2:.6)+R()*.4,p:R()*9})}
  let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.l+=dt;if(e.l>e.L){E.splice(i,1);continue}const a=e.l/e.L;e.vx+=((sin(t*1.7+e.p)+sin(t*3.1+e.p*2.3+e.y*.02)*.8)*34*k-e.vx*.7)*dt;e.vy+=(-20*k-e.vy*.42)*dt;e.x+=e.vx*dt;e.y+=e.vy*dt;const b=(1-a)*(1-a)*(.55+.45*sin(t*11+e.p*7))*1.5;I.set([e.x,e.y,e.vx,e.vy,1.5*b,mix(.75,.22,a)*b,mix(.24,.02,a)*b,e.s*k],n*8);n++}
  blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);blend(null)}
/* ホタル：ゆっくりただよい、息をするように光る */
function flies(S,L,box,n,t,dt,w,h){const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(!ps)return;const F=S.fl||(S.fl=Array.from({length:n},()=>({x:R(),y:R(),p:R()*9,f:.25+R()*.3,a:R()*TAU,s:.9+R()*.6}))),I=S.fli||(S.fli=new Float32Array(n*8)),k=w/390;let c=0;
  for(const f of F){f.a+=(vn1(t*.11+f.p*3)-.5)*dt*2.2;f.x+=cos(f.a)*dt*.012;f.y+=sin(f.a)*dt*.008+sin(t*.5+f.p)*dt*.004;if(f.x<0||f.x>1)f.a=PI-f.a;if(f.y<0||f.y>1)f.a=-f.a;f.x=clamp(f.x,0,1);f.y=clamp(f.y,0,1);
    const b=pow(max(0,sin(t*f.f+f.p)),3)*1.25;if(b<.01)continue;I.set([L.X(mix(box[0],box[2],f.x)),L.Y(mix(box[1],box[3],f.y)),0,0,.62*b,.95*b,.30*b,f.s*1.5*k],c*8);c++}
  blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,c);blend(null)}
function vn1(x){const i=floor(x),f=x-i,s=f*f*(3-2*f),q=z=>{const y=sin(z*127.1)*43758.5453;return y-floor(y)};return mix(q(i),q(i+1),s)}

/* ===== 流れ星：天の川の湖 ===== */
SC.meteor={draw(x,w,h,dpr,t,dt,o){const S=this;if(S.nx==null){S.nx=t+2.5;S.mk=0}
  if(!S.on&&t>=S.nx){/* 空の端から端まで、まっすぐ突っきる（写真の上で、画面の外から外へ） */S.on=1;S.t0=t;const rt=R()<.5,top=R()<.45,y0=top?-.04:.02+R()*.30,x0=top?.1+R()*.8:(rt?1.12:-.12),x1=rt?-.12:1.12,y1=Math.min(.60,Math.max(y0+.10,.18+R()*.42));S.me=[x0,y0,top?(x0<.5?1.12:-.12):x1,y1];S.du=1.5+R()*.8}
  if(S.on){S.mk=(t-S.t0)/S.du;if(S.mk>=1){S.on=0;S.mk=0;S.nx=t+4+R()*9}}
  const L=live('meteor',{im:'meteor',m:1,wat:[0,1,.0,.0030],wg:[7,1.4,.50,1.5],gc:[.22,.27,.36],sky:[1,0,0,0],sw:[.0022,.7],vg:.35},x,w,h,dpr,t,dt,{uMet:S.me||[0,0,0,0],uMk:S.on?max(S.mk,.001):0});if(!L)return false;return out(x,L.W,L.H,w,h)}};
/* ===== 暖炉 ===== */
/* A 石づくり（12/25朝） B れんが C まきストーブ D 大きな石（ひくい目線）  f:炎の根もと fire:明かりの中心 s:大きさ wd:幅 */
const HRT={A:{im:'hearth',ex:.92,vg:.55,fy:.62,li:[.497,.655,.34],fl:[[.497,.628,.150,.70]]},B:{im:'hearthB',ex:1.25,vg:.5,fy:.62,li:[.508,.70,.34],fl:[[.53,.632,.150,.8],[.45,.655,.115,.8],[.61,.655,.105,.8]]},C:{im:'hearthC',ex:1.1,vg:.5,fy:.62,li:[.5,.66,.28],fl:[[.50,.642,.095,1.1],[.40,.655,.075,1.1],[.60,.650,.080,1.1]]},D:{im:'hearthD',ex:.92,vg:.5,fy:.55,li:[.49,.635,.36],fl:[[.47,.612,.185,.8],[.36,.625,.130,.8],[.60,.618,.140,.8]]}};
SC.hearth={draw(x,w,h,dpr,t,dt,o){const S=this,Q=HRT[opt.hearth]||HRT.A,A=clamp((o.a==null?.55:o.a),0,1),AA=A/.55,fk=flick(t*.8),fl=.92+(fk.f-1)*1.15;if(S.v!==Q){S.v=Q;S.q0=S.q1=S.q2=S.e=null}
  const L=live('hearth',Q,x,w,h,dpr,t,dt,{uFire:[Q.li[0],Q.li[1],Q.li[2],.62*(.5+.5*AA)],uFl:fl,uEmb:1});if(!L)return false;
  Q.fl.forEach((f,i)=>fpart(S,'q'+i,L.X(f[0])+sin(t*(.7+i*.23)+i*2)*L.ih*.004,L.Y(f[1]),L.ih*f[2]*(Q.fl.length>1?1.22:1)*(.6+.4*AA)*(1+.13*sin(t*(.9+i*.31)+i*4)),AA,t,dt,w,h,f[3],Q.fl.length>1?240:380));sparks(S,'e',L.X(Q.fl[0][0]),L.Y(Q.fl[0][1]),w/390*.7,AA,t,dt,w,h,1.6);return out(x,L.W,L.H,w,h)}};
/* ===== 川辺の焚き火 ===== */
/* 川の動きの案 A さらさら（泡もすじも流れる） B きらめき（写真は動かさず、光だけが流れる） C ゆったり / O 前の動き */
const RVM={A:[.024,.95,1,1],B:[.026,1.0,0,1.3],C:[.011,1.7,1,.7]};
SC.riverfire={draw(x,w,h,dpr,t,dt,o){const S=this,Rv=RVM[opt.riverfire],ff=Rv?tex('riverfire_f.webp'):null,A=clamp((o.a==null?.55:o.a),0,1),AA=A/.55,fk=flick(t*.8),fl=.92+(fk.f-1)*1.15;
  if(Rv&&!ff)return false;const L=live('riverfire',{im:'riverfire',m:1,mk:Rv?'riverfire2_m':0,fs:Rv?['riv',RIV_FS]:0,wat:[-.42,.91,.026,.0040],wg:[3.4,1.6,.42,1.3],gc:[.30,.36,.46],sw:[.0016,.9],fog:[.385,.05,.20,.018],fc:[.05,.075,.10],vg:.45},x,w,h,dpr,t,dt,Object.assign({uFire:[.708,.735,.20,.55*(.5+.5*AA)],uFl:fl,uEmb:1},Rv?{uF2:ff,uR:Rv}:{}));if(!L)return false;
  flies(S,L,[.04,.30,.62,.60],9,t,dt,w,h);const cx=L.X(.704),by=L.Y(.728),sc=L.ih*.115*(.6+.4*AA);fpart(S,'q',cx,by,sc,AA,t,dt,w,h,.5);sparks(S,'e',cx,L.Y(.70),w/390*.75,AA,t,dt,w,h,2.4);return out(x,L.W,L.H,w,h)}};
/* ===== 海辺の部屋 ===== */
SC.searoom={draw(x,w,h,dpr,t,dt,o){const p3=prog('cflame',CFLM_FS),fk=flick(t*.9),fl=.90+(fk.f-1)*.9;
  const L=live('searoom',{im:'searoom',m:1,wat:[0,1,.010,.0022],wg:[5.5,2.2,.40,2.4],gc:[.55,.64,.80],sky:[0,.012,.021,.010],sw:[.0045,.55],vg:.42},x,w,h,dpr,t,dt,{uFire:[.704,.705,.085,.30],uFl:fl,uEmb:0});if(!L||!p3)return false;
  const W=L.W,H=L.H,ax=(.7045-L.T[2])/L.T[0],ay=(.6935-L.T[3])/L.T[1],fw=.043/L.T[0],/* 太さは前の約2.3倍 */fh=.019*.5625/L.T[1]*2.3;rectDraw(p3,W,H,ax-fw*1.3,ay-fh*1.95,ax+fw*1.3,ay+fh*.45,{uT:t,uFl:fk.f},'over');return out(x,W,H,w,h)}};
/* ===== クジラの海 =====
   水面のゆらぎ・光のすじ・ただよう粒は計算。クジラは写真を切りぬいたもので、ひれと尾をゆっくり動かし、水の色になじませる */
const DEEP_FS=`in vec2 v;uniform sampler2D uP,uW;uniform vec4 uC,uWh;uniform vec2 uRes,uWs;uniform float uT,uWa;out vec4 o;
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;
  /* 水面：上ほど大きくゆらぐ */
  float tp=ss(.42,.0,u.y);vec2 q=u+tp*.014*(vec2(fbm3(u*vec2(7.,11.)+vec2(uT*.16,uT*.10)),fbm3(u*vec2(7.,11.)+vec2(5.-uT*.13,uT*.12)))-.44);vec3 c=texture(uP,q).rgb;c*=c;
  /* クジラ */
  vec2 w=(u-uWh.xy)*vec2(.5625,1.);float cs=cos(uWh.w),sn=sin(uWh.w);w=vec2(cs*w.x+sn*w.y,-sn*w.x+cs*w.y)/uWh.z;
  if(abs(w.x)<.62&&abs(w.y)<.62){vec2 l=w;float ax=abs(l.x);
    /* 胸びれ：付け根から先へ、ゆっくり上下（奥行きの動きを、たたむ形で見せる） */
    float fn=ss(.16,.50,ax)*ss(.30,-.05,l.y)*ss(-.20,.02,l.y);float fp=sin(uT*.55);l.x=sign(l.x)*(ax+fn*(ax-.16)*.10*fp);l.y+=fn*(ax-.16)*.20*fp;
    /* 尾：左右にゆっくり、S字に */
    float tl=ss(-.05,-.50,l.y);l.x+=tl*tl*.045*sin(uT*.8+l.y*5.);
    vec2 tu=l*vec2(uWs.x,1.)+.5;vec4 k=texture(uW,tu);float a=k.a*step(0.,tu.x)*step(tu.x,1.)*step(0.,tu.y)*step(tu.y,1.);
    if(a>.003){vec3 wc=k.rgb/max(k.a,.001);wc*=wc;/* 下から見上げているので、ほとんど影。腹のもようが、まわりの水の色でかすかに見えるだけ */float lw=dot(wc,vec3(.3,.59,.11));vec3 bg=c;vec3 dp=textureLod(uP,q,5.).rgb;dp*=dp;wc=dp*(.10+.55*lw)+vec3(.0,.006,.012);float cau=fbm3(l*9.+vec2(uT*.2,uT*.13));wc*=.85+.3*cau;
      /* ふちは水にとける */float ed=ss(.0,.75,a);c=mix(bg,mix(wc,bg,uWs.y),ed*uWa);}}
  /* 光のすじ：太陽から放射状に、ゆっくり入れかわる */
  vec2 d=(u-vec2(.53,-.10))*vec2(.5625,1.);float an=atan(d.x,d.y),rr=length(d);float ry=vn(vec2(an*26.+uT*.035,uT*.10))*.6+vn(vec2(an*61.-uT*.05,3.+uT*.16))*.4;ry=ss(.42,.86,ry);
  c*=1.+ry*.55*ss(1.25,.15,rr)*ss(.02,.25,rr);c+=vec3(.10,.26,.34)*ry*.10*ss(1.1,.2,rr);
  /* ただよう粒 */
  vec2 p=vec2(s.x*uRes.x/uRes.y,s.y);float pt=0.;for(int L=0;L<3;L++){float l=float(L),sc=22.+l*17.;vec2 g=p*sc+vec2(uT*(.05+.02*l),-uT*(.035+.02*l))+l*17.;vec2 i=floor(g),f=g-i;vec4 r=H4(i+l*31.);pt+=step(.80,r.z)*ss(.085-.02*l,.0,length(f-(.2+.6*r.xy)))*(.25+.75*vn(vec2(uT*.4+r.x*9.,r.y*7.)))*(.5-.12*l);}
  c+=vec3(.55,.80,.95)*pt*.20*(.35+ss(.9,.1,u.y));
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.42;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* U（12/25昼〜の標準）：海の底に寝て、真上を見上げる。水面は、まん中の丸い窓に見える。クジラは、その窓の下を横ぎる */
const DEEPU_FS=DEEP_FS.replace('float tp=ss(.42,.0,u.y);','float rc=length((u-vec2(.5,.5))*vec2(.5625,1.)),tp=ss(.24,.04,rc);')
 .replace('vec2 d=(u-vec2(.53,-.10))*vec2(.5625,1.);float an=atan(d.x,d.y),rr=length(d);float ry=vn(vec2(an*26.+uT*.035,uT*.10))*.6+vn(vec2(an*61.-uT*.05,3.+uT*.16))*.4;','vec2 d=(u-vec2(.5,.5))*vec2(.5625,1.);float rr=length(d);vec2 dq=d/max(rr,.001);float ry=vn(dq*10.+vec2(uT*.05,uT*.09))*.6+vn(dq*23.+vec2(7.-uT*.08,uT*.13))*.4;')
 .replace('ss(1.25,.15,rr)*ss(.02,.25,rr)','ss(.62,.12,rr)*ss(.05,.20,rr)').replace('ss(1.1,.2,rr)','ss(.55,.14,rr)*ss(.03,.16,rr)').replace('(.35+ss(.9,.1,u.y))','(.3+ss(.55,.1,rc))')
 .replace('wc=dp*(.10+.55*lw)+vec3(.0,.006,.012);','wc=dp*(.035+.30*lw)+vec3(.0,.004,.008);/* 逆光なので、ほぼ黒い影 */').replace('void main(){vec2 s=','void main(){float wk=0.;vec2 s=').replace('ed*uWa);}}','ed*uWa);wk=ed*uWa;}}').replace('ry=ss(.42,.86,ry);','ry=ss(.42,.86,ry)*(1.-.6*wk);');
/* W（12/25夜）：アニメふうの海。下から見上げて、大きなクジラの影が ななめに横ぎる。エイの影、小さな魚の群れ、光のすじ。（オリジナルの絵。人は入れない） */
const DEEPW_FS=`in vec2 v;uniform sampler2D uP,uW,uM;uniform vec4 uC,uWh,uMt;uniform vec2 uRes,uWs;uniform float uT,uWa,uMa;out vec4 o;
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;
  /* 水面（上のほう）：ゆらゆら。下へいくほど静か */
  float tp=ss(.58,.0,u.y);vec2 q=u+tp*.013*(vec2(fbm3(u*vec2(6.,10.)+vec2(uT*.15,uT*.09)),fbm3(u*vec2(6.,10.)+vec2(5.-uT*.12,uT*.11)))-.44);vec3 c=texture(uP,q).rgb;c*=c;
  /* 水面のきらめき：明るい所が、ちらちら */
  float lum=dot(c,vec3(.3,.59,.11)),sh=fbm3(u*vec2(9.,16.)+vec2(uT*.35,-uT*.22));c*=1.+tp*ss(.22,.65,lum)*(sh-.45)*1.2;
  /* 深いほうは、もっと暗い紺へ */
  float dp=ss(.28,1.,u.y);c*=mix(vec3(1.),vec3(.34,.46,.70),dp);c=mix(c,vec3(.002,.014,.040),dp*dp*.5);
  vec3 bg=c;float occ=0.;
  /* エイ（影絵）：ひれを、ゆっくり羽ばたく */
  if(uMa>0.){vec2 m=(u-uMt.xy)*vec2(.5625,1.);float cs=cos(uMt.w),sn=sin(uMt.w);m=vec2(cs*m.x+sn*m.y,-sn*m.x+cs*m.y)/uMt.z;
    if(abs(m.x)<.62&&abs(m.y)<.62){float ax=abs(m.x),wg=ss(.06,.42,ax),fp=sin(uT*1.05);m.x=sign(m.x)*ax*(1.+.20*fp*wg);m.y+=wg*ax*.16*fp;
      vec2 tm=m*vec2(1.25,1.)+.5;vec4 k=texture(uM,tm);float a=k.a*step(0.,tm.x)*step(tm.x,1.)*step(0.,tm.y)*step(tm.y,1.);
      if(a>.003){float bl=k.r/max(k.a,.001);vec3 mc=mix(vec3(.004,.020,.042),bg*.30,.25+.25*bl);float e=ss(0.,.8,a)*uMa;c=mix(c,mix(mc,bg,.18),e);occ=max(occ,e);}}}
  /* クジラ（大きな影）：胸びれと尾を、ゆっくり動かす */
  vec2 w=(u-uWh.xy)*vec2(.5625,1.);float cs=cos(uWh.w),sn=sin(uWh.w);w=vec2(cs*w.x+sn*w.y,-sn*w.x+cs*w.y)/uWh.z;
  if(uWa>0.&&abs(w.x)<.62&&abs(w.y)<.62){vec2 l=w;float ax=abs(l.x);
    float fn=ss(.16,.50,ax)*ss(.30,-.05,l.y)*ss(-.20,.02,l.y),fp=sin(uT*.42);l.x=sign(l.x)*(ax+fn*(ax-.16)*.10*fp);l.y+=fn*(ax-.16)*.20*fp;
    float tl=ss(-.05,-.50,l.y);l.x+=tl*tl*.040*sin(uT*.6+l.y*5.);
    vec2 tu=l*vec2(uWs.x,1.)+.5;vec4 k=texture(uW,tu);float a=k.a*step(0.,tu.x)*step(tu.x,1.)*step(0.,tu.y)*step(tu.y,1.);
    if(a>.003){vec3 wc=k.rgb/max(k.a,.001);wc*=wc;float lw=dot(wc,vec3(.3,.59,.11));
      /* ほぼ影。腹のすじが、水の色でかすかに見える。ふちは、まわりの光がまわりこんで少し明るい */
      vec3 sil=vec3(.002,.012,.030)+bg*(.025+.17*lw);float rim=1.-ss(.0,.9,textureLod(uW,tu,3.5).a);sil+=bg*rim*.20;
      float cau=fbm3(l*8.+vec2(uT*.18,uT*.11));sil*=.85+.3*cau;
      float e=ss(.0,.7,a)*uWa;c=mix(c,mix(sil,bg,uWs.y),e);occ=max(occ,e);}}
  /* 光のすじ：水面から、ななめ下へ。ゆっくり入れかわる。生きものの影のところは弱く */
  vec2 d=(u-vec2(.66,-.30))*vec2(.5625,1.);float an=atan(d.x,d.y),rr=length(d);
  float ry=vn(vec2(an*24.+uT*.030,uT*.08))*.6+vn(vec2(an*58.-uT*.045,3.+uT*.13))*.4;ry=ss(.45,.86,ry);
  c+=vec3(.20,.50,.56)*ry*ss(1.55,.30,rr)*ss(.18,.42,rr)*.20*(1.-.75*occ);
  /* ただよう粒 */
  vec2 p=vec2(s.x*uRes.x/uRes.y,s.y);float pt=0.;for(int L=0;L<3;L++){float l=float(L),sc=20.+l*16.;vec2 g=p*sc+vec2(uT*(.05+.02*l),-uT*(.035+.02*l))+l*17.;vec2 i=floor(g),f=g-i;vec4 r=H4(i+l*31.);pt+=step(.80,r.z)*ss(.085-.02*l,.0,length(f-(.2+.6*r.xy)))*(.25+.75*vn(vec2(uT*.4+r.x*9.,r.y*7.)))*(.5-.12*l);}
  c+=vec3(.55,.85,.95)*pt*.16*(.4+ss(.9,.1,u.y));
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.40;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* 小さな魚（影絵）：1ぴきずつ小さな四角に描く。頭は右（進む向きに回す）。尾を左右にふる */
const FSH_VS=`#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec4 a;layout(location=2) in vec4 b;uniform vec2 uWH;out vec2 q;flat out vec4 c;void main(){q=p;c=b;float cs=cos(a.w),sn=sin(a.w);vec2 d=vec2(p.x,p.y*.5)*a.z;vec2 s=(a.xy+vec2(cs*d.x-sn*d.y,sn*d.x+cs*d.y))/uWH;gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.);}`;
const FSH_FS=`in vec2 q;flat in vec4 c;uniform vec3 uCol,uCol2;out vec4 o;void main(){vec2 f=vec2(q.x,q.y*.5);f.y+=sin(c.x+f.x*2.4)*.085*(.95-f.x)*.5;
  float body=1.-length((f-vec2(.20,0.))/vec2(.64,.20)),tl=f.x<-.36?min((-.36-f.x)*.60+.03-abs(f.y),(f.x+.97)*3.):-1.;
  float a=max(ss(0.,.16,body),ss(0.,.06,tl))*c.y;o=vec4(mix(uCol,uCol2,c.z)*a,a);}`;
function fishSchool(I,n0,t,seed,N,sz,T,spread,alpha,w,h){const cyc=floor(t/T),k=(t-cyc*T)/T,r=rng(seed+cyc*131),L=r()<.5,x0=L?-.45:1.45,x1=L?1.45:-.45,y0=.22+r()*.5,y1=.15+r()*.6,cx=.5+(r()-.5)*.3,cy=(y0+y1)/2+(r()-.5)*.45;
  const B=(a,b,c)=>(1-k)*(1-k)*a+2*(1-k)*k*b+k*k*c,D=(a,b,c)=>2*(1-k)*(b-a)+2*k*(c-b),px=B(x0,cx,x1)*w,py=B(y0,cy,y1)*h,ang=atan2(D(y0,cy,y1)*h,D(x0,cx,x1)*w),ca=cos(ang),sa=sin(ang),fr=rng(seed*7+3),sp=spread*h;
  for(let i=0;i<N;i++){const u1=fr(),u2=fr(),u3=fr(),u4=fr(),g=(u1+fr()+fr())/3-.5,lx=g*sp*3.4+sin(t*.55+u3*TAU)*sp*.10,ly=((u2+fr())/2-.5)*sp*1.15+sin(t*.8+u4*TAU)*sp*.09,j=(n0+i)*8;
    I[j]=px+ca*lx-sa*ly;I[j+1]=py+sa*lx+ca*ly;I[j+2]=sz*(.75+.5*u4)*h/844;I[j+3]=ang+sin(t*1.2+u3*9)*.10+(u2-.5)*.10;I[j+4]=t*(7+u4*4)+u3*TAU;I[j+5]=alpha*(.75+.25*u1);I[j+6]=u3*.5;I[j+7]=0}return n0+N}
function deepW(S,x,w,h,dpr,t,dt){const p=prog('deepW',DEEPW_FS),pf=prog('fsh',FSH_FS,FSH_VS,['p','a','b']),im=tex('deepW.webp'),wh=tex('whale.webp',0,null,1),mn=tex('manta.webp',0,null,1);if(!p||!pf||!im||!wh||!mn)return false;
  /* クジラ：画面より大きいくらいの影が、90秒ほどかけて ななめに横ぎる。しばらく間をおいて、別の向きでまた来る */
  if(S.w0==null||t>S.w1){const first=S.w0==null,r=rng((S.wn=(S.wn||0)+1)*7919+29),L=r()<.5,up=r()<.75,sc=.92+r()*.26,yA=up?.95+r()*.25:.05-r()*.25,yB=up?.05-r()*.25:.95+r()*.25,R=.75+sc*.5;
    S.wa=[L?.5-R/.5625*.62:.5+R/.5625*.62,yA+(up?.35:-.35)*sc];S.wb=[L?.5+R/.5625*.62:.5-R/.5625*.62,yB-(up?.35:-.35)*sc];S.wsc=sc;S.w0=first?t-26:t+14+r()*22;S.wd=86+r()*24;S.w1=S.w0+S.wd}
  const k=clamp((t-S.w0)/S.wd,0,1),px=mix(S.wa[0],S.wb[0],k),py=mix(S.wa[1],S.wb[1],k)+.008*sin(t*.19),dx=(S.wb[0]-S.wa[0])*.5625,dy=S.wb[1]-S.wa[1],ang=atan2(dx,-dy)+.04*sin(t*.15);
  /* エイ：上のほうを、50秒ほどで すべるように通る */
  const MT=74,mc=floor((t+31)/MT),mk=((t+31)-mc*MT)/MT,mr=rng(mc*977+5),mL=mr()<.5,my0=.16+mr()*.30,my1=.12+mr()*.38,msc=.17+mr()*.08,mkk=clamp(mk/.72,0,1),mx=mix(mL?-.35:1.35,mL?1.35:-.35,mkk),my=mix(my0,my1,mkk)+.012*sin(t*.5),mang=atan2((mL?1:-1)*1.7*.5625,-(my1-my0))+.06*sin(t*.31);
  const q=qual('deepW',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0;to(null,W,H);blend(null);
  use(p,{uP:im,uW:wh,uM:mn,uC:cover(im.w,im.h,w,h),uRes:[W,H],uT:t,uWh:[px,py,S.wsc,ang],uWs:[wh.h/wh.w,.04],uWa:t<S.w0?0:1,uMt:[mx,my,msc,mang],uMa:mk<.72?1:0});quad();
  /* 魚の群れ：近くの群れ（大きめ）と、遠くの群れ（小さく、うすい） */
  const I=S.fi||(S.fi=new Float32Array(8*200));let n=0;n=fishSchool(I,n,t+9,11,70,7.5,52,.10,.92,w,h);n=fishSchool(I,n,t+31,23,90,3.6,67,.085,.55,w,h);
  blend('over');use(pf,{uWH:[w,h],uCol:[.004,.020,.040],uCol2:[.012,.070,.105]});instDraw(pf,I,n);blend(null);return out(x,W,H,w,h)}
SC.deep={draw(x,w,h,dpr,t,dt){if(opt.deep==='W')return deepW(this,x,w,h,dpr,t,dt);const S=this,UP=opt.deep!=='A',p=UP?prog('deepU',DEEPU_FS):prog('deep',DEEP_FS),im=tex(UP?'deepU.webp':'deep.webp'),wh=tex('whale.webp',0,null,1);if(!p||!im||!wh)return false;
  /* クジラの通り道：70秒ほどかけて画面を横ぎり、しばらく間をおいて、別の向き・大きさでまた来る */
  if(S.t0==null||t>S.t1){const first=S.t0==null,r=rng((S.n=(S.n||0)+1)*7919+13),L=r()<.5,sc=.30+r()*.26,y0=.52+r()*.30,y1=.16+r()*.34;S.a=[L?-.45:1.45,y0];S.b=[L?1.45:-.45,y1];S.sc=sc;if(UP){/* どの向きからでも来て、まん中の光の近くを通る */const an=(L?0:PI)+(r()-.5)*1.7,cx=.5+(r()-.5)*.22,cy=.5+(r()-.5)*.14,R=.80;S.sc=.30+r()*.20;S.a=[cx-cos(an)*R/.5625,cy-sin(an)*R];S.b=[cx+cos(an)*R/.5625,cy+sin(an)*R]}S.t0=first?t-22:t+5+r()*9;S.du=64+r()*22;S.t1=S.t0+S.du}
  const k=clamp((t-S.t0)/S.du,0,1),px=mix(S.a[0],S.b[0],k),py=mix(S.a[1],S.b[1],k)+(UP?.008:.02)*sin(t*.21),dx=(S.b[0]-S.a[0])*.5625,dy=S.b[1]-S.a[1],ang=atan2(dx,-dy)+.05*sin(t*.17);
  const q=qual('deep',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0;to(null,W,H);blend(null);use(p,{uP:im,uW:wh,uC:cover(im.w,im.h,w,h),uRes:[W,H],uT:t,uWh:[px,py,S.sc,ang],uWs:[wh.h/wh.w,UP?.05+(.5-S.sc)*.4:.10+(.56-S.sc)*.75],uWa:t<S.t0?0:1});quad();return out(x,W,H,w,h)}};
/* ===== 夜の電車 =====
   車内は写真。窓の外は、海の写真を「遠くはほとんど動かず、手前ほど速く」流す。ときどき電柱と線路わきの灯りが横ぎる */
const TRAIN_FS=`in vec2 v;uniform sampler2D uP,uS;uniform vec4 uC,uWn;uniform vec2 uRes;uniform float uT,uX,uPole,uLamp;uniform vec3 uTint,uGlow;out vec4 o;
vec3 S(vec2 u){vec3 c=texture(uS,u).rgb;return c*c;}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec4 k=texture(uP,u);vec3 in_=k.rgb/max(k.a,.001);in_*=in_;vec3 c=vec3(0.);
  if(k.a<.995){vec2 g=(u-uWn.xy)/uWn.zw;/* ゆれ：車体が小さく上下する */g.y+=.004*sin(uT*2.1)+.003*(vn(vec2(uT*3.1,2.))-.5);
    float near=pow(clamp((g.y-.60)/.40,0.,1.),1.7),sp=mix(.0035,1.9,near);vec2 cu=vec2(g.x*.62+.19+uX*sp,g.y*.94+.03);
    /* 手前は流れてぶれる */
    float bl=near*.05;vec3 a=vec3(0.);for(int i=0;i<7;i++){float f=(float(i)-3.)/3.;a+=S(cu+vec2(f*bl,0.));}c=a/7.;
    /* 町の灯りは、ちらちらまたたく */
    float tw=.75+.5*vn(vec2(cu.x*300.,uT*2.4));c*=mix(1.,tw,ss(.10,.5,max(c.r-c.b,0.)*6.)*(1.-near));
    /* 海のきらめき */
    float sea=ss(.50,.56,g.y)*(1.-near);vec2 gp=cu*vec2(900.,520.);float gl=vn(gp+vec2(uT*.9,uT*2.2))*vn(gp*vec2(.6,1.4)+vec2(7.,uT*1.6));c+=vec3(.75,.84,1.)*ss(.34,.56,gl)*sea*ss(.006,.07,dot(c,vec3(.33)))*.9;
    c*=1.35;
    /* 電柱：近いので、ぼけた黒い帯が一瞬で通る */
    float px=1.25-uPole*1.5;c*=1.-.86*ss(.085,.0,abs(g.x-px))*step(0.,uPole);
    /* 線路わきの灯り */
    float lx=1.3-uLamp*1.6;float ld=length((g-vec2(lx,.60))*vec2(1.,1.6));c+=vec3(1.,.72,.40)*(exp(-ld*ld*40.)*.9+exp(-ld*7.)*.10)*step(0.,uLamp);
    /* ガラス：車内の明かりがうっすら映る・ふちの汚れ */
    vec2 e=min(g,1.-g);c+=uTint*vec3(.10,.10,.10)*(.35+.65*ss(.0,.9,g.y))*(.8+.4*vn(g*vec2(3.,2.)));c*=.90+.10*ss(0.,.06,min(e.x,e.y));}
  /* 車内：夜の暗さに。灯りが通ると、窓のまわりがかすかに明るむ */
  float lampI=step(0.,uLamp)*exp(-pow((uLamp-.5)*2.6,2.));vec3 it=in_*uTint*(1.+.03*sin(uT*.9)+.45*lampI*ss(.9,.2,length((u-vec2(.5,.47))*vec2(1.,.8))));/* 暗い所に、ほんのり色をのせる（夜の空気の色） */it+=uGlow*(1.-ss(0.,.25,dot(it,vec3(.33))))*(.6+.4*s.y);
  c=mix(c,it,k.a);vec2 vg=s-.5;c*=1.-dot(vg,vg)*.6;o=vec4(sqrt(max(c,0.))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* 車内の候補：A 古い緑の座席（12/24） B 木の窓わくと紺の座席（あたたかい灯り） C 通勤電車（青い夜の色） D 特急の窓ぎわ（読書灯とコーヒー） */
const TRN={A:{f:'trainin',wn:[.168,.308,.662,.321],ti:[.44,.40,.30],gl:[0,0,0],fy:.42},B:{f:'trainB',wn:[.083,.216,.691,.342],ti:[.62,.50,.36],gl:[.010,.004,.0],fy:.40},C:{f:'trainC',wn:[.209,.331,.745,.213],ti:[.40,.50,.66],gl:[.012,.002,.016],fy:.45},D:{f:'trainD',wn:[.115,.295,.664,.317],ti:[.60,.60,.70],gl:[.002,.004,.014],fy:.42}};
SC.train={draw(x,w,h,dpr,t,dt){const S=this,Q=TRN[opt.train]||TRN.A,p=prog('train',TRAIN_FS),im=tex(Q.f+'.webp',0,null,1),sc=tex('coast.webp',2);if(!p||!im||!sc)return false;
  if(S.x==null){S.x=0;S.pn=t+1.2;S.ln=t+6;S.pp=-1;S.lp=-1}S.x+=dt*.020;
  if(S.pp<0&&t>=S.pn){S.pp=0}if(S.pp>=0){S.pp+=dt/.34;if(S.pp>1){S.pp=-1;S.pn=t+1.5+R()*.5+(R()<.15?2.5:0)}}
  if(S.lp<0&&t>=S.ln){S.lp=0}if(S.lp>=0){S.lp+=dt/.9;if(S.lp>1){S.lp=-1;S.ln=t+7+R()*12}}
  const q=qual('train',dt,PHONE?1.6:min(dpr,2),1),W=w*q|0,H=h*q|0;to(null,W,H);blend(null);use(p,{uP:im,uS:sc,uC:cover(im.w,im.h,w,h,.5,Q.fy),uRes:[W,H],uT:t,uWn:Q.wn,uX:S.x,uPole:S.pp,uLamp:S.lp,uTint:Q.ti,uGlow:Q.gl});quad();return out(x,W,H,w,h)}};
