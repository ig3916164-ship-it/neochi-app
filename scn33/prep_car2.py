# 12/25：車の窓枠（本物の比率）と電車の車内。緑を抜いて透明に。窓の位置（緑の範囲）も書き出す
import numpy as np,cv2,os,sys,json
sys.argv=['x'];exec(open('prep_plates.py').read().split("for n in ['fire'")[0])
exec('def keyout'+open('prep_plates.py').read().split('def keyout')[1].split("for n in ['wingA'")[0])
R={}
for n,flip in [('carJ',0),('carK',0),('carL',0),('carE',1),('carF',1),('carG',1),('trainB',0),('trainC',0),('trainD',0),('carI',0)]:
    if not os.path.exists(f'gm/{n}.png'):continue
    im=rd(n)
    if flip:im=im[:,::-1]
    fg,a=keyout(im);a=np.where(a>.985,1,a);c=solidify(fg,a,8);c=np.where((a>.97)[...,None],fg,c);o=np.dstack([c,a]);wr(n+'.webp',(np.clip(o,0,1)*255).astype(np.uint8),88)
    ys,xs=np.where(a<.5);h,w=a.shape;R[n]=[round(xs.min()/w,4),round(ys.min()/h,4),round(xs.max()/w,4),round(ys.max()/h,4)];print(n,R[n])
json.dump(R,open('win.json','w'))
