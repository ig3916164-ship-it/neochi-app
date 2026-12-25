# 新しい4シーンのバリエーション（12/26朝）：写真（Gemini）→ webp と、動かす範囲のマスク（赤=水または雨・雪の見える所 緑=ゆれる物 青=空・星／手前の柱／光のすじ）
#   python3 prep_var6.py [名前…]   名前：engawaR engawaM engawaZ tentS tentR tentL shishiA shishiW shishiD caveG caveL caveS
import sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
W,H=756,1344
def load(n):
    a=np.asarray(Image.open(f'gm/{n}.png').convert('RGB')).copy();a[671:673]=a[670];a[-2:]=a[-3];return a
def save(a,n,q=86):Image.fromarray(a).save(f'sc3/{n}.webp',quality=q,method=6)
def poly(pts,blur=6):
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon(pts,fill=255);return np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)/255
def bl(a,s):return cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def mask(r,g,b,n):
    z=np.zeros((H,W),np.float32);a=np.stack([x if x is not None else z for x in (r,g,b)],-1);im=Image.fromarray((a.clip(0,1)*255).astype(np.uint8));im.save(f'sc3/{n}_m.webp',quality=82,method=6);im.resize((252,448)).save(f'/tmp/{n}_m.png')
def ch(a):f=a.astype(np.float32)/255;return f[...,0],f[...,1],f[...,2]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
A=sys.argv[1:] or 'engawaR engawaM engawaZ tentS tentR tentL shishiA shishiW shishiD caveG caveL caveS'.split()
BOARD=[(110,940),(756,1090),(756,1344),(0,1344),(0,900)]                                    # 縁側の板（ゆらさない・雨も降らない）
def veg(r,g,b,red=0):
    L=r*.3+g*.59+b*.11;v=np.clip((g-np.maximum(r*1.04,b*.97))/.03,0,1)
    if red:v=np.maximum(v,np.clip((r-np.maximum(g*1.3,b*1.5))/.04,0,1)*np.clip((L-.05)/.05,0,1))
    return v
for n in A:
    if n in('engawaR','engawaM'):
        a=load(n);save(a,n);r,g,b=ch(a)
        leaf=veg(r,g,b,n=='engawaM')*np.clip((yy-400)/60,0,1)*np.clip((xx-118)/20,0,1)*(1-poly(BOARD,8))
        if n=='engawaR':
            out=poly([(120,448),(756,190),(756,1085),(120,940)],5)                           # 屋根の外（空と庭）。軒の線より下、柱より右、板より上
            mask(out,bl(leaf,2.5),None,n)
        else:
            sky=np.clip((b-r*1.25-.02)/.05,0,1)*np.clip((b-g*1.02)/.04,0,1)*np.clip((700-yy)/40,0,1)
            L=r*.3+g*.59+b*.11;moon=bl((L>.55).astype(np.float32)*(yy<700),14);sky*=1-np.clip(moon*6,0,1)   # 月とそのまわりは、またたかせない
            mask(None,bl(leaf,2.5),bl(sky,2),n)
    if n=='engawaZ':
        # 風鈴のアップ：短冊（明るい紙）を切りぬいて別の絵にし、うしろは短冊を消してうめる
        a=load(n);r,g,b=ch(a);L=r*.3+g*.59+b*.11
        m=((L>.42)&(xx>300)&(xx<460)&(yy>560)&(yy<930)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));nn,lab,st,_=cv2.connectedComponentsWithStats(m,8);k=1+np.argmax(st[1:,4]);tz=(lab==k).astype(np.uint8)
        ys,xs=np.where(tz>0);print('短冊 x',xs.min(),xs.max(),'y',ys.min(),ys.max())
        big=cv2.dilate(tz,np.ones((19,19),np.uint8)).astype(np.float32);keep=(1-big)[...,None];af=a.astype(np.float32);fillc=a.astype(np.float32)
        for sg in (18,36,72):num=cv2.GaussianBlur(af*keep,(0,0),sg);den=cv2.GaussianBlur(keep[...,0],(0,0),sg)[...,None];ok=(den>.12);fillc=np.where((big[...,None]>0)&ok&(fillc==af),num/np.maximum(den,1e-3),fillc)
        rng=np.random.default_rng(3);fillc+=rng.normal(0,2.2,fillc.shape[:2])[...,None];soft=np.clip(bl(big,6)*1.25,0,1)[...,None];bg=(af*(1-soft)+fillc*soft).clip(0,255).astype(np.uint8);save(bg,n)   # うしろは、もともとぼけているので、広めにぼかしてなじませる
        al=bl(cv2.erode(tz,np.ones((3,3),np.uint8)),.9);rgba=np.dstack([a,(al*255).clip(0,255)]).astype(np.uint8);rgba[...,:3][tz==0]=a[tz>0].mean(0).astype(np.uint8)
        Image.fromarray(rgba,'RGBA').save(f'sc3/{n}_t.webp',quality=92,method=6,exact=True)
        leaf=veg(r,g,b)*np.clip((yy-300)/80,0,1)*(1-poly([(0,960),(520,1080),(756,1344),(0,1344)],10))*(1-poly([(270,250),(490,250),(490,960),(270,960)],20))
        mask(None,bl(leaf,4)*.7,None,n)
        Image.fromarray(np.concatenate([bg[380:1000,150:610],a[380:1000,150:610]],1)).resize((460,310)).save('/tmp/engZ_chk.png')
    if n in('tentS','tentR'):
        a=load(n);save(a,n);r,g,b=ch(a)
        door=np.clip((.05-(r-b))/.05,0,1)*poly([(70,405),(215,405),(360,880),(360,1040),(70,1040)],5)   # 入口の外（布はあたたかい色なので、色で分ける）
        door=bl(cv2.morphologyEx((door>.5).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),2.5)
        wall=poly([(150,0),(756,0),(756,640),(300,640),(120,300)],40)
        mask(door,wall*(.8 if n=='tentS' else 0),None,n)
    if n=='tentL':
        a=load(n);save(a,n);r,g,b=ch(a);cold=np.clip((b-r*1.08)/.05,0,1)
        sky=cold*np.clip((672-yy)/14,0,1)*np.clip((yy-330)/20,0,1);lake=cold*np.clip((yy-752)/10,0,1)*np.clip((945-yy)/12,0,1)*poly([(95,740),(690,740),(700,960),(80,960)],6)
        mask(bl(lake,2),None,bl(sky,1.5),n)
    if n in('shishiA','shishiW'):
        a=load(n);save(a,n);r,g,b=ch(a);L=r*.3+g*.59+b*.11
        pond=poly([(95,1010),(130,985),(250,975),(330,960),(445,945),(480,975),(560,1000),(640,1005),(680,1090),(640,1150),(590,1160),(560,1185),(470,1185),(300,1215),(215,1175),(120,1150),(80,1080)],7)
        v=veg(r,g,b,n=='shishiA')*np.clip((L-.05)/.05,0,1)
        if n=='shishiW':v=np.maximum(v,np.clip((L-.2)/.2,0,1)*.6)                              # 雪をかぶった葉も少しゆらす
        plants=v*np.maximum.reduce([poly([(0,40),(250,40),(250,320),(0,340)],12),poly([(470,0),(756,0),(756,200),(500,150)],12),poly([(0,350),(150,380),(170,672),(120,800),(0,800)],12),poly([(660,470),(756,470),(756,640),(660,640)],10)])
        mask(pond,bl(plants,2),poly([(299,604),(355,604),(355,870),(299,870)],1.2),n)
    if n=='shishiD':
        # 朝：同じ絵から筒だけ消した絵（shishiDB）との差で、朝の光の筒を切りぬく（夜と同じやり方）
        a=load('shishiD');b_=load('shishiDB');d=np.abs(a.astype(np.float32)-b_.astype(np.float32)).max(-1)
        m=(cv2.GaussianBlur(d,(0,0),1.5)>26).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((11,11),np.uint8));nn,lab,st,_=cv2.connectedComponentsWithStats(m,8);k=1+np.argmax(st[1:,4]);arm=(lab==k).astype(np.uint8)
        core=cv2.erode(arm,np.ones((25,25),np.uint8));ys,xs=np.where(core>0);P=np.stack([xs,ys],1).astype(np.float32);c0=P.mean(0);u_,s_,vt=np.linalg.svd(P-c0,full_matrices=False);ax=vt[0]*(1 if vt[0][0]>0 else -1);nr=np.array([-ax[1],ax[0]])
        ys,xs=np.where(arm>0);Q=np.stack([xs,ys],1).astype(np.float32)-c0;al_=Q@ax;pe=Q@nr;inb=np.abs(pe)<60;hw=float(np.percentile(np.abs(pe[inb]),96))+2;t0,t1=float(np.percentile(al_[inb],.3)),float(np.percentile(al_[inb],99.7))
        G=np.stack([xx-c0[0],yy-c0[1]],-1);ga=G@ax;gp=G@nr;band=((np.abs(gp)<hw)&(ga>t0-3)&(ga<t1+3)).astype(np.uint8)
        hull=cv2.convexHull(cv2.findContours(arm&band,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][0]);hm=np.zeros((H,W),np.uint8);cv2.fillConvexPoly(hm,hull,1);hm&=band;hm=cv2.erode(hm,np.ones((3,3),np.uint8));al=cv2.GaussianBlur(hm.astype(np.float32),(0,0),1.0)
        ys,xs=np.where(hm>0);print('朝の筒：向き',ax.round(3),'太さの半分',round(hw,1),'長さ',round(t1-t0),'まん中',c0.round(1),'範囲 x',xs.min(),xs.max(),'y',ys.min(),ys.max(),'口の先',(c0+ax*t0).round(0),'軸x=372での高さ',round(float(c0[1]+(372-c0[0])/ax[0]*ax[1]),1))
        closed=cv2.morphologyEx(arm,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));notch=((hm>0)&(closed==0)&(xx>292)&(xx<362)).astype(np.uint8);notch=cv2.dilate(notch,np.ones((5,5),np.uint8))&hm
        src=a.astype(np.float32).copy();fill=src.copy();w8=np.zeros((H,W),np.float32)
        for sft in (-75,75,-120,120):
            M=np.float32([[1,0,ax[0]*sft],[0,1,ax[1]*sft]]);sh=cv2.warpAffine(src,M,(W,H));ok=cv2.warpAffine(((closed>0)&(notch==0)).astype(np.float32),M,(W,H));use=(ok>.9)&(w8<.5)&(notch>0);fill[use]=sh[use];w8[use]=1
        rgba=np.dstack([fill,al*255]).clip(0,255).astype(np.uint8);Image.fromarray(rgba,'RGBA').save('sc3/shishiD_arm.webp',quality=90,method=6,exact=True)
        grow=cv2.GaussianBlur(cv2.dilate(hm,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),2.5)[...,None];bg=(a*(1-grow)+b_*grow).clip(0,255).astype(np.uint8);save(bg,'shishiD')
        r,g,b=ch(a);L=r*.3+g*.59+b*.11
        pond=poly([(95,1010),(130,985),(250,975),(330,960),(445,945),(480,975),(560,1000),(640,1005),(680,1090),(640,1150),(590,1160),(560,1185),(470,1185),(300,1215),(215,1175),(120,1150),(80,1080)],7)
        plants=veg(r,g,b)*np.clip((L-.05)/.05,0,1)*np.maximum.reduce([poly([(0,40),(250,40),(250,320),(0,340)],12),poly([(470,0),(756,0),(756,200),(500,150)],12),poly([(0,350),(150,380),(170,672),(120,800),(0,800)],12),poly([(660,470),(756,470),(756,640),(660,640)],10)])
        mask(pond,bl(plants,2),poly([(299,604),(355,604),(355,870),(299,870)],1.2),n)
        Image.fromarray(np.concatenate([bg[380:920,60:720],(rgba[380:920,60:720,:3]*(rgba[380:920,60:720,3:]/255.)).astype(np.uint8)],1)).resize((660,270)).save('/tmp/shD_chk.png')
    if n in('caveG','caveL'):
        a=load(n);save(a,n,88);b0=load('cave');r,g,b=ch(b0)                                   # 水面の形は、もとの鍾乳洞と同じ
        wat=np.clip((b-r*1.12)/.05,0,1)*np.clip((g-r*1.05)/.04,0,1)*np.clip((yy-742)/14,0,1);wat=bl(cv2.morphologyEx(wat,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),3)
        r,g,b=ch(a);glow=np.clip((b-r*1.2)/.08,0,1)*np.clip((720-yy)/30,0,1) if n=='caveG' else None  # 土ボタルの光る所（天井がわ）
        mask(wat,None,bl(cv2.dilate(glow,np.ones((7,7),np.uint8)),2) if glow is not None else None,n)
    if n=='caveS':
        a=load(n);save(a,n,88);r,g,b=ch(a)
        wat=np.clip((g-r*1.10)/.05,0,1)*np.clip((b-r*.95)/.05,0,1)*np.clip((yy-862)/12,0,1)
        wat=bl(cv2.morphologyEx(wat,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),3)
        vine=veg(r,g,b)*np.clip((560-yy)/60,0,1)*np.clip((yy-150)/40,0,1)                      # 穴のふちの、たれた草やつる
        shaft=poly([(320,250),(440,250),(560,965),(335,965)],22)*np.clip((985-yy)/50,0,1)       # 光のすじ
        mask(wat,bl(vine,2.5)*.8,shaft,n)
    print('ok',n)
