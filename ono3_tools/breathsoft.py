# 息継ぎを「かすかに聞こえる」程度まで下げる（単独の息は-14dB、語の頭にくっついた吸う息も-14dB）
import soundfile as sf,numpy as np,sys
from gap2 import segs
def env_db(x,sr):
    w=int(sr*.02);return 20*np.log10(np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))+1e-9)
def soften(src,dst,att=-14):
    x,sr=sf.read(src);x=x if x.ndim==1 else x.mean(1);g=np.ones(len(x))
    S=segs(x,sr,th=-50,merge=.2,minlen=.08);e=env_db(x,sr)
    lv=[np.percentile(e[a:b],90) for a,b in S];med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.6] or lv)
    A=10**(att/20);nb=nw=0;f=int(sr*.03)
    def dip(a,b):
        g[a:b]=np.minimum(g[a:b],A)
        if a-f>0:g[a-f:a]=np.minimum(g[a-f:a],np.linspace(1,A,f))
        if b+f<len(g):g[b:b+f]=np.minimum(g[b:b+f],np.linspace(A,1,f))
    for (a,b),l in zip(S,lv):
        if (b-a)/sr<.75 and l<med-4: dip(a,b);nb+=1;continue
        core=np.where(e[a:b]>l-8)[0]
        if len(core) and core[0]/sr>.15:
            on=a+core[0]-int(sr*.03)
            if (on-a)/sr<.9: dip(a,on);nw+=1
    sf.write(dst,x*g,sr,subtype='PCM_16');return dict(alone=nb,head=nw)
