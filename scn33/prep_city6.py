# 夜間飛行⑥（12/25 23:30「夜景をもっとリアルに。規則的すぎる」）：真上から見た街の灯りの絵を、ふぞろいな街なみの写真ふうの絵（Gemini）から作りなおす
#  gm/cityJ.png（近く用：日本の街ふう。曲がった道・川・公園の暗がり） → sc3/cityC.webp（2倍に引きのばして 1326×2496）
#  gm/cityK.png（遠く用：広い範囲。明るい中心部・高速道路・暗い山や川） → sc3/cityD.webp（663×1248）
# くり返しの継ぎ目：前は「2枚をなだらかに重ねる」→ 道が二重に見える帯ができた。今回は「ぐにゃぐにゃの線で切りかえる」ので、二重にならない
import sys,os,numpy as np,cv2
from PIL import Image
def load(n):
    im=np.asarray(Image.open(f'gm/{n}.png').convert('RGB')).copy();im[-2:]=im[-3];im[671:673]=im[670];return im.astype(np.float32)
def wnoise(h,w,sig,seed,wrapx=False,wrapy=False):
    r=np.random.RandomState(seed).rand(h,w).astype(np.float32)
    px=int(sig*4) if wrapx else 0;py=int(sig*4) if wrapy else 0
    if px or py:r=np.pad(r,((py,py),(px,px)),mode='wrap')
    r=cv2.GaussianBlur(r,(0,0),sig)
    if px or py:r=r[py:r.shape[0]-py or None,px:r.shape[1]-px or None]
    r=(r-r.mean())/(r.std()+1e-6);return np.clip(r*.22,-.5,.5)          # だいたい −0.5〜0.5
def tile2(a,w=663,h=1248,seed=3):
    H,W=a.shape[:2];mx,my=W-w,H-h
    rx=(np.arange(mx)+.5)/mx;n=wnoise(H,mx,14,seed)                       # 横の継ぎ目（たてに走る、ぐにゃぐにゃの線）
    ax=np.clip((rx[None,:]-.5+n*.9)/.07+.5,0,1)[...,None]
    b=a[:,:w].copy();b[:,:mx]=a[:,:mx]*ax+a[:,w:]*(1-ax)
    ry=(np.arange(my)+.5)/my;n=wnoise(my,w,14,seed+1,wrapx=True)          # たての継ぎ目（横に走る線。左右でつながるように）
    ay=np.clip((ry[:,None]-.5+n*.9)/.07+.5,0,1)[...,None]
    c=b[:h].copy();c[:my]=b[:my]*ay+b[h:]*(1-ay);return c
def wrapblur(f,s):
    p=int(s*4)+1;g=np.pad(f,((p,p),(p,p),(0,0)),mode='wrap');return cv2.GaussianBlur(g,(0,0),s)[p:-p,p:-p]
def city(src,out,up,gain,q=88,loc=.35,shp=.6):
    im=tile2(load(src)).clip(0,255).astype(np.uint8)
    if up>1:
        p=8;g=np.pad(im,((p,p),(p,p),(0,0)),mode='wrap');g=cv2.resize(g,(g.shape[1]*up,g.shape[0]*up),interpolation=cv2.INTER_LANCZOS4);im=g[p*up:-p*up,p*up:-p*up]
    f=(im.astype(np.float32)/255)**2.2;f=np.clip(f-loc*wrapblur(f,9*up)+shp*(f-wrapblur(f,1.2*up)),0,None)*gain
    o=(np.clip(f,0,1)**(1/2.2)*255).astype(np.uint8);Image.fromarray(o).save(f'sc3/{out}.webp',quality=q,method=6)
    s=(o.astype(np.float32)/255)**2;print(out,o.shape,os.path.getsize(f'sc3/{out}.webp')//1024,'KB  明るさ(2乗の平均)',s.mean((0,1)).round(4));return o
def stat(n):
    o=np.asarray(Image.open(f'sc3/{n}.webp').convert('RGB')).astype(np.float32)/255;s=o**2;print(n,o.shape,'明るさ(2乗の平均)',s.mean((0,1)).round(4),'上位1%',np.percentile(s.mean(2),99).round(3))
if __name__=='__main__':
    stat('cityA');stat('cityB')
    a=city('cityJ','cityC',2,float(sys.argv[1]) if len(sys.argv)>1 else 1.15,q=80);b=city('cityK','cityD',1,float(sys.argv[2]) if len(sys.argv)>2 else 1.25)
    stat('cityC');stat('cityD')
    # 継ぎ目の確認用：2×2に並べた絵
    Image.fromarray(np.tile(a[::4,::4],(2,2,1))).save('/tmp/cityC_22.png');Image.fromarray(np.tile(b[::2,::2],(2,2,1))).save('/tmp/cityD_22.png')
