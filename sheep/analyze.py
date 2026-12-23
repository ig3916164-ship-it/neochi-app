# 羊の声：チャンク（10匹ずつ）を1匹ずつに分け、音声認識で数と読みを厳しく確かめる。声の高さ・明るさ・雑音も測る
import sys,os,json,re,subprocess,glob,numpy as np
import sherpa_onnx
M='/home/claude/work/asr/sherpa-onnx-zipformer-ja-reazonspeech-2024-08-01/'
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=M+'encoder-epoch-99-avg-1.int8.onnx',decoder=M+'decoder-epoch-99-avg-1.onnx',joiner=M+'joiner-epoch-99-avg-1.int8.onnx',tokens=M+'tokens.txt',num_threads=2,sample_rate=16000,feature_dim=80,decoding_method='greedy_search')
SR=48000
def load(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def asr(x):
    import scipy.signal as ss
    y=ss.resample_poly(np.concatenate([np.zeros(SR//4),x,np.zeros(SR//4)]),1,3).astype(np.float32)
    s=rec.create_stream();s.accept_waveform(16000,y);rec.decode_stream(s);return s.result.text
D={'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}
def parse(t):
    """厳しめ：「匹」まで正しく出ていて、変な読み（は比企・は引き・四一 など）がないときだけ数を返す"""
    t=t.replace(' ','')
    if re.search(r'は比|は引|葉引|はひ|ハヒ|四一|よんい|四位|シイ',t):return None
    m=re.search(r'([一二三四五六七八九十百千\d]+)(匹|ぴき|ひき|びき)',t)
    if not m:return None
    s=m.group(1)
    if s.isdigit():return int(s)
    tot=0;cur=0
    for ch in s:
        if ch in D:cur=D[ch]
        elif ch=='十':tot+=(cur or 1)*10;cur=0
        elif ch=='百':tot+=(cur or 1)*100;cur=0
        elif ch=='千':tot+=(cur or 1)*1000;cur=0
    return tot+cur
def segs(x,n_expect):
    w=int(.02*SR);e=np.array([np.sqrt(np.mean(x[i:i+w]**2)+1e-12) for i in range(0,len(x)-w,w)]);db=20*np.log10(e)
    thr=max(np.percentile(db,10)+12,np.percentile(db,97)-38);act=db>thr
    idx=np.where(act)[0]
    if not len(idx):return []
    st,en=idx[0],idx[-1]+1
    # 無音のすきま（0.15秒以上）を見つけ、長い順に n_expect-1 個で区切る
    gaps=[];i=st
    while i<en:
        if not act[i]:
            j=i
            while j<en and not act[j]:j+=1
            if (j-i)*w>=.15*SR:gaps.append((j-i,i,j))
            i=j
        else:i+=1
    gaps=sorted(sorted(gaps,reverse=True)[:max(0,n_expect-1)],key=lambda g:g[1])
    cuts=[st]+[ (g[1]+g[2])//2 for g in gaps]+[en]
    R=[]
    for k in range(len(cuts)-1):
        a0,b0=cuts[k],cuts[k+1]
        seg=np.where(act[a0:b0])[0]
        if not len(seg):continue
        a1,b1=a0+seg[0],a0+seg[-1]+1
        R.append((max(0,a1*w-int(.06*SR)),min(len(x),b1*w+int(.14*SR))))
    return R
def feat(x):
    import scipy.signal as ss
    y=ss.resample_poly(x,1,3);fl=640;F=[]
    en=[np.sqrt(np.mean(y[k:k+fl]**2)) for k in range(0,len(y)-fl,160)];emax=max(en) if en else 0
    for k in range(0,len(y)-fl,160):
        fr=y[k:k+fl]
        if np.sqrt(np.mean(fr**2))<emax*.3:continue
        fr=fr-fr.mean();ac=np.correlate(fr,fr,'full')[fl-1:]
        if ac[0]<=0:continue
        p=40+int(np.argmax(ac[40:229]))
        if ac[p]/ac[0]>.45:F.append(16000/p)
    sp=np.abs(np.fft.rfft(y*np.hanning(len(y))));fr_=np.fft.rfftfreq(len(y),1/16000)
    return float(np.median(F)) if F else 0.0,float((sp*fr_).sum()/(sp.sum()+1e-9))
out={}
os.makedirs('utt',exist_ok=True)
import soundfile as sf
for v in 'ADY':
    for c in range(40):
        f=None
        for d in ['nz_sheep_c0','nz_sheep_c1']:
            if os.path.exists(f'{d}/{v}_c{c}'):f=f'{d}/{v}_c{c}'
        if not f:print('miss chunk',v,c);continue
        x=load(f);R=segs(x,10)
        for a,b in R:
            u=x[a:b];t=asr(u);n=parse(t)
            f0,cen=feat(u)
            key=None
            if n and c*10<n<=c*10+10:key=f'{v}_c_{n}'
            else:key=f'{v}_c{c}_x{a}'
            if key in out:key=key+'_dup'
            sf.write(f'utt/{key}.wav',u,SR)
            out[key]=dict(v=v,src='c',chunk=c,n=n,txt=t,f0=round(f0,1),cen=round(cen),dur=round(len(u)/SR,2))
        print(v,c,len(R),flush=True)
    for d,tag in [('nz_sheep_regen','r'),('nz_sheep_indiv','i'),('sheepY_fix2','k'),('sheepY_ones','o'),('sheepY_fix3','k3')]:
        for f in sorted(glob.glob(f'{d}/{v}_*')):
            x=load(f);R=segs(x,1)
            for a,b in R[:3]:
                u=x[a:b];t=asr(u);n=parse(t);f0,cen=feat(u)
                key=f'{v}_{tag}_{os.path.basename(f)}_{a}'
                sf.write(f'utt/{key}.wav',u,SR)
                out[key]=dict(v=v,src=tag,file=os.path.basename(f),n=n,txt=t,f0=round(f0,1),cen=round(cen),dur=round(len(u)/SR,2))
        print(v,d,flush=True)
json.dump(out,open('ana.json','w'),ensure_ascii=False)
