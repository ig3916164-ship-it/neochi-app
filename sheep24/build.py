# Ellis 500匹を組み直す：assets27.py と同じ手順で元の500匹を作り、sel.json の羊だけ新しい回に入れかえる
import sys,os,json,pickle,subprocess,numpy as np,soundfile as sf,scipy.signal as ss,pyloudnorm as pyln
sys.path.insert(0,'../app27')
from proc10 import *
SR=48000;W='/home/claude/work';OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
def load48(f):
    x,sr=mono(f);return x if sr==SR else ss.resample_poly(x,SR,sr)
units=[]
for c in range(100):
    x=load48(f'{W}/sheep500/raw/e{c:03d}.wav');S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35]
    g=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];cut=sorted(sorted(range(len(g)),key=lambda j:-g[j])[:4]);b=[0]+[j+1 for j in cut]+[len(S)]
    # 476匹：小さな「ぴき」が雑音あつかいで落ちていたので、終わりを0.24秒のばす
    s=[cutw(x,SR,S[b[j]][0],S[b[j+1]-1][1]+(int(.24*SR) if c*5+j+1==476 else 0),tail=False) for j in range(5)];units.append((s,rmsdb(np.concatenate(s))))
tl=np.median([l for _,l in units]);allu=[u*10**((tl-l)/20) for s,l in units for u in s];assert len(allu)==500
asm=lambda us:np.concatenate([np.zeros(int(SR*.6))]+[z for i,u in enumerate(us) for z in ([np.zeros(SR*4)] if i else [])+[u]]+[np.zeros(int(SR*1.5))])
g=10**((-26-pyln.Meter(SR).integrated_loudness(asm(allu[:100])))/20);g*=min(1,.89/(max(abs(u).max() for u in allu)*g));allu=[u*g for u in allu]
old=[u.copy() for u in allu]
sel={int(k):v for k,v in json.load(open('sel.json')).items()};A=pickle.load(open('/tmp/e24u.pkl','rb'))
t=np.median([rmsdb(old[n-1]) for n in range(1,501) if n not in sel])
for n,s in sel.items():
    u=A[s['k'],s['j']];allu[n-1]=u*10**((t-rmsdb(u))/20)
pk=max(abs(u).max() for u in allu);print('最大',round(pk,2));assert pk<.95
IDX=[]
for c in range(50):
    o=[np.zeros(int(SR*.2))];tt=.2
    for u in allu[c*10:(c+1)*10]:IDX.append([round(tt,3),round(len(u)/SR,3)]);o+=[u,np.zeros(int(SR*.4))];tt+=len(u)/SR+.4
    sf.write('/tmp/_c.wav',np.concatenate(o),SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/_c.wav','-ac','1','-ar','48000','-c:a','aac','-b:a','64k','-movflags','+faststart',f'{OUT}/c{c:02d}.m4a'],check=True)
J=json.load(open('../app27/out/sheep.json'));bad=[n for n in range(1,501) if n not in sel and abs(J['idx'][n-1][1]-IDX[n-1][1])>.002];print('残した羊の長さが前と違うもの',bad)
json.dump(dict(idx=IDX,br=J['br'],speech=round(sum(d for _,d in IDX),1)),open('sheep_e2.json','w'));pickle.dump((old,allu),open('/tmp/e24all.pkl','wb'))
# 音色・雑音くらべ（残した羊 と 新しい羊）
def lt(us):
    f,p=ss.welch(np.concatenate(us),SR,nperseg=4096);r=[]
    for a,b in ((100,300),(300,1000),(1000,3000),(3000,6000),(6000,10000),(10000,16000)):r.append(10*np.log10(p[(f>=a)&(f<b)].sum()))
    return np.array(r)-10*np.log10(p.sum())
kp=[old[n-1] for n in range(1,501) if n not in sel];nw=[allu[n-1] for n in sel]
q=lambda us:np.median([20*np.log10(np.percentile(np.sqrt(np.convolve(u**2,np.ones(960)/960,'valid')[::480]),3)+1e-9) for u in us])
print('帯ごとの差 新-前 dB',(lt(nw)-lt(kp)).round(1),'静かな所',q(kp).round(1),q(nw).round(1));print('大きさ',np.std([rmsdb(u) for u in old]).round(2),np.std([rmsdb(u) for u in allu]).round(2))
print('「羊が」で始まらない',[(n,s['asr']) for n,s in sel.items() if not s['asr'].startswith('羊が')])
