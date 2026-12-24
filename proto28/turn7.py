# めくる紙を、写真のコマ送りではなく計算で動かすための材料：左右のページの形（なぞった線）と、ページの絵をまっすぐにのばした画像
import numpy as np,cv2,json
im=cv2.imread('site/ph/open.jpg');K=24
SP0=(583,552);SP1=(583,744)
FR=[(583,552),(590,546),(600,538),(620,531),(640,528),(660,526),(680,526),(700,527),(720,529),(740,531),(760,534),(780,537),(800,539),(820,541),(840,542),(860,543),(880,544),(900,545),(920,545),(936,546)]
NR=[(583,744),(590,733),(600,722),(620,714),(640,712),(680,711),(720,711),(740,712),(760,714),(780,716),(800,718),(820,721),(840,723),(860,725),(880,727),(900,729),(920,731),(960,734),(1000,737),(1046,739)]
FL=[(583,552),(574,553),(568,549),(560,544),(540,534),(520,529),(500,527),(480,526),(460,527),(440,528),(420,530),(400,533),(380,535),(360,538),(340,540),(320,542),(300,543),(280,544),(260,545),(240,546),(221,548)]
NL=[(583,744),(575,742),(560,736),(540,726),(520,720),(500,715),(480,712),(460,711),(440,711),(420,712),(400,713),(380,715),(360,717),(340,719),(320,722),(300,725),(280,727),(260,729),(240,731),(200,734),(140,738),(108,740)]
def samp(P,n):  # xについて等間隔に n+1 点
    P=np.array(P,float);x0,x1=P[0,0],P[-1,0];xs=np.linspace(x0,x1,n+1);o=np.argsort(P[:,0]);return np.c_[xs,np.interp(xs,P[o,0],P[o,1])]
G={k:samp(v,K) for k,v in dict(FR=FR,NR=NR,FL=FL,NL=NL).items()}
def tex(F,N,w=420,h=300):
    u=np.linspace(0,1,w);v=np.linspace(0,1,h)[:,None];fx=np.interp(u,np.linspace(0,1,K+1),F[:,0]);fy=np.interp(u,np.linspace(0,1,K+1),F[:,1]);nx=np.interp(u,np.linspace(0,1,K+1),N[:,0]);ny=np.interp(u,np.linspace(0,1,K+1),N[:,1])
    return cv2.remap(im,((1-v)*fx+v*nx).astype(np.float32),((1-v)*fy+v*ny).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite('site/ph/pg_r.jpg',tex(G['FR'],G['NR']),[cv2.IMWRITE_JPEG_QUALITY,88]);cv2.imwrite('site/ph/pg_l.jpg',tex(G['FL'],G['NL']),[cv2.IMWRITE_JPEG_QUALITY,88])
json.dump({k:[[round(float(a),1),round(float(b),1)] for a,b in v] for k,v in G.items()},open('turn7.json','w'))
d=im.copy()
for k,c in(('FR',(0,255,0)),('NR',(0,255,0)),('FL',(255,0,255)),('NL',(255,0,255))):cv2.polylines(d,[G[k].astype(np.int32)],False,c,1)
cv2.line(d,tuple(map(int,G['FR'][-1])),tuple(map(int,G['NR'][-1])),(0,255,0),1);cv2.line(d,tuple(map(int,G['FL'][-1])),tuple(map(int,G['NL'][-1])),(255,0,255),1)
cv2.imwrite('/tmp/t31/trace.png',cv2.resize(d[480:790,60:1120],None,fx=1.4,fy=1.4));cv2.imwrite('/tmp/t31/texs.png',np.hstack([cv2.imread('site/ph/pg_l.jpg'),cv2.imread('site/ph/pg_r.jpg')]))
