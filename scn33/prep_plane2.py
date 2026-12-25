# 夜間飛行の写真の土台（12/25夜）：P 夜明け前 / Q 夜の街
# ・〜_bg：機体を消して、まわりの色でうめた背景（流しても機体の色が引きずられないように）
# ・〜_fg：機体だけ（透明つき）。形は緑ぬきの絵（〜g）から取る
# ・〜_m ：赤=下の景色（雲・街）が流れる速さ（手前ほど速い） 緑=街の灯り 青=空（星）
import sys,os,numpy as np,cv2
from PIL import Image,ImageFilter
def blur(a,r):return np.asarray(Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
def go(n,g,hz,city=0):
    im=np.asarray(Image.open(f'gm/{n}.png').convert('RGB')).copy();im[-2:]=im[-3];im[671:673]=im[670]
    G=np.asarray(Image.open(f'gm/{g}.png').convert('RGB')).astype(np.float32)/255;G[-2:]=G[-3];G[671:673]=G[670]
    gr=G[...,1]-np.maximum(G[...,0],G[...,2]);air=1-np.clip((gr-.10)/.22,0,1);air=blur(air,.8)              # 1=機体
    hole=(cv2.dilate((air>.08).astype(np.uint8),np.ones((9,9)))>0).astype(np.uint8)*255
    small=cv2.resize(im,(378,672),interpolation=cv2.INTER_AREA);hs=cv2.resize(hole,(378,672),interpolation=cv2.INTER_NEAREST)
    bg=cv2.inpaint(small,hs,9,cv2.INPAINT_TELEA);bg=cv2.GaussianBlur(cv2.resize(bg,(756,1344),interpolation=cv2.INTER_CUBIC),(0,0),3)
    hm=blur((hole>0).astype(np.float32),3)[...,None];bgf=(im*(1-hm)+bg*hm).clip(0,255).astype(np.uint8)
    Image.fromarray(bgf).save(f'sc3/{n}_bg.webp',quality=86,method=6)
    Image.fromarray(np.dstack([im,(air*255).astype(np.uint8)]),'RGBA').save(f'sc3/{n}_fg.webp',quality=90,method=6,exact=True)
    H,W=air.shape;yy=(np.arange(H)[:,None]/H)*np.ones((1,W))
    below=np.clip((yy-hz)/.012,0,1);spd=np.clip((yy-hz)/(1-hz),0,1)**1.5*.92+.08
    Image.fromarray((np.dstack([below*spd,below*city,1-np.clip((yy-hz+.05)/.05,0,1)]).clip(0,1)*255).astype(np.uint8)).save(f'sc3/{n}_m.webp',quality=90,method=6);print(n,'ok')
if __name__=='__main__':
    go('planeP','planePg',.445)
    if os.path.exists('gm/planeQ.png'):go('planeQ','planeQg',float(sys.argv[1]) if len(sys.argv)>1 else .445,1)
