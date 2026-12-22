# 第26弾：12/23 0:37の感想を反映
#  ・◎の12番（夜凪 栞 クリア）・13番（癒し手）と同じ声・同じ指示・同じ仕上げで「よし、よし」「にゃんにゃん」
#  ・てくてく：「てく」だけの回を声自身に言わせた回を使い、間と息継ぎをもっと不規則に
#  ・ふか、ふか（柔らかい声）：間と息継ぎを不規則にして、くり返し感を減らす
import sys,json,re,shutil,random,subprocess,numpy as np,soundfile as sf,pyloudnorm as pyln,scipy.signal as ss;sys.path.insert(0,'.')
from proc10 import *
import fu
HERE='/home/claude/work/ono26';YB=bank(BANK_SRC);D=[];SR=48000
def add(k,cat,name,mood,orig,ok=False):
    shutil.copy(f'out/{k}.mp3',f'site/a/{k}.mp3');d=dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=round(sf.info(f'out/{k}.mp3').duration),file=f'a/{k}.mp3')
    if ok:d['ok']=True
    D.append(d)
def fine(f,minlen=.25,merge=.12):
    x,sr=mono(f);assert sr==SR;return x,[u for u in segs(x,sr,-45,merge,.08) if (u[1]-u[0])/sr>=minlen]
def span(x,a,b,post=.18):
    # 生成のままの区間（切れ目を入れない）。言い終わりは切らずに、自然に消えるところまで
    seg=x[max(0,a-int(SR*.03)):min(len(x),b+int(SR*post))].copy();f=int(SR*.012);seg[:f]*=np.linspace(0,1,f);g=int(SR*.08);seg[-g:]*=np.linspace(1,0,g);return seg
def flt(seg,af):return fu.ff(seg,af) if af else seg
def join(a,b,d):return np.concatenate([a,np.zeros(int(SR*d)),b])
def deess(v,fc=3800,maxcut=9.0,thr_rel=-14.0):
    # 「し」のシャーという音だけを、出ている間だけ下げる（声の部分は変えない）
    lo=ss.sosfiltfilt(ss.butter(4,fc,btype='low',fs=SR,output='sos'),v);hi=v-lo;w=int(SR*.012)
    e=np.sqrt(np.convolve(hi**2,np.ones(w)/w,'same'))+1e-9;ref=np.sqrt(np.mean(v**2))*10**(thr_rel/20)
    over=np.clip(20*np.log10(e/ref),0,None);cut=np.minimum(maxcut,over*.75);g=10**(-cut/20)
    k=int(SR*.02);g=np.convolve(g,np.hanning(k)/np.hanning(k).sum(),'same');return lo+hi*g
def build3(k,phr,gaps,lufs=-29,seed=1,wts=None):
    # 息継ぎ：ふつう／小さめ／ごく小さい を不規則に（同じ大きさを続けない・今までより大きくしない）。間も1回ごとに変える
    wts=wts or {'n':4,'s':4,'t':2}
    rnd=random.Random(seed);wr=np.sqrt(np.mean(np.concatenate(phr)**2));out=[np.zeros(int(SR*.6))];last=None;lv=[];prev=None
    for i,w in enumerate(phr):
        if i>0:
            g=gaps[(i-1)%len(gaps)];c=[j for j in range(len(YB)) if j!=last] or [0];last=rnd.choice(c)
            kinds=[x for x in ('n','s','t') if x!=prev];kind=rnd.choices(kinds,weights=[wts[x] for x in kinds])[0];prev=kind
            L={'n':rnd.uniform(-26.5,-24),'s':rnd.uniform(-32,-28.5),'t':rnd.uniform(-38,-34.5)}[kind];lv.append(round(L));br=YB[last][2]*wr*10**(L/20);tl=rnd.uniform(.22,.5)
            out+=[np.zeros(int(SR*max(.3,g-len(br)/SR-tl))),br,np.zeros(int(SR*tl))]
        out.append(w)
    out.append(np.zeros(int(SR*1.2)));y=np.concatenate(out);L0=pyln.Meter(SR).integrated_loudness(y);y*=10**((lufs-L0)/20);y*=min(1,.89/abs(y).max())
    sf.write(f'out/{k}.wav',y,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-b:a','192k',f'out/{k}.mp3'],check=True)
    print(k,len(phr),round(len(y)/SR,1),'息',lv);return round(len(y)/SR,1)
MU='highshelf=f=5500:g=-4'
if __name__=='__main__':
    exec(open('items26.py').read())
