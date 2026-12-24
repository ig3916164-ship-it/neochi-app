import io,contextlib,sys
with contextlib.redirect_stdout(io.StringIO()):
    from split import *
import soundfile as sf
sys.argv=['x'];F=json.load(open('feat.json'));ref=np.array(F['ref']);C=json.load(open('cand.json'));A=pickle.load(open('/tmp/e24u.pkl','rb'))
env=lambda x:[round(float(20*np.log10(np.sqrt(np.mean(x[i:i+960]**2))+1e-9))) for i in range(0,len(x)-960,960)]
def feat(y):
    f0=parselmouth.Sound(y,24000).to_pitch(time_step=.01,pitch_floor=60,pitch_ceiling=500).selected_array['frequency'];i=np.where(f0>0)[0];st=12*np.log2(f0[i]);n=len(f0)
    g=lambda v:float(np.median(v)) if len(v)>4 else np.nan
    return [round(z,2) for z in (float(np.median(st)),float(np.percentile(st,90)-np.percentile(st,10)),g(st[i<=.33*n]),g(st[(i>.33*n)&(i<=.66*n)]),g(st[i>.66*n]),len(y)/24000)]
print('基準',ref.round(2))
for r in C:
    if r['n'] in(47,438):print(r['n'],r['k'],r['j'],r['asr'],feat(ss.resample_poly(A[r['k'],r['j']],1,2)),'終わり',env(A[r['k'],r['j']])[-22:])
# 元のまま残した羊も、同じ理由で終わりが切れていないか
sel=json.load(open('sel.json'))
def runs(v,th):
    b=c=0
    for z in v:c=c+1 if z>th else 0;b=max(b,c)
    return b
for c in range(100):
    x,sr=sf.read(f'../sheep500/raw/e{c:03d}.wav');x=x if x.ndim==1 else x.mean(1);x=x if sr==SR else ss.resample_poly(x,SR,sr)
    S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35]
    g=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];cut=sorted(sorted(range(len(g)),key=lambda j:-g[j])[:4]);b=[0]+[j+1 for j in cut]+[len(S)]
    for j in range(5):
        n=c*5+j+1
        if str(n) in sel:continue
        e=S[b[j+1]-1][1]+5760;nx=S[b[j+1]][0]-2400 if j<4 else len(x);v=env(x[e:min(e+28800,nx)])
        if runs(v,-50)>=3:print('元の羊',n,v)
