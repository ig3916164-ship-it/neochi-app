# 黒地の白い線画 → 白・透明背景のPNG（明るさをそのまま不透明度に）
import sys,numpy as np
from PIL import Image
src,dst,maxw=sys.argv[1],sys.argv[2],int(sys.argv[3])
a=np.array(Image.open(src).convert('L')).astype(float)
al=np.clip((a-18)/(200-18),0,1)
ys,xs=np.where(al>0.15);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();pad=6
al=al[max(0,y0-pad):y1+pad,max(0,x0-pad):x1+pad]
o=np.zeros(al.shape+(4,),np.uint8);o[...,:3]=255;o[...,3]=(al*255).astype(np.uint8)
im=Image.fromarray(o,'RGBA');im.thumbnail((maxw,maxw*4),Image.LANCZOS);im.save(dst);print(dst,im.size)
