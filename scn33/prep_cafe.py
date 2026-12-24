# 雨のカフェ：窓に描きこまれている止まった雨粒を消した下絵と、窓の形のマスクを作る。ろうそくの描かれた炎も消す（どちらも動くものに置きかえるため）
import numpy as np,cv2
W='/home/claude/neochi-app/www/scn/'
im=cv2.imread(W+'lp_cafe.webp')[...,:3];m=cv2.imread(W+'lp_cafe_m.png',-1)[...,3].astype(np.float32)/255.;h,w=m.shape;print(im.shape)
mm=(m>.5).astype(np.uint8);core=cv2.erode(mm,np.ones((3,3)))
# 窓の中：外の色（窓枠）が混ざらないよう、まず窓の色で外側を埋めてから、細い線と粒を消す
def fill(c,mask,it=60):
    c=c.astype(np.float32).copy();k=mask.astype(np.float32);c*=k[...,None]
    for _ in range(it):
        kw=cv2.blur(k,(9,9));cc=cv2.blur(c,(9,9));f=(k<.5)&(kw>1e-4);c[f]=(cc/np.maximum(kw,1e-6)[...,None])[f];k[f]=1
    return c
f=fill(im,core);u=np.clip(f,0,255).astype(np.uint8)
a=cv2.medianBlur(u,11);a=cv2.medianBlur(a,9)
# 縦の細いすじは、横向きの中央値で消す
def hmed(x,r):
    s=np.stack([np.roll(x,d,1) for d in range(-r,r+1)],0);return np.median(s,0).astype(np.uint8)
a=hmed(a,6);a=cv2.GaussianBlur(a,(0,0),2.2).astype(np.float32)
# 玉ボケの明るい所は、元の絵の輪郭を少し戻す
b=cv2.GaussianBlur(cv2.medianBlur(u,7),(0,0),1.2).astype(np.float32);L=b.max(2);k=np.clip((L-150)/70,0,1);k=cv2.GaussianBlur(k,(0,0),3)[...,None];win=a*(1-k)+b*k
ma=cv2.GaussianBlur(m,(0,0),.8)[...,None];o=im*(1-ma)+win*ma
# ろうそくの炎（元の絵の中心 569.7,885）を消す：まわりの色でなじませる
cx,cy=570,885;mk=np.zeros((h,w),np.uint8);cv2.ellipse(mk,(cx,cy),(7,15),0,0,360,255,-1);o8=np.clip(o,0,255).astype(np.uint8);q=cv2.inpaint(o8,mk,5,cv2.INPAINT_TELEA);q=np.where(cv2.GaussianBlur(mk,(0,0),2)[...,None]>4,cv2.GaussianBlur(q,(0,0),1.6),q)
cv2.imwrite('sc3/cafe.webp',q,[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite('sc3/cafe_m.webp',(np.clip(m,0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
v=np.hstack([im[60:660,40:740],q[60:660,40:740]]);cv2.imwrite('/tmp/cw.jpg',v);c=np.hstack([im[840:940,520:640],q[840:940,520:640]]);cv2.imwrite('/tmp/cc.jpg',cv2.resize(c,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
import os;print(os.path.getsize('sc3/cafe.webp')//1024,'KB',os.path.getsize('sc3/cafe_m.webp')//1024,'KB')
