# ユーザーの9つの羊アイコン（Gemini）から、指定番号を白・透明背景のPNGに
import sys
from PIL import Image,ImageOps
import numpy as np
im=Image.open('/mnt/user-data/uploads/Downloads/Gemini_Generated_Image (1).jpeg').convert('L')
W,H=im.size
# 3x3 grid; label text below each icon -> crop upper ~78% of each cell
cx=[0.19,0.5,0.81]; 
def crop(n):
    r,c=(n-1)//3,(n-1)%3
    a=np.array(im).astype(float)
    x0=int(W*(c/3)+W*0.04);x1=int(W*((c+1)/3)-W*0.04)
    y0=int(H*0.04+r*H*0.31);y1=int(y0+H*0.25)
    sub=a[y0:y1,x0:x1]
    alpha=np.clip((235-sub)/(235-40),0,1)
    ys,xs=np.where(alpha>0.1);sub_a=alpha[ys.min():ys.max()+1,xs.min():xs.max()+1]
    h,w=sub_a.shape;pad=int(max(h,w)*0.06)
    out=np.zeros((h+2*pad,w+2*pad,4),np.uint8);out[...,:3]=255;out[pad:pad+h,pad:pad+w,3]=(sub_a*255).astype(np.uint8)
    return Image.fromarray(out,'RGBA')
for n in map(int,sys.argv[2:]):
    im2=crop(n);im2.thumbnail((360,360),Image.LANCZOS);im2.save(f'{sys.argv[1]}/one{n}.png',optimize=False);print(n,im2.size)
