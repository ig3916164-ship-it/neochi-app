# とろーん：1つの言い方をくり返して使う（変えるのは長さ・音量・間だけ）。トの頭を少し弱める
import sys,subprocess,soundfile as sf,numpy as np,pyloudnorm as pyln,glob,os
sys.path.insert(0,'/home/claude/work/ono3');from gap2 import segs
def stretch(seg,sr,f):
    if abs(f-1)<1e-3:return seg
    sf.write('/tmp/s_in.wav',seg,sr);subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/s_in.wav','-filter:a',f'atempo={1/f:.4f}','/tmp/s_out.wav']);return sf.read('/tmp/s_out.wav')[0]
def soft_t(seg,sr,db=-6,ms=150):
    n=int(sr*ms/1000);g=10**(np.linspace(db,0,n)/20);seg=seg.copy();seg[:n]*=g;f=int(sr*.01);seg[:f]*=np.linspace(0,1,f);return seg
def pick(x,sr):
    S=segs(x,sr);best=None
    for a,b in S:
        d=(b-a)/sr
        if not 1.1<=d<=2.4:continue
        r=np.sqrt((x[a:b]**2).mean());on=np.sqrt((x[a:a+int(sr*.12)]**2).mean())/r
        sc=on+abs(d-1.4)*.3
        if best is None or sc<best[0]:best=(sc,a,b,round(on,2),round(d,2))
    _,a,b,on,d=best;return x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.12))],on,d
def breath():
    x,sr=sf.read('raw/tg6v2.wav');a=int(8.17*sr)-int(sr*.03);return x[a:a+int(.5*sr)]
ST=[1.0,1.06,0.96,1.10,1.0,1.04];VOL=[0,-1.5,-3,-0.5,-4,-2];GAP=[2.2,2.6,2.0,3.0,2.4];BR=set()  # 息継ぎは足さない（吐息が多いとの指摘）
def build(k):
    x,sr=sf.read(f'raw/{k}.wav');w,on,d=pick(x,sr);w=soft_t(w,sr);b=breath()*10**(-14/20)
    out=[np.zeros(int(sr*.6))]
    for i in range(6):
        s=stretch(w,sr,ST[i])*10**(VOL[i]/20);f=int(sr*.05);s[-f:]*=np.linspace(1,0,f)
        if i>0:
            g=GAP[i-1]
            if i in BR: out+= [np.zeros(int(sr*(g-.75))),b,np.zeros(int(sr*.25))]
            else: out.append(np.zeros(int(sr*g)))
        out.append(s)
    out.append(np.zeros(int(sr*1.2)));y=np.concatenate(out)
    L=pyln.Meter(sr).integrated_loudness(y);y*=10**((-26-L)/20);y*=min(1,.89/abs(y).max())
    sf.write(f'out/Y_tor01_{k}.wav',y,sr,subtype='PCM_16')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/Y_tor01_{k}.wav','-b:a','192k',f'out/Y_tor01_{k}.mp3'])
    return dict(k=k,onset=on,dur=d,len=round(len(y)/sr,1))
if __name__=='__main__':
    for k in ['tg5v1','tg5v2','tg6v1','tg6v2']:print(build(k))
