# 羊の音声を1匹ずつに切り分けて、間を指定の秒数にそろえる
import sys,numpy as np,soundfile as sf
def segs(x,sr,merge):
    w=int(sr*.02);e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'));act=e>10**(-45/20)
    out=[];i=0;N=len(x);G=int(sr*merge)
    while i<N:
        if act[i]:
            j=i;g=0
            while j<N and g<G: g=0 if act[j] else g+1; j+=1
            out.append([i,j-g]);i=j
        else:i+=1
    return out
def split20(x,sr,want=20):
    best=None
    for m in np.arange(.5,2.2,.05):
        s=segs(x,sr,m)
        if len(s)==want: return s,m
        if best is None or abs(len(s)-want)<abs(len(best[0])-want): best=(s,m)
    return best
if __name__=='__main__':
    src,dst,gap=sys.argv[1],sys.argv[2],float(sys.argv[3])
    x,sr=sf.read(src)
    if x.ndim>1:x=x.mean(1)
    fine=segs(x,sr,.3);s=[];m=0
    for a,b in fine:
        if s and (b-s[-1][0])/sr<=2.9 and (a-s[-1][1])/sr<1.0: s[-1][1]=b
        else: s.append([a,b])
    print('pieces',len(s),'merge',round(m,2),[round((b-a)/sr,1) for a,b in s])
    pad=lambda a,b:(max(0,a-int(sr*.06)),min(len(x),b+int(sr*.25)))
    parts=[np.zeros(int(sr*.5))]
    for k,(a,b) in enumerate(s):
        a,b=pad(a,b);p=x[a:b].copy();f=int(sr*.01);p[:f]*=np.linspace(0,1,f);f2=int(sr*.06);p[-f2:]*=np.linspace(1,0,f2)
        parts.append(p);parts.append(np.zeros(int(sr*gap)))
    y=np.concatenate(parts);sf.write(dst,y,sr,subtype='PCM_16');print('len',round(len(y)/sr,1))
