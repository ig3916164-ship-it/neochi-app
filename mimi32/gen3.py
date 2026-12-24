# 耳圧 その3：お手本を測った特徴（25〜40Hzが主役・左右べつべつ・不規則なゆれ・離すと静かな部屋の音）だけで、ノイズから合成する。お手本の波形は使わない
import numpy as np,scipy.signal as ss,soundfile as sf,subprocess,json
SR=48000
def noise(n,curve,rng):
    f=np.fft.rfftfreq(n,1/SR);X=np.fft.rfft(rng.standard_normal(n));fx,db=zip(*curve);g=np.interp(np.log2(np.maximum(f,5)),np.log2(fx),db)-10*np.log10(np.maximum(f,5)/100)/1  # 1/3oct の高さにそろえる（-3dB/oct分を引く）
    y=np.fft.irfft(X*10**(g/20),n);return y
def rms(x):return np.sqrt(np.mean(x**2)+1e-15)
DEEP=[(5,-60),(14,-26),(22,-5),(31,0),(40,-2.5),(50,-6),(63,-9.5),(80,-13),(100,-17),(125,-20),(200,-26),(315,-33),(500,-37),(800,-45),(1200,-58),(3000,-70),(20000,-76)]
WARM=[(5,-60),(16,-26),(26,-6),(38,-1),(50,0),(63,-1.5),(80,-4.5),(100,-8.5),(125,-13),(200,-21),(315,-29),(500,-35),(800,-44),(1200,-57),(3000,-69),(20000,-76)]
ROOM=[(5,-40),(20,-12),(40,-3),(80,0),(125,-4),(250,-9),(500,-17),(1000,-24),(4000,-31),(12000,-37),(20000,-60)]
RUB=[(5,-80),(120,-30),(300,-9),(700,-3),(1500,0),(3000,-2),(6000,-8),(12000,-20),(20000,-50)]
def slow(n,hz,rng):  # ゆっくりした不規則な波（平均0・標準1）
    k=int(n/SR*hz*2)+4;x=np.interp(np.linspace(0,k-1,n),np.arange(k),rng.standard_normal(k));x=ss.sosfiltfilt(ss.butter(2,min(hz*2,20),fs=SR,output='sos'),x);return (x-x.mean())/x.std()
def make(name,T,ev,curve,seed,rub=1.,low=1.,wob=2.9):
    """ev=[(耳0左/1右, ふさぎ始め, 離し始め, 強さ)]"""
    n=int(T*SR);out=np.zeros((n,2));t=np.arange(n)/SR
    for c in(0,1):
        r=np.random.default_rng(seed*10+c);d=noise(n,curve,r);d/=rms(d);room=noise(n,ROOM,r);room/=rms(room);rb=noise(n,RUB,r);rb/=rms(rb)
        cov=np.zeros(n);hand=np.zeros(n)
        for ch,a,b,s in ev:
            if ch!=c:continue
            up=1.1;dn=.55;g=np.clip((t-a)/up,0,1);g=g*g*(3-2*g);h=np.clip((t-b)/dn,0,1);h=h*h*(3-2*h);cov=np.maximum(cov,s*g*(1-h))
            # 手がふれる・離れるときの、かすかなこすれ
            for q in range(r.integers(3,6)):
                p=a+r.uniform(-.5,.9);w=r.uniform(.05,.16);hand+=r.uniform(.3,1)*np.exp(-((t-p)/w)**2)
            for q in range(r.integers(2,5)):
                p=b+r.uniform(-.1,.7);w=r.uniform(.05,.14);hand+=r.uniform(.4,1.1)*np.exp(-((t-p)/w)**2)
            for q in range(int((b-a)/4.5)):  # ふさいだまま、ときどき手が動く
                p=r.uniform(a+1.5,b-.6);w=r.uniform(.03,.09);hand+=r.uniform(.12,.4)*np.exp(-((t-p)/w)**2)
        am=10**((wob*slow(n,1.3,r)+1.4*slow(n,4.5,r)+1.2*slow(n,.25,r))/20)
        lv=np.where(cov>1e-4,10**((-38*(1-np.clip(cov,0,1.2)))/20),10**(-38/20))
        out[:,c]=low*d*am*lv*10**(-13.5/20)+room*10**(-51/20)*(1-.75*np.clip(cov,0,1))+rub*rb*hand*10**(-43/20)
    f=int(.4*SR);w=np.linspace(0,1,f)[:,None];out[:f]*=w;out[-f:]*=w[::-1]
    k=.89/abs(out).max();soft=np.percentile(abs(out),99.9);out=np.tanh(out*(1.02/soft)/.89)*.89  # 大きい山だけ、なめらかにおさえる
    sf.write('/tmp/_j.wav',out,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_j.wav','-b:a','320k',f'out/{name}.mp3'],check=True);sf.write(f'out/{name}.wav',out,SR,subtype='PCM_16')
    return dict(len=round(T),peak=round(float(abs(out).max()),2),rms=round(float(20*np.log10(rms(out))),1))
two=lambda L:[(c,a+(0 if c else .55),b+(.0 if c else .35),s) for a,b,s in L for c in(1,0)]
R={'G1_otehon':make('G1_otehon',46,two([(1.5,17,.96),(21.5,43,1.03)]),DEEP,321),
'G2_atsumi':make('G2_atsumi',46,two([(1.5,17,.96),(21.5,43,1.03)]),WARM,322),
'G3_katamimi':make('G3_katamimi',48,[(1,1.5,14,1),(0,12.5,26,1),(1,27.5,44.5,1.02),(0,28.2,45,1.02)],DEEP,323),
'G4_te':make('G4_te',46,two([(1.5,12,.95),(14.5,27,1),(29.5,43,1.02)]),DEEP,324,rub=2.6),
'G5_zutto':make('G5_zutto',60,two([(1.0,57.5,1)]),DEEP,325,rub=.55,wob=1.6)}
json.dump(R,open('out/meta.json','w'));print(R)
fc=[25,31.5,40,50,63,80,100,125,200,315,500,1000,4000]
for k in R:
    y,_=sf.read(f'out/{k}.wav');s=y[int(30*SR):int(40*SR)]
    for c in(0,1):
        f,p=ss.welch(s[:,c],SR,nperseg=16384);v=[10*np.log10(p[(f>=q/2**(1/6))&(f<q*2**(1/6))].sum()*f[1]+1e-15) for q in fc];print(k,'LR'[c],[round(float(z)) for z in v])
    e=ss.sosfiltfilt(ss.butter(3,[20,80],'band',fs=SR,output='sos'),s[:,0]);e=[20*np.log10(rms(e[i:i+4800])) for i in range(0,len(e)-4800,4800)];print('   ゆれ',round(float(np.std(e)),1),'左右',round(float(np.corrcoef(s[:,0],s[:,1])[0,1]),2))
