# 耳圧 その4：ふさぐ直前の「クイー」を足す。
# 大内さんの録音（R1_jibun）を測ると、手が耳に近づく0.8〜1.5秒のあいだ、細い共鳴の山（幅50〜250Hz、まわりより20〜35dB高い）が
# 2.2〜1.7kHz → 700Hz前後へ下がっていく。手と耳のすきまが狭くなるほど、すきまの空気が低い音で鳴るため。離すときは逆に上がる。
# それを、部屋の音（ノイズ）に「動く共鳴」をかけて再現する。ふさいでいる間の音は その3 と同じ（同じ乱数）。
import numpy as np,scipy.signal as ss,soundfile as sf,subprocess,json
src=open('gen3.py').read();exec(src.split("def make(")[0])
def reson(n,r,fc,q,env):
    """動く共鳴：白いノイズを、中心の高さ fc(t)・鋭さ q(t) の共鳴に通す（1サンプルずつ計算）"""
    x=r.standard_normal(n);y=np.zeros(n);w=2*np.pi*np.clip(fc,80,9000)/SR;al=np.sin(w)/(2*q);b0=al;a0=1+al;a1=-2*np.cos(w);a2=1-al;x1=x2=y1=y2=0.
    for i in range(n):
        v=(b0[i]*(x[i]-x2)-a1[i]*y1-a2[i]*y2)/a0[i];x2=x1;x1=x[i];y2=y1;y1=v;y[i]=v
    return y*env
def kui(n,t,ev,c,seed,gain=1.,dur=1.15,f0=(1750,2450),f1=(620,760)):
    """1つの耳ぶんの「クイー」。ev の ふさぎ始め a の手前から鳴りはじめ、ふさがると消える。離すときは短く、上がる"""
    r=np.random.default_rng(seed*100+c+7);out=np.zeros(n)
    for ch,a,b,s in ev:
        if ch!=c:continue
        # 近づく：高い→低い。途中で手がためらうので、少し戻ったり止まったりする
        D=dur*r.uniform(.85,1.2);i0=int((a-D+.10)*SR);i1=int((a+.42)*SR);i0=max(i0,0);m=i1-i0;u=np.linspace(0,1,m);fa=r.uniform(*f0);fb=r.uniform(*f1)
        k=u**r.uniform(.8,1.25)+.07*np.sin(u*np.pi*r.uniform(1.5,3.2)+r.uniform(0,6))*np.sin(u*np.pi);k=np.clip(k,0,1);fc=fa*(fb/fa)**k*(1+.012*slow(m,6,r))
        q=9+11*u;env=np.clip(u/.22,0,1)**1.5*np.clip((1-u)/.20,0,1)**1.2*(.55+.45*np.sin(u*np.pi)**.5)*10**(1.6*slow(m,5,r)/20)
        seg=reson(m,r,fc,q,env);out[i0:i1]+=seg/(rms(seg)+1e-12)*10**(-41/20)*gain
        # 離す：低い→高い（短く、小さめ）
        i0=int((b-.05)*SR);i1=min(n,int((b+.62)*SR));m=i1-i0
        if m>100:
            u=np.linspace(0,1,m);fc=fb*1.05*((fa*.85)/(fb*1.05))**(u**.8)*(1+.012*slow(m,6,r));q=17-8*u;env=np.clip(u/.15,0,1)*np.clip((1-u)/.45,0,1)**1.4
            seg=reson(m,r,fc,q,env);out[i0:i1]+=seg/(rms(seg)+1e-12)*10**(-47/20)*gain
    return out
exec("def make("+src.split("def make(")[1].split("two=lambda")[0].replace("name,T,ev,curve,seed,rub=1.,low=1.,wob=2.9):","name,T,ev,curve,seed,rub=1.,low=1.,wob=2.9,kg=1.,kd=1.15):",1).replace("+rub*rb*hand*10**(-43/20)","+rub*rb*hand*10**(-43/20)+kui(n,t,ev,c,seed,kg,kd)",1))
two=lambda L:[(c,a+(0 if c else .55),b+(.0 if c else .35),s) for a,b,s in L for c in(1,0)]
EV=two([(2.2,17,.96),(21.5,43,1.03)])
R={'K1_kui':make('K1_kui',46,EV,DEEP,321,kg=1.0),
   'K2_kui_tsuyo':make('K2_kui_tsuyo',46,EV,DEEP,321,kg=2.0),
   'K3_kui_yukkuri':make('K3_kui_yukkuri',46,EV,DEEP,321,kg=1.5,kd=1.75)}
json.dump(R,open('out/meta4.json','w'));print(R)
# 確かめ：近づく間（ふさぐ1秒前〜）の共鳴の山が、下がっていくか
y,_=sf.read('out/K2_kui_tsuyo.wav');m=y[:,1];f,t,S=ss.spectrogram(m,SR,nperseg=2048,noverlap=2048-512);P=10*np.log10(S+1e-20);sel=(f>450)&(f<3200)
print([(round(float(t[i]),2),int(f[sel][np.argmax(P[sel,i])]),int(P[sel,i].max()-np.median(P[sel,i]))) for i in np.where((t>1.0)&(t<2.7))[0][::6]])
