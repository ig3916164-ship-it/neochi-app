# 語と語の間を約2秒に広げる（語の直前の小さな息は、そのまま語の前に残す）
import soundfile as sf,numpy as np,pyloudnorm as pyln,sys,json
def segs(x,sr,th=-45,merge=.2,minlen=.1):
    w=int(sr*.02);e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'));act=e>10**(th/20)
    out=[];i=0;N=len(x);G=int(sr*merge)
    while i<N:
        if act[i]:
            j=i;g=0
            while j<N and g<G: g=0 if act[j] else g+1; j+=1
            if (j-g-i)/sr>minlen: out.append([i,j-g])
            i=j
        else:i+=1
    return out
def build(src,dst,gap=2.0):
    x,sr=sf.read(src);x=x if x.ndim==1 else x.mean(1)
    S=segs(x,sr);rms=[20*np.log10(np.sqrt((x[a:b]**2).mean())+1e-9) for a,b in S]
    med=np.median([r for (a,b),r in zip(S,rms) if (b-a)/sr>=.7] or rms)
    kind=['b' if ((b-a)/sr<.75 and r<med-4) else 'w' for (a,b),r in zip(S,rms)]
    units=[];pend=None
    for (a,b),k in zip(S,kind):
        if k=='b': pend=(a,b);continue
        units.append(dict(b=pend,w=(a,b)));pend=None
    pad=lambda a,b:(max(0,a-int(sr*.04)),min(len(x),b+int(sr*.12)))
    out=[np.zeros(int(sr*.6))];nb=0
    for i,u in enumerate(units):
        wa,wb=pad(*u['w'])
        if u['b']:
            ba,bb=pad(*u['b']);ba=max(ba,0);pre=x[ba:wa];nb+=1
        else: pre=np.zeros(0)
        if i>0:
            sil=max(.35,gap-len(pre)/sr);out.append(np.zeros(int(sr*sil)))
        seg=np.concatenate([pre,x[wa:wb]]);f=int(sr*.01);seg[:f]*=np.linspace(0,1,f);f2=int(sr*.05);seg[-f2:]*=np.linspace(1,0,f2)
        out.append(seg)
    out.append(np.zeros(int(sr*1.2)));y=np.concatenate(out)
    L=pyln.Meter(sr).integrated_loudness(y);y*=10**((-26-L)/20);y*=min(1,.89/abs(y).max())
    sf.write(dst,y,sr,subtype='PCM_16');return dict(words=len(units),breaths=nb,len=round(len(y)/sr,1))
if __name__=='__main__':
    print(build(sys.argv[1],sys.argv[2]))
