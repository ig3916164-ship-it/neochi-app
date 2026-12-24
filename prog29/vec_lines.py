# 一筆書き（黒地に白い線の画像）を、羊と同じ「白くぬった形」のSVGにする。線は少し太らせて、カード上で羊の線と同じくらいの太さに
import cv2,numpy as np,sys
from skimage import measure
APP='/home/claude/neochi-app/www/img/pg'
def vec(src,dst,T=2.5,VW=200,VH=150,pad=6):
    g=cv2.imread(src,0)[:,:864]
    g=cv2.resize(g,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    m=(g>70).astype(np.uint8)*255
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    for i in range(1,n):
        if st[i][4]<200:m[lab==i]=0            # ごみを消す
    ys,xs=np.where(m>0);k0=min((VW-2*pad)/(xs.max()-xs.min()),(VH-2*pad)/(ys.max()-ys.min()));gk=max(1,int(round(T/k0-9)))  # 仕上がりの線の太さがT（200x150の中で）になるよう太らせる
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(gk,gk)))
    f=cv2.GaussianBlur(m.astype(np.float32),(0,0),3.2)
    ys,xs=np.where(f>127);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    k=min((VW-2*pad)/(x1-x0),(VH-2*pad)/(y1-y0));ox=(VW-(x1-x0)*k)/2-x0*k;oy=(VH-(y1-y0)*k)/2-y0*k
    d=[]
    for c in measure.find_contours(f,127):
        c=measure.approximate_polygon(c,1.6)
        if len(c)<4:continue
        d.append('M'+'L'.join(f'{x*k+ox:.2f} {y*k+oy:.2f}' for y,x in c[:-1])+'Z')
    open(dst,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}"><path fill="#fff" fill-rule="evenodd" d="{"".join(d)}"/></svg>')
    import os;print(dst.split('/')[-1],len(d),'paths',os.path.getsize(dst)//1024,'KB','line≈%.2f units'%((9+gk)*k))
for n in ['story','medi','ono','noise']:vec(f'full/ln_{n}.jpg',f'{APP}/{n}_line.svg')
# 背景：上の 1152x648 を切り出して保存
for n in ['story','medi','ono','noise']:
    a=cv2.imread(f'full/bg_{n}.jpg')[:648];cv2.imwrite(f'{APP}/bg_{n}.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,86]);print(n,a.shape)
