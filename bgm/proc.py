import sys,glob,os,json,subprocess,numpy as np,soundfile as sf,pyloudnorm as pyln
SR=44100;meter=pyln.Meter(SR);OUT='out/';os.makedirs(OUT,exist_ok=True)
P=json.load(open('picks.json'))
meta=[]
for fid,cat in P:
    fs=[f for f in glob.glob(f'/mnt/user-data/uploads/Downloads/{fid}__*') if 'crdownload' not in f]
    if not fs: print('missing',fid);continue
    f=sorted(fs,key=len)[0]
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','2','-ar',str(SR),'-af','highpass=f=30','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).reshape(-1,2).copy();dur=len(x)/SR
    # 前後の無音を削る
    e=np.abs(x).max(1);nz=np.where(e>10**(-50/20))[0];x=x[nz[0]:nz[-1]+1]
    if len(x)>360*SR: x=x[:360*SR]
    # ループのつなぎ目：最後の3秒を最初に重ねる
    xf=3*SR;r=np.linspace(0,1,xf)[:,None];head=x[:xf]*np.sqrt(r)+x[-xf:]*np.sqrt(1-r);y=np.concatenate([head,x[xf:-xf]])
    L=meter.integrated_loudness(y);y=y*10**((-22-L)/20);pk=np.abs(y).max()
    if pk>.89:y*=.89/pk
    # 特徴（明るさ・テンポ感）
    mono=y.mean(1);seg=mono[:min(len(mono),60*SR)]
    sp=np.abs(np.fft.rfft(seg));fr=np.fft.rfftfreq(len(seg),1/SR);cen=float((sp*fr).sum()/sp.sum())
    env=np.array([np.sqrt(np.mean(seg[i:i+1024]**2)) for i in range(0,len(seg)-1024,512)]);d=np.maximum(np.diff(env),0);ac=np.correlate(d-d.mean(),d-d.mean(),'full')[len(d)-1:]
    lo,hi=int(60/180*SR/512),int(60/60*SR/512);k=lo+int(np.argmax(ac[lo:hi]));bpm=60*SR/512/k;beat=float(ac[k]/ac[0])
    fn=f'bgm_fs{fid}';sf.write('wav/'+fn+'.wav' if os.path.isdir('wav') else fn+'.wav',y.astype(np.float32),SR,subtype='PCM_16')
    subprocess.run(['ffmpeg','-v','error','-y','-i',('wav/' if os.path.isdir('wav') else '')+fn+'.wav','-b:a','160k',OUT+fn+'.mp3'],check=True)
    meta.append(dict(fid=fid,cat=cat,file=fn,len=round(len(y)/SR),orig=round(dur),cen=round(cen),bpm=round(bpm),beat=round(beat,2),src=os.path.basename(f)))
    print(fid,cat,round(len(y)/SR),round(cen),round(bpm),round(beat,2),flush=True)
json.dump(meta,open('meta.json','w'),ensure_ascii=False)
