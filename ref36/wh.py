# 「息だけのささやき」にする加工：声帯のふるえ（声の高さ）を抜いて、口の形（ひびき）だけを息の音で鳴らす。
#   もとは自分の声（Noizのマイボイス）で作った音。参考の音（人の声）は数字を測るだけで、ここには一切入れない。
import numpy as np,scipy.signal as ss
SR=48000
def _st(x,n,hop):return ss.stft(x,SR,window='hann',nperseg=n,noverlap=n-hop,boundary='zeros',padded=True)[2]
def _ist(Z,n,hop,L):return ss.istft(Z,SR,window='hann',nperseg=n,noverlap=n-hop,boundary=True)[1][:L]
def whisper(x,seed=1,n=1024,hop=128,lift_ms=1.15,vgain=-5.0,lowcut=-8.0,keep=0.0):
    rnd=np.random.default_rng(seed);L=len(x);Z=_st(x,n,hop);mag=np.abs(Z)+1e-9
    c=np.fft.irfft(np.log(mag),n=n,axis=0);q=int(SR*lift_ms/1000);lif=np.zeros(n);lif[:q]=1;lif[q:q+q//2]=np.linspace(1,0,q//2);lif[-(q+q//2)+1:]=lif[1:q+q//2][::-1]
    env=np.exp(np.fft.rfft(c*lif[:,None],axis=0).real)
    # 声の高さがあるコマ（ケプストラムの山）を見つける：80〜450Hz
    a,b=int(SR/450),int(SR/80);pk=c[a:b].max(0);thr=.035;w=np.clip((pk-thr)/.02,0,1);k=np.hanning(9);w=np.convolve(np.maximum.reduce([np.roll(w,s) for s in (-2,-1,0,1,2)]),k/k.sum(),'same')
    Zn=_st(rnd.standard_normal(L),n,hop);Zn=Zn[:,:Z.shape[1]]/np.sqrt(np.mean(np.abs(Zn)**2))
    f=np.fft.rfftfreq(n,1/SR);tilt=10**((lowcut*np.clip((420-f)/220,0,1))/20)[:,None]          # 息だけの声は低い音が少ないので、420Hzより下をへらす
    W=env*Zn*tilt
    # 大きさ：コマごとに、もとの大きさ（−vgain）に合わせる
    eo=np.sqrt((mag**2).sum(0));ew=np.sqrt((np.abs(W)**2).sum(0))+1e-9;W*= (eo/ew)*10**(vgain/20)
    Y=Z*(1-w)+W*w+Z*w*keep
    return _ist(Y,n,hop,L),float(w.mean())
def ear(y,side='R',low=7.0,high=-7.0,other=-20.0):
    # 耳元：近い声のあたたかさ（低い音を少し足す）、高い音を少しこもらせる、片耳に寄せる（反対の耳には、こもった小さい音だけ）
    sos=ss.butter(1,230,'low',fs=SR,output='sos');lo=ss.sosfilt(sos,y);z=y+lo*(10**(low/20)-1)
    sos=ss.butter(1,3600,'low',fs=SR,output='sos');l2=ss.sosfilt(sos,z);z=l2+(z-l2)*10**(high/20)
    sos=ss.butter(2,1100,'low',fs=SR,output='sos');far=ss.sosfilt(sos,z)*10**(other/20);d=int(SR*.00045);far=np.concatenate([np.zeros(d),far[:-d]])
    return np.stack([far,z],1) if side=='R' else np.stack([z,far],1)
if __name__=='__main__':
    import sys,soundfile as sf
    x,sr=sf.read(sys.argv[1]);y,w=whisper(x);sf.write('/tmp/wh_test.wav',y,SR);sf.write('/tmp/wh_ear.wav',ear(y),SR);print('声のあったコマの割合',round(w,2))
