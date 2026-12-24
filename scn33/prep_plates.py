# 写真素材をアプリ用に書き出す：写真はそのまま、翼と車の窓枠は緑を抜いて透明に、雪山は空を抜いたマスクを別に
import numpy as np,cv2,os,sys
Q=[cv2.IMWRITE_WEBP_QUALITY]
def wr(n,im,q=84):cv2.imwrite('sc3/'+n,im,Q+[q]);print(n,im.shape,os.path.getsize('sc3/'+n)//1024,'KB')
def rd(n):return cv2.imread(f'gm/{n}.png')[...,:3]
for n in ['fire','snow','sunA','sunB','sunC','tideA','tideB','tideC']:wr(n+'.webp',rd(n),86)
def keyout(im,lo=.10,hi=.72,ch=1):
    """緑→透明。輪郭は細く、緑のかぶりは取る"""
    f=im.astype(np.float32)/255.;b,g,r=f[...,0],f[...,1],f[...,2];m=np.maximum(r,b);gd=np.clip((g-m)/.98,0,1);a=1-np.clip((gd-lo)/(hi-lo),0,1)
    A=np.maximum(a,1e-3)[...,None];bg=np.array([0,.98,.03],np.float32);fg=np.clip((f-bg*(1-A))/A,0,1);fg[...,1]=np.minimum(fg[...,1],np.maximum(fg[...,0],fg[...,2]));return fg,a
def solidify(fg,a,it=10):
    w=(cv2.erode((a>.97).astype(np.uint8),np.ones((3,3)))).astype(np.float32);c=fg*w[...,None]
    for _ in range(it):
        cw=cv2.blur(w,(5,5));cc=cv2.blur(c,(5,5));q=(w<.5)&(cw>1e-4);c[q]=(cc/np.maximum(cw,1e-6)[...,None])[q];w[q]=1
    return c
for n in ['wingA','wingB','wingC','wingD']:
    im=rd(n);fg,a=keyout(im);k,lb,st,ce=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));i=1+np.argmax(st[1:,4]);keep=cv2.dilate((lb==i).astype(np.uint8),np.ones((5,5)));a=a*keep;c=solidify(fg,a,8);o=np.dstack([c,a]);wr(n+'.webp',(np.clip(o,0,1)*255).astype(np.uint8),88)
for n in ['carA','carB','carC','carD']:
    if not os.path.exists(f'gm/{n}.png'):continue
    im=rd(n);
    if n=='carA':im=im[:,::-1]   # 日本の車は右ハンドル：左右を入れかえる
    fg,a=keyout(im);a=np.where(a>.985,1,a);c=solidify(fg,a,8);c=np.where((a>.97)[...,None],fg,c);o=np.dstack([c,a]);wr(n+'.webp',(np.clip(o,0,1)*255).astype(np.uint8),88)
# 雪山：上から見ていって最初に明るくなる所が稜線。湖は、水平線〜岸の間
im=rd('aurfg');L=cv2.GaussianBlur(im,(0,0),1.0).max(2).astype(np.float32);h,w=L.shape;m=np.zeros((h,w),np.float32);rid=np.zeros(w)
for x in range(w):
    ys=np.flatnonzero(L[600:960,x]>17);rid[x]=600+(ys[0] if len(ys) else 300)
rid=np.minimum(rid,cv2.medianBlur(rid.astype(np.float32).reshape(1,-1),5).ravel()+2)
yy=np.arange(h)[:,None];m=np.clip((yy-rid[None]+.5)/2.0,0,1);print('稜線',rid.min(),rid.max())
wr('aur.webp',im,88)
hz=900;lake=np.clip((yy-hz)/3.,0,1)*np.ones((1,w));sn=cv2.GaussianBlur(im.max(2).astype(np.float32),(0,0),2.2);shore=np.clip((sn-26)/22,0,1)*np.clip((yy-1110)/40.,0,1);lake=lake*(1-shore)*(1-np.clip((yy-1240)/60.,0,1))
wr('aur_m.webp',np.dstack([np.zeros((h,w)),lake*255,m*255]).astype(np.uint8),92)
