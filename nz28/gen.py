# ブラウンノイズ系の作り直し候補。周波数ごとの大きさを式で決めて作る（長さぶんで1周するので、つなぎ目なしでループできる）
import numpy as np,soundfile as sf,pyloudnorm as pyln,subprocess,json,os
SR=48000;SEC=60;N=SR*SEC;f=np.fft.rfftfreq(N,1/SR);f[0]=1e-6;rng=np.random.default_rng(1228)
hp=f**2/(f**2+18.0**2)                       # 18Hzより下はゆるく切る（スピーカーに無駄な負担をかけない）
def lp(fc,order=2):return 1/np.sqrt(1+(f/fc)**(2*order))
def tilt(db_oct,f0=1000):return (f/f0)**(db_oct/6.0206)
def bump(fc,q,db):return 1+(10**(db/20)-1)*np.exp(-0.5*(np.log2(f/fc)*q)**2)
CURVE={
 'A_sunao':  tilt(-6)*hp,
 'B_fukame': tilt(-6)*lp(450,1)*hp,
 'C_yawaraka':tilt(-4.5)*lp(9000,1)*hp,
 'D_futome': (1/np.maximum(f,180))*np.minimum(1,(f/40)**1.2)*lp(3500,1)*hp,
 'F_kinai':  (1/np.maximum(f,140))*np.minimum(1,(f/40)**1.2)*bump(120,3,3)*bump(240,3,2)*lp(1500,2)*hp,
}
def stereo(mag):
    rho=1/(1+(f/160)**2)*0.85+0.15           # 低い音はまんなか、高い音ほど左右べつべつ
    W=lambda:(rng.standard_normal(len(f))+1j*rng.standard_normal(len(f)))
    c,a,b=W(),W(),W();L=np.sqrt(rho)*c+np.sqrt(1-rho)*a;R=np.sqrt(rho)*c+np.sqrt(1-rho)*b
    return np.stack([np.fft.irfft(L*mag,N),np.fft.irfft(R*mag,N)],1)
def norm(y,lufs=-24):
    y=y*(0.05/np.sqrt((y**2).mean()));y=y*10**((lufs-pyln.Meter(SR).integrated_loudness(y))/20);pk=np.abs(y).max()
    return y,20*np.log10(pk)
OUT={}
for k,mag in CURVE.items():
    y,pk=norm(stereo(mag));OUT[k]=y;print(k,'peak %.1f dBFS'%pk)
# E：Aに、とてもゆっくりした大きさのゆらぎ（±1.2dB、1周でぴったり戻る）
t=np.arange(N)/SR;g=sum(a*np.sin(2*np.pi*k*t/SEC+p) for k,a,p in [(2,.6,.3),(3,.45,1.9),(5,.3,4.1)]);g=g/np.abs(g).max()*1.2
y,pk=norm(OUT['A_sunao']*(10**(g/20))[:,None]);OUT['E_yuragi']=y;print('E_yuragi peak %.1f'%pk)
meta={}
for k,y in OUT.items():
    y=y*min(1,10**(-1.5/20)/np.abs(y).max());sf.write(f'wav/{k}.wav',y,SR,subtype='PCM_24')
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'wav/{k}.wav','-c:a','aac','-b:a','256k','-movflags','+faststart',f'site/a/{k}.m4a'],check=True)
    # 帯ごとの大きさ（確認用）
    S=np.abs(np.fft.rfft(y[:,0]))**2;band=lambda a,b:10*np.log10(S[(f>=a)&(f<b)].sum()+1e-20)
    ref=band(20,20000);meta[k]={'LUFS':round(pyln.Meter(SR).integrated_loudness(y),1),'peak':round(20*np.log10(np.abs(y).max()),1),'corrLR':round(float(np.corrcoef(y[:,0],y[:,1])[0,1]),2),
      'bands':{n:round(band(a,b)-ref,1) for n,a,b in [('20-80',20,80),('80-250',80,250),('250-1k',250,1000),('1k-4k',1000,4000),('4k-20k',4000,20000)]},'kb':os.path.getsize(f'site/a/{k}.m4a')//1024}
# G：Aを、今のアプリの音と同じ強さで圧縮したもの（MP3 64kbps）
subprocess.run(['ffmpeg','-v','error','-y','-i','wav/A_sunao.wav','-c:a','libmp3lame','-b:a','64k','-ar','44100','site/a/G_mp3_64k.mp3'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','wav/A_sunao.wav','-c:a','libmp3lame','-b:a','64k','-ar','44100','-ac','1','site/a/H_mp3_64k_mono.mp3'],check=True)
json.dump(meta,open('meta.json','w'),indent=1);print(json.dumps(meta))
