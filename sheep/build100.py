# 今ある録音から、1〜100匹の声を3つ作る（正しく読めている録音を優先：10匹まとめて作った分→作り直し分→1匹ずつ作った分）
import json,os,sys,subprocess,numpy as np,soundfile as sf
import pyloudnorm as pyln
sys.path.insert(0,'/home/claude/work/sheep')
import importlib.util
spec=importlib.util.spec_from_file_location('an','/home/claude/work/sheep/analyze.py')
SR=48000;meter=pyln.Meter(SR)
A=json.load(open('/home/claude/work/sheep/ana.json'))
PRI={'c':0,'r':1,'k':2,'k3':2,'o':3,'i':4}
def load(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
# segs をそのまま使う（analyze.py から関数だけ取り出す）
src=open('/home/claude/work/sheep/analyze.py').read()
ns={'np':np,'SR':SR};exec(src[src.index('def segs'):src.index('def feat')],ns);segs=ns['segs']
def level(x,t=-20.0):
    w=int(.3*SR);h=int(.05*SR);e=[np.sqrt(np.mean(x[i:i+w]**2)+1e-12) for i in range(0,max(1,len(x)-w),h)]
    y=x*10**((t-20*np.log10(max(e)))/20);pk=np.abs(y).max()
    if pk>.6:y*=.6/pk
    f=int(.02*SR);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);return y
CH={}
def chunk_seg(v,c,k):
    key=(v,c)
    if key not in CH:
        f=[f'/home/claude/work/sheep/{d}/{v}_c{c}' for d in ['nz_sheep_c0','nz_sheep_c1'] if os.path.exists(f'/home/claude/work/sheep/{d}/{v}_c{c}')][0]
        x=load(f);CH[key]=(x,segs(x,10))
    x,R=CH[key]
    if len(R)==10:a,b=R[k];return x[a:b]
    return None
rep={}
for v in 'ADY':
    out=[np.zeros(int(1.0*SR),np.float32)];bad=[]
    rng=np.random.default_rng(1)
    for n in range(1,101):
        C=[(PRI.get(x['src'],9),k) for k,x in A.items() if x['v']==v and x['n']==n]
        u=None
        if C:
            C.sort();u,_=sf.read(f'/home/claude/work/sheep/utt/{C[0][1]}.wav')
            if A[C[0][1]]['src']!='c':bad.append((n,'別に作った録音'))
        else:
            u=chunk_seg(v,(n-1)//10,(n-1)%10);bad.append((n,'正しく読めた録音なし'))
            if u is None:u=np.zeros(SR,np.float32)
        out.append(level(u.astype(np.float32)));out.append((rng.standard_normal(int(3.0*SR))*10**(-72/20)).astype(np.float32))
    y=np.concatenate(out);L=meter.integrated_loudness(y);y=y*10**((-24-L)/20);pk=np.abs(y).max()
    if pk>.9:y*=.9/pk
    nm={'A':'ひだまりの声','D':'夜更けの低い声','Y':'耳もとのささやき'}[v]
    wav=f'/tmp/sheep100_{v}.wav';sf.write(wav,y,SR)
    mp3=f'/mnt/user-data/outputs/羊を数える_100匹_{nm}.mp3'
    subprocess.run(['ffmpeg','-v','error','-y','-i',wav,'-b:a','128k',mp3],check=True)
    rep[nm]=bad;print(nm,round(len(y)/SR/60,1),'分',bad)
json.dump(rep,open('/home/claude/work/sheep/rep100.json','w'),ensure_ascii=False)
