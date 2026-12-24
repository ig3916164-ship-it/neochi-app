# 羊500匹×6声：1匹ごとの「声の高さ・抑揚の幅・長さ・大きさ」を測って、ばらつきを数字にする
import json,subprocess,io,numpy as np,soundfile as sf,parselmouth,os,sys
V={'E':('Ellis','/home/claude/neochi-app/www/snd/sheepE','/home/claude/work/app27/out/sheep.json'),'L':('Luna','/tmp/r2mock/sheepL','/home/claude/work/app27/out/sheep_luna.json'),'C':('Chloe','/tmp/r2mock/sheepC','/home/claude/work/app27/out/sheep_chloe.json'),
   'K':('Kai','/tmp/r2mock/sheepK','/home/claude/work/app27/out/sheep_kai.json'),'G':('Hugo','/tmp/r2mock/sheepG','/home/claude/work/app27/out/sheep_hugo.json'),'P':('Hope','/tmp/r2mock/sheepP','/home/claude/work/app27/out/sheep_hope.json')}
out={}
for k,(name,d,js) in V.items():
    idx=json.load(open(js))['idx'];rows=[]
    for c in range(50):
        raw=subprocess.run(['ffmpeg','-v','error','-i',f'{d}/c{c:02d}.m4a','-f','wav','-ac','1','-ar','24000','-'],capture_output=True).stdout
        y,sr=sf.read(io.BytesIO(raw))
        for j in range(10):
            n=c*10+j
            if n>=len(idx):break
            o,du=idx[n];x=y[int(o*sr):int((o+du)*sr)]
            if len(x)<sr*0.3:rows.append(None);continue
            snd=parselmouth.Sound(x,sr);f0=snd.to_pitch(time_step=0.01,pitch_floor=60,pitch_ceiling=500).selected_array['frequency'];f=f0[f0>0]
            if len(f)<8:rows.append([n+1,du,None,None,None]);continue
            st=12*np.log2(f);med=float(np.median(st));rng=float(np.percentile(st,90)-np.percentile(st,10));rms=float(20*np.log10(np.sqrt(np.mean(x**2))+1e-9))
            rows.append([n+1,round(du,3),round(med,2),round(rng,2),round(rms,1)])
    out[k]=rows;R=[r for r in rows if r and r[2] is not None];a=np.array([r[1:] for r in R],float)
    med=np.median(a[:,1]);dev=a[:,1]-med
    print(f'{name:6s} 測れた {len(R)}匹 | 高さ：中央 {440*2**((med-12*np.log2(440))/12):.0f}Hz、ずれ 標準 {dev.std():.2f} 半音、範囲 {dev.min():+.1f}〜{dev.max():+.1f}、±1半音をこえる {int((abs(dev)>1).sum())}匹、±2半音をこえる {int((abs(dev)>2).sum())}匹 | 抑揚の幅：中央 {np.median(a[:,2]):.1f} 半音（{np.percentile(a[:,2],5):.1f}〜{np.percentile(a[:,2],95):.1f}）| 長さ：中央 {np.median(a[:,0]):.2f}秒（{a[:,0].min():.2f}〜{a[:,0].max():.2f}）| 大きさのずれ 標準 {a[:,3].std():.1f}dB')
json.dump(out,open('measure.json','w'))
