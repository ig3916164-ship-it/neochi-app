# リアル寄りの月の表面を計算で描く（写真・素材は使わない）。海＝にじんだ暗い模様、クレーター＋光条、ふちはうっすら暗く
import numpy as np,cv2
N=720;S=360;rng=np.random.default_rng(12);yy,xx=np.mgrid[0:N,0:N].astype(np.float32);u=(xx-N/2+.5)/(N/2);v=(yy-N/2+.5)/(N/2);r=np.sqrt(u*u+v*v)
def fbm(seed,base,oc=6):
    g=np.random.default_rng(seed);o=np.zeros((N,N),np.float32);a=1;t=0
    for i in range(oc):
        k=base*2**i
        if k>N:break
        o+=a*cv2.resize(g.standard_normal((k+3,k+3)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);t+=a;a*=.55
    return o/t
wx,wy=fbm(1,4)*.10,fbm(2,4)*.10;U,V=u+wx,v+wy
# 海：自分で置いた楕円（左上に大きな海、右に連なる小さめの海、左に広がる浅い海）
M=np.zeros((N,N),np.float32)
for cx,cy,a,b,s in [(-.28,-.42,.30,.24,1),(.16,-.36,.19,.17,.95),(.40,-.16,.23,.18,1),(.62,-.32,.12,.10,.85),(.56,.10,.17,.13,.7),(.40,.20,.12,.13,.65),(-.58,-.08,.26,.40,.72),(-.30,.24,.22,.16,.62),(-.08,-.60,.42,.06,.5),(-.02,-.06,.16,.10,.45)]:
    d=((U-cx)/a)**2+((V-cy)/b)**2;M=np.maximum(M,s/(1+np.exp((np.sqrt(d)-1)*7)))
M*=.82+.42*fbm(3,10);H=.86+.055*fbm(4,14)+.03*fbm(5,60,3)
L=H-.27*np.clip(M,0,1.1)
def crater(cx,cy,R,d):
    global L
    q=np.sqrt((u-cx)**2+(v-cy)**2)/R;rim=np.exp(-((q-1)/.18)**2);bowl=np.exp(-(q/.75)**4);lit=((u-cx)*-.7+(v-cy)*-.7)/(R*np.maximum(q,.2))
    L+=d*(.55*rim-.45*bowl+.35*rim*lit)
for _ in range(230):
    a=rng.uniform(0,2*np.pi);q=np.sqrt(rng.uniform(0,.9));cx,cy=q*np.cos(a),q*np.sin(a);R=.010+.03*rng.random()**4;m=M[int((cy+1)*N/2),int((cx+1)*N/2)];crater(cx,cy,R,.07*(1-.6*min(m,1)))
for cx,cy,R,d,ray in [(-.12,.70,.052,.16,1),(-.34,-.12,.036,.15,.5),(-.62,-.22,.022,.15,.35),(.72,-.52,.02,.12,.25)]:
    crater(cx,cy,R,d);q=np.sqrt((u-cx)**2+(v-cy)**2);th=np.arctan2(v-cy,u-cx);g=sum(np.cos(th*k+p)*w for k,p,w in[(7,1,.5),(13,2,.35),(23,.5,.25)]);L+=ray*.11*np.clip(g,0,1)*np.exp(-q/.34)*(q>R)
L=np.clip(L*(1-.16*np.clip(r,0,1)**5),0,1)
c0,c1=np.array([166,140,112],np.float32),np.array([255,247,224],np.float32);t=np.clip((L-.44)/.44,0,1)[...,None];rgb=c0+(c1-c0)*t
al=np.clip((1-r)*N/2,0,1)*255;im=np.dstack([rgb[...,::-1],al]).clip(0,255).astype(np.uint8);im=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA)
cv2.imwrite('site/moon.png',im);cv2.imwrite('site/moon.webp',im,[cv2.IMWRITE_WEBP_QUALITY,86])
b=np.full((S+40,S+240,3),(42,24,20),np.uint8).astype(np.float32);A=im[...,3:]/255.;b[20:20+S,20:20+S]=b[20:20+S,20:20+S]*(1-A)+im[...,:3]*A
for k,(sz,y) in enumerate([(120,40),(80,200),(40,310)]):
    s=cv2.resize(im,(sz,sz),interpolation=cv2.INTER_AREA);A=s[...,3:]/255.;b[y:y+sz,S+60:S+60+sz]=b[y:y+sz,S+60:S+60+sz]*(1-A)+s[...,:3]*A
cv2.imwrite('/tmp/t31/moon.png',b.astype(np.uint8))
