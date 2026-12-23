# Geminiで作った写真のコマを、右に机を足して（とじた本をまんなかに見せるため）、試作ページ用に書き出す
import sys,os
import numpy as np
from PIL import Image
SRC=sys.argv[2] if len(sys.argv)>2 else 'photo';PAD=247;FE=56;os.makedirs('site/ph',exist_ok=True)
strip=np.asarray(Image.open(f'{SRC}/closed.jpg').convert('RGB')).astype(np.float32)[:, :PAD+FE]   # とじた本の写真の左がわ：机と背景だけ
for n in sys.argv[1].split(','):
    a=np.asarray(Image.open(f'{SRC}/{n}.jpg').convert('RGB')).astype(np.float32);h,w,_=a.shape
    out=np.zeros((h,w+PAD,3),np.float32);out[:,:w]=a;out[:,w:]=strip[:,FE:]
    r=np.linspace(0,1,FE)[None,:,None];out[:,w-FE:w]=a[:,w-FE:]*(1-r)+strip[:,:FE]*r
    Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(f'site/ph/{n}.jpg',quality=80,optimize=False,progressive=True);print(n,os.path.getsize(f'site/ph/{n}.jpg')//1024,'KB')
