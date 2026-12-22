# 息っぽさの目安：声の部分のHNR（高いほど息が少ない）と、4kHz以上のエネルギー比（低いほど息が少ない）
import soundfile as sf,numpy as np,sys
def measure(f):
    x,sr=sf.read(f);x=x if x.ndim==1 else x.mean(1)
    if sr!=16000:
        import scipy.signal as ss;x=ss.resample_poly(x,16000,sr);sr=16000
    N=int(sr*.04);H=int(sr*.01);hn=[];hf=[]
    lo,hi=int(sr/400),int(sr/80)
    for i in range(0,len(x)-N,H):
        w=x[i:i+N]*np.hanning(N);e=(w**2).sum()
        if e<1e-4:continue
        ac=np.correlate(w,w,'full')[N-1:];ac/=ac[0]+1e-12
        # ハニング窓の自己相関で補正
        wa=np.correlate(np.hanning(N),np.hanning(N),'full')[N-1:];wa/=wa[0]
        r=(ac[lo:hi]/wa[lo:hi]).max();r=min(r,.999)
        if r>.45:
            hn.append(10*np.log10(r/(1-r)))
            S=np.abs(np.fft.rfft(w))**2;fq=np.fft.rfftfreq(N,1/sr);hf.append(10*np.log10(S[fq>4000].sum()/S.sum()+1e-12))
    return round(float(np.median(hn)),1),round(float(np.median(hf)),1),len(hn)
if __name__=='__main__':
    for f in sys.argv[1:]:print(f,measure(f))
