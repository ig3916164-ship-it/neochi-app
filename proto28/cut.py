# 公式レシピの絵（単色の背景）から、物だけを切りぬく（飛び出す絵本の部品用）。背景とつながった所だけを透明にする
import numpy as np,cv2,os
from PIL import Image
os.makedirs('site/pop',exist_ok=True)
for i in range(10):
    im=cv2.imread(f'site/img/oc{i}.jpg');h,w=im.shape[:2];lab=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),1.2),cv2.COLOR_BGR2LAB).astype(np.float32)
    edge=np.concatenate([lab[:6].reshape(-1,3),lab[-6:].reshape(-1,3),lab[:,:6].reshape(-1,3),lab[:,-6:].reshape(-1,3)]);bg=np.median(edge,0)
    dist=np.sqrt((((lab-bg)*np.array([.6,1,1]))**2).sum(2))          # 明るさのちがいは少し甘く（影を背景あつかいにしすぎない）
    TH={2:6.5,6:5.5}.get(i,11);cand=(dist<TH).astype(np.uint8)                                  # 背景らしい色
    n,lbl=cv2.connectedComponents(cand,connectivity=4);keep=np.zeros(n,bool)
    for l in np.unique(np.concatenate([lbl[0],lbl[-1],lbl[:,0],lbl[:,-1]])):keep[l]=True
    keep[0]=False;bgm=keep[lbl]                                       # ふちとつながった背景だけ
    a=1-bgm.astype(np.float32);a=cv2.GaussianBlur(a,(0,0),1.3);a=np.clip((a-.35)/.5,0,1)
    # ふちに残る背景色を、物の色へ寄せる（色のにじみ取り）
    rgb=im[:,:,::-1].astype(np.float32);bgc=cv2.cvtColor(np.uint8([[bg]]),cv2.COLOR_LAB2RGB)[0,0].astype(np.float32)
    aa=np.clip(a,.25,1)[...,None];fg=np.clip((rgb-bgc*(1-aa))/aa,0,255)
    out=np.dstack([fg,a*255]).astype(np.uint8);ys,xs=np.where(a>.05);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    pim=Image.fromarray(out,'RGBA').crop((max(0,x0-6),max(0,y0-6),min(w,x1+7),min(h,y1+7)));pim.thumbnail((440,440),Image.LANCZOS);pim.save(f'site/pop/p{i}.png')
    print(i,'bg',bgc.astype(int),'cover %.0f%%'%(a.mean()*100),pim.size,os.path.getsize(f'site/pop/p{i}.png')//1024,'KB')
# 確認用：暗い背景に並べる
ims=[Image.open(f'site/pop/p{i}.png') for i in range(10)];s=Image.new('RGB',(5*240,2*240),(28,33,56))
for i,p in enumerate(ims):
    q=p.copy();q.thumbnail((220,220));s.paste(q,((i%5)*240+(240-q.width)//2,(i//5)*240+(240-q.height)//2),q)
s.save('/tmp/t29/p28/cut.png')
