import struct,soundfile as sf,numpy as np,pyloudnorm as pyln,sys,json,random
sys.path.insert(0,'/home/claude/work/ono3')
from gap2 import segs
from breathsoft import soften
def unpack(p):
    d=open(p,'rb').read();i=0;ks=[]
    while i<len(d):
        k=d[i:i+24].decode().strip();i+=24;L=struct.unpack('<I',d[i:i+4])[0];i+=4;open(k+'.wav','wb').write(d[i:i+L]);i+=L;ks.append(k)
    return ks
def units(k):
    x,sr=sf.read(k+'.wav');x=x if x.ndim==1 else x.mean(1)
    S=segs(x,sr);rms=[20*np.log10(np.sqrt((x[a:b]**2).mean())+1e-9) for a,b in S]
    med=np.median([r for (a,b),r in zip(S,rms) if (b-a)/sr>=.6] or rms)
    U=[];pend=None
    for (a,b),r in zip(S,rms):
        if (b-a)/sr<.75 and r<med-4: pend=(a,b);continue
        wa,wb=max(0,a-int(sr*.04)),min(len(x),b+int(sr*.12))
        pre=x[max(0,pend[0]-int(sr*.04)):wa] if pend else np.zeros(0)
        w=x[wa:wb].copy();f=int(sr*.01);w[:f]*=np.linspace(0,1,f);f2=int(sr*.05);w[-f2:]*=np.linspace(1,0,f2)
        U.append(dict(pre=pre,w=w,dur=(b-a)/sr,src=k));pend=None
    return U,sr
def classify(U):
    d=np.array([u['dur'] for u in U]);t=(np.percentile(d,25)+np.percentile(d,75))/2
    for u in U:u['t']='W' if u['dur']>t else 'S'
    return t
SUYA=[('W',0,2.0),('W',0,2.0),('S',0,2.0),('W',0,4.0),('S',0,2.0),('S',0,2.2),('S',1,2.4),('S',0,2.0),('W',0,2.0),('S',1,3.0),('W',0,2.0),('W',0,4.0),('S',0,2.0),('S',1,2.6),('W',0,2.0),('S',0,2.0),('S',0,2.2),('S',0,2.0),('W',0,4.2),('S',1,2.4),('W',0,2.0),('S',0,2.0)]
TORON=[('T',0,g) for g in [2.0,2.3,2.0,3.5,2.1,2.0,2.6,2.0,2.2,4.0,2.0,2.3,2.0,2.5,2.0,2.2,2.0]]
def build(pool,plan,sr,dst,target=45):
    rng=random.Random(7);last=None;out=[np.zeros(int(sr*.6))];t=.6;cnt={}
    for typ,soft,gap in plan:
        cand=[u for u in pool if u['t']==typ or typ=='T'] or pool
        cand=[u for u in cand if u is not last] or cand
        cand.sort(key=lambda u:cnt.get(id(u),0));m=min(cnt.get(id(u),0) for u in cand)
        u=rng.choice([c for c in cand if cnt.get(id(c),0)==m]);cnt[id(u)]=cnt.get(id(u),0)+1;last=u
        g=10**(-5/20) if soft else 1.0
        seg=np.concatenate([u['pre'],u['w']*g]);out.append(seg);t+=len(seg)/sr
        if t>target-1.5:break
        sil=max(.35,gap-len(u['pre'])/sr);out.append(np.zeros(int(sr*sil)));t+=sil
    out.append(np.zeros(int(sr*1.2)));y=np.concatenate(out)
    L=pyln.Meter(sr).integrated_loudness(y);y*=10**((-26-L)/20);y*=min(1,.89/abs(y).max())
    sf.write('tmp_'+dst,y,sr,subtype='PCM_16');r=soften('tmp_'+dst,dst);return round(len(y)/sr,1),r
