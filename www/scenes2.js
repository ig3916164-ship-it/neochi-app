/* 新シーン：朝焼けの海・夜明けの浅瀬・早朝の公園・UFOとねこ・線香花火（2Dキャンバスに描く） */
(()=>{
/* 共通：WebGLの小道具 */
const GLU={
  ctx(alpha){const c=document.createElement('canvas');const g=c.getContext('webgl2',{alpha:!!alpha,premultipliedAlpha:true,antialias:false,preserveDrawingBuffer:true});if(!g)return null;
    const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),g.STATIC_DRAW);return {c,g,b}},
  prog(G,fs){const g=G.g,sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS)){console.log(g.getShaderInfoLog(o));return null}return o};
    const p=g.createProgram(),a=sh(g.VERTEX_SHADER,'#version 300 es\nin vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}'),b=sh(g.FRAGMENT_SHADER,fs);if(!a||!b)return null;
    g.attachShader(p,a);g.attachShader(p,b);g.bindAttribLocation(p,0,'p');g.linkProgram(p);p.u={};const n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);for(let i=0;i<n;i++){const nm=g.getActiveUniform(p,i).name;p.u[nm.replace('[0]','')]=g.getUniformLocation(p,nm)}return p},
  quad(G){const g=G.g;g.bindBuffer(g.ARRAY_BUFFER,G.b);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);g.drawArrays(g.TRIANGLE_STRIP,0,4)},
  tex(G,src,t,mip){const g=G.g;if(!t){t=g.createTexture()}g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,src);
    if(mip){g.generateMipmap(g.TEXTURE_2D);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR)}else g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);return t}
};
const NOISE=`
float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
vec2 h22(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;mat2 m=mat2(1.6,1.2,-1.2,1.6);for(int i=0;i<5;i++){s+=a*vn(p);p=m*p;a*=.5;}return s;}
`;
const R=Math.random,TAU=Math.PI*2,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),lerp=(a,b,t)=>a+(b-a)*t;
function rnd(seed){let s=seed>>>0||1;return()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return((s>>>0)%100000)/100000}}
/* ⑤ 朝焼けの海（写真5の空）：深い青の空に、朝日で下から照らされた雲。水平線に朝日、左に低い島影。砂浜はなし
   - 空：天頂の濃い青 → 水平線の淡い色。朝日のまわりは金色、水平線ぞいは桃色
   - 雲：高い所にある1枚の雲の層を、視線と交わる点で模様を作る（遠くほど水平線へ寄って縞が朝日に向かって集まって見える）
     朝日の方向へ数点たどって、どれだけ雲にさえぎられるかで「照らされた面（金・桃）」と「影の面（青灰）」を分ける
   - 海：波を重ねた水面に空を映す。朝日の下は金色の光の道、手前左は浅いので青緑 */
const SUNRISE=(()=>{let G=null,P=null;
const FS=`#version 300 es
precision highp float;uniform vec2 uRes;uniform float uT,uA;out vec4 o;
${NOISE}
const vec3 SD=vec3(.0598,.0105,.9982);
vec3 skyBase(vec3 d){float y=max(d.y,0.),mu=dot(d,SD);
  vec3 zen=vec3(.02,.09,.36),mid=vec3(.05,.22,.60),hor=vec3(.50,.52,.70);
  vec3 c=mix(hor,mid,smoothstep(0.,.14,y));c=mix(c,zen,smoothstep(.12,.5,y));
  float hb=exp(-y*16.);float sm=smoothstep(-.2,1.,mu);
  c=mix(c,mix(vec3(.95,.52,.50),vec3(1.,.62,.26),pow(max(mu,0.),3.)),hb*(.45+.5*sm));
  c+=vec3(1.,.5,.16)*pow(max(mu,0.),14.)*.6*exp(-y*9.);c+=vec3(1.,.8,.45)*pow(max(mu,0.),260.)*1.1;
  return c;}
/* 雲の層：中ほどの高さに帯のように広がる。水平線の近くほど横に長い筋になる */
float cloudD(vec2 q,float t){float k=smoothstep(4.,18.,t);vec2 w=q*mix(vec2(.36,.28),vec2(.42,.12),k)+vec2(uT*.005,0.);
  w+=vec2(fbm(w*.9+uT*.003),fbm(w*.9+4.2))*.75;float d=fbm(w*1.3+1.7)+.3*(fbm(w*3.8+7.)-.5)+.16*(fbm(w*9.+3.)-.5);
  float band=smoothstep(1.6,3.2,t)*(1.-.35*smoothstep(25.,60.,t));
  return smoothstep(.36,.6,d)*band;}
vec4 clouds(vec3 d,bool cheap){if(d.y<.002)return vec4(0.);float t=1./d.y;vec2 q=d.xz*t;float den=cloudD(q,t);if(den<.003)return vec4(0.);
  float mu=dot(d,SD);float sh=0.;
  if(!cheap){vec2 ls=vec2(SD.x/SD.z,1.)*.34;for(int i=1;i<=4;i++)sh+=cloudD(q+ls*float(i),t+.34*float(i));}else sh=den*2.;
  float tr=exp(-sh*1.0);
  /* 朝日の近く（約10度）だけ金色、それより外は桃色〜赤橙。影の面は青紫がかった灰色 */
  float gz=pow(max(mu,0.),80.),low=smoothstep(3.,14.,t);
  float ph=.65+1.3*gz+.7*pow(max(mu,0.),500.);
  vec3 sunL=mix(mix(vec3(1.,.40,.42),vec3(1.,.38,.14),low*1.1),vec3(1.,.66,.30),gz);
  vec3 amb=mix(vec3(.26,.25,.46),vec3(.40,.32,.52),smoothstep(0.,.3,d.y))*(.85+.3*low);
  vec3 col=amb*(.5+.35*(1.-den))+sunL*ph*(.25+.75*tr)*1.4*(.45+.55*(1.-den*.5));
  col+=vec3(1.,.78,.45)*gz*(1.-den)*den*3.;
  float a=min(1.,den*1.25)*smoothstep(.002,.03,d.y);col=mix(col,skyBase(d),smoothstep(18.,70.,t)*.6);
  return vec4(col,a);}
/* 高いところの薄いすじ雲（水平線と平行に、桃色） */
vec4 cirrus(vec3 d){if(d.y<.05)return vec4(0.);float az=atan(d.x,d.z),el=asin(d.y);
  float c=fbm(vec2(az*2.2+uT*.002,el*9.)+vec2(fbm(vec2(az*4.,el*3.))*.8,0.));c=smoothstep(.55,.8,c)*smoothstep(.12,.3,el)*smoothstep(.75,.45,el);
  float mu=dot(d,SD);vec3 col=mix(vec3(.9,.5,.62),vec3(1.,.72,.55),pow(max(mu,0.),3.));return vec4(col,c*.32);}
vec3 sky(vec3 d,bool cheap){vec3 c=skyBase(d);float mu=dot(d,SD);
  c+=vec3(1.,.86,.6)*smoothstep(.99984,.99992,mu)*3.;
  if(!cheap){vec4 ci=cirrus(d);c=mix(c,ci.rgb,ci.a);}vec4 cl=clouds(d,cheap);return mix(c,cl.rgb,cl.a);}
/* 左の水平線に低い島影 */
float island(vec3 d){float az=atan(d.x,d.z);float h=.0075*smoothstep(-.42,-.32,az)*smoothstep(-.05,-.16,az)*(.75+.5*fbm(vec2(az*40.,1.)));return h;}
float wav(vec2 x){float h=0.,a=1.,f=.16;for(int i=0;i<9;i++){float fi=float(i);float an=fi*2.39996+.3;vec2 dd=vec2(cos(an),sin(an)*.8+.2);float ph=dot(normalize(dd),x)*f+uT*sqrt(f*9.8)*.5+fi*1.7;float s=sin(ph)*.5+.5;h+=a*pow(s,2.2);a*=.6;f*=1.55;x=mat2(.8,.6,-.6,.8)*x+vec2(3.1,1.7);}return h*uA;}
void main(){vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;vec2 sv=gl_FragCoord.xy/uRes;
  vec3 ro=vec3(0.,2.,0.),rd=normalize(vec3(p.x,p.y+.08,.85));vec3 col;
  float isl=island(rd);
  if(rd.y>isl-.0004){col=sky(rd,false);}
  else if(rd.y>-.0004){col=mix(vec3(.10,.10,.17),skyBase(rd),.35);}
  else{float t=-ro.y/rd.y;vec3 pos=ro+rd*t;vec2 x=pos.xz;float e=.03+t*.002;
    float h=wav(x),hx=wav(x+vec2(e,0.)),hz=wav(x+vec2(0.,e));vec3 n=normalize(vec3(-(hx-h)/e,1.,-(hz-h)/e));
    n=normalize(mix(n,vec3(0,1,0),smoothstep(12.,140.,t)));
    vec3 r=reflect(rd,n);r.y=abs(r.y)+.002;float fr=.02+.98*pow(1.-max(dot(-rd,n),0.),5.);
    /* 手前左の浅瀬は青緑に透ける */
    float shal=smoothstep(.62,.0,sv.x)*smoothstep(.36,.0,sv.y);
    vec3 deep=mix(vec3(.015,.04,.07),vec3(.05,.30,.32),shal)+vec3(.10,.22,.25)*pow(max(h/max(uA,.01)*.5,0.),2.)*.4;
    col=mix(deep,sky(r,true),fr*(1.-shal*.55));
    float s=max(dot(r,SD),0.);col+=vec3(1.,.78,.5)*(pow(s,1200.)*4.+pow(s,90.)*.25+pow(s,12.)*.05)*(1.-shal*.5);
    col=mix(col,skyBase(vec3(rd.x,.0,rd.z))*.9,smoothstep(40.,190.,t));}
  vec2 v=sv-.5;col*=1.-dot(v,v)*.4;col*=.88;col=clamp((col*(2.51*col+.03))/(col*(2.43*col+.59)+.14),0.,1.);o=vec4(pow(col,vec3(.88)),1.);}`;
return {draw(x,w,h,dpr,t){if(!G){G=GLU.ctx();if(!G)return;P=GLU.prog(G,FS)}if(!P)return;const W=w*Math.min(dpr,1.5)|0,H=h*Math.min(dpr,1.5)|0;if(G.c.width!==W||G.c.height!==H){G.c.width=W;G.c.height=H}
  const g=G.g;g.viewport(0,0,W,H);g.useProgram(P);g.uniform2f(P.u.uRes,W,H);g.uniform1f(P.u.uT,t);g.uniform1f(P.u.uA,.3);GLU.quad(G);x.drawImage(G.c,0,0,w,h)}}})();
/* ⑥ 夜明けの浅瀬（朝焼けの海の派生・写真に合わせた版）
   - 空：上は暗い青緑。朝日の上だけが金色〜赤橙に燃え、左右と上は暗く沈む
     雲は「背後の空の色」をそのまま明るく・暗くする筋として重ね、色の配置を写真に合わせる
   - 水平線：左に低い山、朝日のすぐ左に丸い島。朝日は小さく、水平線に触れる高さ
   - 岩：遠くの細い岩の列・中ほどの厚い岩棚・手前に散らばる岩。高さを薄切りで調べて黒いシルエットに
   - 水：ほぼ鏡。空と岩をそのまま映す。手前ほど上空の青緑を映して暗くなる */
const TIDE=(()=>{let G=null,P=null;
const FS=`#version 300 es
precision highp float;uniform vec2 uRes;uniform float uT;out vec4 o;
${NOISE}
const vec3 SD=normalize(vec3(.006,.0065,1.));
float glowAz(float az){return exp(-pow((az+.04)/.26,2.))*(1.-.55*smoothstep(.05,.2,az));}
/* 雲の筋で、金色の帯の上の境目をぎざぎざにする */
float edgeN(vec3 d){vec2 q=d.xz/max(d.y,.02);return fbm(vec2(q.x*.35+uT*.003,q.y*.12))-.5;}
vec3 skyBase(vec3 d){float el=max(d.y,0.),az=atan(d.x,d.z),mu=dot(d,SD),m=max(mu,0.);float g=glowAz(az);
  /* 上空：暗い青緑。金色の帯との間はオリーブ色 */
  vec3 teal=mix(vec3(.040,.115,.105),vec3(.012,.060,.062),smoothstep(.22,.6,el));
  vec3 olive=mix(vec3(.10,.115,.05),teal,smoothstep(.13,.30,el+.05*edgeN(d)));
  /* 朝日の上の金色の帯（左右は茶色く沈む） */
  float ge=el+.07*edgeN(d);float k=g*(1.-smoothstep(.055,.20,ge));
  vec3 lo=mix(vec3(.10,.085,.03),olive,smoothstep(.06,.19,ge));
  vec3 gm=vec3(.30,.25,.045),gh=vec3(2.0,.58,.0);vec3 c=mix(mix(lo,gm,k),mix(gm,gh,k),k);
  /* 水平線ぎわの赤橙 */
  float hk=exp(-pow((az+.01)/.16,2.))*(1.-.6*smoothstep(.05,.18,az));vec3 h0=vec3(.07,.035,.01),h1=vec3(.42,.14,.01),h2=vec3(1.40,.17,.0);vec3 hor=mix(mix(h0,h1,hk),mix(h1,h2,hk),hk);
  c=mix(hor,c,smoothstep(0.,.10,el));
  c+=vec3(1.3,.24,.0)*pow(m,900.)*.8+vec3(1.,.32,.02)*pow(m,90.)*.2*(1.-smoothstep(0.,.1,el));
  return c;}
/* 雲：横に長い筋。色は背後の空そのもので、明るい筋と暗い筋を作るだけ */
/* 雲：横にたなびく繊維のような筋。色は背後の空のまま、明るい筋と暗い筋を作る
   水平線に近いほど筋が細かく詰まって見えるよう、高さは平方根でとる */
float fiber(float az,float el){vec2 u=vec2(az*2.4+uT*.0007,sqrt(el)*24.);
  vec2 wv=vec2(fbm(vec2(az*2.2,el*5.)+3.),fbm(vec2(az*1.8,el*6.)+9.));u+=(wv-.5)*vec2(1.6,3.2);
  return fbm(u)*.6+fbm(u*vec2(2.3,3.2)+5.)*.4;}
vec3 cloudy(vec3 d,vec3 c,bool cheap){if(d.y<.002)return c;float az=atan(d.x,d.z),el=d.y;float n=fiber(az,el);
  float fade=smoothstep(.002,.02,el)*(1.-smoothstep(.35,.6,el));
  float br=1.+(smoothstep(.47,.78,n)*.85-smoothstep(.47,.22,n)*.5)*fade;
  vec3 o2=c*br;o2=mix(o2,o2*vec3(1.,.80,.6),smoothstep(1.,.5,br)*.6);return o2;}
/* 上空の大きな雲：オリーブがかった青緑の筋が、左上から右へ流れる */
vec3 hiCloud(vec3 d,vec3 c){if(d.y<.10)return c;float az=atan(d.x,d.z),el=asin(d.y);vec2 u=vec2(az*1.7+el*1.1+uT*.0015,el*4.2-az*.6);
  u+=vec2(fbm(u*1.2+3.),fbm(u*1.2+8.))*.7;float n=fbm(u*vec2(1.2,2.6))+.3*(fbm(u*vec2(4.,9.))-.5);float a=smoothstep(.42,.72,n)*smoothstep(.10,.22,el);
  float warm=1.-smoothstep(.14,.30,el);vec3 cc=mix(vec3(.13,.16,.085),vec3(.55,.30,.03),warm*glowAz(az)*.8);
  float dk=smoothstep(.40,.20,n)*smoothstep(.12,.25,el);c=mix(c,c*.45,dk*.7);return mix(c,cc,a*.75);}
vec3 sky(vec3 d,bool cheap){vec3 c=skyBase(d);c=cloudy(d,c,cheap);c=hiCloud(d,c);
  if(!cheap){float mu=dot(d,SD);c+=vec3(1.6,.85,.35)*smoothstep(.999982,.999990,mu)*2.5;}return c;}
/* 水平線の山と島：左の端に低い山、朝日のすぐ左に丸い島 */
float island(vec3 d){float az=atan(d.x,d.z);
  float mt=.017*smoothstep(-.14,-.30,az)+.004*smoothstep(-.09,-.18,az);
  float il=.0085*exp(-pow((az+.062)/.022,2.))+.0035*smoothstep(-.105,-.085,az)*smoothstep(-.012,-.03,az);
  return (mt+il)*(.9+.2*vn(vec2(az*120.,1.)));}
/* 岩の高さ（水面からの高さ）。距離ごとに必要な岩だけを計算して軽くする */
float rockH(vec2 x){float z=x.y;if(z<1.6)return 0.;float ang=x.x/z;
  if(z<11.5){
    /* 手前に散らばる岩（左に多め）。高さはなだらかな丘の形にして、輪郭をなめらかに */
    float n3=fbm(x*vec2(2.2,3.4)+9.)+.06*(vn(x*9.)-.5)+.17*smoothstep(-.4,-1.,ang*6.)*smoothstep(4.5,6.,z)*(1.-smoothstep(8.,9.5,z));
    float r3=smoothstep(.66,.79,n3);r3=r3*r3*(3.-2.*r3);
    return r3*(.035+.06*vn(x*4.))*smoothstep(2.,3.2,z)*(1.-smoothstep(9.,11.,z));}
  if(z<34.){
    /* 中ほどの厚い岩棚（ふちがギザギザで、ところどころ水がのぞく） */
    float zc=z-16.5-5.*(fbm(vec2(x.x*.09,7.))-.5);float bw=mix(1.,.45,smoothstep(-.07,.0,ang));float b2=1.-smoothstep(3.*bw,7.*bw,abs(zc));
    float r2=smoothstep(.53,.67,b2*.45+.55*fbm(x*vec2(.7,1.0)+3.))*(1.-smoothstep(.60,.70,fbm(x*vec2(.35,.7)+31.))*.95);
    return r2*(.09+.13*fbm(x*vec2(.9,.6)+11.));}
  /* 遠くの細い岩の列（右がやや厚い） */
  float zc1=z-mix(95.,62.,smoothstep(-.08,-.06,ang))-8.*(fbm(vec2(x.x*.03,1.3))-.5);float r1=smoothstep(10.,5.,abs(zc1))*(1.-smoothstep(-.075,-.07,ang)*smoothstep(-.045,-.05,ang))*smoothstep(ang<-.07?.30:.16,ang<-.07?.36:.22,fbm(vec2(x.x*.05+5.,2.)));
  return r1*(ang<-.075?.16:.28+.22*fbm(vec2(x.x*.5,3.)));}
/* 視線が岩に当たる所：上から高さを刻んで探し、見つかったら二分探索で正確な高さまで詰める（輪郭がなめらかになる） */
float rockAt(vec3 ro,vec3 rd,out vec2 hit){
  /* 視線が水面に届く距離で、ありうる岩の高さの上限を決めて、その範囲を細かく刻む */
  float zw=(-ro.y/rd.y)*rd.z;float hm=zw<12.?.105:zw<40.?.235:.52;float hi=hm+.002,lo=-1.;
  for(int i=0;i<22;i++){float lv=hm-hm/22.*float(i);float t=(ro.y-lv)/-rd.y;vec2 x=(ro+rd*t).xz;if(rockH(x)>lv){lo=lv;break;}hi=lv;}
  if(lo<0.)return -1.;
  for(int k=0;k<6;k++){float m=.5*(hi+lo);float t=(ro.y-m)/-rd.y;vec2 x=(ro+rd*t).xz;if(rockH(x)>m)lo=m;else hi=m;}
  float t=(ro.y-lo)/-rd.y;hit=(ro+rd*t).xz;return max(lo,.0005);}
float wav(vec2 x){float h=0.,a=1.,f=1.1;for(int i=0;i<4;i++){float fi=float(i);float an=fi*2.39996+.5;vec2 dd=vec2(cos(an),sin(an)*.6+.4);float ph=dot(normalize(dd),x)*f+uT*sqrt(f*9.8)*.3+fi*1.7;h+=a*sin(ph);a*=.55;f*=1.6;x=mat2(.8,.6,-.6,.8)*x+vec2(3.1,1.7);}return h*.0020;}
void main(){vec2 p=(gl_FragCoord.xy-.5*uRes)/uRes.y;vec2 sv=gl_FragCoord.xy/uRes;
  vec3 ro=vec3(0.,1.4,0.),rd=normalize(vec3(p.x,p.y+.03,.9));vec3 col;
  float isl=island(rd);
  if(rd.y>isl-.0003){col=sky(rd,false);}
  else if(rd.y>-.0003){col=mix(vec3(.025,.012,.006),skyBase(rd),.10);}
  else{vec2 hx;float lv=rockAt(ro,rd,hx);float tw=-ro.y/rd.y;
    if(lv>0.){float tt=(ro.y-lv)/-rd.y;
      /* 逆光の岩：ほぼ黒。面の向きは高さの傾きから。上を向いた濡れた面に、空の青緑と橙がかすかに映る */
      float e=.012+tt*.0015;float h0=rockH(hx);vec3 nn=normalize(vec3(-(rockH(hx+vec2(e,0.))-h0)/e,1.,-(rockH(hx+vec2(0.,e))-h0)/e));
      float g=vn(hx*7.);vec3 r=reflect(rd,nn);
      col=vec3(.012,.012,.010)*(.6+.8*g)+sky(r,true)*.075*(.3+.7*g)*smoothstep(.2,.9,nn.y);
      col=mix(col,skyBase(vec3(rd.x,0.,rd.z))*.5,smoothstep(40.,140.,tt));}
    else{vec3 pos=ro+rd*tw;vec2 x=pos.xz;float e=.02+tw*.002;
      float rk=rockH(x);
      float h=wav(x),dx=wav(x+vec2(e,0.)),dz=wav(x+vec2(0.,e));vec3 n=normalize(vec3(-(dx-h)/e,1.,-(dz-h)/e));
      n=normalize(mix(n,vec3(0,1,0),smoothstep(5.,30.,tw)*.85));
      vec3 r=reflect(rd,n);r.y=max(r.y,.0015);
      vec3 rr=normalize(vec3(r.x,r.y*.92,r.z));vec3 rc=sky(rr,true);
      /* 映り込んだ岩：反射した視線が岩の高さに届くまでのあいだに岩があれば暗く */
      float sh=0.;vec2 dir=normalize(r.xz);float hl=length(r.xz)/r.y;
      float hm2=x.y<9.?.10:.24;for(int i=0;i<22;i++){float f=float(i)/21.;float lv2=.002+hm2*pow(f,1.5);float w2=.002+hm2*.05*f;vec2 q=x+dir*lv2*hl;sh=max(sh,smoothstep(lv2-w2,lv2+w2*.5,rockH(q)));}
      rc=mix(rc,vec3(.012,.011,.009),sh*.94);
      float fr=.02+.98*pow(1.-max(dot(-rd,n),0.),5.);fr=mix(.62,1.,fr);
      /* 浅いので、手前は底の砂がごくかすかに透ける */
      float shal=smoothstep(10.,2.5,tw);vec2 b=x+n.xz*.3;float sand=.6+.4*vn(b*vec2(2.,5.))*vn(b*9.);
      vec3 bed=vec3(.05,.035,.02)*sand;
      col=mix(bed*shal+vec3(.006,.008,.008)*(1.-shal),rc,fr);
      /* 朝日の映り：水平線から遠くの岩の列まで、細い縦の光の筋 */
      float daz=atan(rd.x,rd.z)-atan(SD.x,SD.z),dep=-rd.y;float wob=.0012*sin(dep*900.+uT*1.3)+.0008*sin(dep*2300.-uT*2.1);
      col+=vec3(1.5,.55,.05)*exp(-pow((daz+wob)/.0032,2.))*smoothstep(.0,.003,dep)*(1.-smoothstep(.012,.03,dep))*(1.-sh)*1.3;}}
  vec2 v=sv-.5;col*=1.-dot(v*vec2(1.25,1.),v*vec2(1.25,1.))*.75;col*=.85;col=clamp((col*(2.51*col+.03))/(col*(2.43*col+.59)+.14),0.,1.);o=vec4(pow(col,vec3(.92)),1.);}`;
return {draw(x,w,h,dpr,t){if(!G){G=GLU.ctx();if(!G)return;P=GLU.prog(G,FS)}if(!P)return;const W=w*Math.min(dpr,1.5)|0,H=h*Math.min(dpr,1.5)|0;if(G.c.width!==W||G.c.height!==H){G.c.width=W;G.c.height=H}
  const g=G.g;g.viewport(0,0,W,H);g.useProgram(P);g.uniform2f(P.u.uRes,W,H);g.uniform1f(P.u.uT,t);GLU.quad(G);x.drawImage(G.c,0,0,w,h)}}})();
/* ② 早朝の公園：アスファルトに木もれ日の影がゆれ、イチョウの葉が落ちている
   - アスファルト：小石（骨材）を1粒ずつ形と高さを持たせて作り、低い朝日で粒の陰影を出す（日なたはザラッと、日かげはなめらか）
   - 木の影：葉の茂みを低い解像度で描いてから大きくぼかす（太陽には大きさがあるので、地面に落ちる影の縁はぼやける）
   - イチョウ：長い葉柄つき。地面の葉は別の層に描き、影と光を同じように受ける */
const PARK=(()=>{let G=null,Pm=null,Pc=null,Pb=null,ltx=null,leafC=null,lx=null,dirty=true,fall=[],W0=0,H0=0,fbA=null,fbB=null,fW=0,fH=0;
const CAN_FS=`#version 300 es
precision highp float;uniform vec2 uRes;uniform float uT;in vec2 v;out vec4 o;
${NOISE}
/* 葉の茂み：大きなかたまり＋縁の細かいぎざぎざ＋すき間。1＝日をさえぎる */
float canopy(vec2 p,float t){vec2 s=vec2(sin(t*.55)*.010+sin(t*1.7)*.004,cos(t*.47)*.008+sin(t*1.3)*.003);
  vec2 q=p*3.4+s*2.;q+=vec2(fbm(q*.5+t*.02),fbm(q*.5+3.1))*.9;
  float big=fbm(q*1.1+1.7);float mid=fbm(p*6.+s*12.+2.);float fine=fbm(p*18.+s*30.+5.);
  float m=smoothstep(.43,.48,big+(mid-.5)*.24+(fine-.5)*.14);
  float holes=smoothstep(.6,.66,fbm(p*12.+s*25.+7.))*smoothstep(.62,.46,big);
  return clamp(m-holes,0.,1.);}
void main(){vec2 p=vec2(v.x*uRes.x/uRes.y,v.y)+vec2(-.2,.15);o=vec4(canopy(p,uT),0.,0.,1.);}`;
const BLUR_FS=`#version 300 es
precision highp float;uniform sampler2D uS;uniform vec2 uD;in vec2 v;out vec4 o;
void main(){float s=texture(uS,v).r*.2270;s+=(texture(uS,v+uD*1.3846).r+texture(uS,v-uD*1.3846).r)*.3162;s+=(texture(uS,v+uD*3.2308).r+texture(uS,v-uD*3.2308).r)*.0703;o=vec4(s,0.,0.,1.);}`;
const MAIN_FS=`#version 300 es
precision highp float;uniform sampler2D uL;uniform sampler2D uSh;uniform vec2 uRes;uniform float uT;uniform float uPx;in vec2 v;out vec4 o;
${NOISE}
/* アスファルト：明るい灰色に、ごく細かい粒（明るい粒・暗い粒が少しまじる）と、大きなむら・しみ */
float grain(vec2 p){return h21(floor(p));}
void main(){vec2 uv=vec2(v.x,1.-v.y);vec2 p=v*uRes/uPx;vec2 q=uv*vec2(uRes.x/uRes.y,1.);
  float g0=grain(p),g1=vn(p*.55+3.),g2=vn(p*.22+7.);
  /* 粒のでこぼこ（日なたで少しだけきらっとする） */
  float h0=vn(p*.8),hx=vn((p+vec2(.6,0.))*.8),hy=vn((p+vec2(0.,.6))*.8);vec3 n=normalize(vec3(-(hx-h0)*.35,-(hy-h0)*.35,1.));
  vec3 alb=vec3(.47,.47,.478);
  alb*=.93+.13*fbm(q*2.2+5.);                    /* 大きなむら */
  alb*=1.-.07*smoothstep(.55,.78,fbm(q*5.5+2.));  /* しみ */
  alb*=.90+.10*g1+.06*(g2-.5);                     /* 細かい粒のざらつき */
  alb*=.94+.12*g0;
  alb=mix(alb,vec3(.64,.635,.62),step(.982,g0)*.5); /* 明るい小石 */
  alb=mix(alb,vec3(.20,.20,.20),step(g0,.05)*.4);  /* 暗い粒 */
  float gap=1.;
  vec4 L=texture(uL,uv);vec3 c0=mix(alb,L.rgb,L.a);vec3 nn=normalize(mix(n,vec3(0.,0.,1.),L.a));
  /* 低い朝日（左上から）。日なたは粒の凹凸がくっきり、日かげは空の光だけでやわらかく */
  float S=texture(uSh,uv).r;vec3 sd=normalize(vec3(-.5,.55,.45));float lam=max(dot(nn,sd),0.)/sd.z;
  float ao=mix(.72,1.,mix(gap,1.,L.a));
  vec3 sunC=vec3(1.06,.97,.84),skyC=vec3(.40,.38,.37);
  vec3 col=c0*(sunC*lam*(1.-S)*.82+skyC*ao*(.55+.45*(1.-S)));
  col+=c0*vec3(.10,.05,0.)*smoothstep(.2,.5,S)*smoothstep(.8,.5,S);
  vec2 cq=v-.5;col*=1.-dot(cq,cq)*.4;o=vec4(col,1.);if(uT<-1.)o=vec4(vec3(S),1.);}`;
/* イチョウ：扇形、外側はゆるく波打ち、まん中に浅い切れこみ。葉柄は長く細い */
function ginkgo(y,sz,ang,col,alpha,stem){y.save();y.rotate(ang);y.globalAlpha=alpha;const R=sz;
  if(!col.startsWith('rgba')){const g=y.createRadialGradient(0,-R*.25,R*.05,0,-R*.55,R*1.05);g.addColorStop(0,'rgb(190,168,112)');g.addColorStop(.35,col);g.addColorStop(1,col);y.fillStyle=g}else y.fillStyle=col;
  y.beginPath();y.moveTo(0,0);y.quadraticCurveTo(-R*.62,-R*.3,-R*.98,-R*.62);
  y.quadraticCurveTo(-R*.9,-R*.9,-R*.6,-R*1.0);y.quadraticCurveTo(-R*.3,-R*1.08,-R*.1,-R*1.0);y.quadraticCurveTo(-R*.03,-R*.98,0,-R*.93);
  y.quadraticCurveTo(R*.03,-R*.98,R*.1,-R*1.0);y.quadraticCurveTo(R*.3,-R*1.08,R*.6,-R*1.0);y.quadraticCurveTo(R*.9,-R*.9,R*.98,-R*.62);y.quadraticCurveTo(R*.62,-R*.3,0,0);y.fill();
  if(!col.startsWith('rgba')){y.strokeStyle='rgba(120,92,50,.18)';y.lineWidth=.45;for(let i=-4;i<=4;i++){y.beginPath();y.moveTo(0,0);y.lineTo(Math.sin(i*.2)*R*.92,-Math.cos(i*.2)*R*.92);y.stroke()}}
  if(stem!==false){y.strokeStyle=col.startsWith('rgba')?col:'rgb(150,124,72)';y.globalAlpha=alpha*.95;y.lineWidth=Math.max(.8,sz*.06);y.beginPath();y.moveTo(0,0);y.quadraticCurveTo(R*.12,R*.5,R*.05,R*.95);y.stroke()}y.restore()}
function leafCol(r){const c=[[226,206,150],[218,196,134],[236,222,178],[206,184,122],[196,170,110],[228,212,160],[205,190,130],[240,230,196],[186,160,100]][r*9|0];return `rgb(${c[0]},${c[1]},${c[2]})`}
function buildLeaves(w,h){const s=2;leafC=document.createElement('canvas');leafC.width=w*s;leafC.height=h*s;lx=leafC.getContext('2d');lx.scale(s,s);lx.clearRect(0,0,w,h);
  for(let i=0;i<70;i++){const xx=R()*w,yy=R()*h,sz=13+R()*10,an=R()*TAU;lx.save();lx.translate(xx,yy);
    lx.save();lx.translate(2.2,2.8);lx.filter='blur(1.4px)';ginkgo(lx,sz,an,'rgba(0,0,0,.55)',.5);lx.filter='none';lx.restore();ginkgo(lx,sz,an,leafCol(R()),.98);lx.restore()}
  dirty=true}
function fbo(g,w,h){const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,w,h,0,g.RGBA,g.UNSIGNED_BYTE,null);
  g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
  const f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);g.bindFramebuffer(g.FRAMEBUFFER,null);return {t,f}}
return {draw(x,w,h,dpr,t,dt){if(!G){G=GLU.ctx();if(!G)return;Pm=GLU.prog(G,MAIN_FS);Pc=GLU.prog(G,CAN_FS);Pb=GLU.prog(G,BLUR_FS)}if(!Pm||!Pc||!Pb)return;
  if(!leafC||W0!==w||H0!==h){W0=w;H0=h;buildLeaves(w,h);fall=[]}
  if(fall.length<5&&R()<dt*.8)fall.push({x:R()*w*1.1-w*.05,y:-20,z:R(),sz:13+R()*9,a:R()*TAU,ra:(R()-.5)*3,tu:R()*TAU,tus:2+R()*2,vy:22+R()*18,c:leafCol(R()),land:h*(.15+R()*.85)});
  const k=Math.min(dpr,1.5),W=w*k|0,H=h*k|0,g=G.g;if(G.c.width!==W||G.c.height!==H){G.c.width=W;G.c.height=H}
  const fw=Math.max(8,W/5|0),fh=Math.max(8,H/5|0);if(fw!==fW||fh!==fH){fW=fw;fH=fh;fbA=fbo(g,fw,fh);fbB=fbo(g,fw,fh)}
  if(dirty){ltx=GLU.tex(G,leafC,ltx,false);dirty=false}
  /* 1) 茂みを小さく描く → 2) 縦横に3回ぼかす */
  g.bindFramebuffer(g.FRAMEBUFFER,fbA.f);g.viewport(0,0,fw,fh);g.useProgram(Pc);g.uniform2f(Pc.u.uRes,fw,fh);g.uniform1f(Pc.u.uT,t);GLU.quad(G);
  g.useProgram(Pb);g.activeTexture(g.TEXTURE0);g.uniform1i(Pb.u.uS,0);
  for(let i=0;i<2;i++){g.bindFramebuffer(g.FRAMEBUFFER,fbB.f);g.bindTexture(g.TEXTURE_2D,fbA.t);g.uniform2f(Pb.u.uD,1/fw,0);GLU.quad(G);
    g.bindFramebuffer(g.FRAMEBUFFER,fbA.f);g.bindTexture(g.TEXTURE_2D,fbB.t);g.uniform2f(Pb.u.uD,0,1/fh);GLU.quad(G)}
  /* 3) 地面と葉に、ぼけた影と朝日をのせる */
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,W,H);g.useProgram(Pm);
  g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,ltx);g.uniform1i(Pm.u.uL,0);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,fbA.t);g.uniform1i(Pm.u.uSh,1);g.activeTexture(g.TEXTURE0);
  g.uniform2f(Pm.u.uRes,W,H);g.uniform1f(Pm.u.uT,window.__pdbg?-5:t);g.uniform1f(Pm.u.uPx,1.15*k);GLU.quad(G);x.drawImage(G.c,0,0,w,h);
  /* 落ちてくる葉：くるくる回りながら横に流れ、地面に着いたら葉の層に描き足す */
  fall.forEach(f=>{f.tu+=dt*f.tus;f.y+=f.vy*dt*(.6+.4*Math.abs(Math.cos(f.tu)));f.x+=Math.sin(f.tu)*28*dt+6*dt;f.a+=f.ra*dt;
    const flat=Math.abs(Math.cos(f.tu));const lift=clamp((f.land-f.y)/60,0,1);
    x.save();x.translate(f.x+lift*14,f.y+lift*22);x.filter='blur('+(1+lift*3).toFixed(1)+'px)';ginkgo(x,f.sz*.9,f.a,'rgba(0,0,0,.3)',.5*(1-lift*.6));x.filter='none';x.restore();
    x.save();x.translate(f.x,f.y);x.scale(1,.35+.65*flat);ginkgo(x,f.sz,f.a,f.c,1);x.restore();
    if(f.y>=f.land){lx.save();lx.translate(f.x,f.y);lx.save();lx.translate(2,2.5);lx.filter='blur(1.4px)';ginkgo(lx,f.sz,f.a,'rgba(0,0,0,.5)',.5);lx.filter='none';lx.restore();ginkgo(lx,f.sz,f.a,f.c,.97);lx.restore();dirty=true;f.done=1}});
  fall=fall.filter(f=>!f.done)}}})();
/* ⑦ UFOとねこ（作り直し）：真っ暗な夜空。上にシンプルなUFO、底からやわらかい緑の光がふわっと広がる
   その光の中を、黒ねこのシルエットがふわふわ浮かぶ
   - 光の柱は、ぼかしたような柔らかい明かり（ガウス状の広がり）。ゆっくり上へ流れるゆらぎと、吸い上げられる光の粒
   - ねこの下は光がさえぎられて、うっすら影の筋ができる。地面には光だまり
   - ねこの形は Gemini で作ったシルエット画像から輪郭をとり、なめらかな曲線でつないだもの
   - UFO は線と塗り（グラデーション）だけで描く、シンプルな円盤 */
const UFOCAT=(()=>{let G=null,P=null;
const FS=`#version 300 es
precision highp float;uniform vec2 uRes;uniform float uT;uniform vec4 uSrc,uCat;out vec4 o;
${NOISE}
float hs(float n){return fract(sin(n*127.1)*43758.5453);}
void main(){vec2 q=vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y);float H=uRes.y,W=uRes.x;
  float y01=clamp((q.y-uSrc.y)/(H-uSrc.y),0.,1.);float hw=mix(uSrc.z,uSrc.w,pow(y01,.8));float dx=(q.x-uSrc.x)/hw;
  float above=smoothstep(uSrc.y-6.,uSrc.y+14.,q.y);
  /* 光の柱：中心ほど明るく、ふちはふんわり消える */
  float prof=exp(-pow(abs(dx)/.70,2.6));
  float n=fbm(vec2(q.x/W*5.,q.y/H*2.6+uT*.10)),n2=fbm(vec2(q.x/W*13.+3.,q.y/H*7.+uT*.26));
  float shim=.80+.28*n+.10*n2;
  float vf=mix(1.,.72,y01)+.55*exp(-y01*12.);
  float beam=prof*vf*shim*above*(.96+.04*sin(uT*1.7)*sin(uT*.9));
  /* ねこの下：光がさえぎられて、うっすら暗い筋 */
  float cw=uCat.w*(1.+max(q.y-uCat.z,0.)/H*.9);float cdx=(q.x-uCat.x)/cw;
  float below=smoothstep(mix(uCat.y,uCat.z,.35),uCat.z,q.y);
  float cs=(1.-smoothstep(.45,1.15,abs(cdx)))*below*exp(-max(q.y-uCat.z,0.)/(H*.45));
  beam*=1.-.40*cs;
  /* 地面の光だまり（ねこの影がうっすら落ちる） */
  vec2 gp=vec2(uSrc.x,H*.99);float gd=length(vec2((q.x-gp.x)/(uSrc.w*1.05),(q.y-gp.y)/(H*.05)));
  float pool=exp(-gd*gd*1.8);
  float sh=1.-smoothstep(.2,1.,length(vec2((q.x-uCat.x)/(uCat.w*.9*(1.+(gp.y-uCat.z)/H*1.5)),(q.y-gp.y+H*.004)/(H*.016))));
  pool*=1.-.45*sh;
  /* UFO の底の光源のまわりのにじみ */
  float sg=exp(-pow(length(vec2((q.x-uSrc.x)/(uSrc.z*2.4),(q.y-uSrc.y)/(uSrc.z*.75))),2.)*1.3);
  /* 吸い上げられる光の粒 */
  float pt=0.;
  for(int i=0;i<40;i++){float fi=float(i);float h1=hs(fi*1.3+.1),h2=hs(fi*2.7+.3),h3=hs(fi*4.1+.7);
    float sp=.025+.045*h2;float yy=H-mod(h3*(H-uSrc.y)+uT*sp*H,H-uSrc.y);float y1=(yy-uSrc.y)/(H-uSrc.y);
    float hw1=mix(uSrc.z,uSrc.w,pow(y1,.8));vec2 pp=vec2(uSrc.x+(h1*2.-1.)*hw1*.70+sin(uT*.6+fi*1.7)*hw1*.05,yy);
    float r=(.9+1.6*h2)*uRes.y/844.;float d=length(q-pp);
    float tw=.55+.45*sin(uT*(1.+h1*2.)+fi);pt+=exp(-d*d/(2.*r*r))*tw*smoothstep(.0,.12,y1)*(.5+.5*smoothstep(1.,.6,y1));}
  vec3 org=vec3(1.,.58,.22);
  vec3 col=org*(beam*.46+pool*.28)+vec3(1.,.86,.62)*pt*.65+vec3(1.,.80,.55)*sg*.55;
  col+=org*.05*exp(-pow(abs(dx)/1.5,2.))*above;
  o=vec4(col,1.);}`;
/* ねこのシルエット（Gemini 画像から取った輪郭。高さ 1000 の座標）。しっぽは外して、下の tailPath でコードから描いて動かす */
const CAT=[370,1,381,1,389,11,395,34,398,59,393,97,394,110,390,139,397,162,399,188,397,206,390,233,376,269,375,292,403,362,409,405,410,461,413,476,427,504,438,537,446,573,450,617,475,649,495,682,509,728,514,755,514,794,503,848,487,889,471,915,490,932,493,956,486,977,472,991,455,998,424,998,350,995,291,985,265,977,215,979,170,978,115,970,100,967,83,958,59,936,49,920,46,919,33,897,12,847,1,789,5,736,14,703,26,672,41,649,66,620,70,576,77,540,105,468,107,410,112,371,124,335,141,295,141,279,138,268,134,262,121,229,114,205,114,179,117,155,111,139,110,119,101,93,97,66,99,40,103,23,109,16,115,14,132,17,156,34,183,60,198,67,251,56,299,62,312,54,348,13];
function catPath(c,S){const k=S/1000,n=CAT.length/2,X=i=>(CAT[((i+n)%n)*2]-257)*k,Y=i=>(CAT[((i+n)%n)*2+1]-1000)*k;
  /* 点の列をなめらかな曲線（カトマル・ロム）でつなぐ */
  c.beginPath();c.moveTo(X(0),Y(0));
  for(let i=0;i<n;i++){const x0=X(i-1),y0=Y(i-1),x1=X(i),y1=Y(i),x2=X(i+1),y2=Y(i+1),x3=X(i+2),y3=Y(i+2);
    c.bezierCurveTo(x1+(x2-x0)/6,y1+(y2-y0)/6,x2-(x3-x1)/6,y2-(y3-y1)/6,x2,y2)}c.closePath()}
/* 紙に刷ったような細かいざらつき（UFOとねこの質感用） */
function grainCanvas(w,h,amt){const c=document.createElement('canvas');c.width=w;c.height=h;const y=c.getContext('2d');const im=y.createImageData(w,h),d=im.data;
  for(let i=0;i<w*h;i++){const v=Math.random();const k=v<.5?0:255;d[i*4]=d[i*4+1]=d[i*4+2]=k;d[i*4+3]=Math.random()<amt?Math.round(8+Math.random()*22):0}y.putImageData(im,0,0);return c}
/* UFO：平たく大きな円盤。上に低いふた、胴の帯に丸窓が9つ、縁に細い光のふち、下は暗くしぼむ。
   形は一度だけ別のキャンバスに描いておき（ざらつきも込み）、毎フレームは傾けて貼るだけ */
let ufoSpr=null,ufoKey='';
/* UFO：丸い屋根（ドーム）と、うすく広いつば。つばの上に段の線、縁に細い光。下はほとんど見えない。全体に点描のざらつき */
function ufoSprite(R,dpr){const key=Math.round(R)+'_'+dpr;if(ufoSpr&&ufoKey===key)return ufoSpr;ufoKey=key;
  const sc=Math.min(dpr,2),W=Math.ceil(R*2.3*sc),H=Math.ceil(R*.95*sc);const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d');
  c.scale(sc,sc);c.translate(R*1.15,R*.62);
  /* 下側：縁から底へゆるくしぼむ（暗い） */
  c.beginPath();c.moveTo(-R,R*.005);c.bezierCurveTo(-R*.80,R*.08,-R*.52,R*.17,-R*.30,R*.20);c.lineTo(R*.30,R*.20);c.bezierCurveTo(R*.52,R*.17,R*.80,R*.08,R,R*.005);c.closePath();
  const gb=c.createLinearGradient(0,0,0,R*.2);gb.addColorStop(0,'#1d1d1d');gb.addColorStop(1,'#0b0b0b');c.fillStyle=gb;c.fill();
  /* つばの上面：ドームの根元から縁へなだらかに下がる */
  c.beginPath();c.moveTo(-R,0);c.quadraticCurveTo(-R*.66,-R*.15,-R*.38,-R*.195);c.lineTo(R*.38,-R*.195);c.quadraticCurveTo(R*.66,-R*.15,R,0);c.quadraticCurveTo(0,R*.05,-R,0);c.closePath();
  const gt=c.createLinearGradient(-R,-R*.2,R,R*.05);gt.addColorStop(0,'#3e3e3c');gt.addColorStop(.45,'#262625');gt.addColorStop(1,'#141414');c.fillStyle=gt;c.fill();
  /* つばの段の線（手前半分だけ見える） */
  c.strokeStyle='rgba(120,120,116,.35)';c.lineWidth=Math.max(1,R*.008);c.beginPath();c.ellipse(0,-R*.095,R*.69,R*.05,0,0,Math.PI);c.stroke();
  /* 縁の細い光 */
  const hg=c.createLinearGradient(-R,0,R,0);hg.addColorStop(0,'rgba(150,150,146,0)');hg.addColorStop(.25,'rgba(150,150,146,.55)');hg.addColorStop(.5,'rgba(175,175,170,.75)');hg.addColorStop(.8,'rgba(150,150,146,.4)');hg.addColorStop(1,'rgba(150,150,146,0)');
  c.strokeStyle=hg;c.lineWidth=Math.max(1,R*.011);c.beginPath();c.moveTo(-R*.99,R*.002);c.quadraticCurveTo(0,R*.052,R*.99,R*.002);c.stroke();
  /* ドーム：左上が少し明るい */
  c.beginPath();c.ellipse(0,-R*.19,R*.375,R*.30,0,Math.PI,0);c.closePath();
  const gd=c.createRadialGradient(-R*.14,-R*.40,R*.02,0,-R*.22,R*.42);gd.addColorStop(0,'#5a5a57');gd.addColorStop(.45,'#2c2c2b');gd.addColorStop(1,'#121212');c.fillStyle=gd;c.fill();
  c.strokeStyle='rgba(0,0,0,.6)';c.lineWidth=Math.max(1,R*.01);c.beginPath();c.ellipse(0,-R*.19,R*.375,R*.03,0,0,Math.PI);c.stroke();
  /* 点描のざらつき（形の中だけ） */
  c.globalCompositeOperation='source-atop';c.setTransform(1,0,0,1,0,0);c.drawImage(grainCanvas(W,H,.55),0,0);c.drawImage(grainCanvas(W,H,.35),0,0);c.globalCompositeOperation='source-over';
  ufoSpr={cv,W,H,sc,ox:R*1.15,oy:R*.62};return ufoSpr}
function drawUFO(c,cx,cy,R,a,t,dpr){const s=ufoSprite(R,dpr);c.save();c.translate(cx,cy);c.rotate(a);
  c.drawImage(s.cv,-s.ox,-s.oy,s.W/s.sc,s.H/s.sc);
  /* 底の光の出口（ここからオレンジの光が出る） */
  c.globalCompositeOperation='lighter';
  const g2=c.createRadialGradient(0,R*.20,0,0,R*.20,R*.34);g2.addColorStop(0,'rgba(255,210,150,.55)');g2.addColorStop(.35,'rgba(255,160,80,.18)');g2.addColorStop(1,'rgba(255,140,60,0)');c.fillStyle=g2;c.fillRect(-R*.4,R*.08,R*.8,R*.3);
  c.globalCompositeOperation='source-over';c.beginPath();c.ellipse(0,R*.203,R*.25,R*.02,0,0,Math.PI*2);c.fillStyle='rgba(255,222,175,.9)';c.fill();
  c.restore()}
/* しっぽ：体の右下から地面にそって右へ伸び、先がくるんと上へ巻く。巻き方と先の向きがゆっくり変わる */
function tailPath(c,S,t){const k=S/1000,N=28,L=540;const th0=-.10+.07*Math.sin(t*.9)+.03*Math.sin(t*2.3);const curl=2.75+.40*Math.sin(t*1.25)+.15*Math.sin(t*2.9+1.)+.10*Math.sin(t*.37);
  let x=170,y=-30,a=th0;const P=[[x,y,a]];let wsum=0;for(let i=1;i<=N;i++)wsum+=Math.pow(i/N,1.7);
  for(let i=1;i<=N;i++){const s=i/N;a-=curl*Math.pow(s,1.7)/wsum+.02*Math.sin(t*3.1-s*5.)*s;x+=Math.cos(a)*L/N;y+=Math.sin(a)*L/N;P.push([x,y,a])}
  const thick=s=>(74*(1-s)+38*s)*.5;const Lf=[],Rt=[];P.forEach((p,i)=>{const s=i/N,h=thick(s),nx=-Math.sin(p[2]),ny=Math.cos(p[2]);Lf.push([(p[0]+nx*h)*k,(p[1]+ny*h)*k]);Rt.push([(p[0]-nx*h)*k,(p[1]-ny*h)*k])});
  const e=P[N],he=thick(1)*k;
  c.beginPath();c.moveTo(Lf[0][0],Lf[0][1]);for(let i=1;i<=N;i++)c.lineTo(Lf[i][0],Lf[i][1]);c.arc(e[0]*k,e[1]*k,he,e[2]+Math.PI/2,e[2]-Math.PI/2,true);for(let i=N;i>=0;i--)c.lineTo(Rt[i][0],Rt[i][1]);c.closePath()}
/* ねこ：輪郭のまわりに短い毛を足して、うしろからの光で毛先がうっすら光るようにした絵を、一度だけ作っておく */
let catSpr=null,catKey='';
function catSprite(S,dpr){const key=Math.round(S)+'_'+dpr;if(catSpr&&catKey===key)return catSpr;catKey=key;
  const sc=Math.min(dpr,2),pad=S*.08,W=Math.ceil((S*.82+pad*2)*sc),H=Math.ceil((S+pad*2)*sc);const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d');
  c.scale(sc,sc);const ox=pad+S*.257,oy=pad+S;c.translate(ox,oy);
  /* 輪郭の点を細かくとる */
  const k=S/1000,n=CAT.length/2,P=i=>[(CAT[((i+n)%n)*2]-257)*k,(CAT[((i+n)%n)*2+1]-1000)*k];const pts=[];
  for(let i=0;i<n;i++){const [x0,y0]=P(i-1),[x1,y1]=P(i),[x2,y2]=P(i+1),[x3,y3]=P(i+2);for(let j=0;j<6;j++){const t=j/6,t2=t*t,t3=t2*t;
      pts.push([.5*((2*x1)+(-x0+x2)*t+(2*x0-5*x1+4*x2-x3)*t2+(-x0+3*x1-3*x2+x3)*t3),.5*((2*y1)+(-y0+y2)*t+(2*y0-5*y1+4*y2-y3)*t2+(-y0+3*y1-3*y2+y3)*t3)])}}
  const N=pts.length;const fur=(col,len,wid,alpha)=>{c.strokeStyle=col;c.lineCap='round';
    for(let i=0;i<N;i++){const a=pts[(i+N-1)%N],b=pts[(i+1)%N],p=pts[i];let nx=b[1]-a[1],ny=-(b[0]-a[0]);const l=Math.hypot(nx,ny)||1;nx/=l;ny/=l;
      for(let m=0;m<1;m++){const L=len*(.4+.8*Math.random()),ang=(Math.random()-.5)*.7,cx=nx*Math.cos(ang)-ny*Math.sin(ang),cy=nx*Math.sin(ang)+ny*Math.cos(ang);
        c.globalAlpha=alpha*(.6+.4*Math.random());c.lineWidth=wid;c.beginPath();c.moveTo(p[0]-nx*len*.3,p[1]-ny*len*.3);c.lineTo(p[0]+cx*L,p[1]+cy*L);c.stroke()}}c.globalAlpha=1};
  /* 毛先の光（緑がかった明かり）→ 黒い体と毛 */
  fur('rgba(255,190,120,1)',S*.010,Math.max(.5,S*.003),.22);
  c.beginPath();c.moveTo(pts[0][0],pts[0][1]);for(let i=1;i<N;i++)c.lineTo(pts[i][0],pts[i][1]);c.closePath();c.fillStyle='#040504';c.fill();
  fur('#040504',S*.006,Math.max(.5,S*.0035),1);
  /* 体の中のごくわずかなざらつき */
  c.globalCompositeOperation='source-atop';c.setTransform(1,0,0,1,0,0);c.globalAlpha=.25;c.drawImage(grainCanvas(W,H,.3),0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';
  catSpr={cv,W,H,sc,ox,oy};return catSpr}
let earT=0;
return {draw(x,w,h,dpr,t,dt){if(!G){G=GLU.ctx();if(!G)return false;P=GLU.prog(G,FS)}if(!P)return false;
  const sc=.5,W=Math.max(2,Math.round(w*sc)),H=Math.max(2,Math.round(h*sc));if(G.c.width!==W||G.c.height!==H){G.c.width=W;G.c.height=H}
  /* UFO：ゆっくり上下にゆれ、少しかたむく */
  const R=.25*w,ux=.5*w+Math.sin(t*.21)*.012*w,uy=.13*h+Math.sin(t*.7)*.006*h,ua=Math.sin(t*.5)*.03;
  const srcY=uy+.22*R,topHW=.30*R,botHW=.46*w;
  /* ねこ：光の中でふわふわ。ときどき少し高く吸い上げられて、ゆっくり戻る */
  const S=.17*h,lift=.016*h*Math.sin(t*.8)+.04*h*Math.pow(Math.max(0,Math.sin(t*.1)),3);
  const cyB=.83*h-lift,cx=ux+Math.sin(t*.33)*.01*w,rot=Math.sin(t*.55)*.06+Math.sin(t*.21)*.03;
  const g=G.g;g.viewport(0,0,W,H);g.useProgram(P);g.uniform2f(P.u.uRes,W,H);g.uniform1f(P.u.uT,t);
  g.uniform4f(P.u.uSrc,ux*sc,srcY*sc,topHW*sc,botHW*sc);g.uniform4f(P.u.uCat,cx*sc,(cyB-S)*sc,cyB*sc,S*.30*sc);GLU.quad(G);
  x.save();x.fillStyle='#000';x.fillRect(0,0,w,h);x.drawImage(G.c,0,0,w,h);
  drawUFO(x,ux,uy,R,ua,t,dpr);
  /* ねこ */
  const cs=catSprite(S,dpr);x.translate(cx,cyB-S*.5);x.rotate(rot);x.translate(0,S*.5);
  /* しっぽを先に（うしろの光で縁がうっすら光る）→ 体を重ねる */
  x.shadowColor='rgba(255,180,110,.45)';x.shadowBlur=Math.max(3,S*.03);x.fillStyle='#040504';tailPath(x,S,t);x.fill();x.shadowBlur=0;x.fill();
  x.drawImage(cs.cv,-cs.ox,-cs.oy,cs.W/cs.sc,cs.H/cs.sc);
  x.restore();return true}}})();
/* ⑧ 線香花火：上からたれる、こより（ねじった紙）の先に火の玉。火花が松葉のように枝分かれして散る
   - 一本の流れ：蕾（火の玉がふくらむ）→ 牡丹（ぱちぱち）→ 松葉（いちばん盛ん）→ 柳（細く長くたれる）→ 散り菊 → 火の玉が落ちる → 少し間をおいて次の一本
   - 火花：まっすぐ飛んで、先で3〜6本に分かれ、それがまた分かれる。重力で少したれる
   - 残像：火花は「少しずつ消える重ね塗り用の画面」に描き、目に残る光の筋を出す。さらに縮小して重ね、ぼんやりした光をつける */
const SENKO=(()=>{let acc=null,ac=null,sm=null,smc=null,parts=[],T=0,lastT=null,emitAcc=0,drop=null;
const R=Math.random,TAU=Math.PI*2;
/* 段階ごとの火花の出かた：rate=1秒あたりの数、gen=枝分かれの段数、v=速さ、life=最初の枝の長さ（秒）、g=たれ具合 */
const PH=[
 {n:'bud',d:3.5,rate:0,gen:0},
 {n:'botan',d:6.5,rate:7,gen:1,v:[110,200],life:[.10,.18],g:1.,kids:[2,4]},
 {n:'matsuba',d:18,rate:34,gen:3,v:[280,450],life:[.10,.17],g:1.,kids:[3,5]},
 {n:'yanagi',d:10,rate:12,gen:1,v:[130,230],life:[.30,.50],g:2.6,kids:[1,3]},
 {n:'chiri',d:10,rate:5,gen:1,v:[90,170],life:[.08,.15],g:1.2,kids:[2,4]},
 {n:'drop',d:2.2,rate:0,gen:0},
 {n:'dark',d:2.8,rate:0,gen:0}];
const TOT=PH.reduce((a,p)=>a+p.d,0);
function phaseAt(tt){let a=0;for(const p of PH){if(tt<a+p.d)return [p,(tt-a)/p.d];a+=p.d}return [PH[PH.length-1],1]}
const rr=(a)=>a[0]+R()*(a[1]-a[0]);
function spawn(x,y,vx,vy,life,gen,ph,sc){parts.push({x,y,vx,vy,life,age:0,gen,ph,w:1.9,heat:1})}
function emit(bx,by,ph,sc){/* 下向き〜横向きが多く、真上にはほとんど飛ばない */
  const a=(R()*2-1)*Math.PI*.82,sp=rr(ph.v)*sc*(.75+.5*R());spawn(bx,by,Math.sin(a)*sp,Math.cos(a)*sp*.9,rr(ph.life),0,ph,sc)}
function step(dt,sc){const g=230*sc;const nw=[];
  for(const p of parts){p.age+=dt;p.vy+=g*p.ph.g*dt;const dr=Math.exp(-2.2*dt);p.vx*=dr;p.vy*=dr;p.x+=p.vx*dt;p.y+=p.vy*dt;
    if(p.age>=p.life){if(p.gen<p.ph.gen){const k=Math.round(rr(p.ph.kids));const base=Math.atan2(p.vy,p.vx),sp=Math.hypot(p.vx,p.vy);
        for(let i=0;i<k;i++){const a=base+(R()*2-1)*1.8,s2=Math.max(60*sc,sp*(.55+.45*R()))*(p.ph.n==='yanagi'?.8:1);
          nw.push({x:p.x,y:p.y,vx:Math.cos(a)*s2,vy:Math.sin(a)*s2,life:p.life*(.5+.35*R()),age:0,gen:p.gen+1,ph:p.ph,w:p.gen+1===1?1.1:.85,heat:.9-p.gen*.15,burst:1})}}
      p.dead=1}}
  parts=parts.filter(p=>!p.dead).concat(nw)}
function col(h,a){/* 熱いほど黄白、冷めると橙〜赤 */
  const r=255,gg=Math.round(55+115*h),b=Math.round(10+70*Math.max(0,h-.7));return `rgba(${r},${gg},${b},${a})`}
return {draw(x,w,h,dpr,t,dt){dt=Math.min(Math.max(dt,0),.05);const sc=h/844,D=Math.min(dpr,2),W=Math.round(w*D),H=Math.round(h*D);
  if(!acc){acc=document.createElement('canvas');ac=acc.getContext('2d');sm=document.createElement('canvas');smc=sm.getContext('2d')}
  if(acc.width!==W||acc.height!==H){acc.width=W;acc.height=H;sm.width=Math.max(1,W>>2);sm.height=Math.max(1,H>>2)}
  T+=dt;if(T>=TOT){T-=TOT;parts=[];drop=null}const [ph,f]=phaseAt(T);
  /* こよりは手で持った先からたれて、ゆっくり振り子のようにゆれる */
  const px=.43*w,py=-.03*h,ang=.022*Math.sin(t*.8)+.01*Math.sin(t*2.1+1.),L=.57*h;
  let bx=px+Math.sin(ang)*L+.035*w,by=py+Math.cos(ang)*L;
  /* 火の玉の大きさ */
  let rad=.0105*h,alive=1;
  if(ph.n==='bud')rad*=Math.min(1,.25+f*1.1);else if(ph.n==='chiri')rad*=1-.25*f;else if(ph.n==='yanagi')rad*=.97;
  if(ph.n==='drop'){if(!drop)drop={y:0,v:0};drop.v+=520*sc*dt;drop.y+=drop.v*dt;by+=drop.y;rad*=.72;alive=Math.max(0,1-f*1.3)}
  if(ph.n==='dark'){alive=0}
  rad*=1+.06*Math.sin(t*31)+.04*Math.sin(t*17.3);const jx=(R()-.5)*.6,jy=(R()-.5)*.6;
  /* 火花を出す */
  if(ph.rate){const k=ph.n==='matsuba'?(.75+.25*Math.sin(t*1.7)*Math.sin(t*.63)):1;emitAcc+=ph.rate*k*dt;while(emitAcc>=1){emitAcc-=1;emit(bx,by+rad*.4,ph,sc)}}
  step(dt,sc);
  /* 残像の画面：少しずつ消してから、新しい火花を重ねる */
  ac.setTransform(1,0,0,1,0,0);ac.globalCompositeOperation='destination-out';ac.fillStyle=`rgba(0,0,0,${1-Math.exp(-dt/.085)})`;ac.fillRect(0,0,W,H);
  ac.globalCompositeOperation='lighter';ac.setTransform(D,0,0,D,0,0);ac.lineCap='round';
  for(const p of parts){const sp=Math.hypot(p.vx,p.vy);const tl=Math.min(p.age+.004,.03);const x0=p.x-p.vx*tl,y0=p.y-p.vy*tl;
    const fade=p.gen>=p.ph.gen?Math.max(0,1-Math.pow(p.age/p.life,1.6)):1;const hh=p.heat*(1-.5*p.age/p.life);
    ac.strokeStyle=col(hh,.62*fade);ac.lineWidth=p.w*(.8+.4*Math.min(1,sp/(200*sc)));ac.beginPath();ac.moveTo(x0,y0);ac.lineTo(p.x,p.y);ac.stroke();
    if(p.burst&&p.age<.016){ac.fillStyle=col(1,.55);ac.beginPath();ac.arc(x0,y0,.9,0,TAU);ac.fill()}}
  /* 画面 */
  x.save();x.fillStyle='#000';x.fillRect(0,0,w,h);
  /* こより：上は赤、なかほどで緑に変わり、火の玉の近くは焦げて赤く光る */
  const cx1=px+Math.sin(ang)*L*.55+.002*w,cy1=py+Math.cos(ang)*L*.55,cx2=px+Math.sin(ang)*L*.86+.012*w,cy2=py+Math.cos(ang)*L*.86;
  const gr=x.createLinearGradient(px,py,bx,by);gr.addColorStop(0,'#5a1410');gr.addColorStop(.35,'#9a2a1a');gr.addColorStop(.55,'#c0541e');gr.addColorStop(.66,'#5a8a26');gr.addColorStop(.84,'#2f7a2a');gr.addColorStop(.93,'#7a2a14');gr.addColorStop(.985,'#ff9a40');gr.addColorStop(1,'#ffd27a');
  if(ph.n!=='dark'){x.strokeStyle=gr;x.lineWidth=Math.max(1.2,1.7*sc);x.lineCap='round';x.beginPath();x.moveTo(px,py);x.bezierCurveTo(cx1,cy1,cx2,cy2,ph.n==='drop'?bx:bx+jx,ph.n==='drop'?by-drop.y-rad:by-rad*.6+jy);x.stroke();
    /* ねじれの細かい影 */
    x.strokeStyle='rgba(0,0,0,.35)';x.lineWidth=Math.max(.6,.8*sc);x.setLineDash([1.2,2.4]);x.stroke();x.setLineDash([])}
  /* 火の玉のまわりの明かり */
  const act=Math.min(1,parts.length/90);
  if(alive>0){const gl=x.createRadialGradient(bx,by,0,bx,by,rad*(6+4*act));gl.addColorStop(0,`rgba(255,160,70,${.22*alive})`);gl.addColorStop(.2,`rgba(255,110,40,${(.035+.04*act)*alive})`);gl.addColorStop(1,'rgba(255,90,30,0)');
    x.globalCompositeOperation='lighter';x.fillStyle=gl;x.fillRect(bx-rad*14,by-rad*14,rad*28,rad*28)}
  /* 火花（にじんだ光 → くっきりした線） */
  x.globalCompositeOperation='lighter';smc.setTransform(1,0,0,1,0,0);smc.clearRect(0,0,sm.width,sm.height);smc.drawImage(acc,0,0,sm.width,sm.height);
  x.globalAlpha=.75;x.drawImage(sm,0,0,w,h);x.globalAlpha=1;x.drawImage(acc,0,0,w,h);
  /* 火の玉：芯は黄白、ふちは橙 */
  if(alive>0){const b=x.createRadialGradient(bx+jx-rad*.25,by+jy-rad*.25,0,bx+jx,by+jy,rad*1.25);b.addColorStop(0,`rgba(255,254,245,${alive})`);b.addColorStop(.55,`rgba(255,236,180,${alive})`);b.addColorStop(.82,`rgba(255,165,75,${.9*alive})`);b.addColorStop(1,'rgba(255,100,30,0)');
    x.globalCompositeOperation='source-over';x.fillStyle=b;x.beginPath();x.arc(bx+jx,by+jy,rad*1.25,0,TAU);x.fill()}
  x.restore();return true}}})();

window.SUNRISE=SUNRISE;window.TIDE=TIDE;window.PARK=PARK;window.UFOCAT=UFOCAT;window.SENKO=SENKO;})();
