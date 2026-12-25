# 第27弾：Noizの返信（もとからある声は有料アプリに入れられない）を受けて、自分の声で作り直し
import sys,json,os;sys.path.insert(0,'/home/claude/work/ono26');sys.path.insert(0,'.')
os.chdir('/home/claude/work/ono27')
from build26 import *
def phr(f,minlen=.3,merge=.6,th=-50):
    x,sr=mono(f);assert sr==SR;return x,[u for u in segs(x,sr,th,merge,.08) if (u[1]-u[0])/sr>=minlen]
R={}
def mk(k,f,idx,order,gaps,seed,de=None,wts=None,**kw):
    x,U=phr(f,**kw);u=[flt(span(x,U[i][0],U[i][1],.22),MU) for i in idx]
    if de:u=[deess(v,maxcut=de) for v in u]
    L=build3(k,[u[i] if isinstance(i,int) else join(u[i[0]],u[i[1]],.5) for i in order],gaps,seed=seed,wts=wts);R[k]=L
if __name__=='__main__':
    G=[3.3,4.0,3.1,4.3,3.6,2.9,3.8,3.2,4.1,3.4,3.0]
    mk('kotoY','raw/KTy_v1.wav',[0,1,2,3],[0,1,2,3,1,(0,2),3,0,2,1,3,(1,0)],G,51)
    mk('tekuY','raw/TKy_v1.wav',[0,1,2,3],[0,1,3,2,1,0,(3,1),0,2,3,1,0],G,52,wts={'n':3,'s':4,'t':3})
    mk('kotoD','raw/KTd_v1.wav',[0,1,2,3],[0,1,2,3,1,(0,2),3,0,2,1,3,(1,0)],G,53)
    mk('tekuD','raw/TKd_v2.wav',[0,1,2,3],[0,1,3,2,1,0,(3,1),0,2,3,1,0],G,54,wts={'n':3,'s':4,'t':3})
    mk('yoshiD','raw/YSd_v1.wav',[0,1,2,3],[1,2,3,0,2,1,3,0],G,55,de=9)
    mk('munyaY','raw/MNy_v3.wav',[1,2,3],[0,1,2,1,0,2,1,0,2,0,1,2],G,56,th=-45,merge=.12,minlen=.5)
    mk('munyaY2','raw/MNy_v6.wav',[0,1,2,3],[0,1,2,3,1,0,3,2,0,1,3,2],G,57)
    # 12/25 昼：音声デザインで作った自分の声「ねおち ささやき1」
    mk('yoshiS','raw/YSs_v1.wav',[0,1,2,3],[0,1,2,3,1,0,3,2],G,61,de=9)
    mk('nyanS','raw/NNs_v1.wav',[0,1,2,3],[0,1,2,3,1,0,3,2],G,62)
    mk('nyanS2','raw/NNs_v2.wav',[0,1,2,3],[0,1,2,3,1,0,3,2,0,1],G,63)
    mk('munyaS','raw/MNs_v2.wav',[0,1,2,3],[0,1,2,3,1,0,3,2,0,1,3,2],G,64)
    mk('kotoS','raw/KTs_v1.wav',[0,1,2,3],[0,1,2,3,1,(0,2),3,0,2,1,3,(1,0)],G,65)
    mk('tekuS','raw/TKs_v2.wav',[0,1,3,2],[0,1,2,3,1,0,(2,1),0,3,2,1,0],G,66,wts={'n':3,'s':4,'t':3})
    json.dump(R,open('len.json','w'))
