import sys, soundfile as sf, numpy as np
from scipy.signal import resample_poly, welch
def meas(x,sr):
    y=resample_poly(x,1,3) if sr==48000 else x; fs=sr//3 if sr==48000 else sr
    W=int(fs*0.04);H=int(fs*0.01);lo=int(fs/500);hi=int(fs/120)
    f0=[];act=0;vo=0
    for i in range(0,len(y)-W,H):
        fr=y[i:i+W]
        if np.sqrt((fr**2).mean())<10**(-45/20): continue
        act+=1
        fr=fr-fr.mean();ac=np.correlate(fr,fr,'full')[W-1:]
        if ac[0]<=0: continue
        ac=ac/ac[0];k=lo+int(np.argmax(ac[lo:hi]))
        if ac[k]>0.45: vo+=1;f0.append(fs/k)
    f,P=welch(y,fs,nperseg=2048)
    return dict(f0=round(float(np.median(f0)) if f0 else 0,1),voiced=round(100*vo/max(act,1),1),hf=round(float(P[f>4000].sum()/P.sum()),3),act=round(act*H/fs,1))
if __name__=='__main__':
    for n in sys.argv[1:]:
        x,sr=sf.read(n)
        if x.ndim>1:x=x.mean(1)
        print(n,meas(x,sr))
