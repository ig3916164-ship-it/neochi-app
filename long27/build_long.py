# 朗読・瞑想の長い版：音読さんの1回ぶん（数文）を文ごとに分け、台本で決めた間を入れてつなぐ
import sys,json,os,struct,re,subprocess,numpy as np,soundfile as sf,scipy.signal as ss,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
SR=48000;APP='/home/claude/neochi-app/www/snd/vc';META=json.load(open('meta27.json'));JOBS={j['key']:j for j in json.load(open('jobs27.json'))}
os.makedirs('raw',exist_ok=True);os.makedirs('out',exist_ok=True);os.makedirs(APP,exist_ok=True)
for p in sys.argv[1:]:
    d=open(p,'rb').read();i=0
    while i<len(d):
        k=d[i:i+24].rstrip(b'\0').decode();i+=24;L=struct.unpack('<I',d[i:i+4])[0];i+=4;assert re.fullmatch(r'[a-z0-9]+_\d{3}',k),k;open(f'raw/{k}.wav','wb').write(d[i:i+L]);i+=L
def load48(f):
    x,sr=mono(f)
    if sr!=SR:x=ss.resample_poly(x,SR,sr)
    return x
def piece(x,a,b):
    s=x[max(0,a-int(SR*.03)):min(len(x),b+int(SR*.15))].copy();f=int(SR*.012);s[:f]*=np.linspace(0,1,f);g=int(SR*.08);s[-g:]*=np.linspace(1,0,g);return s
def build(name):
    keys=sorted(k for k in META if k.startswith(name+'_'));miss=[k for k in keys if not os.path.exists(f'raw/{k}.wav')]
    if miss:print(name,'まだ無い回',len(miss));return None
    chunks=[];flag=[]
    for k in keys:
        x=load48(f'raw/{k}.wav');G=META[k];n=len(G);S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.1 or rmsdb(x[u[0]:u[1]])>-38]
        gaps=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];voiced=sum((e-a) for a,e in S)/SR;exp=len(JOBS[k]['text'])/5.6
        cut=sorted(sorted(range(len(gaps)),key=lambda j:-gaps[j])[:n-1])
        if len(cut)<n-1 or (cut and min(gaps[j] for j in cut)<.3):flag.append((k,'区切り不足',n,len(S)))
        if voiced<exp*.72 or len(x)/SR>57.5:flag.append((k,'短い/上限',round(voiced,1),round(exp,1),round(len(x)/SR,1)))
        bb=[0]+[j+1 for j in cut]+[len(S)];P=[piece(x,S[bb[j]][0],S[bb[j+1]-1][1]) for j in range(len(bb)-1)]
        gg=G[:len(P)-1]+[G[-1]] if len(P)<n else G
        chunks.append((P,gg,rmsdb(np.concatenate(P))))
    tl=np.median([lv for _,_,lv in chunks]);out=[np.zeros(int(SR*1.0))]
    for P,gg,lv in chunks:
        m=10**((tl-lv)/20)
        for p,g in zip(P,gg):out+=[p*m,np.zeros(int(SR*max(.4,g-.15)))]
    y=np.concatenate(out+[np.zeros(int(SR*2))]);y*=10**((-26-pyln.Meter(SR).integrated_loudness(y))/20);y*=min(1,.89/abs(y).max())
    sf.write(f'out/{name}.wav',y,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{name}.wav','-ac','1','-ar','48000','-c:a','aac','-b:a','56k','-movflags','+faststart',f'{APP}/{name}.m4a'],check=True)
    print(name,'%.1f分'%(len(y)/SR/60),'回',len(keys),'要確認',flag,os.path.getsize(f'{APP}/{name}.m4a')//1024,'KB');return len(y)/SR/60
if __name__=='__main__':
    R={n:build(n) for n in ('story10','story30','story40','medi10','medi30','medi40')};json.dump(R,open('out/dur.json','w'))
