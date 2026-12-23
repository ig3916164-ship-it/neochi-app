import numpy as np,soundfile as sf,subprocess,json
SR=44100;T=120;N=SR*T;t=np.arange(N)/SR;rng=np.random.default_rng(5)
def noise(shape):  # 周期的（つなぎ目なし）な色つきノイズ。shape(f)->振幅
    f=np.fft.rfftfreq(N,1/SR);S=shape(np.maximum(f,1e-6))*np.exp(2j*np.pi*rng.random(len(f)));S[0]=0
    x=np.fft.irfft(S,N);return x/np.sqrt(np.mean(x**2))
def q(f):return round(f*T)/T   # 120秒でちょうど整数回になる周波数に
def rev(x,dec=2.8,wet=.35):
    n=int(dec*2*SR);ir=rng.standard_normal(n)*np.exp(-np.arange(n)/(dec/6.9*SR));ir[:200]*=np.linspace(0,1,200)
    y=np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(ir,N),N);y*=np.sqrt(np.mean(x**2))/np.sqrt(np.mean(y**2)+1e-12)
    return (1-wet)*x+wet*y
def put(buf,sig,at):
    i=int(at*SR)%N;idx=(i+np.arange(len(sig)))%N;np.add.at(buf,idx,sig)
out={}
# --- 脳波（モノラルでも効く「うなり」方式） ---
def brain(car,beat,pad):
    x=np.sin(2*np.pi*q(car)*t)+np.sin(2*np.pi*q(car+beat)*t)
    x+=.35*(np.sin(2*np.pi*q(car*2)*t)+np.sin(2*np.pi*q(car*2+beat)*t))
    x+=.25*(np.sin(2*np.pi*q(car*1.5)*t)+np.sin(2*np.pi*q(car*1.5+beat)*t))
    bed=noise(lambda f:1/f*(f>40)*(1/(1+(f/600)**2)))
    return x/np.abs(x).max()+pad*bed*.25
out['brain_delta']=('デルタ波（深い眠り・2Hz）','脳波',brain(96,2,1))
out['brain_theta']=('シータ波（まどろみ・6Hz）','脳波',brain(132,6,1))
out['brain_alpha']=('アルファ波（リラックス・10Hz）','脳波',brain(180,10,.8))
# --- ノイズ ---
br=noise(lambda f:1/f*(f>25));lfo=10**((3.5*np.sin(2*np.pi*t/12))/20)
out['noise_swell']=('ゆっくり揺れるノイズ（波のような強弱）','ノイズ',br*lfo)
out['noise_softpink']=('やわらかピンクノイズ','ノイズ',noise(lambda f:1/np.sqrt(f)*(f>30)/(1+(f/2500)**4)))
fan=noise(lambda f:(1/f**.8)*(f>60)/(1+(f/1800)**4))
hum=sum(a*np.sin(2*np.pi*q(fq)*t+p) for fq,a,p in [(118,.05,0),(236,.035,1),(354,.02,2),(708,.008,.5)])
out['noise_pcfan']=('パソコンのファン','ノイズ',fan*(1+.03*np.sin(2*np.pi*t/7.5))+hum*4)
# --- メロディー ---
def bowl(f,dur=22,dec=5.5):
    n=int(dur*SR);tt=np.arange(n)/SR;y=np.zeros(n)
    for r,a,d in [(1,1,dec),(2.71,.5,dec*.6),(5.15,.22,dec*.35),(8.2,.08,dec*.2)]:
        for det,g in [(0,1),(.45*r**.5,.8)]: y+=a*g*np.sin(2*np.pi*(f*r+det)*tt+rng.random()*6.28)*np.exp(-tt/d)
    att=int(.012*SR);y[:att]*=np.linspace(0,1,att);y[-2000:]*=np.linspace(1,0,2000);return y
b=np.zeros(N)
for at,f,g in [(1,174,1),(19,261,.7),(34,196,.9),(52,174,1),(68,293,.6),(83,220,.85),(101,196,.9)]: put(b,bowl(f)*g,at)
out['mel_bowl']=('シンギングボウル（ゆっくり）','メロディー',rev(b,3.5,.3))
def kal(f,v=1):
    n=int(3.5*SR);tt=np.arange(n)/SR
    y=np.sin(2*np.pi*f*tt)*np.exp(-tt/.9)+.25*np.sin(2*np.pi*f*6.27*tt)*np.exp(-tt/.12)+.12*np.sin(2*np.pi*f*2*tt)*np.exp(-tt/.5)
    y[:60]*=np.linspace(0,1,60);return y*v
sc=[261.6,293.7,329.6,392,440,523.3,587.3,659.3,784];k=np.zeros(N);at=.5;i=4
while at<T-1:
    i=int(np.clip(i+rng.choice([-2,-1,-1,1,1,2]),0,len(sc)-1));put(k,kal(sc[i],rng.uniform(.6,1)),at)
    if rng.random()<.25: put(k,kal(sc[max(i-2,0)],.5),at+.02)
    at+=rng.choice([1.2,1.2,1.8,2.4,2.4,3.6])
out['mel_kalimba']=('カリンバ（ぽろん、ぽろん）','メロディー',rev(k,2.4,.32))
def pluck(f,v=1,dur=5):
    n=int(dur*SR);p=int(SR/f);buf=rng.uniform(-1,1,p);buf=np.convolve(buf,np.ones(6)/6,'same');y=np.empty(n)
    for j in range(n):
        y[j]=buf[j%p];buf[j%p]=.4985*(buf[j%p]+buf[(j+1)%p])
    y[-2000:]*=np.linspace(1,0,2000);return y*v
h=np.zeros(N);chords=[[130.8,196,261.6,329.6,392,523.3],[110,164.8,220,261.6,329.6,440],[87.3,174.6,220,261.6,349.2,440],[98,146.8,196,246.9,293.7,392]];at=0;c=0
while at<T-.5:
    ch=chords[c%4];
    for j,f in enumerate(ch): put(h,pluck(f,rng.uniform(.55,.9)),at+j*.55+rng.uniform(-.02,.02))
    put(h,pluck(ch[rng.integers(3,6)]*1,.5),at+4.4);at+=7.5;c+=1
out['mel_harp']=('ハープ（ゆったりアルペジオ）','メロディー',rev(h,2.8,.33))
meta=[]
for k_,(name,cat,x) in out.items():
    x=x/np.sqrt(np.mean(x**2))*10**(-27/20);pk=np.abs(x).max()
    if pk>.7:x*=.7/pk
    sf.write(k_+'.wav',np.stack([x,x],1).astype(np.float32),SR,subtype='PCM_16')
    subprocess.run(['ffmpeg','-v','error','-y','-i',k_+'.wav','-b:a','128k','site/a/'+k_+'.mp3'],check=True)
    meta.append(dict(id=k_,cat=cat,name=name));print(k_,round(pk,2))
json.dump(meta,open('syn.json','w'),ensure_ascii=False)
