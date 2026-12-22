import sys; sys.path.insert(0,"/home/claude/work/nz_src"); import os; os.chdir("/home/claude/work/nz")
import numpy as np, soundfile as sf
from binau import *
from scipy.signal import resample_poly
x,sr0=sf.read('/mnt/user-data/uploads/Downloads/v_toron_orig.flac')
if x.ndim>1:x=x.mean(1)
sr=48000
if sr0!=sr:
    from math import gcd; g=gcd(sr,sr0); x=resample_poly(x,sr//g,sr0//g)
w=int(sr*0.02); e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')); act=e>10**(-46/20)
segs=[];i=0;N=len(x);G=int(sr*0.35)
while i<N:
    if act[i]:
        j=i;gap=0
        while j<N and gap<G:
            gap=0 if act[j] else gap+1; j+=1
        segs.append((i,j-gap)); i=j
    else: i+=1
print(len(segs),'segments')
good=[0.0,3.8,7.9,11.4,16.5,20.2,23.2,27.0,32.4,41.9,86.3,90.0,93.6,113.1,129.7]
pick=[]
for g in good:
    c=min(segs,key=lambda s:abs(s[0]/sr-g))
    if abs(c[0]/sr-g)<0.5 and (c[1]-c[0])/sr<2.6: pick.append(c)
    else: print('miss',g,c[0]/sr,(c[1]-c[0])/sr)
print(len(pick),[(round(a/sr,1),round((b-a)/sr,2)) for a,b in pick])
starts=sorted(a for a,b in segs)
def ext(a,b):
    nxt=min([q for q in starts if q>b]+[len(x)])
    lim=min(b+int(sr*0.9), nxt-int(sr*0.05)); j=b
    lo=10**(-60/20)
    while j<lim and e[j]>lo: j+=1
    return max(0,a-int(sr*.08)), j
ph=[]
for a,b in pick:
    a2,b2=ext(a,b); ph.append(fade(x[a2:b2],sr,0.02,0.12))
print('phrase lengths',[round(len(p)/sr,2) for p in ph])
rng=np.random.default_rng(11)
gaps=rng.uniform(3.0,3.8,len(ph))
lead=int(sr*0.8)
pos=[];p=lead
for s,g in zip(ph,gaps):
    pos.append(p); p+=len(s)+int(sr*g)
N=p
before=np.zeros(N)
for s,q in zip(ph,pos): before[q:q+len(s)]+=s
sf.write('before_toron.wav',before,sr,subtype='PCM_16')
st=np.zeros((N+int(sr*0.4),2))
for k,(s,q) in enumerate(zip(ph,pos)):
    pl=place(s, 80 if k%2==0 else -80, sr); st[q:q+len(pl)]+=pl
st=room(st,sr); st+=pink(len(st),sr)
st*=10**(-1.5/20)/np.abs(st).max()
f=int(sr*0.4); st[:f]*=np.linspace(0,1,f)[:,None]; st[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('after_toron.wav',st,sr,subtype='PCM_16')
print('len',N/sr,len(st)/sr,'before peak',abs(before).max())
