# 第19弾の合格16音をアプリ用に：合成5音→snd/n19_*.m4a（-27LUFS）、BGM11曲→snd/m43..m53.mp4（-25LUFS、既存の曲と同じAAC 96k）
import json,subprocess,numpy as np,soundfile as sf,pyloudnorm as pyln,os
B='/home/claude/work/b19/';S='/home/claude/neochi-app/www/snd/';T='/home/claude/work/b19fin/tmp/';os.makedirs(T,exist_ok=True)
SYN=['noise_swell','noise_softpink','noise_pcfan','mel_bowl','mel_kalimba']
BGM=['553417','554415','679738','832628','545460','673525','680134','436677','871863','731612','691510']
def norm(src,dst,target):
    x,sr=sf.read(src);m=pyln.Meter(sr);L=m.integrated_loudness(x);x=x*10**((target-L)/20);pk=abs(x).max()
    if pk>.89:x*=.89/pk
    sf.write(dst,x,sr,subtype='PCM_24');return sr,len(x)/sr
out={}
for k in SYN:
    sr,d=norm(B+k+'.wav',T+k+'.wav',-27)
    subprocess.run(['ffmpeg','-v','error','-y','-i',T+k+'.wav','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',S+'n19_'+k+'.m4a'],check=True)
    out['n19_'+k]=dict(dur=round(d),size=os.path.getsize(S+'n19_'+k+'.m4a'))
for i,f in enumerate(BGM):
    mid='m%d'%(43+i);sr,d=norm(B+'wav/bgm_fs'+f+'.wav',T+mid+'.wav',-25)
    subprocess.run(['ffmpeg','-v','error','-y','-i',T+mid+'.wav','-c:a','aac','-b:a','96k','-ar','48000','-movflags','+faststart',S+mid+'.mp4'],check=True)
    out[mid]=dict(fid=f,dur=round(d),size=os.path.getsize(S+mid+'.mp4'))
json.dump(out,open('enc.json','w'),indent=0)
for k,v in out.items():print(k,v)
print('total MB',sum(v['size'] for v in out.values())/1e6)
