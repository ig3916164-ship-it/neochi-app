/* ---------- 新しいシーン（2026-12-26 採用：夜の風鈴の縁側・テントの中のランタン・ししおどしの庭・鍾乳洞） ----------
   土台は写真（Gemini）。動く所だけを計算する（j_live.js の live() を使う） */
/* ===== 夜の風鈴の縁側 =====
   風鈴は、つるしてある所を軸に、ふりこのように小さくゆれる。短冊（たんざく）は、その下でもっと大きくゆれ、ときどき向きが変わって細く見える。
   写真を「回して読む」だけなので、うしろの夜空はそのまま。uPd＝[軸x,軸y,風鈴の角度,短冊の角度] uP2＝[短冊の軸x,軸y,細く見える割合,0] */
const ENG_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uPd,uP2;').replace('  vec3 c;float wm=m.r;',`  {vec2 px=vec2(756.,1344.);float hw=mix(.014,.080,ss(.168,.196,u.y)),k1=(1.-ss(hw*.62,hw,abs(u.x-uPd.x)))*ss(.430,.398,u.y);
    if(k1>0.){float a1=uPd.z*k1;vec2 d=(q-uPd.xy)*px;q=uPd.xy+vec2(cos(a1)*d.x-sin(a1)*d.y,sin(a1)*d.x+cos(a1)*d.y)/px;
      float k2=k1*ss(.284,.298,q.y),a2=uPd.w*k2;d=(q-uP2.xy)*px;d=vec2(cos(a2)*d.x-sin(a2)*d.y,sin(a2)*d.x+cos(a2)*d.y);d.x/=mix(1.,uP2.z,k2);q=uP2.xy+d/px;}}
  vec3 c;float wm=m.r;`);
/* 雨・雪（バリエーション用）：写真の上に、細い雨のすじ／小さい雪の粒を重ねる。uWx＝[1=雨 2=雪, 強さ, ななめに流れる量, 1=全面（0ならマスクの赤い所だけ）] */
const WX_FN=`uniform vec4 uWx;
float rainL(vec2 p,float sc,float sp,float sd){p.x+=p.y*uWx.z;float cx=floor(p.x*sc);vec4 hc=H4(vec2(cx,sd));float gy=p.y*sc*.11-uT*sp*(.8+.4*hc.y)+hc.x*9.,f=fract(gy);vec4 h=H4(vec2(cx,floor(gy))+sd*17.);float fx=fract(p.x*sc);
  return step(h.z,.55)*(1.-ss(0.,.09,abs(fx-.2-.6*h.x)))*ss(0.,.2,f)*(1.-ss(.3,.62,f))*(.45+.55*h.w);}
float snowL(vec2 p,float sc,float sp,float sd){vec2 g=p*sc;g.y-=uT*sp;g.x+=uWx.z*g.y+sin(uT*.5+g.y*1.1+sd)*.22;vec2 id=floor(g),f=g-id;vec4 h=H4(id+sd*31.);float r=.045+.065*h.z;return step(h.w,.62)*(1.-ss(r*.35,r,length(f-(.22+.56*h.xy))))*(.45+.55*h.z);}
`,WX_MAIN=`  if(uWx.x>.5){vec2 wp=u*vec2(7.56,13.44);float ar=mix(m.r,1.,uWx.w),wk=0.;
    if(uWx.x<1.5)wk=rainL(wp,7.,9.,1.)+.6*rainL(wp+3.3,11.,7.,2.);else wk=snowL(wp,2.6,1.8,1.)+.7*snowL(wp+1.7,4.4,1.6,2.)+.5*snowL(wp+5.1,7.,1.5,3.);
    c+=(uWx.x<1.5?vec3(.42,.50,.62):vec3(.80,.86,.95))*wk*ar*uWx.y;}
`,wx=fs=>fs.replace('void main(){',WX_FN+'void main(){').replace('  /* もや */',WX_MAIN+'  /* もや */');
const ENGW_FS=wx(ENG_FS),LIVEW_FS=wx(LIVE_FS);
/* 風鈴のアップ（バリエーションZ）：ガラスは写真を回してゆらし、短冊は切りぬいた絵（engawaZ_t）を、ふりこ＋ねじれで動かす。uPd＝[軸x,軸y,ガラスの角度,0] uTz＝[短冊の軸x,軸y,角度,細く見える割合] */
const ENGZ_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM,uA;uniform vec4 uPd,uTz;').replace('  vec3 c;float wm=m.r;',`  {vec2 px=vec2(756.,1344.);float hw=.014+.130*ss(.205,.228,u.y)*(1.-ss(.352,.376,u.y)),k1=(1.-ss(hw*.62,hw,abs(u.x-uPd.x)))*(1.-ss(.425,.447,u.y));
    if(k1>0.){float a1=uPd.z*k1;vec2 d=(q-uPd.xy)*px;q=uPd.xy+vec2(cos(a1)*d.x-sin(a1)*d.y,sin(a1)*d.x+cos(a1)*d.y)/px;}}
  vec3 c;float wm=m.r;`).replace('  /* もや */',`  {vec2 px=vec2(756.,1344.),d=(u-uTz.xy)*px;float ca=cos(uTz.z),sa=sin(uTz.z);d=vec2(ca*d.x-sa*d.y,sa*d.x+ca*d.y);d.x/=uTz.w;vec2 ua=vec2(.5007,.4345)+d/px;
    vec4 k=texture(uA,ua)*step(0.,ua.x)*step(ua.x,1.)*step(0.,ua.y)*step(ua.y,1.);vec3 ac=k.rgb/max(k.a,.001);c=mix(c,ac*ac*mix(.72,1.,uTz.w),k.a);}
  /* もや */`);
/* 軒先から落ちるしずく（雨の夜）：樋（とい）の下の決まった所から、ぽたぽた落ちる */
const DRP=[[225,402],[280,384],[345,357],[425,326],[530,286],[645,240]];
function drips(S,L,t,dt,w,h){const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(!ps)return;const E=S.e||(S.e=[]),I=S.ei||(S.ei=new Float32Array(40*8)),k=L.ih/1344;
  for(const d of DRP)if(R()<dt*1.5&&E.length<36)E.push({x:d[0]+(R()-.5)*3,y:d[1],vy:20,g:d[1]+430+R()*120});
  let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.vy+=2600*dt;e.y+=e.vy*dt;if(e.y>e.g){E.splice(i,1);continue}I.set([L.X(e.x/756),L.Y(e.y/1344),0,e.vy*k,.30,.36,.46,.5*w/390],n*8);n++}
  if(n){blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);blend(null)}}
function engZ(S,x,w,h,dpr,t,dt){const gs=.22+.78*vn1(t*.11+3.7),a1=.012*gs*sin(t*2.1)+.005*sin(t*.8+1.),a2=gs*(.16*sin(t*2.6+.8)+.06*sin(t*4.7+2.)),tw=cos(gs*1.15*sin(t*1.2+2.2)),fk=flick(t*.45),fl=.96+(fk.f-1)*.5,tz=tex('engawaZ_t.webp',0,null,1);if(!tz)return false;
  const L=live('engawa',{im:'engawaZ',m:1,fs:['engz',ENGZ_FS],sw:[.0026*(.5+gs),.7],vg:.42},x,w,h,dpr,t,dt,{uA:tz,uPd:[.5,-.02,a1,0],uTz:[.5007+sin(a1)*611/756,.4345,a2,tw],uFire:[.305,.52,.10,.22],uFl:fl,uEmb:0});if(!L)return false;
  flies(S,L,[.04,.44,.96,.70],5,t,dt,w,h);return out(x,L.W,L.H,w,h)}
/* バリエーション：N=夏の夜（ホタル） R=雨の夜 M=月見の秋 Z=風鈴のアップ。R・Mは、もとの絵から天気・季節だけ変えた写真（物の位置は同じ） */
const ENGV={N:{im:'engawa',sky:.8,fly:7},R:{im:'engawaR',wx:[1,.25,.05,0],drip:1},M:{im:'engawaM',sky:.7}};
SC.engawa={draw(x,w,h,dpr,t,dt,o){const S=this,V=opt.engawa;if(S.v!==V){S.v=V;S.fl=S.fli=S.e=S.ei=null}if(V==='Z')return engZ(S,x,w,h,dpr,t,dt);
  const Q=ENGV[V]||ENGV.N,gs=.22+.78*vn1(t*.11+3.7),/* 風の強さ：ゆっくり強くなったり弱くなったり */a1=.020*gs*sin(t*2.3)+.008*sin(t*.83+1.),a2=gs*(.19*sin(t*2.9+.8)+.07*sin(t*5.1+2.)),tw=cos(gs*1.05*sin(t*1.3+2.2)),fk=flick(t*.45),fl=.96+(fk.f-1)*.5;
  const L=live('engawa',{im:Q.im,m:1,fs:Q.wx?['engw',ENGW_FS]:['eng',ENG_FS],sky:[Q.sky||0,0,0,0],sw:[.0030*(.5+gs),.8],vg:.42},x,w,h,dpr,t,dt,Object.assign({uPd:[.5,.021,a1,a2],uP2:[.505,.294,tw,0],uFire:[.377,.604,.10,.24],uFl:fl,uEmb:0},Q.wx?{uWx:Q.wx}:{}));if(!L)return false;
  if(Q.fly)flies(S,L,[.20,.53,.98,.76],Q.fly,t,dt,w,h);if(Q.drip)drips(S,L,t,dt,w,h);return out(x,L.W,L.H,w,h)}};
/* ===== テントの中のランタン ===== ランタンの火がゆれて、布の明るさも一緒にゆれる。布にうつる枝の影は、風でゆっくり動く。入口の星がまたたく */
/* ふりこ（どのシーンでも使える形）：uPd＝[軸x,軸y,角度,下の物の角度] uP2＝[下の物の軸x,軸y,細く見える割合,0] uPg＝[広がりはじめy,広がりおわりy,下の消えはじめy,消えおわりy] uPh＝[細い所の幅,広い所の幅,下の物のはじまりy0,y1] */
const PEN_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uPd,uP2,uPg,uPh;').replace('  vec3 c;float wm=m.r;',`  {vec2 px=vec2(756.,1344.);float hw=mix(uPh.x,uPh.y,ss(uPg.x,uPg.y,u.y)),k1=(1.-ss(hw*.62,hw,abs(u.x-uPd.x)))*(1.-ss(uPg.z,uPg.w,u.y));
    if(k1>0.){float a1=uPd.z*k1;vec2 d=(q-uPd.xy)*px;q=uPd.xy+vec2(cos(a1)*d.x-sin(a1)*d.y,sin(a1)*d.x+cos(a1)*d.y)/px;
      float k2=k1*ss(uPh.z,uPh.w,q.y),a2=uPd.w*k2;d=(q-uP2.xy)*px;d=vec2(cos(a2)*d.x-sin(a2)*d.y,sin(a2)*d.x+cos(a2)*d.y);d.x/=mix(1.,uP2.z,k2);q=uP2.xy+d/px;}}
  vec3 c;float wm=m.r;`);
/* バリエーションL：入口から見る湖と星空。つるしたランタンが小さくゆれ、火がゆらぐ。星がまたたき、湖にさざ波 */
function tentL(S,x,w,h,dpr,t,dt){const fk=flick(t*.8),fl=.94+(fk.f-1)*.8,gs=.3+.7*vn1(t*.09+1.3),a1=.010*gs*sin(t*1.7)+.004*sin(t*.7+1.);
  const L=live('tent',{im:'tentL',m:1,fs:['pen',PEN_FS],sky:[.9,0,0,0],wat:[0,1,0,.0016],wg:[6,1.2,.52,1.2],gc:[.16,.20,.30],vg:.45},x,w,h,dpr,t,dt,{uPd:[.5,.100,a1,0],uP2:[.5,.3,1,0],uPg:[.108,.135,.335,.352],uPh:[.012,.092,2.,3.],uFire:[.5,.262,.34,.34],uFl:fl,uEmb:0});if(!L)return false;return out(x,L.W,L.H,w,h)}
/* バリエーション：N=星の夜 S=雪の夜 R=雨の夜 L=湖と星空。S・Rは、もとの絵から天気だけ変えた写真（物の位置は同じ）。雪・雨は、入口の外（マスクの赤）にだけ降る */
const TENV={N:{im:'tent',sky:.9,sw:.0042},S:{im:'tentS',sw:.0030,wx:[2,.55,.10,0]},R:{im:'tentR',sw:0,wx:[1,.26,.06,0]}};
SC.tent={draw(x,w,h,dpr,t,dt,o){const S=this,V=opt.tent;if(V==='L')return tentL(S,x,w,h,dpr,t,dt);const Q=TENV[V]||TENV.N,fk=flick(t*.8),fl=.93+(fk.f-1)*.9,gs=.3+.7*vn1(t*.09+1.3);
  const L=live('tent',{im:Q.im,m:1,fx:.62,fs:Q.wx?['livew',LIVEW_FS]:null,sky:[Q.sky||0,0,0,0],sw:[Q.sw*gs,.45],vg:.45},x,w,h,dpr,t,dt,Object.assign({uFire:[.812,.680,.30,.36],uFl:fl,uEmb:0},Q.wx?{uWx:Q.wx}:{}));if(!L)return false;return out(x,L.W,L.H,w,h)}};
/* ===== ししおどしの庭 =====
   竹の筒は、写真から切りぬいた絵（shishi_arm）。水がたまると口のほうがゆっくり下がり、水をこぼして、すばやく戻って石を打つ（約13秒に1回）。
   うしろの絵は「筒を消した写真」。手前の柱はマスクの青で、筒より前に残す。池はさざ波と、月のうつりこみのゆらぎ。uAr＝[軸x,軸y,角度,0] uSt＝水のすじ（はじまりx,y,おわりx,y） */
const SHI_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM,uA;uniform vec4 uAr,uSt;').replace('  /* もや */',`  {vec2 px=vec2(756.,1344.),pa=(u-uSt.xy)*px,ba=(uSt.zw-uSt.xy)*px;float hh=clamp(dot(pa,ba)/dot(ba,ba),0.,1.),ds=length(pa-ba*hh);c*=1.+(1.-ss(2.5,6.,ds))*1.2*(vn(vec2(hh*24.-uT*6.,3.))-.45);
    vec2 d=(u-uAr.xy)*px;float ca=cos(uAr.z),sa=sin(uAr.z);vec2 ua=uAr.xy+vec2(ca*d.x-sa*d.y,sa*d.x+ca*d.y)/px;vec4 k=texture(uA,ua)*step(0.,ua.x)*step(ua.x,1.)*step(0.,ua.y)*step(ua.y,1.);vec3 ac=k.rgb/max(k.a,.001);c=mix(c,ac*ac,k.a*(1.-m.b));}
  /* もや */`);
/* バリエーション：N=夏の夜（ホタル） A=紅葉の秋 W=雪の夜 D=朝もや。A・Wは、もとの絵から季節だけ変えた写真（物の位置は同じ）。Dは朝の光の筒を切りぬきなおした */
const SHIW_FS=wx(SHI_FS),SHIV={N:{im:'shishi',arm:'shishi_arm',pv:[.492,.4755],fire:.24,fly:5,gc:[.30,.36,.46]},A:{im:'shishiA',arm:'shishi_arm',pv:[.492,.4755],fire:.24,gc:[.30,.36,.46]},W:{im:'shishiW',arm:'shishi_arm',pv:[.492,.4755],fire:.24,gc:[.34,.40,.50],wx:[2,.42,.05,1]},D:{im:'shishiD',arm:'shishiD_arm',pv:[.492,.480],fire:0,gc:[.40,.46,.42],fog:[.22,.11,.20,.012],fc:[.50,.58,.54]}};
SC.shishi={draw(x,w,h,dpr,t,dt,o){const S=this,Q=SHIV[opt.shishi]||SHIV.N,T=13,ta=(t+3.5)%T,TM=.74,e2=k=>k<.5?2*k*k:1-2*(1-k)*(1-k);let th=0;
  if(ta>9.6&&ta<=10.5)th=TM*e2((ta-9.6)/.9);else if(ta>10.5&&ta<=11.6)th=TM*(1+.012*sin((ta-10.5)*9));else if(ta>11.6&&ta<=12)th=TM*(1-pow((ta-11.6)/.4,2.2));else if(ta>12&&ta<12.6)th=.032*exp(-(ta-12)*8)*abs(sin((ta-12)*21));
  const fk=flick(t*.45),fl=.96+(fk.f-1)*.5,gs=.3+.7*vn1(t*.1+5.1),ar=tex(Q.arm+'.webp',0,null,1);if(!ar)return false;if(S.v!==Q){S.v=Q;S.fl=S.fli=null}
  const L=live('shishi',{im:Q.im,m:1,fs:Q.wx?['shiw',SHIW_FS]:['shi',SHI_FS],wat:[0,1,0,.0030],wg:[6,1.3,.46,1.4],gc:Q.gc,sw:[.0028*(.5+gs),.7],fog:Q.fog,fc:Q.fc,vg:.45},x,w,h,dpr,t,dt,Object.assign({uA:ar,uAr:[Q.pv[0],Q.pv[1],th,0],uSt:[.2405,.2915,.283,.381],uFire:[.843,.266,.13,Q.fire],uFl:fl,uEmb:0},Q.wx?{uWx:Q.wx}:{}));if(!L)return false;
  /* 口からこぼれる水（かたむいている間だけ） */
  const ps=prog('fspk',SPK_FS,SPK_VS,['p','a','b']);if(ps){const E=S.e||(S.e=[]),I=S.ei||(S.ei=new Float32Array(70*8)),k=L.ih/1344,c=cos(th),s=sin(th),px0=Q.pv[0]*756,py0=Q.pv[1]*1344,dx=(150-372),dy=(497-639),mx=L.X((px0+c*dx+s*dy)/756),my=L.Y((py0-s*dx+c*dy)/1344);
    if(ta>10.15&&ta<11.5&&E.length<60){const n=min(4,Math.round(dt*70+R()-.5));for(let i=0;i<n;i++)E.push({x:mx+(R()-.5)*10*k,y:my+(R()-.5)*8*k,vx:(-30-R()*40)*k,vy:(20+R()*50)*k,l:0,L:.55+R()*.35})}
    let n=0;for(let i=E.length-1;i>=0;i--){const e=E[i];e.l+=dt;if(e.l>e.L){E.splice(i,1);continue}e.vy+=900*k*dt;e.x+=e.vx*dt;e.y+=e.vy*dt;const b=(1-e.l/e.L)*.5;I.set([e.x,e.y,e.vx,e.vy,.50*b,.60*b,.72*b,.8*w/390],n*8);n++}
    if(n){blend('add');use(ps,{uWH:[w,h]});instDraw(ps,I,n);blend(null)}}
  if(Q.fly)flies(S,L,[.08,.05,.92,.30],Q.fly,t,dt,w,h);return out(x,L.W,L.H,w,h)}};
/* ===== 鍾乳洞 =====
   青い水面に、天井からしずくが落ちて、輪が広がる（4か所。7〜11秒に1回ずつ、ばらばらに）。奥の水面に、うすいもや。uD0〜3＝[落ちる所x,y,落ちてからの秒数,落ちている途中の進みぐあい（なければ−1）] */
const CAVE_FS=LIVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uD0,uD1,uD2,uD3;').replace('  vec3 c;float wm=m.r;',`  float rg=0.,dr=0.;{vec2 px=vec2(756.,1344.);vec4 D[4]=vec4[4](uD0,uD1,uD2,uD3);
    for(int i=0;i<4;i++){vec4 d=D[i];float ps=mix(.30,.62,ss(.56,1.,d.y));vec2 e=(u-d.xy)*px*vec2(1.,1./ps);float rr=length(e),rad=d.z*46.+2.,wv=sin((rr-rad)*.22)*exp(-pow((rr-rad)/26.,2.))*exp(-d.z*.55)*ss(0.,.12,d.z);
      q+=normalize(e+1e-4)/px*wv*7.*m.r;rg+=wv*m.r;
      if(d.w>=0.){float fy=mix(d.y-.27,d.y,d.w*d.w),dx=abs(u.x-d.x)*756.,dyy=(fy-u.y)*1344.;dr+=(1.-ss(.5,1.5,dx))*ss(22.,0.,dyy)*step(0.,dyy);}}}
  vec3 c;float wm=m.r;`).replace('  /* 星のまたたき',`  c+=vec3(.50,.80,.90)*(max(rg,0.)*.10*(.3+lm(c)*4.)+dr*.30);
  /* 星のまたたき`);
/* バリエーション用：あかりを2つ足す（uL1,uL2＝[x,y,広がり,ゆらぎの量]）、光のすじのゆらぎ（uSh.x＝強さ。マスクの青い所） */
const CAVE2_FS=CAVE_FS.replace('uniform sampler2D uP,uM;','uniform sampler2D uP,uM;uniform vec4 uL1,uL2,uSh;').replace('  /* もや */',`  {vec2 as=vec2(.5625,1.);float d1=length((u-uL1.xy)*as)/uL1.z,d2=length((u-uL2.xy)*as)/uL2.z;c*=1.+uL1.w/(1.+d1*d1*d1)+uL2.w/(1.+d2*d2*d2);
    if(uSh.x>0.){float f=fbm(u*vec2(9.,2.4)+vec2(uT*.025,-uT*.10));c*=1.+uSh.x*m.b*(f-.5)*2.;}}
  /* もや */`);
/* バリエーション：N=青い水 G=土ボタル（天井の青い光がまたたく） L=ランタンの灯り（3つの火がばらばらにゆらぐ） S=光のさす地底湖（光のすじがゆらぎ、たれた草がゆれる）。G・Lは、もとの絵から明かりだけ変えた写真 */
const CAVE_D=[[.50,.735,7.3,0],[.30,.80,9.1,3.2],[.68,.70,11.4,6.5],[.46,.89,8.2,5.1]],CAVE_DS=[[.60,.722,8.3,0],[.50,.705,10.1,3.2],[.69,.742,12.4,6.5],[.44,.80,9.2,5.1]];
const CAVV={N:{im:'cave',fog:[.567,.028,.24,.010],fc:[.10,.21,.25],gc:[.20,.34,.38]},G:{im:'caveG',sky:.75,fog:[.567,.028,.12,.010],fc:[.06,.14,.18],gc:[.16,.30,.36]},L:{im:'caveL',two:1,lan:1,gc:[.42,.30,.16]},S:{im:'caveS',two:1,D:CAVE_DS,sh:.20,sw:.0022,fog:[.655,.030,.16,.010],fc:[.30,.42,.40],gc:[.26,.40,.36]}};
SC.cave={draw(x,w,h,dpr,t,dt,o){const Q=CAVV[opt.cave]||CAVV.N,U={};(Q.D||CAVE_D).forEach((d,i)=>{const ta=(t+d[3])%d[2];U['uD'+i]=[d[0],d[1],ta,ta>d[2]-.55?(ta-(d[2]-.55))/.55:-1]});
  if(Q.two){const f1=flick(t*.8).f,f2=flick(t*.8+11.3).f,f3=flick(t*.8+23.7).f;U.uL1=Q.lan?[.844,.612,.22,(f2-1)*.55]:[0,0,1,0];U.uL2=Q.lan?[.608,.560,.11,(f3-1)*.5]:[0,0,1,0];U.uSh=[Q.sh||0,0,0,0];if(Q.lan){U.uFire=[.185,.608,.22,.30];U.uFl=.95+(f1-1)*.9;U.uEmb=0}}
  const L=live('cave',{im:Q.im,m:1,fs:Q.two?['cave2',CAVE2_FS]:['cave',CAVE_FS],wat:[0,1,0,.0024],wg:[7,1.2,.50,1.3],gc:Q.gc,sky:[Q.sky||0,0,0,0],sw:Q.sw?[Q.sw,.6]:[0,0],fog:Q.fog,fc:Q.fc,vg:.48},x,w,h,dpr,t,dt,U);if(!L)return false;return out(x,L.W,L.H,w,h)}};
