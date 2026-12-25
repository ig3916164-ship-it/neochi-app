# 川辺の焚き火：水だけの正しいマスク（岩を除く）と、岩をよけて流れる向きの地図をつくる
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,cv2
W,H=756,1344;OY=440
water=[(205,96),(250,82),(300,92),(345,86),(338,104),(300,104),(258,114),(246,128),(252,158),(290,168),(322,186),(326,208),(372,212),(445,214),(452,238),(425,240),(262,312),(300,342),(336,352),(392,386),(396,406),(372,430),(340,446),(300,470),(268,488),(205,508),(166,538),(156,562),(178,584),(186,602),(166,640),(140,666),(126,700),(102,750),(90,800),(62,850),(40,903),(0,903),(0,318),(30,318),(34,280),(0,282),(0,250),(48,245),(60,205),(125,190),(135,165),(150,140),(180,125)]
rocks=[[(58,238),(95,213),(150,220),(190,240),(205,270),(192,290),(165,312),(110,306),(75,287),(60,262)],[(60,206),(90,192),(120,205),(110,218),(70,220)],[(200,206),(225,198),(246,207),(225,215)],[(275,201),(295,192),(312,203),(295,211)],[(262,312),(275,280),(310,262),(370,243),(430,240),(452,265),(430,300),(410,332),(340,341),(280,336)],[(320,191),(350,178),(378,190),(370,209),(330,211)],[(252,146),(270,120),(310,108),(341,118),(343,140),(310,160),(270,167)],[(300,161),(330,155),(335,172),(305,176)],[(28,300),(60,285),(96,300),(96,321),(50,326),(30,317)],[(70,481),(110,472),(150,481),(140,501),(90,508)],[(155,546),(190,505),(240,500),(266,530),(230,556),(180,563)],[(185,131),(215,131),(215,142),(190,142)]]
m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);d.polygon([(x,y+OY) for x,y in water],fill=255)
for r in rocks:d.polygon([(x,y+OY) for x,y in r],fill=0)
wm=np.asarray(m).astype(np.float32)/255
# 流れ：上流（上のふち）から下流（左下のふち）へ。岩と岸は通さない（ポテンシャル流）
S=4;w=cv2.resize(wm,(W//S,H//S),interpolation=cv2.INTER_AREA)>.45;h_,w_=w.shape;idx=-np.ones(w.shape,int);ys,xs=np.where(w);idx[ys,xs]=np.arange(len(ys));n=len(ys)
R=[];C=[];V=[];b=np.zeros(n)
for i,(y,x) in enumerate(zip(ys,xs)):
    if y*S<OY+100:R.append(i);C.append(i);V.append(1.);b[i]=1.;continue
    if y>=h_-2 or (x==0 and y*S>OY+560):R.append(i);C.append(i);V.append(1.);continue
    k=0
    for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
        a,c=y+dy,x+dx
        if 0<=a<h_ and 0<=c<w_ and w[a,c]:R.append(i);C.append(idx[a,c]);V.append(-1.);k+=1
    R.append(i);C.append(i);V.append(k+1e-5)
p=sl.spsolve(sp.csr_matrix((V,(R,C)),shape=(n,n)),b);P=np.zeros(w.shape);P[ys,xs]=p
gx=np.zeros(w.shape);gy=np.zeros(w.shape)
for y,x in zip(ys,xs):
    def g(y1,x1,y0,x0):
        o1=0<=y1<h_ and 0<=x1<w_ and w[y1,x1];o0=0<=y0<h_ and 0<=x0<w_ and w[y0,x0];return ((P[y1,x1] if o1 else P[y,x])-(P[y0,x0] if o0 else P[y,x]))/max(1,int(o1)+int(o0))
    gx[y,x]=-g(y,x+1,y,x-1);gy[y,x]=-g(y+1,x,y-1,x)
ln=np.hypot(gx,gy);ok=(w&(ln>1e-7)).astype(np.float32);dx=np.where(ok>0,gx/np.maximum(ln,1e-9),0);dy=np.where(ok>0,gy/np.maximum(ln,1e-9),0)
bl=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
wt=bl(ok,2.2)+1e-4;dx=bl(dx*ok,2.2)/wt;dy=bl(dy*ok,2.2)/wt;q=np.hypot(dx,dy)+1e-6;dx/=q;dy/=q
sp_=bl(np.minimum(ln/np.median(ln[w]),3)*ok,2)/wt;yy=np.arange(h_)[:,None]/h_;per=np.clip((yy-.38)/.35,0,1)*.75+.25   # 遠くは小さく見えるので、画面の上では遅い
sp_=np.clip(np.sqrt(np.maximum(sp_,0))*per/1.5,.05,1)
f=np.stack([dx*.5+.5,dy*.5+.5,sp_],-1);f=cv2.resize(f.astype(np.float32),(W//2,H//2),interpolation=cv2.INTER_CUBIC);Image.fromarray((f.clip(0,1)*255).astype(np.uint8)).save('sc3/riverfire_f.webp',quality=94,method=6)
# マスク：R=水 G=草 B=泡・波の白い所（写真の上で流してよい所）。底の石が見える所は、流さずに光だけ動かす
a=np.asarray(Image.open('gm/riverfire.png').convert('RGB')).astype(np.float32)/255;L=a@np.array([.3,.59,.11],np.float32)
foam=np.clip((cv2.GaussianBlur(L,(0,0),5)-.085)/.10,0,1)*np.clip((cv2.GaussianBlur(a[...,2]-a[...,0],(0,0),4)+.005)/.04,0,1)
er=cv2.GaussianBlur(cv2.erode(wm,np.ones((5,5))),(0,0),2.5);foam=cv2.GaussianBlur(foam*er,(0,0),4)*er
old=np.asarray(Image.open('sc3/riverfire_m.webp').convert('RGB')).astype(np.float32)/255
Image.fromarray((np.stack([er,old[...,1],foam],-1).clip(0,1)*255).astype(np.uint8)).save('sc3/riverfire2_m.webp',quality=88,method=6)
v=(np.clip(a*1.8,0,1)*255).astype(np.uint8).copy();v[...,0]=np.maximum(v[...,0],(er*70).astype(np.uint8))
for y in range(520,1340,26):
    for x in range(8,470,26):
        if er[y,x]>.5:
            i,j=y//2,x//2;u=f[i,j];cv2.arrowedLine(v,(x,y),(int(x+(u[0]-.5)*2*(8+26*u[2])),int(y+(u[1]-.5)*2*(8+26*u[2]))),(255,255,0),1,tipLength=.35)
W2=np.hstack([v[500:,:480],(np.repeat(foam[500:,:480,None],3,2)*255).astype(np.uint8)]);Image.fromarray(W2).save('/tmp/rv.png')
