# 取りこんだ上半分・下半分をつないで b8/sheets/名前.png に： python3 b8/stitch.py 名前 上のキー 下のキー
import sys,glob
from PIL import Image
D='/tmp/claude-tool-results/05831529-d1dc-5bae-9c40-59a9a15feacc/'
def f(k):
    r=glob.glob(D+'*'+k+'*.png');assert len(r)==1,(k,r);im=Image.open(r[0]).convert('RGB');return im.crop((0,0,756,672))
n,a,b=sys.argv[1:4];im=Image.new('RGB',(756,1344));im.paste(f(a),(0,0));im.paste(f(b),(0,672))
px=im.load()
for y in (671,672,1342,1343):
    for x in range(756):px[x,y]=px[x,y-2]
im.save(f'b8/sheets/{n}.png');print(n,im.size)
