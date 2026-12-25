# 緑の背景の部品シートを1つずつ切り抜く： python3 b8/cut.py シート名 名前1,名前2,…（上の段→下の段、左→右の順）
# 出力：b8/parts/名前.webp（透明つき）。数が合わないときは止まって、見つけた部品の位置を出す
import sys,cv2,numpy as np,os
from PIL import Image
def cut(sh,names,merge=17,minarea=1500):
    a=cv2.imread(f'b8/sheets/{sh}.png').astype(np.float32);b,g,r=a[...,0],a[...,1],a[...,2]
    key=g-np.maximum(r,b);al=1-np.clip((key-28)/70,0,1)
    m=(al>.5).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    mm=cv2.dilate(m,np.ones((merge,merge),np.uint8))          # 近い破片（湯気・小物）を同じ部品にまとめる
    n,lab,st,cen=cv2.connectedComponentsWithStats(mm,8)
    comps=[i for i in range(1,n) if (m*(lab==i)).sum()>minarea]
    comps.sort(key=lambda i:cen[i][1]);rows=[];
    for i in comps:
        if rows and abs(cen[i][1]-np.mean([cen[j][1] for j in rows[-1]]))<110:rows[-1].append(i)
        else:rows.append([i])
    order=[i for rw in rows for i in sorted(rw,key=lambda i:cen[i][0])]
    if len(order)!=len(names):
        print('数が合わない',sh,len(order),len(names),[(int(cen[i][0]),int(cen[i][1]),int(st[i][2]),int(st[i][3])) for i in order]);return False
    for i,nm in zip(order,names):
        x,y,w,h,_=st[i];p=4;x0,y0,x1,y1=max(0,x-p),max(0,y-p),min(756,x+w+p),min(1344,y+h+p)
        only=(lab==i).astype(np.float32)[y0:y1,x0:x1]
        c=a[y0:y1,x0:x1].copy();alc=al[y0:y1,x0:x1]*only
        alc=cv2.GaussianBlur(alc,(0,0),.8);alc=np.clip((alc-.25)/.6,0,1)
        lim=np.maximum(c[...,2],c[...,0])+6;c[...,1]=np.minimum(c[...,1],lim)
        ys,xs=np.where(alc>.05);c=c[ys.min():ys.max()+1,xs.min():xs.max()+1];alc=alc[ys.min():ys.max()+1,xs.min():xs.max()+1]
        rgba=np.dstack([c[...,2],c[...,1],c[...,0],alc*255]).clip(0,255).astype(np.uint8)
        Image.fromarray(rgba).save(f'b8/parts/{nm}.webp',quality=90,method=5,exact=True)
        print(nm,rgba.shape[1],rgba.shape[0],os.path.getsize(f'b8/parts/{nm}.webp')//1024,'KB')
    return True
if __name__=='__main__':cut(sys.argv[1],sys.argv[2].split(','))
