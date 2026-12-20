# Freesound の音を、聴きくらべ用に60〜100秒のループに（2秒クロスフェード、-27 LUFS、ピーク0.89以下）
import sys,glob,os,json,subprocess,numpy as np
import pyloudnorm as pyln
sys.path.insert(0,'/home/claude/work/b18');from picks2 import P
SR=48000;meter=pyln.Meter(SR);OUT='/home/claude/b18/site/a/';W='/home/claude/work/b18/wav/';os.makedirs(W,exist_ok=True)
def load(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','2','-ar',str(SR),'-af','highpass=f=25','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
meta=[]
for fid,name,cat,close in P:
    fs=glob.glob(f'/mnt/user-data/uploads/Downloads/{fid}__*');
    if not fs: print('missing',fid);continue
    x=load(fs[0]);dur=len(x)/SR
    a=int(min(1.0,dur*.05)*SR);x=x[a:len(x)-a]
    if len(x)>100*SR:
        # いちばん落ちついた（音量の変化が小さい）100秒を選ぶ
        w=SR;e=np.array([np.sqrt(np.mean(x[i:i+w]**2)) for i in range(0,len(x)-w,w)])+1e-9;db=20*np.log10(e);best=0;bs=1e9
        for st in range(0,len(db)-100,5):
            v=np.std(db[st:st+100])
            if v<bs:bs=v;best=st
        x=x[best*SR:best*SR+100*SR]
    xf=2*SR
    while len(x)<62*SR:
        r=np.linspace(0,1,xf)[:,None];y=x.copy();x=np.concatenate([y[:-xf],y[-xf:]*np.sqrt(1-r)+y[:xf]*np.sqrt(r),y[xf:]])
    # ループのつなぎ目：最後の2秒を最初に重ねる
    r=np.linspace(0,1,xf)[:,None];head=x[:xf]*np.sqrt(r)+x[-xf:]*np.sqrt(1-r);x=np.concatenate([head,x[xf:-xf]])
    try: L=meter.integrated_loudness(x)
    except Exception: L=-40
    if not np.isfinite(L): L=-40
    x=x*10**((-27-L)/20);pk=np.abs(x).max()
    if pk>.89:x*=.89/pk
    fn=f'b18_fs{fid}';import soundfile as sf
    sf.write(W+fn+'.wav',x.astype(np.float32),SR,subtype='PCM_24')
    subprocess.run(['ffmpeg','-v','error','-y','-i',W+fn+'.wav','-b:a','160k',OUT+fn+'.mp3'],check=True)
    meta.append(dict(fid=str(fid),name=name,cat=cat,close=bool(close),file=fn,len=round(len(x)/SR,1),orig=round(dur,1),src=f'Freesound #{fid}（CC0・商用OK）'))
    print(fid,name,round(len(x)/SR,1),flush=True)
json.dump(meta,open('/home/claude/work/b18/fs2.json','w'),ensure_ascii=False)
