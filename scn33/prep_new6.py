# 新しいけしきシーン（12/26 採用：夜の風鈴の縁側・テントの中のランタン・ししおどしの庭・鍾乳洞）の素材：写真（Gemini）→ webp と、動かす範囲のマスク（赤=水 緑=ゆれる物 青=空）
import sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
W,H=756,1344
def load(n):
    a=np.asarray(Image.open(f'gm/{n}.png').convert('RGB')).copy();a[671:673]=a[670];a[-2:]=a[-3];return a
def save(a,n,q=86):Image.fromarray(a).save(f'sc3/{n}.webp',quality=q,method=6)
def poly(pts,blur=6):
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon(pts,fill=255);return np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)/255
def bl(a,s):return cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def mask(r,g,b,n):
    z=np.zeros((H,W),np.float32);a=np.stack([x if x is not None else z for x in (r,g,b)],-1);Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).save(f'sc3/{n}_m.webp',quality=82,method=6)
    Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).resize((378,672)).save(f'/tmp/{n}_m.png')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
A=sys.argv[1:] or ['engawa','tent','shishi','cave']
if 'engawa' in A:
    a=load('engawa');save(a,'engawa');f=a.astype(np.float32)/255;r,g,b=f[...,0],f[...,1],f[...,2]
    sky=np.clip((b-r*1.25-.02)/.05,0,1)*np.clip((b-g*1.02)/.04,0,1)*np.clip((700-yy)/40,0,1);sky=bl(sky,2)
    leaf=np.clip((g-np.maximum(r*1.04,b*.97))/.03,0,1)*np.clip((yy-400)/60,0,1)*np.clip((xx-118)/20,0,1)      # 庭の木・シダ（緑がかった所だけ。屋根や竹垣はゆらさない）
    leaf*=1-poly([(110,940),(756,1090),(756,1344),(0,1344),(0,900)],8)                                          # 縁側の板はゆらさない
    mask(None,bl(leaf,2.5),sky,'engawa')
if 'tent' in A:
    a=load('tent');save(a,'tent');f=a.astype(np.float32)/255;r,g,b=f[...,0],f[...,1],f[...,2]
    star=np.clip((b-r*1.3)/.06,0,1)*poly([(80,400),(190,400),(300,672),(80,672)],4)                               # 入口からのぞく星空
    wall=poly([(150,0),(756,0),(756,640),(300,640),(120,300)],40)                                                   # 枝の影がうつる布
    mask(None,wall*.8,bl(star,1.5),'tent')
print('ok',A)
if 'shishi' in A:
    # ししおどし：竹の筒（うで）だけを切り出して、あとで回す。背景は「筒を消した絵」（Geminiで同じ絵から筒だけ消したもの）を、筒のあった所にだけ使う
    a=load('shishi');b=load('shishiB');d=np.abs(a.astype(np.float32)-b.astype(np.float32)).max(-1)
    m=(cv2.GaussianBlur(d,(0,0),1.5)>26).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((11,11),np.uint8))       # 細い水のすじの差は消える
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8);k=1+np.argmax(st[1:,4]);arm=(lab==k).astype(np.uint8)
    # 筒の向きと太さ：差の出た所の「しん」から、まっすぐな帯として決める（下の石のしぶきなど、よけいな所を入れない）
    core=cv2.erode(arm,np.ones((25,25),np.uint8));ys,xs=np.where(core>0);P=np.stack([xs,ys],1).astype(np.float32);c0=P.mean(0);u_,s_,vt=np.linalg.svd(P-c0,full_matrices=False);ax=vt[0]*(1 if vt[0][0]>0 else -1);nr=np.array([-ax[1],ax[0]])
    ys,xs=np.where(arm>0);Q=np.stack([xs,ys],1).astype(np.float32)-c0;al_=Q@ax;pe=Q@nr;inb=np.abs(pe)<60;hw=float(np.percentile(np.abs(pe[inb]),96))+2;t0,t1=float(np.percentile(al_[inb],.3)),float(np.percentile(al_[inb],99.7))
    G=np.stack([xx-c0[0],yy-c0[1]],-1);ga=G@ax;gp=G@nr;band=((np.abs(gp)<hw)&(ga>t0-3)&(ga<t1+3)).astype(np.uint8)
    hull=cv2.convexHull(cv2.findContours(arm&band,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][0]);hm=np.zeros((H,W),np.uint8);cv2.fillConvexPoly(hm,hull,1);hm&=band
    hm=cv2.erode(hm,np.ones((3,3),np.uint8));al=cv2.GaussianBlur(hm.astype(np.float32),(0,0),1.0)
    ys,xs=np.where(hm>0);print('筒：向き',ax.round(3),'太さの半分',round(hw,1),'長さ',round(t1-t0),'まん中',c0.round(1),'範囲 x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    # 手前の柱にかくれていた所だけ、筒にそって少しずらした色でうめる（ふだんは柱の絵が上に重なるので、ほとんど見えない）
    closed=cv2.morphologyEx(arm,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));notch=((hm>0)&(closed==0)&(xx>292)&(xx<362)).astype(np.uint8);notch=cv2.dilate(notch,np.ones((5,5),np.uint8))&hm
    src=a.astype(np.float32).copy();fill=src.copy();w8=np.zeros((H,W),np.float32)
    for sft in (-75,75,-120,120):
        M=np.float32([[1,0,ax[0]*sft],[0,1,ax[1]*sft]]);sh=cv2.warpAffine(src,M,(W,H));ok=cv2.warpAffine(((closed>0)&(notch==0)).astype(np.float32),M,(W,H))
        use=(ok>.9)&(w8<.5)&(notch>0);fill[use]=sh[use];w8[use]=1
    print('うめた割合',float(w8[notch>0].mean()) if notch.sum() else 1)
    rgba=np.dstack([fill,al*255]).clip(0,255).astype(np.uint8)
    Image.fromarray(rgba,'RGBA').save('sc3/shishi_arm.webp',quality=90,method=6,exact=True)
    grow=cv2.GaussianBlur(cv2.dilate(hm,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),2.5)[...,None]
    bg=(a*(1-grow)+b*grow).clip(0,255).astype(np.uint8);save(bg,'shishi')
    f=a.astype(np.float32)/255;r,g,bb=f[...,0],f[...,1],f[...,2];L=r*.3+g*.59+bb*.11
    pond=poly([(95,1010),(130,985),(250,975),(330,960),(445,945),(480,975),(560,1000),(640,1005),(680,1090),(640,1150),(590,1160),(560,1185),(470,1185),(300,1215),(215,1175),(120,1150),(80,1080)],7)
    grn=np.clip((g-np.maximum(r,bb)*1.06)/.03,0,1)*np.clip((L-.05)/.05,0,1)
    plants=grn*np.maximum.reduce([poly([(0,40),(250,40),(250,320),(0,340)],12),poly([(470,0),(756,0),(756,200),(500,150)],12),poly([(0,350),(150,380),(170,672),(120,800),(0,800)],12),poly([(660,470),(756,470),(756,640),(660,640)],10)])
    post=poly([(299,604),(355,604),(355,870),(299,870)],1.2)
    mask(pond,bl(plants,2),post,'shishi')
    Image.fromarray(np.concatenate([bg[380:920,60:720],(rgba[380:920,60:720,:3]*(rgba[380:920,60:720,3:]/255.)).astype(np.uint8)],1)).resize((660,270)).save('/tmp/sh2.png')
if 'cave' in A:
    a=load('cave');save(a,'cave',88);f=a.astype(np.float32)/255;r,g,bb=f[...,0],f[...,1],f[...,2]
    wat=np.clip((bb-r*1.12)/.05,0,1)*np.clip((g-r*1.05)/.04,0,1)*np.clip((yy-742)/14,0,1);wat=bl(cv2.morphologyEx(wat,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),3)
    mask(wat,None,None,'cave')
print('ok2')
