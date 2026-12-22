import soundfile as sf,numpy as np,json
C=json.load(open('cuts.json'))
def env(x,sr):
    w=int(sr*.03);return np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))
out={}
for k,v in C.items():
    x,sr=sf.read(k+'.wav');x=x if x.ndim==1 else x.mean(1);e=env(x,sr)
    S=[list(s) for s in v['segs']]
    changed=True
    while changed:
        changed=False
        for i,(a,b) in enumerate(S):
            if (b-a)/sr>2.3:
                lo,hi=a+int(sr*.6),b-int(sr*.6);c=lo+int(np.argmin(e[lo:hi]))
                S[i:i+1]=[[a,c-int(sr*.02)],[c+int(sr*.02),b]];changed=True;break
    while len(S)>20:
        g=[S[i+1][0]-S[i][1] for i in range(len(S)-1)];i=int(np.argmin(g));S[i:i+2]=[[S[i][0],S[i+1][1]]]
    L=[round((b-a)/sr,2) for a,b in S]
    out[k]=dict(segs=S,L=L,sd=float(np.std(L)),n=len(S))
    print(k,len(S),round(float(np.std(L)),2),L)
json.dump(out,open('cuts20.json','w'),default=int)
