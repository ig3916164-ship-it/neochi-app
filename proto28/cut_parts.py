# 緑の背景で作った部品（flat/parts1.jpg, parts2.jpg）を1つずつ切り抜いて site/pop/pt_*.webp に書き出す
import cv2,numpy as np,os
from PIL import Image
NAMES={'parts1':['moon','wave','cloudA','cloudB'],'parts2':['bottle','towel','lantern','brush']}
for sh,names in NAMES.items():
    a=cv2.imread(f'flat/{sh}.jpg').astype(np.float32);b,g,r=a[...,0],a[...,1],a[...,2]
    key=g-np.maximum(r,b)                       # 緑の強さ
    al=1-np.clip((key-28)/70,0,1)
    m=(al>.5).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
    comps=[i for i in range(1,n) if st[i][4]>3000]
    # 上の段→下の段、左→右の順に並べる
    comps.sort(key=lambda i:(0 if cen[i][1]<470 else 1,cen[i][0]))
    assert len(comps)==len(names),(sh,len(comps))
    for i,nm in zip(comps,names):
        x,y,w,h,_=st[i];p=6;x0,y0,x1,y1=max(0,x-p),max(0,y-p),x+w+p,y+h+p
        only=cv2.dilate((lab==i).astype(np.uint8),np.ones((7,7),np.uint8))[y0:y1,x0:x1]
        c=a[y0:y1,x0:x1].copy();alc=al[y0:y1,x0:x1]*only
        alc=cv2.GaussianBlur(alc,(0,0),.8);alc=np.clip((alc-.25)/.6,0,1)   # ふちを少し内がわへ
        lim=np.maximum(c[...,2],c[...,0])+6;c[...,1]=np.minimum(c[...,1],lim)   # 緑かぶりを取る
        rgba=np.dstack([c[...,2],c[...,1],c[...,0],alc*255]).clip(0,255).astype(np.uint8)
        Image.fromarray(rgba).save(f'site/pop/pt_{nm}.webp',quality=88,method=4)
        print(nm,rgba.shape[1],rgba.shape[0],os.path.getsize(f'site/pop/pt_{nm}.webp')//1024,'KB')
