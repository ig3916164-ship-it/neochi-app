import io,contextlib,sys
with contextlib.redirect_stdout(io.StringIO()):
    from split import *
import soundfile as sf
env=lambda x:[round(float(20*np.log10(np.sqrt(np.mean(x[i:i+960]**2))+1e-9))) for i in range(0,len(x)-960,960)]
sel=json.load(open('sel.json'))
for n in (175,340,475,476):
    c,j=(n-1)//5,(n-1)%5;x,sr=sf.read(f'../sheep500/raw/e{c:03d}.wav');x=x if x.ndim==1 else x.mean(1);x=x if sr==SR else ss.resample_poly(x,SR,sr)
    S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35]
    g=[(S[i+1][0]-S[i][1])/SR for i in range(len(S)-1)];cut=sorted(sorted(range(len(g)),key=lambda i:-g[i])[:4]);b=[0]+[i+1 for i in cut]+[len(S)]
    B=[(S[b[i]][0],S[b[i+1]-1][1]) for i in range(5)];a,e=B[j];print(n,'差しかえ' if str(n) in sel else '元','長さ',round((e-a)/SR,2),'そのまま',asr(x[a-9600:e+14400].astype(np.float32)),'| 前後つき',asr(x[max(0,a-48000):e+72000].astype(np.float32)))
    print('  終わり',env(x[e-24000:e+24000]));print('  5匹の区切り',[(round(p/SR,2),round(q/SR,2)) for p,q in B],[round(z,2) for z in g])
