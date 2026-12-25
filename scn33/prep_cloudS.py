# 夜の街の上を流れる雲の「高さ」の絵（くり返しても継ぎ目なし・計算で作る）→ sc3/cloudS.webp   （12/25 23:30「夜⑤夜景に雲を足して」）
#   赤＝雲の多い所・少ない所の大きなむら   緑＝こまかいでこぼこ   青＝雲の高さ（0＝雲のない所。ふちは、ちぎれてギザギザ。上は、もこもこ）
# cloudH の青（ちぎれ雲）は、ふちが丸くて「かたまり」に見えたので、ふちが細かくちぎれる形で作りなおした。cloudH はそのまま（前の案が変わらないように）
import numpy as np,cv2
from PIL import Image
N=1024
def vnoise(n,seed):
    r=np.random.RandomState(seed).rand(n,n).astype(np.float32);r=np.tile(r,(3,3));b=cv2.resize(r,(N*3,N*3),interpolation=cv2.INTER_CUBIC);return b[N:2*N,N:2*N]
def fbm(n0,oct,seed,gain=.5):
    s=np.zeros((N,N),np.float32);a=1.;tot=0
    for o in range(oct):s+=a*vnoise(n0*2**o,seed+o*7);tot+=a;a*=gain
    return s/tot
def domes(n,seed,jit=.9):
    r=np.random.RandomState(seed);cs=N/n;big=np.full((N*3,N*3),255,np.uint8)
    for i in range(n):
        for j in range(n):
            x=(j+.5+(r.rand()-.5)*jit)*cs;y=(i+.5+(r.rand()-.5)*jit)*cs
            for dx in(0,N,2*N):
                for dy in(0,N,2*N):big[int(y+dy)%(3*N),int(x+dx)%(3*N)]=0
    d=cv2.distanceTransform(big,cv2.DIST_L2,5)[N:2*N,N:2*N]/cs;return np.clip(1-d/.78,0,1)
def warp(a,amt,seed,n0=4):
    wx=(fbm(n0,3,seed)-.5)*amt*N;wy=(fbm(n0,3,seed+50)-.5)*amt*N;yy,xx=np.mgrid[0:N,0:N].astype(np.float32);return cv2.remap(a,(xx+wx)%N,(yy+wy)%N,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
nz=lambda a:(a-a.min())/(a.max()-a.min())
pc=lambda a,p:float(np.percentile(a,p))
puff=lambda d:np.sqrt(np.clip(d,0,1))
G=nz(fbm(24,4,31,.55))
# 雲のある所：細かいところまでギザギザな むら（5段）を、さらにゆがませる → ふちがちぎれた形
cv=.50*fbm(7,6,141,.56)+.30*fbm(3,3,143,.5)+.20*fbm(14,4,147,.6);cv=warp(warp(cv,.05,151),.018,157,16)
t=(cv-pc(cv,68))/(pc(cv,99.7)-pc(cv,68));heap=np.clip(t,0,1)**.8      # 雲のある所は3割ほど。ふちは、うすく広がる（急に立ち上がらない）
d2=warp(domes(13,202),.05,212);d3=warp(domes(29,203),.025,213)
lump=.50*puff(d2)+.30*puff(d3)+.20*G
B=np.clip(heap*(.50+.50*lump),0,1);B=B/B.max();B=B*(1.6-.6*B)
R=nz(cv2.GaussianBlur(np.tile(.6*fbm(2,2,171,.5)+.4*fbm(4,2,173,.5),(3,3)),(0,0),18)[N:2*N,N:2*N])
print('雲のある割合',round(float((B>.03).mean()),3),'高さの平均',round(float(B[B>.03].mean()),3),'赤（大きなむら）の分位',np.percentile(R,[10,30,50,70,90]).round(2))
Image.fromarray((np.dstack([R,G,B])*255).astype(np.uint8)).save('sc3/cloudS.webp',quality=93,method=6)
Image.fromarray((np.hstack([R,G,B])*255).astype(np.uint8)).resize((1536,512)).save('/tmp/cloudS.png')
import os;print('ok',os.path.getsize('sc3/cloudS.webp')//1024,'KB')
