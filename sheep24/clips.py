import pickle,json,subprocess,numpy as np,soundfile as sf
old,new=pickle.load(open('/tmp/e24all.pkl','rb'));F=json.load(open('feat.json'));sel={int(k):v for k,v in json.load(open('sel.json')).items()};ref=F['ref'][0]
o={int(n):f[0]-ref for n,f in F['old'].items()};w={n:(sel[n]['f'][0]-ref if n in sel else o[n]) for n in o}
def out(name,us,gap=1.5):
    z=[np.zeros(24000)]
    for u in us:z+=[u,np.zeros(int(48000*gap))]
    y=np.concatenate(z);sf.write('/tmp/_k.wav',y,48000,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/_k.wav','-ac','1','-b:a','128k',f'/tmp/chk/a/{name}.mp3'],check=True);return round(len(y)/48000)
gain=sorted(range(0,500,10),key=lambda s:-(np.std([o[s+i] for i in range(1,11)])-np.std([w[s+i] for i in range(1,11)])))
print('よくなった順',[(s+1,round(np.std([o[s+i] for i in range(1,11)]),2),round(np.std([w[s+i] for i in range(1,11)]),2),sum(s+i in sel for i in range(1,11))) for s in gain[:8]])
R={}
pick=[40]+[s for s in gain if s!=40][:2]
for q,s in enumerate(pick):
    for t,a in (('mae',old),('ato',new)):R[f'S{q+1}_{t}']=(s+1,s+10,out(f'S{q+1}_{t}',a[s:s+10]))
R['S4_ato']=(1,50,out('S4_ato',new[:50]))
R['S5_ato']=('78',0,out('S5_ato',[new[n-1] for n in range(1,201) if n%10 in(7,8)],1.0))
b=sorted([n for n in w if abs(w[n])>1.5],key=lambda n:-abs(w[n]));print('後でも1.5半音超',len(b),[(n,round(w[n],1)) for n in b if abs(w[n])>2])
json.dump(R,open('clips.json','w'));print(R)
