# 12/26 20:10 マイボイスだけで：よしよし・にゃんにゃん（合格なし→作り直し）と、4番のほしい音 すぴー・くぅ・ぬく・ふわぁ。右耳版は作らない（20:08の決まり）
import sys,json,os;sys.path.insert(0,'/home/claude/work/ref36')
from build38 import *
os.chdir('/home/claude/work/ono39')
def mk(k,f,groups,order,seed,m=.25,de=None,minl=.25,sb=8,th=-48):
    x,sr=mono(f'w48/{f}.wav');assert sr==SR;U=[u for u in segs(x,sr,th,m,.08) if (u[1]-u[0])/sr>=minl];print(k,len(U),[(round(a/SR,2),round((b-a)/SR,2)) for a,b in U])
    u=[trim(soft(flt(span(x,U[a][0],U[b][1],.18),MU),sb),keep=.14) for a,b in groups]
    if de:u=[deess(v,maxcut=de) for v in u]
    r=[np.sqrt(np.mean(v**2)) for v in u];t=np.median(r);u=[v*np.clip(t/q,.7,1.4) for v,q in zip(u,r)]
    return {k:build3(k,[u[i] if isinstance(i,int) else join(u[i[0]],u[i[1]],.42) for i in order],G,seed=seed,wts={'n':0,'s':3,'t':4})}
if __name__=='__main__':
    R={}
    R.update(mk('yoshiA','YSc_v2',[(0,0),(1,2),(3,4)],[0,1,2,1,0,2,1,0,2],91,de=9))
    R.update(mk('yoshiB','YSy_v1',[(0,1),(2,3),(4,5)],[0,1,2,1,0,2,1,0,2],92,de=9))
    R.update(mk('nyanA','NNc_v1',[(0,0),(1,1)],[0,1,0,1,1,0,1,0],93))
    R.update(mk('nyanB','NNc_v2',[(0,1),(2,3),(4,5)],[0,1,2,1,0,2,1,0,2],94))
    R.update(mk('supii','SP_v1',[(0,1),(2,3),(4,5),(2,2)],[0,1,2,3,1,0,2,1],95,de=7))
    R.update(mk('kuu','KU_v1',[(0,1),(2,3),(4,5),(6,6)],[0,1,2,3,1,0,2,3,1],96))
    R.update(mk('nuku','NK_v2',[(2,2),(4,4)],[(0,1),0,(1,0),(0,1),1,(1,0),0,(0,1),(1,0)],97))   # 母音を測って「ぬく」の口の形に近い2回だけ（ほかは「ねこ」寄り）
    R.update(mk('fuwa','FW_v2',[(0,0),(1,1),(3,3),(4,4)],[0,1,2,3,1,0,2,3,1,2],98))
    json.dump(R,open('len.json','w'))
