# 四角く切れた帯の左右のはしを、丸くすぼめる： python3 b8/taper.py 名前 [はしの幅0〜.5]
import sys,numpy as np
from PIL import Image
n=sys.argv[1];ew=float(sys.argv[2]) if len(sys.argv)>2 else .1
im=np.asarray(Image.open(f'b8/parts/{n}.webp').convert('RGBA')).astype(np.float32);h,w=im.shape[:2]
x=np.arange(w)[None,:]/w;y=np.arange(h)[:,None]/h;e=np.clip(np.minimum(x,1-x)/ew,0,1);half=.5*np.sqrt(np.clip(1-(1-e)**2,0,1))
im[...,3]*=np.clip((half-np.abs(y-.5))/.02+.5,0,1)
Image.fromarray(im.clip(0,255).astype(np.uint8)).save(f'b8/parts/{n}.webp',quality=90,method=5,exact=True);print('ok',n)
