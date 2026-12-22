import sys; sys.path.insert(0,"/home/claude/work/nz_src"); import os; os.chdir("/home/claude/work/nz")
import numpy as np, soundfile as sf, subprocess
from binau import *
sr=48000
h1,_=sf.read('h1v1.wav'); h2,_=sf.read('h2v1.wav')
def trim(x):
    e=np.abs(x)>10**(-45/20); i=np.argmax(e); j=len(x)-np.argmax(e[::-1])
    return fade(x[max(0,i-int(sr*.05)):min(len(x),j+int(sr*.12))],sr)
h1=trim(h1); h2=trim(h2)
lead=int(sr*0.6); gap=int(sr*1.6); tail=int(sr*1.2)
# つける前: Noizの声そのまま（前半と後半をつないだだけ）
before=np.concatenate([np.zeros(lead),h1,np.zeros(gap),h2,np.zeros(tail)])
sf.write('before_whisper.wav',before,sr,subtype='PCM_16')
# つけた後: 前半=右耳の真横(80度)、後半=左耳(-80度)
N=len(before)+int(sr*0.4); st=np.zeros((N,2))
for seg,az,pos in ((h1,80,lead),(h2,-80,lead+len(h1)+gap)):
    p=place(seg,az,sr); st[pos:pos+len(p)]+=p
st=room(st,sr); st+=pink(len(st),sr)
pk=np.abs(st).max(); st*=10**(-1.5/20)/pk
f=int(sr*0.4); st[:f]*=np.linspace(0,1,f)[:,None]; st[-f:]*=np.linspace(1,0,f)[:,None]
sf.write('after_whisper.wav',st,sr,subtype='PCM_16')
print(len(before)/sr,len(st)/sr,pk)
L=np.sqrt((st[:,0]**2).mean());R=np.sqrt((st[:,1]**2).mean())
a=lead+len(h1)
print('first half L/R dB',20*np.log10(np.sqrt((st[lead:a,0]**2).mean())/np.sqrt((st[lead:a,1]**2).mean())))
print('second half L/R dB',20*np.log10(np.sqrt((st[a+gap:a+gap+len(h2),0]**2).mean())/np.sqrt((st[a+gap:a+gap+len(h2),1]**2).mean())))
