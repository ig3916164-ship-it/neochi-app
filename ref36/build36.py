# 12/26 ねんねのことば（6語）を「かすかなささやき」で試作。声は自分の声（Noizのマイボイス「ねおち ささやき1」・［ささやき］・感情0.3・速さ0.7）。
#   A＝今までの合格した作り方のまま ／ B＝声を少しのこして息に寄せる ／ C＝息だけのささやき ／ D＝Cを耳元（右耳）に
#   添付の参考の音（人の声）は、測っただけ。ここには入れていないし、Noizにも渡していない。
import sys,os,json,subprocess;sys.path.insert(0,'/home/claude/work/ono26');sys.path.insert(0,'/home/claude/work/ono27');sys.path.insert(0,'/home/claude/work/ref36')
from build26 import *
import wh,pyloudnorm as pyln
os.chdir('/home/claude/work/ref36')
def phr(f,minlen=.3,merge=.6,th=-50):
    x,sr=mono(f);assert sr==SR;return x,[u for u in segs(x,sr,th,merge,.08) if (u[1]-u[0])/sr>=minlen]
G=[3.3,4.0,3.1,4.3,3.6,2.9,3.8,3.2,4.1,3.4,3.0]
def save(k,y):
    m=pyln.Meter(SR);L0=m.integrated_loudness(y);y=y*10**((-29-L0)/20);y=y*min(1,.89/np.abs(y).max());sf.write(f'out/{k}.wav',y,SR,subtype='PCM_16')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-b:a','192k',f'out/{k}.mp3'],check=True);return round(len(y)/SR,1)
def mk(k,f,idx,order,seed,**kw):
    x,U=phr(f,**kw);u=[flt(span(x,U[i][0],U[i][1],.22),MU) for i in idx]
    build3(k+'A',[u[i] if isinstance(i,int) else join(u[i[0]],u[i[1]],.5) for i in order],G,seed=seed)
    a,_=sf.read(f'out/{k}A.wav')
    b,_=wh.whisper(a,seed=seed,keep=.30);c,_=wh.whisper(a,seed=seed)
    return {k+'A':round(len(a)/SR,1),k+'B':save(k+'B',b),k+'C':save(k+'C',c),k+'D':save(k+'D',wh.ear(c))}
if __name__=='__main__':
    R={}
    R.update(mk('toron','r48/TR_s_e03_v2.wav',[0,1,2,3],[0,1,2,3,1,0,3,2,0,1],71))
    R.update(mk('uto','r48/UT_v2.wav',[0,1,2,3,4],[0,1,2,3,4,1,(0,3),2,4,0,1],72))
    R.update(mk('kokkuri','r48/KK_v1.wav',[0,1,2,3],[0,1,2,3,1,(0,2),3,0,2,1],73))
    R.update(mk('munya','r48/MN_v1.wav',[0,1,2],[0,1,2,1,0,2,1,0,2],74))
    R.update(mk('suya','r48/SY_v1.wav',[0,1,2,3],[0,1,2,3,0,1,3,2,1],75))
    R.update(mk('suu','r48/SS_v1.wav',[0,1,2,3,4,5],[0,1,3,2,5,0,3,1,4],76,th=-45,merge=.25,minlen=.5))
    json.dump(R,open('len.json','w'));print(R)
