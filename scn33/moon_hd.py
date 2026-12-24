# けしき用の大きな月（ホームの「6 最初の背景・リアルな月」と同じ海の並び・同じ色みで、4倍の細かさに描き直す。写真・素材は使わない）
import numpy as np,cv2
N=2048;S=1024;rng=np.random.default_rng(12);yy,xx=np.mgrid[0:N,0:N].astype(np.float32);u=(xx-N/2+.5)/(N/2);v=(yy-N/2+.5)/(N/2);r=np.sqrt(u*u+v*v)
z=np.sqrt(np.clip(1-r*r,0,1))
def fbm(seed,base,oc=7,g_=.55):
    g=np.random.default_rng(seed);o=np.zeros((N,N),np.float32);a=1;t=0
    for i in range(oc):
        k=base*2**i
        if k>N:break
        o+=a*cv2.resize(g.standard_normal((k+3,k+3)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);t+=a;a*=g_
    return o/t
wx,wy=fbm(1,4)*.10,fbm(2,4)*.10;wx+=fbm(21,24,5)*.028;wy+=fbm(22,24,5)*.028;U,V=u+wx,v+wy
M=np.zeros((N,N),np.float32)
for cx,cy,a,b,s in [(-.28,-.42,.30,.24,1),(.16,-.36,.19,.17,.95),(.40,-.16,.23,.18,1),(.62,-.32,.12,.10,.85),(.56,.10,.17,.13,.7),(.40,.20,.12,.13,.65),(-.58,-.08,.26,.40,.72),(-.30,.24,.22,.16,.62),(-.08,-.60,.42,.06,.5),(-.02,-.06,.16,.10,.45)]:
    d=((U-cx)/a)**2+((V-cy)/b)**2;M=np.maximum(M,s/(1+np.exp((np.sqrt(d)-1)*8.5)))
M*=.84+.36*fbm(3,10);M=np.clip(M,0,1.1)
# 高地はでこぼこ（明るい）、海はなめらか（暗い）。起伏を先に作り、左上からの光で陰影をつける
HT=np.zeros((N,N),np.float32);AL=np.zeros((N,N),np.float32)
def crater(cx,cy,R,dep,bright=0):
    x0,x1=int((cx-R*2.6+1)*N/2),int((cx+R*2.6+1)*N/2)+1;y0,y1=int((cy-R*2.6+1)*N/2),int((cy+R*2.6+1)*N/2)+1;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,N),min(y1,N)
    if x1-x0<3 or y1-y0<3:return
    sl=np.s_[y0:y1,x0:x1];uu,vv=u[sl]-cx,v[sl]-cy;zz=max(.25,np.sqrt(max(0,1-cx*cx-cy*cy)));rr=np.hypot(cx,cy)+1e-6;er=(uu*cx+vv*cy)/rr;et=(-uu*cy+vv*cx)/rr
    q=np.sqrt((er/zz)**2+et**2)/R;q=q*(1+.05*np.sin(np.arctan2(et,er)*5+cx*40)+.03*np.sin(np.arctan2(et,er)*9+cy*60))
    bowl=np.where(q<1,(q*q-1)*1.0,0);rim=np.exp(-((q-1)/.17)**2)*.42;ej=np.exp(-np.clip(q-1,0,9)/.55)*.12*(q>1);pk=np.exp(-(q/.13)**2)*.5*(R>.026)
    HT[sl]+=dep*R*(np.maximum(bowl,-.62)+rim+ej+pk)
    if bright:AL[sl]+=bright*np.exp(-np.clip(q-.6,0,9)/.5)
hl=1-np.clip(M,0,1)
n=0
while n<2600:
    a=rng.uniform(0,2*np.pi);q=np.sqrt(rng.uniform(0,.985));cx,cy=q*np.cos(a),q*np.sin(a);h=hl[int((cy+1)*N/2),int((cx+1)*N/2)]
    if rng.random()>.10+.90*h**1.5:continue
    R=.0035*(1-rng.random()*.97)**(-1/1.75);R=min(R,.062);crater(cx,cy,R,rng.uniform(.5,1.0)*(.55 if R>.03 else 1));n+=1
RAY=[(-.12,.70,.047,1.0,1,.42),(-.34,-.12,.034,.9,.55,.2),(-.62,-.22,.018,.9,.42,.15),(.72,-.52,.016,.9,.3,.13),(-.50,-.40,.013,.9,.35,.10),(.30,.46,.012,.9,.2,.10),(.12,.30,.02,.9,.12,.08),(-.44,.52,.03,.7,0,0),(.02,.44,.038,.6,0,0),(-.18,.56,.044,.55,0,0),(.24,.62,.036,.6,0,0)]
rays=np.zeros((N,N),np.float32);RN=fbm(31,40,5)
for cx,cy,R,d,ray,ln in RAY:
    crater(cx,cy,R,d,.05 if ray else 0)
    if not ray:continue
    q=np.sqrt((u-cx)**2+(v-cy)**2);th=np.arctan2(v-cy,u-cx);g_=np.random.default_rng(int(abs(cx*1000)));f=np.zeros_like(q)
    for k in range(26):
        t0=g_.uniform(-np.pi,np.pi);w=g_.uniform(.012,.05);L=ln*g_.uniform(.5,1.8);dt=np.arctan2(np.sin(th-t0),np.cos(th-t0));f+=np.exp(-(dt/w)**2)*np.exp(-q/L)*g_.uniform(.4,1)
    rays+=ray*(np.clip(f,0,1.2)*(.75+.8*RN)+.55*np.exp(-q/(R*2.2)))*(q>R*.9)
# 高地の細かい起伏・海のしわ
HT+=fbm(5,48,6)*.0040*hl+fbm(6,20,6)*.0045*hl+fbm(7,30,5)*.0010
gx=np.gradient(HT,2/N,axis=1);gy=np.gradient(HT,2/N,axis=0)
lx,ly=-.62,-.60;sh=(gx*lx+gy*ly)*-1   # 左上から照らす：左上を向いた斜面が明るい
sh=np.tanh(sh*1.7)*.5
H=.855+.040*fbm(4,14)+.030*fbm(8,60,5)+.05*np.clip(fbm(9,6,4),-1,1)
L=H-.285*M+.055*M*fbm(10,18,5)
L+=sh*(.17*hl+.10)+AL+.13*np.clip(rays,0,1.1)*(.55+.45*M)
L=np.clip(L*(1-.13*np.clip(r,0,1)**6),0,1)
c0,c1=np.array([150,128,106],np.float32),np.array([255,248,228],np.float32);t=np.clip((L-.42)/.50,0,1.06)[...,None];rgb=c0+(c1-c0)*t
rgb*=np.array([1.0,1.0,1.0],np.float32)+((M*.05)[...,None])*np.array([-.3,0,.6],np.float32)
al=np.clip((1-r)*N/2/1.4,0,1)*255;im=np.dstack([rgb[...,::-1],al]).clip(0,255).astype(np.uint8);im=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA)
cv2.imwrite('out/moon_hd.png',im);b=np.full((S,S,3),(18,10,8),np.uint8).astype(np.float32);A=im[...,3:]/255.;b=b*(1-A)+im[...,:3]*A
c=np.zeros((620,1240,3),np.float32)+np.array([18,10,8],np.float32);c[10:610,10:610]=cv2.resize(b,(600,600),interpolation=cv2.INTER_AREA);x=640
for s in(260,150,90,40):
    c[40:40+s,x:x+s]=cv2.resize(b,(s,s),interpolation=cv2.INTER_AREA);x+=s+14
o=cv2.imread('/home/claude/neochi-app/www/img/moon.webp',-1);A=o[...,3:]/255.;o=o[...,:3]*A+np.array([18,10,8])*(1-A);c[330:590,640:900]=cv2.resize(o.astype(np.float32),(260,260),interpolation=cv2.INTER_AREA)
cv2.imwrite('out/moon_view.png',c.astype(np.uint8))
