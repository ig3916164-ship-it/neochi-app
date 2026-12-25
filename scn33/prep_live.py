# 準備中6シーンの素材：写真（Gemini）→ アプリ用のwebpと、動かす範囲のマスク（R=水 G=ゆれる物 B=空）
from PIL import Image,ImageFilter,ImageDraw
import numpy as np
W,H=756,1344
def load(n):return Image.open(f'gm/{n}.png').convert('RGB')
def save(im,n,q=84):im.save(f'sc3/{n}.webp',quality=q,method=6)
def poly(pts,blur=6):
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon(pts,fill=255);return np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)/255
def rect(x0,y0,x1,y1,blur=6):return poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],blur)
def mask(r,g,b,n):
    z=np.zeros((H,W),np.float32);a=np.stack([x if x is not None else z for x in (r,g,b)],-1);Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).save(f'sc3/{n}_m.webp',quality=80,method=6)
def lum(a):return a[...,0]*.3+a[...,1]*.59+a[...,2]*.11
def blur(a,r):return np.asarray(Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# --- 流れ星
im=load('meteor');a=np.asarray(im).astype(np.float32)/255;save(im,'meteor',86)
L=blur(lum(a),5);sky=np.clip((L-.055)/.05,0,1)*np.clip((930-yy)/30,0,1);sky=blur(sky,3)
wat=np.clip((yy-918)/14,0,1);reed=np.clip((yy-1050)/120,0,1)*np.clip((.10-L)/.06,0,1)
mask(wat,blur(reed,4),sky,'meteor')
# --- 暖炉
save(load('hearth'),'hearth',86)
# --- 川辺の焚き火
im=load('riverfire');a=np.asarray(im).astype(np.float32)/255;save(im,'riverfire',86)
P=[(225,505),(345,505),(385,585),(345,640),(430,700),(465,760),(430,815),(400,850),(335,880),(210,945),(160,1025),(150,1125),(115,1225),(60,1344),(0,1344),(0,640),(40,600),(150,560)]
region=poly(P,10);blue=np.clip((a[...,2]-a[...,0]+.012)/.05,0,1);bright=np.clip((lum(a)-.10)/.12,0,1)
wat=region*np.clip(blur(blue,3)*.9+bright*.6,0,1);wat=blur(wat,4)
fern=poly([(430,430),(756,400),(756,760),(560,790),(430,640)],30)*np.clip((a[...,1]-a[...,0])/.04,0,1)
mask(wat,blur(fern,5),None,'riverfire')
# --- 海辺の部屋
im=load('searoom');a=np.asarray(im).astype(np.float32)/255
import cv2   # 12/25：月のまわりの空に残っていた、圧縮のむら（黒っぽい点々）をならす。月と雲と窓わくは、そのまま
o=a.copy();md=np.hypot(xx-416,yy-337);lo=cv2.GaussianBlur(a,(0,0),2.2);df=np.abs(lo-cv2.GaussianBlur(a,(0,0),9)).max(-1)
clean=(((df<.022)|((md>25)&(md<48)))&(md>25)&(yy>262-(xx-300)*.12)&(yy<480)&(xx>268)&(xx<580)&(a[...,2]>a[...,0]+.03)).astype(np.float32);wc=cv2.erode(clean,np.ones((3,3)))
def fill(sg):return cv2.GaussianBlur(a*wc[...,None],(0,0),sg)/(cv2.GaussianBlur(wc,(0,0),sg)[...,None]+1e-4)
kr=np.clip((md-30)/35,0,1)[...,None];n=fill(2.6)*(1-kr)+fill(7)*kr;k=cv2.GaussianBlur(cv2.erode(wc,np.ones((3,3))),(0,0),1.5)[...,None];a=a*(1-k)+n*k
im=Image.fromarray((np.clip(a+(np.random.default_rng(1).random(a.shape)-.5)/255,0,1)*255+.5).astype(np.uint8));save(im,'searoom',95);a=o
blue=np.clip((a[...,2]-a[...,0]-.02)/.06,0,1)
sea=rect(168,655,668,850,2)*blur(blue,2);sea=np.where(xx<262,sea*.55,sea);sea=blur(sea,2)
cur=np.maximum(np.clip((182-xx)/40,0,1)*np.clip((yy-170)/80,0,1)*np.clip((1180-yy)/60,0,1),np.clip((xx-585)/40,0,1)*np.clip((yy-60)/80,0,1)*np.clip((1290-yy)/60,0,1))
cur=cur*np.clip((lum(a)-.28)/.2,0,1);cur=blur(cur,6)
sk=rect(186,232,602,650,2)*blur(blue,2);sk=np.where((xx<262)|(xx>598),0,sk)
sk=sk*np.clip((np.hypot(xx-416,yy-337)-70)/50,0,1)   # 月はゆがませない
mask(sea,cur,blur(sk,2),'searoom')
# --- クジラの海
save(load('deep'),'deep',84)
im=load('whale');a=np.asarray(im).astype(np.float32)/255
g=a[...,1]-np.maximum(a[...,0],a[...,2]);al=1-np.clip((g-.10)/.25,0,1);al=blur(al,1.2);al=np.clip((al-.5)/.42,0,1)
rgb=a.copy();sp=np.clip(g,0,1);rgb[...,1]=np.minimum(rgb[...,1],np.maximum(rgb[...,0],rgb[...,2])*1.02)   # 緑かぶりを取る
ys,xs=np.where(al>.5);x0,x1,y0,y1=xs.min()-8,xs.max()+8,ys.min()-8,ys.max()+8
o=np.dstack([rgb,al])[y0:y1,x0:x1];Image.fromarray((o.clip(0,1)*255).astype(np.uint8),'RGBA').save('sc3/whale.webp',quality=88,method=6,exact=True);print('whale',o.shape)
save(load('deepU'),'deepU',90)
# --- 夜の電車
im=load('trainin');a=np.asarray(im).astype(np.float32)/255
g=a[...,1]-np.maximum(a[...,0],a[...,2]);hole=np.clip((g-.18)/.2,0,1);hole=blur(hole,1.0);al=1-np.clip((hole-.25)/.5,0,1)
rgb=a.copy();rgb[...,1]=np.where(g>.05,np.maximum(rgb[...,0],rgb[...,2]),rgb[...,1])
Image.fromarray((np.dstack([rgb,al]).clip(0,1)*255).astype(np.uint8),'RGBA').save('sc3/trainin.webp',quality=86,method=6,exact=True)
ys,xs=np.where(hole>.5);print('window',xs.min(),xs.max(),ys.min(),ys.max())
c=Image.open('gm/coast.png').convert('RGB');ca=np.asarray(c).astype(np.float32)
ca[478:524,1090:1124]=ca[478:524,1040:1074]   # 写りこんだ矢印を消す
Image.fromarray(ca.astype(np.uint8)).save('sc3/coast.webp',quality=86,method=6)
