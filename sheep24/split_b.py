import io,contextlib,sys,struct,re,json,pickle
with contextlib.redirect_stdout(io.StringIO()):
    import split as Z
from split import *
PB={'eb_00':[175,340,475,270,125],'eb_01':[360,125,475,340,175],'eb_02':[270,475,175,360,340],'eb_03':[340,360,270,125,475]}
d=open('/mnt/user-data/uploads/Downloads/ondoku_e24b.bin','rb').read();i=0
while i<len(d):
    k=d[i:i+24].rstrip(b'\0').decode();L=struct.unpack('<I',d[i+24:i+28])[0];assert re.fullmatch(r'eb_\d\d',k);open(f'raw/{k}.mp3','wb').write(d[i+28:i+28+L]);i+=28+L
F=json.load(open('feat.json'));ref=np.array(F['ref']);A=pickle.load(open('/tmp/e24u.pkl','rb'));sel=json.load(open('sel.json'));best={}
def feat(y):
    f0=parselmouth.Sound(y,24000).to_pitch(time_step=.01,pitch_floor=60,pitch_ceiling=500).selected_array['frequency'];i=np.where(f0>0)[0];st=12*np.log2(f0[i]);n=len(f0);g=lambda v:float(np.median(v)) if len(v)>4 else np.nan
    return np.array([np.median(st),np.percentile(st,90)-np.percentile(st,10),g(st[i<=.33*n]),g(st[(i>.33*n)&(i<=.66*n)]),g(st[i>.66*n]),len(y)/24000])
for k,ns in PB.items():
    x=load(f'raw/{k}.mp3');S=[u for u in segs(x,SR,-45,.15,.04)]
    g=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];cut=sorted(sorted(range(len(g)),key=lambda j:-g[j])[:4]);b=[0]+[j+1 for j in cut]+[len(S)]
    for j,n in enumerate(ns):
        e=S[b[j+1]-1][1];tail=len(x)-e;u=cutw(x,SR,S[b[j]][0],e,tail=False);t=asr(u.astype(np.float32));f=feat(ss.resample_poly(u,1,2));dd=abs(f-ref);dd[np.isnan(dd)]=1.5;c=dd[0]+.35*max(0,f[1]-ref[1])+.5*(dd[2]+dd[3]+dd[4])
        full=j<4 or tail>SR*.1;print(k,n,round(len(u)/SR,2),t,f.round(1),'最後までOK' if full else '端で切れる',round(float(c),1))
        if parse(t)==n and full and (n not in best or c<best[n][0]):best[n]=(c,k,j,t,f);A[k,j]=u
for n,(c,k,j,t,f) in best.items():sel[str(n)]=dict(k=k,j=j,cost=round(float(c),2),f=[None if np.isnan(z) else round(float(z),2) for z in f],asr=t)
print('選んだ',{n:b[1:3] for n,b in best.items()});pickle.dump(A,open('/tmp/e24u.pkl','wb'));json.dump(sel,open('sel.json','w'),ensure_ascii=False,indent=0)
