# 夜間飛行（12/25夜・その4）：機体を「夜の明るさ」に直した写真（planeS2 / planeR2）から、機体だけを切り出す
#   形（透明）は前と同じ planeRg。色は新しい写真。ふちに背景の灯りがにじまないよう、ふちの色は機体の内側の色でうめる
import sys,numpy as np,cv2
from PIL import Image
from prep_plane3 import load,blur
def fg(n,g='planeRg',sh=(0,0)):
    im=load(n);G=load(g).astype(np.float32)/255
    if sh!=(0,0):im=np.roll(np.roll(im,sh[1],0),sh[0],1)
    gr=G[...,1]-np.maximum(G[...,0],G[...,2]);air=1-np.clip((gr-.10)/.22,0,1);air=blur(air,.8)
    inside=cv2.erode((air>.97).astype(np.uint8),np.ones((5,5)));band=((air>.004)&(inside==0)).astype(np.uint8)*255
    # ふちの色は「いちばん近い機体の内側の画素」の色にする（外の街の灯りを拾わないように）
    d,lab=cv2.distanceTransformWithLabels((inside==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    idx=np.zeros(lab.max()+1,np.int64);flat=np.arange(im.shape[0]*im.shape[1]).reshape(im.shape[:2]);idx[lab[inside==1]]=flat[inside==1]
    fill=im.copy();b=band>0;fill[b]=im.reshape(-1,3)[idx[lab[b]]];sm=cv2.GaussianBlur(fill,(0,0),1.2);fill[b]=sm[b]
    Image.fromarray(np.dstack([fill,(air*255).astype(np.uint8)]),'RGBA').save(f'sc3/{n}_fg.webp',quality=92,method=6,exact=True)
    a=air[...,None];L=(fill.astype(np.float32)/255);print(n,'機体の明るさ（平均）',float((L*a).sum()/a.sum()/3))
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,_,s=a.partition(':');fg(n,sh=tuple(int(v) for v in s.split(',')) if s else (0,0))
