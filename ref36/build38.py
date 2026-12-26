# 12/26 19:49「もっと吐息を減らして、一から作り直して。別のボイスで」→ 夜凪 栞 クリア（自分の声・［ささやき］・感情0.3・速さ0.7）で6語
#   息だけにする加工（wh.whisper）は使わない。息つぎは「小さめ」「ごく小さい」だけ。言い終わりの息の尾を短く。耳元は低い音の足しすぎをやめる（×だった4語は300Hzより下が多すぎた）
import json;from build36 import *
def fine_(f,m,minl=.3):
    x,sr=mono(f);return x,[u for u in segs(x,sr,-45,m,.08) if (u[1]-u[0])/sr>=minl]
def trim(v,drop=26,keep=.10):
    # 言い終わりに残る息：声の一番大きい所から26dB下がったら、そこで静かに消す
    h=int(SR*.01);n=len(v)//h;e=np.array([rmsdb(v[i*h:(i+1)*h]) for i in range(n)]);on=np.where(e>e.max()-drop)[0];b=min(len(v),(on[-1]+1)*h+int(SR*keep));v=v[:b].copy();f=int(SR*.09);v[-f:]*=np.linspace(1,0,f)**1.5;return v
def soft(v,maxb=8):
    # 出だしの「ト」「コ」の、はじける所だけをおさえる（ふつうの声の大きさ＋11dBより上をつぶす）
    w=int(SR*.004);e=np.sqrt(np.convolve(v**2,np.ones(w)/w,'same'))+1e-9;r=np.sqrt(np.mean(v**2))*10**(maxb/20);g=np.minimum(1,r/e);k=np.hanning(int(SR*.006));return v*np.convolve(g,k/k.sum(),'same')
def mk2(k,f,groups,order,seed,m=.25,de=None,minl=.3,sb=8):
    x,U=fine_(f,m,minl);print(k,len(U),[(round(a/SR,2),round((b-a)/SR,2)) for a,b in U])
    u=[trim(soft(flt(span(x,U[a][0],U[b][1],.15),MU),sb)) for a,b in groups]
    if de:u=[deess(v,maxcut=de) for v in u]
    r=[np.sqrt(np.mean(v**2)) for v in u];t=np.median(r);u=[v*np.clip(t/q,.7,1.4) for v,q in zip(u,r)]
    build3(k+'E0',[u[i] for i in order],G,seed=seed,wts={'n':0,'s':3,'t':4})
    a,_=sf.read(f'out/{k}E0.wav');return {k+'M':save(k+'M',a),k+'E':save(k+'E',wh.ear(a,low=2.0,high=-4.0,other=-18.0))}
if __name__=='__main__':
    R=json.load(open('len.json'))
    R.update(mk2('toron','y48/TR_v2.wav',[(0,0),(1,1),(2,2),(3,3),(4,4)],[0,1,2,3,1,4,0,2,3,1],81))
    R.update(mk2('uto','y48/UT_v2.wav',[(0,1),(2,3),(4,5),(2,2)],[0,1,2,3,1,0,2,1,3,0],82,sb=1))
    R.update(mk2('kokkuri','y48/KK_v2.wav',[(0,1),(2,3),(4,5),(2,2)],[0,1,2,3,1,0,2,1],83))
    R.update(mk2('munya','y48/MN_v1.wav',[(0,0),(1,2),(3,4)],[0,1,2,1,0,2,1,0,2],84,m=.10,minl=.25))
    R.update(mk2('suya','y48/SY_v2.wav',[(0,1),(2,3),(4,5),(1,1)],[0,1,2,3,1,0,2,1],85,de=9))
    R.update(mk2('suu','y48/SS_v1.wav',[(0,1),(4,5),(7,8),(1,1)],[0,1,2,3,1,0,2],86,de=9))
    json.dump(R,open('len.json','w'))
