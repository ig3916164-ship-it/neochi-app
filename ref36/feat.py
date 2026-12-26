# 声の特ちょうを数字で出す（聞けないので測る）： python3 feat.py ファイル…  [ref.wav は右耳だけ見る]
import sys,numpy as np,soundfile as sf,parselmouth,scipy.signal as ss
def feat(p,ch=None):
    x,sr=sf.read(p);x=x[:,ch] if (x.ndim>1 and ch is not None) else (x.mean(1) if x.ndim>1 else x)
    h=int(sr*.02);n=len(x)//h;e=np.array([20*np.log10(np.sqrt(np.mean(x[i*h:(i+1)*h]**2))+1e-9) for i in range(n)]);fl=np.percentile(e,8);act=e>max(fl+12,np.percentile(e,95)-28)
    snd=parselmouth.Sound(x,sr);pt=snd.to_pitch(time_step=.02,pitch_floor=90,pitch_ceiling=450);f0=pt.selected_array['frequency'];m=min(len(f0),n);va=(f0[:m]>0)&act[:m]
    hnr=snd.to_harmonicity(time_step=.02).values[0];hm=min(len(hnr),n);hv=hnr[:hm][act[:hm]&(hnr[:hm]>-100)]
    # 声のある所だけの、音の高さごとの強さ
    idx=np.where(act)[0];buf=np.concatenate([x[i*h:(i+1)*h] for i in idx]) if len(idx) else x
    f,P=ss.welch(buf,sr,nperseg=4096);band=lambda a,b:10*np.log10(P[(f>=a)&(f<b)].sum()+1e-20)
    tot=band(60,16000);cen=float((f[(f>60)&(f<12000)]*P[(f>60)&(f<12000)]).sum()/P[(f>60)&(f<12000)].sum())
    return dict(sec=round(len(x)/sr,1),act=round(float(act.mean()),2),voiced=round(float(va.sum()/max(act[:m].sum(),1)),2),f0=int(np.median(f0[:m][va])) if va.sum()>5 else 0,hnr=round(float(np.median(hv)),1) if len(hv) else None,
        cen=int(cen),lo=round(band(60,400)-tot,1),mid=round(band(400,2000)-tot,1),hi=round(band(2000,6000)-tot,1),air=round(band(6000,16000)-tot,1),dyn=round(float(np.percentile(e[act],90)-np.percentile(e[act],20)),1),noise=round(float(fl),1),lev=round(float(np.percentile(e[act],70)),1))
if __name__=='__main__':
    for p in sys.argv[1:]:print(p.split('/')[-1],feat(p,1 if 'ref' in p else None))
