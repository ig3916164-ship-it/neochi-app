# 第27弾の試聴：羊カウントの声ちがい（男性・女性）、朗読・瞑想の短いサンプル（音読さんBeta）
import sys,json,re,os,struct,subprocess,numpy as np,soundfile as sf,scipy.signal as ss,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
SR=48000;HERE='/home/claude/work/voice27';D=[]
for p in sys.argv[1:]:
    d=open(p,'rb').read();i=0
    while i<len(d):
        k=d[i:i+24].rstrip(b'\0').decode();i+=24;L=struct.unpack('<I',d[i:i+4])[0];i+=4;assert re.fullmatch(r'[A-Za-z0-9_]+',k);open(f'raw/{k}.wav','wb').write(d[i:i+L]);i+=L
SEED=json.load(open('raw/seed.json')) if os.path.exists('raw/seed.json') else {}
def load(k):
    x,sr=mono(f'raw/{k}.wav')
    if sr!=SR:x=ss.resample_poly(x,SR,sr)
    return x
def f0(x):
    w=int(SR*.04);v=[]
    for i in range(0,len(x)-w,w):
        s=x[i:i+w]
        if np.sqrt(np.mean(s**2))<10**(-38/20):continue
        s=s*np.hanning(w);ac=np.correlate(s,s,'full')[w-1:];lo,hi=int(SR/320),int(SR/60);j=lo+int(np.argmax(ac[lo:hi]))
        if ac[0]>0 and ac[j]/ac[0]>.5:v.append(SR/j)
    return float(np.median(v)) if v else 0
def fin(k,lufs=-26):
    x=load(k);S=segs(x,SR,-45,.3,.08);a=max(0,S[0][0]-int(SR*.15));b=min(len(x),S[-1][1]+int(SR*.5));y=np.concatenate([np.zeros(int(SR*.3)),x[a:b]]);y*=10**((lufs-pyln.Meter(SR).integrated_loudness(y))/20);y*=min(1,.89/abs(y).max())
    sf.write(f'out/{k}.wav',y,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-ac','1','-b:a','128k',f'site/a/{k}.mp3'],check=True);return x,round(len(y)/SR,1),len(S)
def add(k,cat,name,mood,orig):
    x,L,n=fin(k);D.append(dict(id=k,cat=cat,name=name,mood=mood,orig=orig+(f'・声色値 {SEED[k]}' if SEED.get(k) else ''),len=round(L),file=f'a/{k}.mp3'));return x,L,n
