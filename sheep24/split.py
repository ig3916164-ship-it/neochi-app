# Ellis作り直し：93本をほどいて5匹ずつに切り、読み（ASR）・高さ・抑揚・長さを測る
import struct,re,json,sys,os,subprocess,numpy as np,parselmouth,pickle,scipy.signal as ss
sys.path.insert(0,'../app27');sys.path.insert(0,'../sheep')
from analyze import asr,parse
from proc10 import segs,rmsdb,cutw
SR=48000;P=json.load(open('plan.json'));T={x['n']:x for x in json.load(open('ellis_redo.json'))}
d=open('/mnt/user-data/uploads/Downloads/ondoku_e24.bin','rb').read();i=0
while i<len(d):
    k=d[i:i+24].rstrip(b'\0').decode();L=struct.unpack('<I',d[i+24:i+28])[0];assert re.fullmatch(r'ea_\d\d_\d',k);open(f'raw/{k}.mp3','wb').write(d[i+28:i+28+L]);i+=28+L
def load(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
def meas(x):
    y=ss.resample_poly(x,1,2);f0=parselmouth.Sound(y,24000).to_pitch(time_step=.01,pitch_floor=60,pitch_ceiling=500).selected_array['frequency'];f=f0[f0>0]
    if len(f)<8:return None
    st=12*np.log2(f);return float(np.median(st)),float(np.percentile(st,90)-np.percentile(st,10)),float(rmsdb(x))
if __name__=='__main__':
    R=[];A={}
    for k,ns in P.items():
        x=load(f'raw/{k}.mp3');S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35]
        g=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];cut=sorted(sorted(range(len(g)),key=lambda j:-g[j])[:4]);b=[0]+[j+1 for j in cut]+[len(S)]
        rest=sorted(g,reverse=True)[4] if len(g)>4 else 0;mn=min(g[j] for j in cut)
        for j,n in enumerate(ns):
            u=cutw(x,SR,S[b[j]][0],S[b[j+1]-1][1],tail=False);m=meas(u);t=asr(u.astype(np.float32))
            A[k,j]=u;R.append(dict(k=k,j=j,n=n,sec=round(len(u)/SR,2),st=m and round(m[0],2),rng=m and round(m[1],2),db=m and round(m[2],1),asr=t,ok=parse(t)==n,gap=round(mn-rest,2)))
    json.dump(R,open('cand.json','w'),ensure_ascii=False,indent=0);pickle.dump(A,open('/tmp/e24u.pkl','wb'))
    print(len(R),'ok',sum(r['ok'] for r in R),'okが1つ以上ある羊',len({r['n'] for r in R if r['ok']}),'/155')
    for r in R:
        if not r['ok']:print(r['k'],r['n'],r['sec'],r['asr'])
