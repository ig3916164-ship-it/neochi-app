# 夜間飛行（12/25夜・その2）：R 夜明け前 / S 夜の街 ― 翼を大きくした写真＋「下の景色を地面の地図として流す」作り
# ・〜_bg：機体を消してうめた背景（空・水平線・遠くの景色に使う）  ・〜_fg：機体だけ（透明つき。形は緑ぬき planeRg から）
# ・cloudN：真上から見た雲（明るさのむらを取って、凹凸だけにしたもの）  ・cityA：真上から見た街（近く用・低い高さ） ・cityB：真上から見た街（遠く用・広い範囲）
import sys,os,numpy as np,cv2
from PIL import Image,ImageFilter
def load(n):
    im=np.asarray(Image.open(f'gm/{n}.png').convert('RGB')).copy();im[-2:]=im[-3];im[671:673]=im[670];return im
def blur(a,r):return np.asarray(Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
def tile(a,w=663,h=1248):
    # 端と端をなだらかに重ねて、くり返しても継ぎ目が出ない絵にする（横663×縦1248＝68:128）
    a=a.astype(np.float32);H,W=a.shape[:2];mx,my=W-w,H-h
    ax=(np.arange(mx)/mx)[None,:,None] if a.ndim==3 else (np.arange(mx)/mx)[None,:]
    b=a[:,:w].copy();b[:,:mx]=a[:,:mx]*ax+a[:,w:]*(1-ax)
    ay=(np.arange(my)/my)[:,None,None] if a.ndim==3 else (np.arange(my)/my)[:,None]
    c=b[:h].copy();c[:my]=b[:my]*ay+b[h:]*(1-ay);return c
def cut(n,g):
    im=load(n);G=load(g).astype(np.float32)/255
    gr=G[...,1]-np.maximum(G[...,0],G[...,2]);air=1-np.clip((gr-.10)/.22,0,1);air=blur(air,.8)
    hole=(cv2.dilate((air>.08).astype(np.uint8),np.ones((11,11)))>0).astype(np.uint8)*255
    small=cv2.resize(im,(378,672),interpolation=cv2.INTER_AREA);hs=cv2.resize(hole,(378,672),interpolation=cv2.INTER_NEAREST)
    bg=cv2.inpaint(small,hs,9,cv2.INPAINT_TELEA);bg=cv2.GaussianBlur(cv2.resize(bg,(756,1344),interpolation=cv2.INTER_CUBIC),(0,0),3)
    hm=blur((hole>0).astype(np.float32),3)[...,None];bgf=(im*(1-hm)+bg*hm).clip(0,255).astype(np.uint8)
    Image.fromarray(bgf).save(f'sc3/{n}_bg.webp',quality=88,method=6)
    Image.fromarray(np.dstack([im,(air*255).astype(np.uint8)]),'RGBA').save(f'sc3/{n}_fg.webp',quality=92,method=6,exact=True);print(n,'cut ok')
def cloud():
    im=load('cloudN').astype(np.float32)/255;L=im@np.array([.3,.59,.11],np.float32)
    hp=L/np.maximum(cv2.GaussianBlur(L,(0,0),70),.02);hp=tile(hp);hp=(hp-hp.mean())/hp.std();d=np.clip(.5+hp*.13,0,1)
    Image.fromarray((np.dstack([d,d,d])*255).astype(np.uint8)).save('sc3/cloudN.webp',quality=88,method=6);print('cloud',d.mean(),d.std())
def city(src,out,up,gain,q=88):
    im=tile(load(src)).clip(0,255).astype(np.uint8)
    if up>1:im=cv2.resize(im,(im.shape[1]*up,im.shape[0]*up),interpolation=cv2.INTER_LANCZOS4)
    f=(im.astype(np.float32)/255)**2.2;f=np.clip(f-.35*cv2.GaussianBlur(f,(0,0),9*up)+.6*(f-cv2.GaussianBlur(f,(0,0),1.2*up)),0,None)*gain
    Image.fromarray((np.clip(f,0,1)**(1/2.2)*255).astype(np.uint8)).save(f'sc3/{out}.webp',quality=q,method=6);print(out,im.shape,os.path.getsize(f'sc3/{out}.webp'))
if __name__=='__main__':
    a=sys.argv[1:] or ['cut','cloud','city']
    if 'cut' in a:cut('planeR','planeRg');cut('planeS','planeRg')
    if 'cloud' in a:cloud()
    if 'city' in a:
        city('cityN','cityB',1,1.25)
        if os.path.exists('gm/cityL.png'):city('cityL','cityA',2,1.15)
