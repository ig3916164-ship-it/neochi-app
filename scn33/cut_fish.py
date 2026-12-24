# 緑の背景の魚の写真を1匹ずつ切り抜き、背すじをまっすぐ・同じ大きさの帯（頭が上）にそろえて1枚にまとめる
import numpy as np,cv2,sys,json
def key(im):
    """緑の背景→透け具合。ひれの半透明も残し、緑のかぶりを取る"""
    im=im.astype(np.float32)/255.;b,g,r=im[...,0],im[...,1],im[...,2]
    bg=np.median(np.concatenate([im[:12].reshape(-1,3),im[-12:].reshape(-1,3)]),0)
    # 緑の強さ：g-max(r,b)。背景で1、魚で0
    gd=(g-np.maximum(r,b))/(bg[1]-max(bg[0],bg[2]));a=1-np.clip((gd-.04)/.80,0,1)
    a=np.clip(a,0,1);A=np.maximum(a,1e-3)[...,None];fg=(im-bg*(1-A))/A;fg=np.clip(fg,0,1)
    m=np.maximum(fg[...,0],fg[...,2]);fg[...,1]=np.minimum(fg[...,1],m)
    # 半透明のひれに残る青緑のかぶり（色相150〜200度）だけを、ほぼ白に戻す。浅黄の青（210度〜）や目の青は残す
    hsv=cv2.cvtColor(fg.astype(np.float32),cv2.COLOR_BGR2HSV);H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
    k=np.clip((H-140)/12,0,1)*np.clip((204-H)/8,0,1)*np.clip(S/.05,0,1);k=cv2.GaussianBlur(k,(0,0),.8);neu=V[...,None]*np.array([.93,.96,.985],np.float32);fg=fg*(1-k[...,None])+neu*k[...,None]
    # 黄色・オレンジの魚の縁に残る黄緑：色相60〜140度は赤みへ戻す
    hsv=cv2.cvtColor(fg.astype(np.float32),cv2.COLOR_BGR2HSV);H=hsv[...,0];k=np.clip((H-52)/10,0,1)*np.clip((146-H)/6,0,1)*np.clip((hsv[...,1]-.16)/.1,0,1);fg[...,1]=fg[...,1]*(1-k)+np.minimum(fg[...,1],fg[...,2]*.82)*k
    return fg,a
def fishes(path,n):
    im=cv2.imread(path)[...,:3];fg,a=key(im);bw=(a>.35).astype(np.uint8);k,lb,st,ce=cv2.connectedComponentsWithStats(bw)
    I=sorted(sorted(range(1,k),key=lambda i:-st[i,4])[:n],key=lambda i:st[i,0]);out=[]
    for i in I:
        x,y,w,h,_=st[i];p=6;x0,y0,x1,y1=max(0,x-p),max(0,y-p),min(im.shape[1],x+w+p),min(im.shape[0],y+h+p)
        near=cv2.dilate((lb[y0:y1,x0:x1]==i).astype(np.uint8),np.ones((9,9)));out.append((fg[y0:y1,x0:x1],a[y0:y1,x0:x1]*near))
    return out
def bleed(rgb,a,it=24):
    """透明なところの色を、となりの色で埋める（縮小したとき縁が黒くならないように）"""
    w=(a>.5).astype(np.float32);c=rgb*w[...,None]
    for _ in range(it):
        cw=cv2.blur(w,(5,5));cc=cv2.blur(c,(5,5));f=(w<.5)&(cw>1e-4);c[f]=(cc/np.maximum(cw,1e-6)[...,None])[f];w[f]=1
    return c
def atlas(srcs,W,H,out,pad=8):
    F=[f for p,n in srcs for f in fishes(p,n)];at=np.zeros((H,W*len(F),4),np.float32);meta=[]
    for k,(rgb,a) in enumerate(F):
        h,w=a.shape;s=min((H-2*pad)/h,(W-2*pad)/w);nh,nw=int(h*s),int(w*s);c=cv2.resize(bleed(rgb,a),(nw,nh),interpolation=cv2.INTER_AREA);A=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA)
        # 体のまん中（背すじ）を帯のまん中へ
        ys=np.arange(int(nh*.1),int(nh*.6));row=A[ys]>.9;cx=np.median([np.mean(np.flatnonzero(r)) for r in row if r.any()]);ox=int(round(W/2-cx));oy=(H-nh)//2
        x0=max(0,ox);x1=min(W,ox+nw);at[oy:oy+nh,k*W+x0:k*W+x1,:3]=c[:,x0-ox:x1-ox];at[oy:oy+nh,k*W+x0:k*W+x1,3]=A[:,x0-ox:x1-ox];meta.append([round(oy/H,4),round((oy+nh)/H,4),round(nw/nh,3)])
        # 帯のすきまも色で埋める
        t=at[:,k*W:(k+1)*W];t[...,:3]=bleed(t[...,:3],t[...,3],60)
    im=(np.clip(at,0,1)*255).astype(np.uint8);cv2.imwrite(out+'.png',im);cv2.imwrite(out+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,88]);json.dump(meta,open(out+'.json','w'));return im,meta
if __name__=='__main__':
    im,m=atlas([('gm/koi1.png',4),('gm/koi2.png',4)],256,640,'out/koi');print(im.shape,m)
    A=im[...,3:]/255.;b=np.full(im.shape[:2]+(3,),0,np.float32);yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]];b[:]=np.where(((yy//24+xx//24)%2)[...,None],70,30);b=b*(1-A)+im[...,:3]*A;cv2.imwrite('out/koi_view.jpg',b.astype(np.uint8))
