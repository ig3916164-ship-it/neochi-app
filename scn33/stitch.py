# 画面から2回に分けて取り込んだ縦長画像を1枚につなぐ： python3 stitch.py 名前 上 下 [ずらし量]   （取り込みの大きさが違っても 756幅にそろえる）
import sys,glob
from PIL import Image
D='/tmp/claude-tool-results/05831529-d1dc-5bae-9c40-59a9a15feacc/'
def f(k):
    r=glob.glob(D+'*'+k+'*.png');assert len(r)==1,(k,r);im=Image.open(r[0]).convert('RGB')
    if im.size!=(756,919):im=im.resize((756,919),Image.LANCZOS)
    return im
n,a,b=sys.argv[1:4];oy=int(sys.argv[4]) if len(sys.argv)>4 else 425;A,B=f(a),f(b);H=oy+B.size[1];im=Image.new('RGB',(A.size[0],H));im.paste(B,(0,oy));im.paste(A,(0,0));im.save(f'gm/{n}.png');print(n,im.size)
