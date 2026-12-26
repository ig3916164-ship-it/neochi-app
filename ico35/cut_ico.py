# アイコン用の部品シート（緑の背景・2列×4段）を1つずつ切りぬく： python3 cut_ico.py シート名 名前1,名前2,…（上から、左→右）
# 雨つぶなど、はなれた小さい紙も、近くの絵とまとめて1つにする。出力：parts/名前.webp（透明つき、正方形にそろえる）
import sys,cv2,numpy as np,os
from PIL import Image
def cut(sh,names,merge=41,minarea=2500):
    a=cv2.imread(f'sheets/{sh}.png').astype(np.float32);b,g,r=a[...,0],a[...,1],a[...,2]
    key=g-np.maximum(r,b);al=1-np.clip((key-28)/70,0,1)
    m=(al>.5).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    mm=cv2.dilate(m,np.ones((merge,merge),np.uint8));n,lab,st,cen=cv2.connectedComponentsWithStats(mm,8)
    comps=[i for i in range(1,n) if (m*(lab==i)).sum()>minarea];comps.sort(key=lambda i:cen[i][1]);rows=[]
    for i in comps:
        if rows and abs(cen[i][1]-np.mean([cen[j][1] for j in rows[-1]]))<120:rows[-1].append(i)
        else:rows.append([i])
    order=[i for rw in rows for i in sorted(rw,key=lambda i:cen[i][0])]
    if len(order)!=len(names):print('数が合わない',sh,len(order),len(names),[(int(cen[i][0]),int(cen[i][1]),int(st[i][2]),int(st[i][3])) for i in order]);return False
    os.makedirs('parts',exist_ok=True)
    for i,nm in zip(order,names):
        only=(lab==i).astype(np.float32);alc=al*only;alc=cv2.GaussianBlur(alc,(0,0),.8);alc=np.clip((alc-.25)/.6,0,1)
        ys,xs=np.where(alc>.05);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;c=a[y0:y1,x0:x1].copy();alc=alc[y0:y1,x0:x1]
        lim=np.maximum(c[...,2],c[...,0])+6;c[...,1]=np.minimum(c[...,1],lim)                       # 緑のにじみを消す
        rgba=np.dstack([c[...,2],c[...,1],c[...,0],alc*255]).clip(0,255).astype(np.uint8);h,w=rgba.shape[:2];S=max(h,w);sq=np.zeros((S,S,4),np.uint8);sq[...,:3]=rgba[...,:3].reshape(-1,3)[alc.reshape(-1)>.5].mean(0).astype(np.uint8)
        oy,ox=(S-h)//2,(S-w)//2;sq[oy:oy+h,ox:ox+w]=rgba;im=Image.fromarray(sq).resize((256,256),Image.LANCZOS);im.save(f'parts/{nm}.webp',quality=90,method=5,exact=True)
        print(nm,w,h,os.path.getsize(f'parts/{nm}.webp')//1024,'KB')
    return True
if __name__=='__main__':cut(sys.argv[1],sys.argv[2].split(','))
