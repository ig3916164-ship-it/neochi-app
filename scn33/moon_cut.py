# 月の写真素材を、ぴったりの円に切り抜いて 768px の透明つき画像にする
import numpy as np,cv2
im=cv2.imread('gm/moon.png')[...,:3].astype(np.float32);g=im.max(2);bw=(g>26).astype(np.uint8);bw=cv2.morphologyEx(bw,cv2.MORPH_CLOSE,np.ones((15,15)))
c=max(cv2.findContours(bw,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0,:].astype(np.float64)
# 最小二乗の円（はずれを2回落とす）
P=c
for _ in range(3):
    A=np.c_[2*P,np.ones(len(P))];b=(P**2).sum(1);s=np.linalg.lstsq(A,b,rcond=None)[0];cx,cy=s[:2];R=np.sqrt(s[2]+cx*cx+cy*cy);d=abs(np.hypot(P[:,0]-cx,P[:,1]-cy)-R);P=P[d<max(1.2,2*np.median(d))]
print('中心',cx,cy,'半径',R,'ずれ',np.percentile(abs(np.hypot(c[:,0]-cx,c[:,1]-cy)-R),[50,95]))
S=768;Rr=R-1.6;yy,xx=np.mgrid[0:S,0:S].astype(np.float32);RR=.94;u=((xx+.5)/S*2-1)/RR;v=((yy+.5)/S*2-1)/RR
o=cv2.remap(im,(cx+u*Rr).astype(np.float32),(cy+v*Rr).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
r=np.sqrt(u*u+v*v);a=np.clip((1-r)*S*RR/2/1.2,0,1)
# ふちは円の内側の色で埋める（黒いふちが出ないように）
k=np.minimum(1,.985/np.maximum(r,1e-6));e=cv2.remap(im,(cx+u*k*Rr).astype(np.float32),(cy+v*k*Rr).astype(np.float32),cv2.INTER_CUBIC);o=np.where((r>.985)[...,None],e,o)
# 見せてもらった写真に寄せて、少し明るく・ほんのりあたたかく
o=np.clip(o/255.,0,1);o=o**1.02;o=o*np.array([.935,.99,1.04],np.float32);o=np.clip(o*1.10,0,1)
im=np.dstack([o,a]);im=(im*255).astype(np.uint8);cv2.imwrite('out/moon.webp',im,[cv2.IMWRITE_WEBP_QUALITY,88])
b=np.zeros((620,1100,3),np.float32)+np.array([18,10,8]);x=10
for s in(600,260,130):
    t=cv2.resize(im,(s,s),interpolation=cv2.INTER_AREA).astype(np.float32);A=t[...,3:]/255;b[10:10+s,x:x+s]=b[10:10+s,x:x+s]*(1-A)+t[...,:3]*A;x+=s+20
cv2.imwrite('out/moon_view.jpg',b.astype(np.uint8))
