# 上半分・下半分（756x672ずつ、重なりなし）をつなぐ： python3 stitch2.py 名前 上 下  （画面の都合で大きく撮れた時は、左上の756x672を切り出す）
import sys,glob
from PIL import Image
D='/tmp/claude-tool-results/05831529-d1dc-5bae-9c40-59a9a15feacc/'
def f(k):
    r=glob.glob(D+'*'+k+'*.png');assert len(r)==1,(k,r);im=Image.open(r[0]).convert('RGB')
    if im.size[0]>800:im=im.crop((0,0,756,672))
    assert abs(im.size[0]-756)<3 and abs(im.size[1]-672)<3,im.size
    return im.resize((756,672),Image.LANCZOS) if im.size!=(756,672) else im
n,a,b=sys.argv[1:4];im=Image.new('RGB',(756,1344));im.paste(f(a),(0,0));im.paste(f(b),(0,672));im.save(f'gm/{n}.png');print(n,im.size)
