"""耳元配置（記事のdearVR MICRO: 方位80度・高さ16度 の代わり）
球形の頭モデル: 到達時間差 + 頭の影フィルター(Brown-Duda) + 近い耳の音量差、小さな部屋の響き、ごく小さい空気音"""
import numpy as np
from scipy.signal import lfilter, fftconvolve, bilinear
A=0.0875; C=343.0
def shadow(x, th, sr):
    # th: 音源と耳の軸のなす角(rad)
    amin, thmin = 0.1, np.deg2rad(150)
    alpha = 1+amin/2+(1-amin/2)*np.cos(th/thmin*np.pi)
    beta = 2*C/A
    b,a = bilinear([alpha, beta],[1, beta], sr)
    return lfilter(b,a,x)
def place(x, az_deg, sr):
    """az>0 = 右。モノラル→ステレオ"""
    az=np.deg2rad(az_deg)
    out=[]
    for ear in (-1,+1):                       # L, R
        th=np.arccos(np.clip(np.sin(az)*ear, -1, 1))   # 耳の軸との角
        y=shadow(x, th, sr)
        # 到達時間差(Woodworth)
        d = (A/C)*(1-np.cos(th)) if th<=np.pi/2 else (A/C)*(th-np.pi/2+1)
        n=int(round(d*sr)); y=np.concatenate([np.zeros(n),y])
        y*=10**(5.5*np.cos(th)/20)           # 近い耳ほど大きい
        out.append(y)
    L=max(map(len,out)); out=[np.pad(o,(0,L-len(o))) for o in out]
    return np.stack(out,1)
def room(st, sr, seed=7, level_db=-20.5, dur=0.22):
    rng=np.random.default_rng(seed); n=int(sr*dur); t=np.arange(n)/sr
    res=np.zeros((len(st)+n-1,2))
    for c in range(2):
        ir=rng.standard_normal(n)*np.exp(-t/0.045); ir[:int(sr*0.004)]=0
        ir/=np.sqrt((ir**2).sum())
        res[:,c]=fftconvolve(st.mean(1)*0.5+st[:,c]*0.5, ir)
    out=np.pad(st,((0,n-1),(0,0)))+res*10**(level_db/20)
    return out
def pink(n, sr, seed=3, db=-60):
    rng=np.random.default_rng(seed); out=np.zeros((n,2))
    for c in range(2):
        w=rng.standard_normal(n); X=np.fft.rfft(w); f=np.fft.rfftfreq(n,1/sr); f[0]=f[1]
        X/=np.sqrt(f); X[f<40]=0; y=np.fft.irfft(X,n); y/=np.sqrt((y**2).mean())
        out[:,c]=y*10**(db/20)
    return out
def fade(x, sr, a=0.008, b=0.03):
    x=x.copy(); na=int(sr*a); nb=int(sr*b)
    x[:na]*=np.linspace(0,1,na); x[-nb:]*=np.linspace(1,0,nb); return x
