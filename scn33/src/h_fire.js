/* ---------- 焚き火 ----------
   薪と地面は写真（炎は写っていない）。地面と薪は、炎の強さに合わせて照らされ、おき火は息をするように明るさが変わる
   R1〜R6 もとのシーンと同じ構図・同じ炎の形のまま、薪と地面の質感だけを変えた6つ（もとの絵をGeminiで写真に）
   A 炎はいままでと同じ描き方（光の粒を重ねる） / B 炎も描き直し（温度を流れに乗せて運び、温度で色を決める） */
/* B の炎：温度を、上へいくほど速くなる流れで運ぶ（火の舌が自然に縦へのびてちぎれる）。湧く所は薪のすき間 */
const FHT=`in vec2 v;out vec4 o;uniform sampler2D uQ;uniform float uT,uDt,uA;
float psi(vec2 p){return vn(vec2(p.x*7.,p.y*4.2-uT*3.0))+.55*vn(vec2(p.x*15.+5.,p.y*9.-uT*5.2))+.34*vn(vec2(p.x*31.,p.y*17.-uT*8.4+3.))+.16*vn(vec2(p.x*60.,p.y*30.-uT*13.));}
void main(){vec2 p=v;float e=.004;float a=psi(p+vec2(0.,e)),b=psi(p-vec2(0.,e)),c=psi(p+vec2(e,0.)),d=psi(p-vec2(e,0.));vec2 cu=vec2(a-b,d-c)/(2.*e);
  vec2 u=vec2(0.,.60+1.18*p.y);u+=cu*vec2(.074,.036)*(.30+1.45*p.y);u.x+=(.5-p.x)*(1.15-.55*p.y);u.x+=(vn(vec2(uT*.55,p.y*1.6-uT*.5))-.5)*.34*p.y;
  vec4 q=texture(uQ,p-uDt*u);q.x=max(0.,q.x-uDt*(.80+1.85*q.x*q.x)*mix(2.10,1.25,uA));q.y=max(0.,q.y-uDt*.7*q.y);
  float s=0.;for(int i=0;i<11;i++){float f=float(i);vec2 r=N4(vec2(f*3.7+.5,9.5)).xy;float yi=.030+.325*fract(f*.618+.13);float sp=.225*(1.-yi/.56);float xi=.5+(fract(f*.381+.2)*2.-1.)*sp+(vn(vec2(uT*.7+f*7.,f*3.))-.5)*.05;
    float on=ss(.30,.62,vn(vec2(uT*1.5+f*13.,f)))*(.55+.75*vn(vec2(uT*4.6+f*5.,f+4.)));vec2 w=vec2(.021+.024*r.x,.020+.016*r.y)*mix(.85,1.15,uA);vec2 k=(p-vec2(xi,yi))/w;s+=exp(-dot(k,k))*on;}
  s*=.10+1.7*ss(.25,.80,vn(vec2(p.x*46.+uT*3.,p.y*26.-uT*9.)));q.x=min(q.x+uDt*s*15.,1.42);q.y=min(q.y+uDt*s*4.,1.5);float ed=ss(0.,.05,p.x)*ss(1.,.95,p.x)*ss(1.,.93,p.y);q.xy*=ed;o=q;}`;
/* 写真の上に重ねる */
const FCMP=`in vec2 v;uniform sampler2D uP,uH;uniform vec4 uC,uBx,uL;uniform vec2 uRes;uniform float uT,uFl,uA,uF;uniform vec2 uG;out vec4 o;
float seg(vec2 p,vec2 a,vec2 b,float r0,float r1){vec2 d=b-a;float k=clamp(dot(p-a,d)/dot(d,d),0.,1.);return ss(6.,-3.,length(p-a-d*k)-mix(r0,r1,k));}
vec3 heat(float h){/* 温度→色（黒→深い赤→橙→黄→白っぽい黄） */vec3 c=vec3(1.55,.20,.018)*ss(.02,.36,h);c=mix(c,vec3(2.05,.60,.060),ss(.26,.62,h));c=mix(c,vec3(2.35,1.22,.22),ss(.58,.92,h));return mix(c,vec3(2.50,1.95,.92),ss(.88,1.30,h));}
void main(){vec2 s=vec2(v.x,1.-v.y),u=s*uC.xy+uC.zw;vec3 p=texture(uP,u).rgb;p*=p;vec2 q=u*vec2(756.,1344.);
  /* おき火：息をするように、場所ごとに明るくなったり暗くなったり */
  float hot=ss(.08,.42,p.r-1.35*max(p.g,p.b));float br=.62+.85*vn(q*.016+vec2(uT*.22,-uT*.13))+.30*(vn(q*.07+vec2(0.,uT*.5))-.5);p=mix(p,p*vec3(1.75,1.55,1.05)*br+vec3(.10,.035,.0)*p.r,hot);
  /* 炎に照らされる：近いほど強く、暖かい色 */
  vec2 d=(q-uL.xy)/vec2(1.,.62);float r=length(d);float li=(1./(1.+pow(r/190.,2.))*2.9+.30*exp(-r/420.))*uFl*(.55+.6*uA);float sh=1.;/* 薪の影が、地面でかすかにゆれる */sh-=.22*ss(160.,420.,r)*vn(vec2(atan(d.y,d.x)*4.+.5*sin(uT*2.3),uT*1.7));
  vec3 c=p*(vec3(.36,.30,.28)*uG.x+vec3(2.35,1.42,.70)*uG.y*li*sh*(1.-.55*hot));
  /* 炎 */
  vec2 f=(u-uBx.xy)/uBx.zw;f.y=1.-f.y;if(uF>.5&&f.x>0.&&f.x<1.&&f.y>0.&&f.y<1.){float ed=ss(0.,.08,f.x)*ss(1.,.92,f.x)*ss(1.,.80,f.y);vec2 h=texture(uH,f).xy;float hh=h.x*ed;
    /* 手前の薪は、炎の前にある */
    float lg=max(seg(q,vec2(352.,654.),vec2(232.,985.),40.,56.),seg(q,vec2(418.,724.),vec2(498.,1000.),32.,44.));float back=max(seg(q,vec2(330.,590.),vec2(118.,898.),30.,46.),seg(q,vec2(414.,600.),vec2(648.,900.),36.,40.));float oc=1.-.985*lg*ss(600.,720.,q.y);oc*=1.-.40*back*(1.-lg)*ss(620.,800.,q.y);
    float de=ss(.03,.40,hh);vec3 fc=heat(hh)*de*oc;c=c*(1.-.45*de*oc)+fc*.86;
    c+=vec3(.060,.050,.045)*h.y*.05*ed*(1.-de);}
  /* 炎のまわりの、空気の明るみ */
  c+=vec3(1.,.36,.09)*exp(-length((q-uL.zw)/vec2(1.,1.55))/118.)*.21*uFl*(.5+.6*uA);
  vec2 vg=s-.5;c*=1.-dot(vg,vg)*.5;c=aces(c*.96);o=vec4(pow(max(c,0.),vec3(1./2.12))+dth(gl_FragCoord.xy)/255.,1.);}`;
/* 火の粉：舞い上がる小さな点 */
const SPK_VS=`#version 300 es
layout(location=0) in vec2 p;layout(location=1) in vec4 a;layout(location=2) in vec4 b;uniform vec2 uWH;out vec2 q;flat out vec4 c;void main(){q=p;c=b;vec2 d=a.zw;float L=length(d);vec2 t=L>.01?d/L:vec2(0.,1.),n=vec2(-t.y,t.x);vec2 s=(a.xy+n*p.x*b.w*2.6+t*p.y*(b.w*2.6+L*.018))/uWH;gl_Position=vec4(s.x*2.-1.,1.-s.y*2.,0.,1.);}`;
const SPK_FS=`in vec2 q;flat in vec4 c;out vec4 o;void main(){float d=length(q);float a=exp(-d*d*9.)*1.2+.22*exp(-d*3.2);a*=ss(1.,.7,d);o=vec4(c.rgb*a,0.);}`;
/* 粒の炎の1粒（いままでの光の粒と同じ、まん中が明るくふちが消える形） */
const FPT_FS=`in vec2 q;flat in vec4 c;out vec4 o;void main(){float d=length(q);float a=d<.2?mix(1.,.7,d/.2):d<.5?mix(.7,.16,(d-.2)/.3):mix(.16,0.,sat((d-.5)/.5));o=vec4(c.rgb*a,0.);}`;
SC.fire={draw(x,w,h,dpr,t,dt,o){const pq=prog('fht',FHT),pc=prog('fcmp',FCMP),ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']),rv=/^R[1-6]$/.test(opt.fire)?opt.fire:null,im=tex(rv?'fire'+rv+'.webp':'fire.webp');if(!pq||!pc||!ps||!im)return false;
  const A=clamp((o.a==null?.55:o.a),0,1),AA=A/.55,B=opt.fire==='B'&&HF;blend(null);
  const H_=[fbo('fh0',256,344,{hf:1}),fbo('fh1',256,344,{hf:1})];if(B){this.h|=0;const step=k=>{to(H_[1-this.h]);use(pq,{uQ:H_[this.h],uT:t-k/60,uDt:1/60,uA:AA});quad();this.h=1-this.h};if(H_[0].fresh){H_[0].fresh=false;for(let i=70;i>0;i--)step(i)}this.ac=(this.ac||0)+min(dt,.05);let n=0;while(this.ac>=1/60&&n<3){this.ac-=1/60;step(this.ac*60);n++}if(this.ac>.1)this.ac=0}
  const q=qual('fire',dt,PHONE?1.7:min(dpr,2),1),W=w*q|0,H=h*q|0,T=cover(im.w,im.h,w,h),fk=flick(t*.8),fl=.92+(fk.f-1)*1.15;
  to(null,W,H);use(pc,{uP:im,uH:H_[this.h|0],uC:T,uBx:[.05,.100,.90,.640],uRes:[W,H],uT:t,uFl:fl,uA:AA,uF:B?1:0,uL:rv?[392,1004,390,850]:[378,900,378,760],uG:rv?[1.75,.40]:[1,1]});quad();
  /* 火の粉 */
  const E=this.e||(this.e=[]),k=w/390,cx=((rv?.515:.5)-T[2])/T[0]*w,cy=(.60-T[3])/T[1]*h;if(R()<dt*5.5*AA&&E.length<60){const big=R()<.12;E.push({x:cx+(R()-.5)*70*k,y:cy+(R()-.3)*50*k,vx:(R()-.5)*26*k,vy:-(46+R()*88)*k,l:0,L:1.4+R()*2.9,s:(big?1.25:.62)+R()*.45,p:R()*9})}
  const I=this.i||(this.i=new Float32Array(80*8));let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.l+=dt;if(e.l>e.L){E.splice(i,1);continue}const a=e.l/e.L;e.vx+=((sin(t*1.7+e.p)+sin(t*3.1+e.p*2.3+e.y*.02)*.8)*34*k-e.vx*.7)*dt;e.vy+=(-20*k-e.vy*.42)*dt;e.x+=e.vx*dt;e.y+=e.vy*dt;const b=(1-a)*(1-a)*(.55+.45*sin(t*11+e.p*7))*1.5;I.set([e.x,e.y,e.vx,e.vy,1.5*b,mix(.75,.22,a)*b,mix(.24,.02,a)*b,e.s*k],n*8);n++}
  blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);
  /* A：光の粒の炎。湧く所は薪のすき間、量と速さはいままでと同じ */
  if(!B){const Q=this.q||(this.q=[]),J=this.j||(this.j=new Float32Array(1500*8)),sc=min(w*.9,h*.55)*.98*(.45+.55*AA),by=((rv?.668:.672)-T[3])/T[1]*h,F1=[[1.,.784,.431],[1.,.667,.275],[.980,.471,.157],[.863,.275,.078],[.549,.118,.039]];
    const m=min(40,Math.round(dt*(rv?460:560)*AA+R()-.5));for(let i=0;i<m&&Q.length<1500;i++){const u=(R()+R()+R())/3-.5;Q.push(rv?{x:cx+u*sc*.46,y:by+sc*.02,vx:-u*sc*.17+(R()-.5)*sc*.02,vy:-(sc*(.5+R()*.45))*(.75+.25*AA),l:0,L:(.95+R()*.7)*(.55+.45*AA),s:sc*(.08+R()*.08)}:{x:cx+u*sc*.66,y:by-R()*sc*.16,vx:-u*sc*.20+(R()-.5)*sc*.05,vy:-(sc*(.62+R()*.62))*(.75+.25*AA),l:0,L:(.95+R()*.7)*(.55+.45*AA),s:sc*(.08+R()*.085)})}
    let c=0;for(let i=Q.length-1;i>=0;i--){const p=Q[i];p.l+=dt;if(p.l>=p.L){Q[i]=Q[Q.length-1];Q.pop();continue}const a=p.l/p.L;p.vx+=(cx-p.x)*dt*.8+sin(t*1.6+p.y*.02)*sc*.004;p.x+=p.vx*dt;p.y+=p.vy*dt*(1-a*.3);const g0=min(4,a*5),i0=floor(g0),i1=min(4,i0+1),fr=g0-i0,sz=p.s*(.75+.5*min(1,a*4))*(1-a*.75),al=min(1,a*4)*(1-a)*(rv?.25:.15),C0=F1[i0],C1=F1[i1];J.set([p.x,p.y,0,0,mix(C0[0],C1[0],fr)*al,mix(C0[1],C1[1],fr)*al,mix(C0[2],C1[2],fr)*al,sz/2.6],c*8);c++}
    const pp=prog('fpt',FPT_FS,SPK_VS,['p','a','b']);if(pp){use(pp,{uWH:[w,h]});instDraw(pp,J,c)}}
  blend(null);return out(x,W,H,w,h)}};
