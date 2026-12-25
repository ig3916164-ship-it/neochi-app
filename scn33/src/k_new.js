/* ---------- 新しいシーン（2026-12-26 採用：夜の風鈴の縁側・テントの中のランタン・ししおどしの庭・鍾乳洞） ----------
   土台は写真（Gemini）。動く所だけを計算する（j_live.js の live() を使う） */
/* ===== 夜の風鈴の縁側 =====
   風鈴は、つるしてある所を軸に、ふりこのように小さくゆれる。短冊（たんざく）は、その下でもっと大きくゆれ、ときどき向きが変わって細く見える。
   写真を「回して読む」だけなので、うしろの夜空はそのまま。uPd＝[軸x,軸y,風鈴の角度,短冊の角度] uP2＝[短冊の軸x,軸y,細く見える割合,0] */
const ENG_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uPd,uP2;').replace('  vec3 c;float wm=m.r;',`  {vec2 px=vec2(756.,1344.);float hw=mix(.014,.080,ss(.168,.196,u.y)),k1=(1.-ss(hw*.62,hw,abs(u.x-uPd.x)))*ss(.430,.398,u.y);
    if(k1>0.){float a1=uPd.z*k1;vec2 d=(q-uPd.xy)*px;q=uPd.xy+vec2(cos(a1)*d.x-sin(a1)*d.y,sin(a1)*d.x+cos(a1)*d.y)/px;
      float k2=k1*ss(.284,.298,q.y),a2=uPd.w*k2;d=(q-uP2.xy)*px;d=vec2(cos(a2)*d.x-sin(a2)*d.y,sin(a2)*d.x+cos(a2)*d.y);d.x/=mix(1.,uP2.z,k2);q=uP2.xy+d/px;}}
  vec3 c;float wm=m.r;`);
SC.engawa={draw(x,w,h,dpr,t,dt,o){const S=this,gs=.22+.78*vn1(t*.11+3.7),/* 風の強さ：ゆっくり強くなったり弱くなったり */a1=.020*gs*sin(t*2.3)+.008*sin(t*.83+1.),a2=gs*(.19*sin(t*2.9+.8)+.07*sin(t*5.1+2.)),tw=cos(gs*1.05*sin(t*1.3+2.2)),fk=flick(t*.45),fl=.96+(fk.f-1)*.5;
  const L=live('engawa',{im:'engawa',m:1,fs:['eng',ENG_FS],sky:[.8,0,0,0],sw:[.0030*(.5+gs),.8],vg:.42},x,w,h,dpr,t,dt,{uPd:[.5,.021,a1,a2],uP2:[.505,.294,tw,0],uFire:[.377,.604,.10,.24],uFl:fl,uEmb:0});if(!L)return false;
  flies(S,L,[.20,.53,.98,.76],7,t,dt,w,h);return out(x,L.W,L.H,w,h)}};
/* ===== テントの中のランタン ===== ランタンの火がゆれて、布の明るさも一緒にゆれる。布にうつる枝の影は、風でゆっくり動く。入口の星がまたたく */
SC.tent={draw(x,w,h,dpr,t,dt,o){const fk=flick(t*.8),fl=.93+(fk.f-1)*.9,gs=.3+.7*vn1(t*.09+1.3);
  const L=live('tent',{im:'tent',m:1,fx:.62,sky:[.9,0,0,0],sw:[.0042*gs,.45],vg:.45},x,w,h,dpr,t,dt,{uFire:[.812,.680,.30,.36],uFl:fl,uEmb:0});if(!L)return false;return out(x,L.W,L.H,w,h)}};
/* ===== ししおどしの庭 =====
   竹の筒は、写真から切りぬいた絵（shishi_arm）。水がたまると口のほうがゆっくり下がり、水をこぼして、すばやく戻って石を打つ（約13秒に1回）。
   うしろの絵は「筒を消した写真」。手前の柱はマスクの青で、筒より前に残す。池はさざ波と、月のうつりこみのゆらぎ。uAr＝[軸x,軸y,角度,0] uSt＝水のすじ（はじまりx,y,おわりx,y） */
const SHI_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM,uA;uniform vec4 uAr,uSt;').replace('  /* もや */',`  {vec2 px=vec2(756.,1344.),pa=(u-uSt.xy)*px,ba=(uSt.zw-uSt.xy)*px;float hh=clamp(dot(pa,ba)/dot(ba,ba),0.,1.),ds=length(pa-ba*hh);c*=1.+(1.-ss(2.5,6.,ds))*1.2*(vn(vec2(hh*24.-uT*6.,3.))-.45);
    vec2 d=(u-uAr.xy)*px;float ca=cos(uAr.z),sa=sin(uAr.z);vec2 ua=uAr.xy+vec2(ca*d.x-sa*d.y,sa*d.x+ca*d.y)/px;vec4 k=texture(uA,ua)*step(0.,ua.x)*step(ua.x,1.)*step(0.,ua.y)*step(ua.y,1.);vec3 ac=k.rgb/max(k.a,.001);c=mix(c,ac*ac,k.a*(1.-m.b));}
  /* もや */`);
SC.shishi={draw(x,w,h,dpr,t,dt,o){const S=this,T=13,ta=(t+3.5)%T,TM=.74,e2=k=>k<.5?2*k*k:1-2*(1-k)*(1-k);let th=0;
  if(ta>9.6&&ta<=10.5)th=TM*e2((ta-9.6)/.9);else if(ta>10.5&&ta<=11.6)th=TM*(1+.012*sin((ta-10.5)*9));else if(ta>11.6&&ta<=12)th=TM*(1-pow((ta-11.6)/.4,2.2));else if(ta>12&&ta<12.6)th=.032*exp(-(ta-12)*8)*abs(sin((ta-12)*21));
  const fk=flick(t*.45),fl=.96+(fk.f-1)*.5,gs=.3+.7*vn1(t*.1+5.1),ar=tex('shishi_arm.webp',0,null,1);if(!ar)return false;
  const L=live('shishi',{im:'shishi',m:1,fs:['shi',SHI_FS],wat:[0,1,0,.0030],wg:[6,1.3,.46,1.4],gc:[.30,.36,.46],sw:[.0028*(.5+gs),.7],vg:.45},x,w,h,dpr,t,dt,{uA:ar,uAr:[.492,.4755,th,0],uSt:[.2405,.2915,.283,.381],uFire:[.843,.266,.13,.24],uFl:fl,uEmb:0});if(!L)return false;
  /* 口からこぼれる水（かたむいている間だけ） */
  const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(ps){const E=S.e||(S.e=[]),I=S.ei||(S.ei=new Float32Array(70*8)),k=L.ih/1344,c=cos(th),s=sin(th),dx=(150-372),dy=(497-639),mx=L.X((372+c*dx+s*dy)/756),my=L.Y((639-s*dx+c*dy)/1344);
    if(ta>10.15&&ta<11.5&&E.length<60){const n=min(4,Math.round(dt*70+R()-.5));for(let i=0;i<n;i++)E.push({x:mx+(R()-.5)*10*k,y:my+(R()-.5)*8*k,vx:(-30-R()*40)*k,vy:(20+R()*50)*k,l:0,L:.55+R()*.35})}
    let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.l+=dt;if(e.l>e.L){E.splice(i,1);continue}e.vy+=900*k*dt;e.x+=e.vx*dt;e.y+=e.vy*dt;const b=(1-e.l/e.L)*.5;I.set([e.x,e.y,e.vx,e.vy,.50*b,.60*b,.72*b,.8*w/390],n*8);n++}
    if(n){blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);blend(null)}}
  flies(S,L,[.08,.05,.92,.30],5,t,dt,w,h);return out(x,L.W,L.H,w,h)}};
/* ===== 鍾乳洞 =====
   青い水面に、天井からしずくが落ちて、輪が広がる（4か所。7〜11秒に1回ずつ、ばらばらに）。奥の水面に、うすいもや。uD0〜3＝[落ちる所x,y,落ちてからの秒数,落ちている途中の進みぐあい（なければ−1）] */
const CAVE_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uD0,uD1,uD2,uD3;').replace('  vec3 c;float wm=m.r;',`  float rg=0.,dr=0.;{vec2 px=vec2(756.,1344.);vec4 D[4]=vec4[4](uD0,uD1,uD2,uD3);
    for(int i=0;i<4;i++){vec4 d=D[i];float ps=mix(.30,.62,ss(.56,1.,d.y));vec2 e=(u-d.xy)*px*vec2(1.,1./ps);float rr=length(e),rad=d.z*46.+2.,wv=sin((rr-rad)*.22)*exp(-pow((rr-rad)/26.,2.))*exp(-d.z*.55)*ss(0.,.12,d.z);
      q+=normalize(e+1e-4)/px*wv*7.*m.r;rg+=wv*m.r;
      if(d.w>=0.){float fy=mix(d.y-.27,d.y,d.w*d.w),dx=abs(u.x-d.x)*756.,dyy=(fy-u.y)*1344.;dr+=(1.-ss(.5,1.5,dx))*ss(22.,0.,dyy)*step(0.,dyy);}}}
  vec3 c;float wm=m.r;`).replace('  /* 星のまたたき',`  c+=vec3(.50,.80,.90)*(max(rg,0.)*.10*(.3+lm(c)*4.)+dr*.30);
  /* 星のまたたき`);
const CAVE_D=[[.50,.735,7.3,0],[.30,.80,9.1,3.2],[.68,.70,11.4,6.5],[.46,.89,8.2,5.1]];
SC.cave={draw(x,w,h,dpr,t,dt,o){const U={};CAVE_D.forEach((d,i)=>{const ta=(t+d[3])%d[2];U['uD'+i]=[d[0],d[1],ta,ta>d[2]-.55?(ta-(d[2]-.55))/.55:-1]});
  const L=live('cave',{im:'cave',m:1,fs:['cave',CAVE_FS],wat:[0,1,0,.0024],wg:[7,1.2,.50,1.3],gc:[.20,.34,.38],fog:[.567,.028,.24,.010],fc:[.10,.21,.25],vg:.48},x,w,h,dpr,t,dt,U);if(!L)return false;return out(x,L.W,L.H,w,h)}};
