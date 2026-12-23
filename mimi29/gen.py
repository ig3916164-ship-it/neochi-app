# 耳圧（耳を手でふさいだ感じ）を計算で作る：まわりの音がこもる＋耳の奥の低い「ウォーン」＋手や腕の筋肉の細かいゴロゴロ。離すと低音がゆるんで、まわりの音が戻る
import numpy as np,json,subprocess,os
from scipy.signal import butter,sosfilt
SR=48000
def filt(x,kind,fc,order=4):return sosfilt(butter(order,fc,kind,fs=SR,output='sos'),x)
def noise(n,seed,color='pink'):
    r=np.random.default_rng(seed);w=r.standard_normal(n);f=np.fft.rfftfreq(n,1/SR);f[0]=f[1];X=np.fft.rfft(w)
    X/= f**(.5 if color=='pink' else 1.0);y=np.fft.irfft(X,n);return y/np.std(y)
from scipy.signal import fftconvolve
def smooth(e,ms):
    k=int(SR*ms/1000);w=np.hanning(k*2+1);w/=w.sum();return fftconvolve(e,w,'same')
def slow(n,seed,hz):  # ゆっくりした不規則なゆれ（-1〜1）
    r=np.random.default_rng(seed);m=int(n/SR*hz*4)+8;p=r.standard_normal(m);x=np.interp(np.arange(n),np.linspace(0,n,m),p);x=smooth(x,1000/hz/2);return x/np.max(np.abs(x))
def make(name,dur=44,gate=None,f0=52,fc=90,beat=.5,tone=.5,rum=.6,trem=.15,tremhz=8.5,room_cut=250,room_drop=.25,thump=.6,heart=0,glide=0,level=1.0,seed=1,ramp=350):
    n=int(dur*SR);t=np.arange(n)/SR
    if gate is None:gate=[(4,36)]
    g=np.zeros(n)
    for a,b in gate:g[int(a*SR):int(b*SR)]=1
    cov=np.clip(smooth(g,ramp),0,1)                      # ふさぎ具合 0〜1
    ch=[]
    for c in (0,1):
        room=noise(n,seed*10+c,'pink');lo=filt(room,'low',room_cut);hi=room-filt(room,'low',room_cut)
        room=(lo*(1-cov*(1-room_drop))+hi*(1-cov)**3)*.02
        # 低い「ウォーン」：近い高さの音を2〜3本重ねて、ゆっくりうなる。高さもほんの少しふらつく
        fl=f0*(1+glide*cov)*(1+.006*slow(n,seed*20+c,.25));ph=2*np.pi*np.cumsum(fl)/SR
        d=beat*(1+.12*(c-.5));tn=np.sin(ph)+.8*np.sin(ph*(1+d/f0)+1.3)+.45*np.sin(ph*(1-.6*d/f0)+.4)+.28*np.sin(2*ph+.7)+.1*np.sin(3*ph)
        tn*=(1+.18*slow(n,seed*30+c,.12))
        # 筋肉のゴロゴロ：とても低い雑音に、細かいふるえ
        rb=filt(filt(noise(n,seed*40+c,'brown'),'low',fc,4),'high',18,2);rb/=np.std(rb)
        tr=1+trem*np.sin(2*np.pi*np.cumsum(tremhz*(1+.25*slow(n,seed*50+c,.5)))/SR)+trem*.6*slow(n,seed*60+c,3)
        body=(tone*tn*.33+rum*rb*.5*tr)*cov**1.5
        # ふさいだ瞬間の「ボッ」、離した瞬間の小さな「ポッ」
        th=np.zeros(n)
        for a,b in gate:
            i=int(a*SR);k=int(.22*SR);tt=np.arange(k)/SR;th[i:i+k]+=thump*np.sin(2*np.pi*34*tt)*np.exp(-tt/.06)
            j=int(b*SR);k=int(.08*SR);tt=np.arange(k)/SR;th[j:j+k]+=.18*thump*np.sin(2*np.pi*150*tt)*np.exp(-tt/.012)
        hb=np.zeros(n)
        if heart:
            per=60/58
            for b0 in np.arange(0,dur,per):
                for off,amp in((0,1),(.30,.6)):
                    i=int((b0+off)*SR);k=int(.16*SR)
                    if i+k<n:tt=np.arange(k)/SR;hb[i:i+k]+=amp*np.sin(2*np.pi*46*tt)*np.exp(-tt/.045)
            hb=filt(hb,'low',90)*heart*cov
        ch.append(room+(body+th+hb)*.5*level)
    y=np.stack(ch,1);fade=int(.8*SR);y[:fade]*=np.linspace(0,1,fade)[:,None];y[-fade:]*=np.linspace(1,0,fade)[:,None]
    return y
P=[('E1_kihon','① きほん','ふさぐ→低いウォーン→離す。まずこれを基準に。',dict()),
   ('E2_gyutto','② ぎゅっと強く','より低く、より重い。まわりの音はほとんど消えます。',dict(f0=42,fc=70,room_drop=.08,thump=.9,level=1.25,rum=.7,seed=2)),
   ('E3_fuwatto','③ ふわっと軽く','そっと手を当てただけ。低音は軽め、まわりの音も少し残ります。',dict(f0=66,fc=130,room_cut=500,room_drop=.45,thump=.3,level=.7,seed=3)),
   ('E4_unari','④ ウォーンのうなりを強く','低い「ウォーン」がゆっくり波打つのを主役に。ゴロゴロは少なめ。',dict(tone=.85,rum=.25,beat=.32,trem=.08,seed=4)),
   ('E5_gorogoro','⑤ 筋肉のゴロゴロを強く','手や腕の細かいふるえ（遠い雷のようなゴロゴロ）を主役に。',dict(tone=.2,rum=1.0,trem=.3,tremhz=9.5,fc=110,seed=5)),
   ('E6_kodou','⑥ 鼓動つき','きほんに、自分の脈のドクン…ドクン…をうっすら重ねたもの。',dict(heart=.5,seed=6)),
   ('E7_kurikaeshi','⑦ 押す・ゆるめるをくり返す','8秒ふさいで4秒離す、を3回。ゆるむ感じを確かめる用。',dict(gate=[(3,11),(15,23),(27,35)],dur=40,seed=7)),
   ('E8_jiwa','⑧ じわっと圧が増す','押すほど音が低く重くなっていく。離すときもゆっくり。',dict(glide=-.22,f0=60,gate=[(5,33)],seed=8,ramp=3200,thump=.15))]
os.makedirs('mp3',exist_ok=True);M={}
import soundfile as sf
for k,nm,md,kw in P:
    y=make(k,**kw)
    if k=='E8_jiwa':  # 圧がゆっくり増える：ふさぎ具合そのものを長い時間でなめらかに
        pass
    pk=np.max(np.abs(y));y=y/pk*10**(-4/20);sf.write(f'wav/{k}.wav',y,SR,subtype='PCM_24')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'wav/{k}.wav','-codec:a','libmp3lame','-b:a','320k',f'mp3/{k}.mp3'],check=True)
    Y=np.abs(np.fft.rfft(y[int(10*SR):int(20*SR),0]))**2;f=np.fft.rfftfreq(int(10*SR),1/SR);bd=lambda a,b:10*np.log10(Y[(f>=a)&(f<b)].sum()/Y.sum()+1e-12)
    hold=y[int(12*SR):int(20*SR)] if k!='E7_kurikaeshi' else y[int(5*SR):int(10*SR)]
    M[k]=dict(name=nm,mood=md,len=round(len(y)/SR),rms_hold=round(20*np.log10(np.sqrt(np.mean(hold**2))),1),rms_open=round(20*np.log10(np.sqrt(np.mean(y[int(1*SR):int(3*SR)]**2))),1),b20_60=round(bd(20,60),1),b60_120=round(bd(60,120),1),b120_300=round(bd(120,300),1),corr=round(float(np.corrcoef(hold[:,0],hold[:,1])[0,1]),2),kb=os.path.getsize(f'mp3/{k}.mp3')//1024)
    print(k,M[k])
json.dump(M,open('meta.json','w'),ensure_ascii=False)
