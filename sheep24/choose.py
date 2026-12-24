# 残す345匹を基準に、高さ・動き方（「羊が」と数の部分それぞれ）・長さがいちばん近い回を選ぶ。元のものの方が近ければ元のまま（7・8は必ず差しかえ）
import json,subprocess,io,pickle,numpy as np,parselmouth,scipy.signal as ss,soundfile as sf
from collections import defaultdict
red={x['n']:x for x in json.load(open('ellis_redo.json'))};idx=json.load(open('../app27/out/sheep.json'))['idx'];C=json.load(open('cand.json'));A=pickle.load(open('/tmp/e24u.pkl','rb'))
def feat(y):  # 24k mono
    f0=parselmouth.Sound(y,24000).to_pitch(time_step=.01,pitch_floor=60,pitch_ceiling=500).selected_array['frequency'];i=np.where(f0>0)[0]
    st=12*np.log2(f0[i]);h=i<=.33*len(f0);g=lambda v:float(np.median(v)) if len(v)>4 else np.nan
    # 数の部分：前半と後半
    n=i>.33*len(f0);m=i>.66*len(f0)
    return np.array([np.median(st),np.percentile(st,90)-np.percentile(st,10),g(st[h]),g(st[n&~m]),g(st[m]),len(y)/24000])
old={};app='/home/claude/neochi-app/www/snd/sheepE'
for c in range(50):
    y,_=sf.read(io.BytesIO(subprocess.run(['ffmpeg','-v','error','-i',f'{app}/c{c:02d}.m4a','-f','wav','-ac','1','-ar','24000','-'],capture_output=True).stdout))
    for j in range(10):
        o,d=idx[c*10+j];old[c*10+j+1]=feat(y[int(o*24000):int((o+d)*24000)])
keep=np.array([old[n] for n in old if n not in red]);ref=np.nanmedian(keep,0);sd=1.48*np.nanmedian(abs(keep-ref),0);print('基準',ref.round(2),'ばらつき',sd.round(2))
# 長さは文字数で変わるので、文字数との直線で基準を作る
import sys;sys.path.insert(0,'../sheep');import nums
H=lambda n:len({400:'よんひゃっぴき',500:'ごひゃっぴき'}.get(n) or nums.hiki(n));kn=[n for n in old if n not in red]
pl=np.polyfit([H(n) for n in kn],[old[n][5] for n in kn],1)
def cost(f,n):
    d=abs(f-ref);d[np.isnan(d)]=1.5;return 1.0*d[0]+.35*max(0,f[1]-ref[1])+.5*d[2]+.5*d[3]+.5*d[4]+.8*abs(f[5]-np.polyval(pl,H(n)))
by=defaultdict(list)
for r in C:
    if r['ok'] and r['asr'].startswith('羊が'):
        f=feat(ss.resample_poly(A[r['k'],r['j']],1,2));by[r['n']].append((cost(f,r['n']),r,f))
F=[f for v in by.values() for _,_,f in v];print('新しい全体',np.nanmedian(F,0).round(2))
sel={};keepold=[]
for n in red:
    v=sorted(by[n],key=lambda x:x[0]);c0=cost(old[n],n)
    if '読み' not in red[n]['why'] and c0<v[0][0]:keepold.append(n);continue
    sel[n]=dict(k=v[0][1]['k'],j=v[0][1]['j'],cost=round(v[0][0],2),old=round(c0,2),f=[None if np.isnan(z) else round(float(z),2) for z in v[0][2]],asr=v[0][1]['asr'])
print('差しかえ',len(sel),'元のまま',keepold)
new=np.array([sel[n]['f'] if n in sel else old[n] for n in old],float);o=np.array(list(old.values()))
for nm,a in(('前',o),('後',new)):
    d=a[:,0]-np.median(a[:,0]);print(nm,'高さ標準',d.std().round(2),'±2超',int((abs(d)>2).sum()),'±1.5超',int((abs(d)>1.5).sum()),'抑揚 中央',np.median(a[:,1]).round(2),'95%',np.percentile(a[:,1],95).round(2))
s=np.array([sel[n]['f'] for n in sel],float);d=s[:,0]-ref[0];print('差しかえ分 ずれ',d.mean().round(2),d.std().round(2),'±2超',[(n,round(sel[n]['f'][0]-ref[0],1)) for n in sel if abs(sel[n]['f'][0]-ref[0])>2]);print('長さ 差',np.mean([sel[n]['f'][5]-np.polyval(pl,H(n)) for n in sel]).round(2))
print('悪い順',sorted([(sel[n]['cost'],n) for n in sel])[-15:])
json.dump(sel,open('sel.json','w'),ensure_ascii=False,indent=0);json.dump({'ref':list(ref),'pl':list(pl),'old':{n:[None if np.isnan(z) else float(z) for z in f] for n,f in old.items()}},open('feat.json','w'))
