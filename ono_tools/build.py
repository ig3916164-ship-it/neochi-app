import soundfile as sf,numpy as np,json,subprocess,pyloudnorm as pyln,os
R=json.load(open('segs.json'))
def hf(y,sr):
    Y=np.abs(np.fft.rfft(y*np.hanning(len(y))))**2;f=np.fft.rfftfreq(len(y),1/sr);return float(Y[f>4000].sum()/Y.sum())
V={'yonagi':('夜凪 栞',['yonagi_toron_1','yonagi_toron_2'],['yonagi_suya_1','yonagi_suya_2']),
   'neochiA':('ねおち A',['neochiA_mix_1','neochiA_mix_2'],['neochiA_mix_1','neochiA_mix_2']),
   'neochiD':('ねおち D',['neochiD_mix_1','neochiD_mix_2'],['neochiD_mix_1','neochiD_mix_2'])}
os.makedirs('out',exist_ok=True);meta=[]
for vk,(vn,tk,sk) in V.items():
    for word,keys,iswant in (('toron',tk,False),('suya',sk,True)):
        C=[]
        for k in keys:
            x,sr=sf.read(k+'.wav');x=x if x.ndim==1 else x.mean(1)
            for s in R[k]['segs']:
                a,b=s['a'],s['b'];y=x[a:b];h=hf(y,sr);dur=(b-a)/sr
                if (h>0.05)!=iswant: continue
                if dur<(0.6 if word=='toron' else 0.75) or dur>2.2: continue
                C.append(dict(k=k,a=a,b=b,v=s['v'],vt=s['vtail'],dur=dur))
        n0=len(C)
        lim=45 if word=='toron' else 30
        good=[c for c in C if c['v']<=lim and c['vt']<=lim] or sorted(C,key=lambda c:c['v'])[:4]
        # 30秒（1語約1秒＋間2秒）＝10回。足りなければ同じ回をくり返す（続けて同じにはしない）
        seq=[];i=0
        while len(seq)<10: seq.append(good[i%len(good)]);i+=1
        sr=48000;parts=[np.zeros(int(sr*.6))];rms=[]
        for c in seq:
            x,_=sf.read(c['k']+'.wav');x=x if x.ndim==1 else x.mean(1)
            a=max(0,c['a']-int(sr*.05));b=min(len(x),c['b']+int(sr*.3));y=x[a:b].copy()
            f=int(sr*.015);y[:f]*=np.linspace(0,1,f);f2=int(sr*.12);y[-f2:]*=np.linspace(1,0,f2)
            r=np.sqrt((y**2).mean());rms.append(r);parts+=[y,np.zeros(int(sr*2.0))]
        med=np.median(rms)
        for j in range(1,len(parts),2):
            g=np.clip(med/rms[j//2],10**(-3/20),10**(3/20));parts[j]=parts[j]*g
        out=np.concatenate(parts)[:int(sr*31)]
        L=pyln.Meter(sr).integrated_loudness(out);out*=10**((-26-L)/20);out*=min(1,.85/abs(out).max())
        fn=f'{vk}_{word}';sf.write('out/'+fn+'.wav',out,sr,subtype='PCM_16')
        subprocess.run(['ffmpeg','-v','error','-y','-i','out/'+fn+'.wav','-c:a','libmp3lame','-b:a','160k','out/'+fn+'.mp3'],check=True)
        meta.append(dict(id=fn,voice=vn,word='とろーん' if word=='toron' else 'すやすや',cand=n0,used=len(good),len=round(len(out)/sr,1)))
        print(meta[-1],[round(c['v']) for c in good])
json.dump(meta,open('meta.json','w'),ensure_ascii=False)
