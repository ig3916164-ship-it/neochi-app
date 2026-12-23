# ほかの色のノイズ（ホワイト・ピンク・ブルー・バイオレット・グレー・グリーン）の作り直し候補。作り方は gen.py と同じ
import numpy as np,soundfile as sf,pyloudnorm as pyln,subprocess,json,os
SR=48000;SEC=60;N=SR*SEC;f=np.fft.rfftfreq(N,1/SR);f[0]=1e-6;rng=np.random.default_rng(1229)
hp=f**2/(f**2+18.0**2);top=1/np.sqrt(1+(f/19000)**8)
def tilt(db_oct,f0=1000):return (f/f0)**(db_oct/6.0206)
def aw(f):  # A特性（耳の感度の目安）
    f2=f*f;return (12194**2*f2*f2)/((f2+20.6**2)*np.sqrt((f2+107.7**2)*(f2+737.9**2))*(f2+12194**2))
CURVE={'W_white':np.ones_like(f)*hp*top,'P_pink':tilt(-3)*hp*top,'U_blue':tilt(3)*hp*top,'V_violet':tilt(6)*hp*top,
 'Y_grey':np.clip(1/np.maximum(aw(f),1e-4),0,10**(30/20))*hp*top,
 'N_green':tilt(-3)*hp*top*(1/np.sqrt(1+((f/500-500/f)/2.2)**2))}
def stereo(mag):
    rho=1/(1+(f/160)**2)*0.85+0.15;W=lambda:(rng.standard_normal(len(f))+1j*rng.standard_normal(len(f)))
    c,a,b=W(),W(),W();L=np.sqrt(rho)*c+np.sqrt(1-rho)*a;R=np.sqrt(rho)*c+np.sqrt(1-rho)*b
    return np.stack([np.fft.irfft(L*mag,N),np.fft.irfft(R*mag,N)],1)
meta=json.load(open('meta.json'))
for k,mag in CURVE.items():
    y=stereo(mag);y=y*(0.05/np.sqrt((y**2).mean()));y=y*10**((-24-pyln.Meter(SR).integrated_loudness(y))/20);y=y*min(1,.84/np.abs(y).max())
    sf.write(f'wav/{k}.wav',y,SR,subtype='PCM_24');subprocess.run(['ffmpeg','-v','error','-y','-i',f'wav/{k}.wav','-c:a','libmp3lame','-b:a','320k',f'site/a/{k}.mp3'],check=True)
    S=np.abs(np.fft.rfft(y[:,0]))**2;band=lambda a,b:10*np.log10(S[(f>=a)&(f<b)].sum()+1e-20);ref=band(20,20000)
    meta[k]={'LUFS':round(pyln.Meter(SR).integrated_loudness(y),1),'bands':{n:round(float(band(a,b)-ref),1) for n,a,b in [('20-80',20,80),('80-250',80,250),('250-1k',250,1000),('1k-4k',1000,4000),('4k-20k',4000,20000)]}}
    print(k,meta[k])
json.dump(meta,open('meta.json','w'),indent=1)
