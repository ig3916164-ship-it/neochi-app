# 金魚・桜・イチョウの写真素材を切り抜いて、それぞれ1枚の画像（アトラス）にまとめる
import numpy as np,cv2,json
import cut_fish as F
def comps(a,n,key):
    k,lb,st,ce=cv2.connectedComponentsWithStats((a>.35).astype(np.uint8));I=sorted(range(1,k),key=lambda i:-st[i,4])[:n];return sorted(I,key=lambda i:key(st[i])),lb,st
def grab(fg,a,lb,st,i,p=8):
    x,y,w,h,_=st[i];x0,y0,x1,y1=max(0,x-p),max(0,y-p),min(a.shape[1],x+w+p),min(a.shape[0],y+h+p);m=cv2.dilate((lb[y0:y1,x0:x1]==i).astype(np.uint8),np.ones((7,7)));return fg[y0:y1,x0:x1],a[y0:y1,x0:x1]*m
def solid(c,al,th=.93,er=3):
    """不透明なもの（花びら・葉）用：縁の数ピクセルの色を、内側の色で塗りかえる"""
    inner=cv2.erode((al>th).astype(np.uint8),np.ones((er,er))).astype(np.float32);return F.bleed(c,inner,14)
def view(im,out):
    A=im[...,3:]/255.;yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]];b=np.where(((yy//24+xx//24)%2)[...,None],70,30)*np.ones(3);b=b*(1-A)+im[...,:3]*A;cv2.imwrite(out,b.astype(np.uint8))
def save(at,out,q=88):
    im=(np.clip(at,0,1)*255).astype(np.uint8);cv2.imwrite(out+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]);cv2.imwrite(out+'.png',im);view(im,out+'_view.jpg');print(out,im.shape)
def key_blue(im):
    """青い背景：黄色い葉との差で透け具合を出す"""
    im=im.astype(np.float32)/255.;b,g,r=im[...,0],im[...,1],im[...,2];d=b-np.maximum(r,g);a=1-np.clip((d+.05)/.75,0,1);a=np.clip((a-.10)/.80,0,1)
    A=np.maximum(a,1e-3)[...,None];bg=np.array([1,0,0],np.float32);fg=np.clip((im-bg*(1-A))/A,0,1);fg[...,0]=np.minimum(fg[...,0],np.minimum(fg[...,1],fg[...,2])*.95+.02);return fg,a
def dehi(c,al,k):
    """背中のまん中の白いてかり（撮影の照明）を、左右の体の色で埋める。つやはアプリの光で付け直す"""
    c=np.clip(c,0,1).astype(np.float32);hv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);h,w=al.shape;body=cv2.erode((al>.97).astype(np.uint8),np.ones((3,3)))
    base=np.zeros(3);m=(hv[...,1]>.55)&(body>0)
    hi=((hv[...,1]<.58)&(hv[...,2]>.55)&(body>0)).astype(np.uint8);hi=cv2.dilate(hi,np.ones((3,3)))*body
    f=cv2.inpaint((c*255).astype(np.uint8),hi*255,4,cv2.INPAINT_TELEA).astype(np.float32)/255.;f=np.where(hi[...,None]>0,cv2.GaussianBlur(f,(0,0),1.6),f);g=cv2.GaussianBlur(hi.astype(np.float32),(0,0),1.)[...,None]*k;return c*(1-g)+f*g
# --- 金魚：上から見て細い胴体に。体の幅だけ 0.84 倍に締める
def kingyo():
    W,H=160,320;im=cv2.imread('gm/kingyo.png')[...,:3];fg,a=F.key(im);I,lb,st=comps(a,6,lambda s:s[0]);at=np.zeros((H,W*6,4),np.float32)
    for k,i in enumerate(I):
        c,al=grab(fg,a,lb,st,i)
        if k in(0,1,2,4):  # 赤・橙の金魚：ひれに残った黄緑を橙に
            hv=cv2.cvtColor(np.clip(c,0,1).astype(np.float32),cv2.COLOR_BGR2HSV);q=(hv[...,0]>30)&(hv[...,0]<170)&(hv[...,1]>.22);hv[...,0]=np.where(q,30-np.clip((hv[...,0]-30)*.06,0,6),hv[...,0]);c=cv2.cvtColor(hv,cv2.COLOR_HSV2BGR)
        if k in(0,2,4):c=dehi(c,al,.90)
        h,w=al.shape;s=(H-16)/h;nh,nw=int(h*s),int(w*s*.86);nw=min(nw,W-4);cc=cv2.resize(F.bleed(c,al),(nw,nh),interpolation=cv2.INTER_AREA);A=cv2.resize(al,(nw,nh),interpolation=cv2.INTER_AREA);ox=(W-nw)//2;oy=8
        at[oy:oy+nh,k*W+ox:k*W+ox+nw,:3]=cc;at[oy:oy+nh,k*W+ox:k*W+ox+nw,3]=A;t=at[:,k*W:(k+1)*W];t[...,:3]=F.bleed(t[...,:3],t[...,3],50)
    save(at,'out/kingyo')
# --- 桜：花4つ＋花びら10枚。1マス192px
def sakura():
    im=cv2.imread('gm/sakura.png')[...,:3];fg,a=F.key(im);I,lb,st=comps(a,14,lambda s:(s[1]//200,s[0]));C=192;at=np.zeros((C*2,C*7,4),np.float32)
    I=sorted(I,key=lambda i:-st[i,4]);fl=sorted(I[:4],key=lambda i:st[i,0]);pt=sorted(I[4:],key=lambda i:(st[i,1]//180,st[i,0]))
    for k,i in enumerate(fl+pt):
        c,al=grab(fg,a,lb,st,i);c=solid(c,al);h,w=al.shape;s=(C-12)/max(h,w)
        nh,nw=int(h*s),int(w*s);cc=cv2.resize(F.bleed(c,al),(nw,nh),interpolation=cv2.INTER_AREA);A=cv2.resize(al,(nw,nh),interpolation=cv2.INTER_AREA);y=(k//7)*C+(C-nh)//2;x=(k%7)*C+(C-nw)//2;at[y:y+nh,x:x+nw,:3]=cc;at[y:y+nh,x:x+nw,3]=A
        t=at[(k//7)*C:(k//7+1)*C,(k%7)*C:(k%7+1)*C];t[...,:3]=F.bleed(t[...,:3],t[...,3],40)
    save(at,'out/sakura',90)
# --- イチョウ：12枚。1マス224px、葉柄の先まで入れる
def ginkgo():
    im=cv2.imread('gm/ginkgo.png')[...,:3];fg,a=key_blue(im);I,lb,st=comps(a,12,lambda s:(s[1]//200,s[0]));C=224;at=np.zeros((C*3,C*4,4),np.float32);I=sorted(I,key=lambda i:(int((st[i,1]+st[i,3]/2)//250),st[i,0]))
    for k,i in enumerate(I):
        c,al=grab(fg,a,lb,st,i);c=solid(c,al,.95,3);h,w=al.shape;s=min((C-10)/max(h,w),1.);nh,nw=int(h*s),int(w*s);cc=cv2.resize(F.bleed(c,al),(nw,nh),interpolation=cv2.INTER_AREA);A=cv2.resize(al,(nw,nh),interpolation=cv2.INTER_AREA);y=(k//4)*C+(C-nh)//2;x=(k%4)*C+(C-nw)//2;at[y:y+nh,x:x+nw,:3]=cc;at[y:y+nh,x:x+nw,3]=A
        t=at[(k//4)*C:(k//4+1)*C,(k%4)*C:(k%4+1)*C];t[...,:3]=F.bleed(t[...,:3],t[...,3],40)
    save(at,'out/ginkgo',90)
if __name__=='__main__':kingyo();sakura();ginkgo()
