# 飛行機の窓わく（12/25夜）：緑の所＝窓の外（透明にする）。winA＝窓に近づいた構図（左と下にわく） winB＝窓ぜんぶ（少し拡大して切り出し）
import numpy as np,cv2
from PIL import Image,ImageFilter
def go(src,out,crop=None):
    im=np.asarray(Image.open(f'gm/{src}.png').convert('RGB')).astype(np.float32)/255;im[-2:]=im[-3];im[671:673]=im[670]
    if crop:
        x0,y0,w=crop;H,W=im.shape[:2];a=im[int(y0*H):int((y0+w)*H),int(x0*W):int((x0+w)*W)];im=cv2.resize(a,(756,1344),interpolation=cv2.INTER_CUBIC).clip(0,1)
    gr=im[...,1]-np.maximum(im[...,0],im[...,2]);al=1-np.clip((gr-.06)/.20,0,1)
    al=cv2.GaussianBlur(cv2.erode(al,np.ones((3,3))),(0,0),1.0)
    rgb=im.copy();rgb[...,1]=np.minimum(rgb[...,1],np.maximum(rgb[...,0],rgb[...,2])*1.02)
    # 緑がにじんだ縁は、少し内側の色でうめる
    hole=(al<.98).astype(np.uint8)*255;fill=cv2.inpaint((rgb*255).astype(np.uint8),cv2.dilate(hole,np.ones((5,5))),5,cv2.INPAINT_TELEA).astype(np.float32)/255
    m=cv2.GaussianBlur((cv2.dilate(hole,np.ones((5,5)))>0).astype(np.float32),(0,0),1.5)[...,None];rgb=rgb*(1-m)+fill*m
    Image.fromarray((np.dstack([rgb,al]).clip(0,1)*255).astype(np.uint8),'RGBA').save(f'sc3/{out}.webp',quality=90,method=6,exact=True)
    ys,xs=np.where(al<.5);print(out,'opening',xs.min()/756,xs.max()/756,ys.min()/1344,ys.max()/1344)
go('winAsrc','winA');go('winBsrc','winB',(.10,.04,.80))
