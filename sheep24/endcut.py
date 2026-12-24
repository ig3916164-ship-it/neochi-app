import io,contextlib,json,numpy as np,soundfile as sf,sys
sys.path.insert(0,'../sheep');import nums
sel=json.load(open('sel.json'));r=[]
for c in range(100):
    x,sr=sf.read(f'../sheep500/raw/e{c:03d}.wav');x=x if x.ndim==1 else x.mean(1);w=int(sr*.02);v=[20*np.log10(np.sqrt(np.mean(x[len(x)-(i+1)*w:len(x)-i*w]**2))+1e-9) for i in range(8)]
    n=c*5+5
    if max(v[:3])>-45:r.append((n,str(n) in sel,[round(float(z)) for z in v[::-1]]))
print(len(r));[print(z) for z in r]
print([nums.hiki(n) for n in(175,340,475)])
