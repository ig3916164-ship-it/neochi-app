# 「ねっとり」を減らして「儚さ」を出す仕上げの試作（声・言い方・間はそのまま）
# A 軽くする：低い厚みを削る＋語尾をすっと消す＋少し小さく
# B 軽く＋空気感：A＋高い空気感を少し足す＋うすい残響
# C 軽く＋語を少し短く：A＋語だけを1割ほど短く（間はそのまま）
import sys,subprocess,soundfile as sf,numpy as np,pyloudnorm as pyln,scipy.signal as ss
sys.path.insert(0,'/home/claude/work/ono3');from gap2 import segs
def mono(f):
    x,sr=sf.read(f);return (x if x.ndim==1 else x.mean(1)),sr
def rmsdb(v):return 20*np.log10(np.sqrt((v**2).mean())+1e-9)
def words(y,sr,minlen=.1):
    S=segs(y,sr,-45,.45,minlen);lv=[rmsdb(y[a:b]) for a,b in S];med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.7] or lv)
    return [(a,b) for (a,b),l in zip(S,lv) if not((b-a)/sr<.75 and l<med-4)]
def tail_fade(y,sr,W,frac=.4,floor_db=-10):
    y=y.copy()
    for a,b in W:
        n=int((b-a)*frac);b2=min(len(y),b+int(sr*.12));m=b2-(b-n);g=10**(np.linspace(0,floor_db,m)/20);y[b-n:b2]*=g
    return y
def shorten(y,sr,W,rate=1.12):
    y=y.copy()
    for a,b in W:
        a2=max(0,a-int(sr*.03));b2=min(len(y),b+int(sr*.12));sf.write('/tmp/h_in.wav',y[a2:b2],sr)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/h_in.wav','-filter:a',f'atempo={rate}','/tmp/h_out.wav']);s=sf.read('/tmp/h_out.wav')[0]
        y[a2:b2]=0;y[a2:a2+len(s)]=s[:b2-a2]
    return y
def reverb(y,sr,wet=.15,rt=.9,seed=1):
    r=np.random.default_rng(seed);n=int(sr*rt*1.5);ir=r.standard_normal(n)*np.exp(-6.9*np.arange(n)/(sr*rt));ir[:int(sr*.012)]=0
    sos=ss.butter(2,[500,7000],'bandpass',fs=sr,output='sos');ir=ss.sosfilt(sos,ir);ir/=np.sqrt((ir**2).sum())
    w=ss.fftconvolve(y,ir)[:len(y)];return y+wet*w*(np.sqrt((y**2).mean())/ (np.sqrt((w**2).mean())+1e-9))
def finish(y,sr,dst,air=False,lufs=-28):
    sf.write('/tmp/h_f.wav',y,sr);af='highpass=f=170,equalizer=f=320:t=q:w=1:g=-4'+(',highshelf=f=8000:g=2.5' if air else '')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/h_f.wav','-af',af,'/tmp/h_g.wav']);z,_=sf.read('/tmp/h_g.wav')
    L=pyln.Meter(sr).integrated_loudness(z);z*=10**((lufs-L)/20);z*=min(1,.89/abs(z).max());sf.write(dst+'.wav',z,sr,subtype='PCM_16')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'])
def make(src,key,lufs=-28,minlen=.1):
    y,sr=mono(src);W=words(y,sr,minlen);a=tail_fade(y,sr,W)
    finish(a,sr,f'out/{key}_A',lufs=lufs);finish(reverb(a,sr),sr,f'out/{key}_B',air=True,lufs=lufs);finish(tail_fade(shorten(y,sr,W),sr,words(shorten(y,sr,W),sr,minlen)),sr,f'out/{key}_C',lufs=lufs)
    return len(W)
if __name__=='__main__':
    O='/home/claude/work/ono10/out/'
    print(make(O+'W_toron.wav','toron'),make(O+'C_yoshi.wav','yoshi'),make(O+'C_toiki.wav','toiki',lufs=-30))
