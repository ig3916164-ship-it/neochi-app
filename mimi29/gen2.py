# 耳圧 その2：ふさいだときの低音を、合格したブラウンノイズ（深め・機内ふう・素直・太め）そのものにして、しっかり大きく鳴らす
import numpy as np,json,subprocess,os,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000
def filt(x,kind,fc,order=2):return sosfilt(butter(order,fc,kind,fs=SR,output='sos'),x,axis=0)
def smooth(e,ms):
    k=int(SR*ms/1000);w=np.hanning(k*2+1);w/=w.sum();return np.clip(fftconvolve(e,w,'same'),0,1)
def pink(n,seed):
    r=np.random.default_rng(seed);f=np.fft.rfftfreq(n,1/SR);f[0]=f[1];y=np.fft.irfft(np.fft.rfft(r.standard_normal(n))/f**.5,n);return y/np.std(y)
def make(src,dur=44,gate=((4,36),),lp=None,tone=0,ramp=350,seed=1):
    n=int(dur*SR);t=np.arange(n)/SR;low,_=sf.read(f'../nz28/wav/{src}.wav');low=low[:n]
    if lp:low=filt(low,'low',lp)
    low=low/np.sqrt(np.mean(low**2))
    g=np.zeros(n)
    for a,b in gate:g[int(a*SR):int(b*SR)]=1
    cov=smooth(g,ramp)[:,None]
    room=np.stack([pink(n,seed*10+c) for c in(0,1)],1);lo=filt(room,'low',250,4);room=(lo*(1-cov*.85)+(room-lo)*(1-cov)**3)*.035
    body=low*cov**1.3
    if tone:  # 耳の奥の「ウォーン」：聞こえやすい高さ（95Hzあたり）で、ゆっくりうなる
        tn=np.stack([np.sin(2*np.pi*(95+c*.3)*t)+.8*np.sin(2*np.pi*(95.42-c*.25)*t+1.1)+.3*np.sin(2*np.pi*190*t) for c in(0,1)],1);body+=tone*tn*.9*cov**1.3
    th=np.zeros((n,2))
    for a,b in gate:
        i=int(a*SR);k=int(.25*SR);tt=np.arange(k)/SR;th[i:i+k]+=(1.6*np.sin(2*np.pi*62*tt)*np.exp(-tt/.07))[:,None]
        j=int(b*SR);k=int(.08*SR);tt=np.arange(k)/SR;th[j:j+k]+=(.25*np.sin(2*np.pi*170*tt)*np.exp(-tt/.012))[:,None]
    y=room+body+(th if ramp<1000 else th*.2);fade=int(.8*SR);y[:fade]*=np.linspace(0,1,fade)[:,None];y[-fade:]*=np.linspace(1,0,fade)[:,None]
    return y/np.max(np.abs(y))*10**(-2.5/20)
P=[('F1_fukame','① 深めのゴーッで','合格した「B 深め」を、ふさいだときの低音にしたもの。まずこれを基準に。',dict(src='B_fukame')),
   ('F2_kinai','② 機内ふうのゴーッで','合格した「F 機内ふう」を低音に。こもった感じが強め。',dict(src='F_kinai',seed=2)),
   ('F3_sunao','③ 素直なブラウンをこもらせて','合格した「A 素直なブラウン」の高い音を落として低音に。',dict(src='A_sunao',lp=400,seed=3)),
   ('F4_futome','④ 太めのゴーッで','合格した「D 太め」を低音に。スマホのスピーカーでも聞こえやすい高さ。',dict(src='D_futome',lp=700,seed=4)),
   ('F5_unari','⑤ 深め＋ウォーンのうなり','①に、耳の奥の「ウォーン」（ゆっくり波打つ低い音）を重ねたもの。',dict(src='B_fukame',tone=.5,seed=5)),
   ('F6_kurikaeshi','⑥ 深めで、押す・ゆるめるをくり返す','8秒ふさいで4秒離す、を3回。ゆるむ感じを確かめる用。',dict(src='B_fukame',gate=((3,11),(15,23),(27,35)),dur=40,seed=6)),
   ('F7_jiwa','⑦ 深めで、じわっとふさぐ','ゆっくり手を当てて、ゆっくり離す。',dict(src='B_fukame',gate=((6,32),),ramp=3000,seed=7))]
os.makedirs('mp3',exist_ok=True);M={}
for k,nm,md,kw in P:
    y=make(**kw);sf.write(f'wav/{k}.wav',y,SR,subtype='PCM_24')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'wav/{k}.wav','-codec:a','libmp3lame','-b:a','320k',f'mp3/{k}.mp3'],check=True)
    h=y[int(14*SR):int(20*SR)] if 'kuri' not in k else y[int(5*SR):int(10*SR)];Y=np.abs(np.fft.rfft(h[:,0]))**2;f=np.fft.rfftfreq(len(h),1/SR);bd=lambda a,b:round(float(10*np.log10(Y[(f>=a)&(f<b)].sum()/Y.sum()+1e-12)),1)
    M[k]=dict(name=nm,mood=md,len=round(len(y)/SR),hold=round(float(20*np.log10(np.sqrt(np.mean(h**2)))),1),open=round(float(20*np.log10(np.sqrt(np.mean(y[int(1*SR):int(2.5*SR)]**2)))),1),b20_80=bd(20,80),b80_250=bd(80,250),b250_1k=bd(250,1000))
    print(k,{a:b for a,b in M[k].items() if a not in('name','mood')})
json.dump(M,open('meta2.json','w'),ensure_ascii=False)
