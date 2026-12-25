# 雲の「高さ」の絵（くり返しても継ぎ目なし・計算で作る）→ sc3/cloudH.webp
#   赤＝もこもこした雲のこぶ（大小のこぶを重ねる。こぶのあいだは谷）  緑＝こまかいでこぼこ  青＝ちぎれ雲の高さ（0＝雲のない所。下が見える）
import numpy as np,cv2
from PIL import Image
N=1024;rs=np.random.RandomState(20261225)
def vnoise(n,seed):   # n×n の乱数を、端がつながるように N×N へなめらかに拡大
    r=np.random.RandomState(seed).rand(n,n).astype(np.float32);r=np.tile(r,(3,3));b=cv2.resize(r,(N*3,N*3),interpolation=cv2.INTER_CUBIC);return b[N:2*N,N:2*N]
def fbm(n0,oct,seed,gain=.5):
    s=np.zeros((N,N),np.float32);a=1.;tot=0
    for o in range(oct):s+=a*vnoise(n0*2**o,seed+o*7);tot+=a;a*=gain
    return s/tot
def domes(n,seed,jit=.9):   # n×n のます目に1つずつ中心を置き、いちばん近い中心までの近さ＝こぶ
    r=np.random.RandomState(seed);pts=[];cs=N/n
    for i in range(n):
        for j in range(n):pts.append(((j+.5+(r.rand()-.5)*jit)*cs,(i+.5+(r.rand()-.5)*jit)*cs,.75+r.rand()*.5))
    big=np.full((N*3,N*3),255,np.uint8)
    for x,y,_ in pts:
        for dx in(0,N,2*N):
            for dy in(0,N,2*N):big[int(y+dy)%(3*N),int(x+dx)%(3*N)]=0
    d=cv2.distanceTransform(big,cv2.DIST_L2,5)[N:2*N,N:2*N]/cs     # 0（中心）〜約0.7（境目）
    return np.clip(1-d/.78,0,1)
# ゆがませてから、こぶを作る（まん丸が並ぶと作りものに見えるので）
def warp(a,amt,seed):
    wx=(fbm(4,3,seed)-.5)*amt*N;wy=(fbm(4,3,seed+50)-.5)*amt*N;yy,xx=np.mgrid[0:N,0:N].astype(np.float32);return cv2.remap(a,(xx+wx)%N,(yy+wy)%N,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
d1=warp(domes(5,1),.10,11);d2=warp(domes(11,2),.06,12);d3=warp(domes(23,3),.03,13)
puff=lambda d:np.sqrt(np.clip(d,0,1))                     # 丸い頭、せまい谷
big=fbm(3,3,21)
R=(.50*puff(d1)+.30*puff(d2)*(.55+.45*puff(d1))+.20*puff(d3))*(.72+.5*big)
R=(R-R.min())/(R.max()-R.min());R=np.clip((R-.08)/.86,0,1)
G=fbm(24,4,31,.55);G=(G-G.min())/(G.max()-G.min())
cv=.6*fbm(10,3,41,.5)+.4*fbm(4,2,43,.5);cv=(cv-np.percentile(cv,56))/(np.percentile(cv,99.5)-np.percentile(cv,56));heap=np.sqrt(np.clip(cv,0,1))   # 雲のかたまり（およそ4割）
pb=.45*puff(d1)+.35*puff(d2)+.20*puff(d3);B=np.clip(heap*(.50+.50*pb)-.06,0,1)/.94;B=B/B.max();B=B*(2-B);print('ちぎれ雲：雲のある割合',float((B>.02).mean()),'高さの平均',float(B[B>.02].mean()))
Image.fromarray((np.dstack([R,G,B])*255).astype(np.uint8)).save('sc3/cloudH.webp',quality=93,method=6)
Image.fromarray((np.hstack([R,G,B])*255).astype(np.uint8)).resize((1152,384)).save('/tmp/cloudH.png');print('ok',R.mean(),R.std())
