import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
S=4;N=1024*S
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/icon/v3-1024.png'
def H(h):return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
# 背景：19番と同じ紺のグラデーション＋月のまわりの光
yy,xx=np.mgrid[0:1024,0:1024].astype(np.float32);t=(yy/1024)[...,None]
img=H('#09141c')*(1-t)+H('#141f3a')*t
d=np.sqrt((xx-500)**2+(yy-470)**2)/440
g=np.clip(1-d,0,1)**2.1
img=img+(H('#425484')-img)*(g[...,None]*0.95)
im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).resize((N,N),Image.BICUBIC)
# 三日月
m=Image.new('L',(N,N),0);dm=ImageDraw.Draw(m)
dm.ellipse([(512-250)*S,(470-250)*S,(512+250)*S,(470+250)*S],fill=255)
dm.ellipse([(625-215)*S,(375-215)*S,(625+215)*S,(375+215)*S],fill=0)
im.paste(Image.new('RGB',(N,N),(246,232,196)),(0,0),m)
# 線（B案のカーブ）
def cub(p0,p1,p2,p3,n=600):
    return [tuple((1-u)**3*p0[k]+3*(1-u)**2*u*p1[k]+3*(1-u)*u*u*p2[k]+u**3*p3[k] for k in (0,1)) for u in [i/n for i in range(n+1)]]
pts=cub((160,690),(320,600),(460,800),(620,710))+cub((620,710),(780,620),(820,600),(870,630))[1:]
nodes=[(160,690,28,True),(401,704,22,True),(641,698,21,True),(870,630,20,True)]
def stroke(w):
    L=Image.new('L',(N,N),0);dl=ImageDraw.Draw(L);r=w/2
    for x,y in pts: dl.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=255)
    return L
arr=np.asarray(im,np.float32)
bgc=H('#111b30')
# 線の下の縁取り（背景色）
edge=np.asarray(stroke(44),np.float32)[...,None]/255
gold=H('#f0d27a')
# 線のにじみ(後)
gl=np.asarray(stroke(16).resize((1024,1024)).filter(ImageFilter.GaussianBlur(14)).resize((N,N),Image.BILINEAR),np.float32)[...,None]/255
arr=arr+(gold-arr)*gl*0.35
mm=np.asarray(m,np.float32)[...,None]/255
arr=arr+(bgc-arr)*edge*mm  # 月に重なる所だけ、線のまわりを紺で縁取る
line=np.asarray(stroke(16),np.float32)[...,None]/255
arr=arr+(gold-arr)*line*0.95
# 節の灯り（1つ目は強く、ほかは控えめに）
halo=Image.new('L',(1024,1024),0);dh=ImageDraw.Draw(halo)
for x,y,r,lit in nodes: dh.ellipse([x-r*2.1,y-r*2.1,x+r*2.1,y+r*2.1],fill=150 if lit else 90)
h=np.asarray(halo.filter(ImageFilter.GaussianBlur(20)).resize((N,N),Image.BILINEAR),np.float32)[...,None]/255
arr=arr+(H('#ffe296')-arr)*h*0.75
im=Image.fromarray(np.clip(arr,0,255).astype(np.uint8));dn=ImageDraw.Draw(im)
for x,y,r,lit in nodes:
    k=r+12;dn.ellipse([(x-k)*S,(y-k)*S,(x+k)*S,(y+k)*S],fill=(17,27,48))
    dn.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=(250,236,190) if lit else (240,210,122))
o=im.resize((1024,1024),Image.LANCZOS);o.save(out)
