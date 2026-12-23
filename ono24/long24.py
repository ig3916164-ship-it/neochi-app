# 第22弾：12/22 22:59の感想を反映（残りのオノマトペ8語＋よし、よし）
#  ・語の中に小さな間（ワンクッション）を入れる／1回だけ言う／続けて言う、を混ぜる
#  ・息継ぎは今の大きさを上限に、ときどきもっと小さく（大きくはしない）
#  ・むにゃ・にゃん・す〜は息の割合が少ない回（声が少し入った回）を使う
import sys,json,re,shutil,random,subprocess,numpy as np,soundfile as sf,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
import fu
HERE='/home/claude/work/ono24';YB=bank(BANK_SRC);D=[];SR=48000
def add(k,cat,name,mood,orig,ok=False):
    shutil.copy(f'out/{k}.mp3',f'site/a/{k}.mp3');d=dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=round(sf.info(f'out/{k}.wav').duration),file=f'a/{k}.mp3')
    if ok:d['ok']=True
    D.append(d)
def fine(f,minlen=.25):
    x,sr=mono(f);assert sr==SR;return x,[u for u in segs(x,sr,-45,.12,.08) if (u[1]-u[0])/sr>=minlen]
def cut(x,a,b,tail=True,pre=.03,post=.1):
    seg=x[max(0,a-int(SR*pre)):min(len(x),b+int(SR*post))].copy();f=int(SR*.012);seg[:f]*=np.linspace(0,1,f)
    if tail:seg,_=trim_tail(seg,SR)
    else:f2=int(SR*.05);seg[-f2:]*=np.linspace(1,0,f2)
    return seg
def halves(seg):
    # 語のまん中（いちばん音が小さい所＝「て」「と」「ご」の直前の一瞬の無音）で2つに分ける
    w=int(SR*.02);e=np.convolve(seg**2,np.ones(w)/w,'same');n=len(seg);lo,hi=int(n*.32),int(n*.68);c=lo+int(np.argmin(e[lo:hi]));f=int(SR*.015)
    h1=seg[:c].copy();h2=seg[c:].copy();h1[-f:]*=np.linspace(1,0,f);h2[:f]*=np.linspace(0,1,f);return h1,h2
def join(a,b,d):return np.concatenate([a,np.zeros(int(SR*d)),b])
def cush(seg,d):return join(*halves(seg),d)
def single(seg):
    h,_=halves(seg);f=int(SR*.06);h=h.copy();h[-f:]*=np.linspace(1,0,f)**1.5;return h
def flt(seg,af):return fu.ff(seg,af) if af else seg
def build(k,phr,gaps,lufs=-26,seed=1,brk=None):
    # phr: 言う音のリスト。あいだに gaps 秒。次の語の直前にかすかな吸う息（大きさは今までを上限に、ときどき小さく）
    rnd=random.Random(seed);wr=np.sqrt(np.mean(np.concatenate(phr)**2));out=[np.zeros(int(SR*.6))];last=None;lv=[]
    n=len(phr)-1;small=[True]*max(1,round(n*.4))+[False]*(n-max(1,round(n*.4)));rnd.shuffle(small)   # 息継ぎの約4割を小さく（必ず混ざるように）
    for i,w in enumerate(phr):
        if i>0:
            g=gaps[(i-1)%len(gaps)];c=[j for j in range(len(YB)) if j!=last] or [0];last=rnd.choice(c)
            L=rnd.uniform(-34,-28.5) if small[i-1] else rnd.uniform(-26.5,-23.5);lv.append(round(L));br=YB[last][2]*wr*10**(L/20);tl=rnd.uniform(.25,.42)
            out+=[np.zeros(int(SR*max(.3,g-len(br)/SR-tl))),br,np.zeros(int(SR*tl))]
        out.append(w)
    out.append(np.zeros(int(SR*1.2)));y=np.concatenate(out);L0=pyln.Meter(SR).integrated_loudness(y);y*=10**((lufs-L0)/20);y*=min(1,.89/abs(y).max())
    sf.write(f'out/{k}.wav',y,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-b:a','192k',f'out/{k}.mp3'],check=True)
    print(k,len(phr),round(len(y)/SR,1),'息',lv);return round(len(y)/SR,1)

def span(x,a,b,post=.18):
    # 生成のままの区間（切れ目を入れない）。言い終わりは切らずに、自然に消えるところまで
    seg=x[max(0,a-int(SR*.03)):min(len(x),b+int(SR*post))].copy();f=int(SR*.012);seg[:f]*=np.linspace(0,1,f);g=int(SR*.08);seg[-g:]*=np.linspace(1,0,g);return seg

import os

import os
def build2(k,phr,gaps,lufs=-29,seed=1):
    # 息継ぎの大きさを不規則に：ふつう／小さめ／ごく小さい を混ぜ、同じ大きさが続かないようにする。今までより大きくはしない
    rnd=random.Random(seed);wr=np.sqrt(np.mean(np.concatenate(phr)**2));out=[np.zeros(int(SR*.6))];last=None;lv=[];prev=None
    for i,w in enumerate(phr):
        if i>0:
            g=gaps[(i-1)%len(gaps)];c=[j for j in range(len(YB)) if j!=last] or [0];last=rnd.choice(c)
            kinds=[x for x in ('n','s','t') if x!=prev];kind=rnd.choices(kinds,weights=[{'n':4,'s':4,'t':2}[x] for x in kinds])[0];prev=kind
            L={'n':rnd.uniform(-26.5,-24),'s':rnd.uniform(-32,-28.5),'t':rnd.uniform(-38,-34.5)}[kind];lv.append(round(L));br=YB[last][2]*wr*10**(L/20);tl=rnd.uniform(.22,.5)
            out+=[np.zeros(int(SR*max(.3,g-len(br)/SR-tl))),br,np.zeros(int(SR*tl))]
        out.append(w)
    out.append(np.zeros(int(SR*1.2)));y=np.concatenate(out);L0=pyln.Meter(SR).integrated_loudness(y);y*=10**((lufs-L0)/20);y*=min(1,.89/abs(y).max())
    sf.write(f'out/{k}.wav',y,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-b:a','192k',f'out/{k}.mp3'],check=True)
    print(k,len(phr),round(len(y)/SR,1),'息',lv);return round(len(y)/SR,1)
MU='highshelf=f=5500:g=-4';OGW='Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.7'
x,U=fine('../ono21/raw/KU_v1.wav',.5);k=[flt(span(x,a,b),MU) for a,b in U[:8]]
K=[k[0],k[1],k[4],k[5],k[7],k[2]]
seq=[K[0],K[1],K[2],K[3],K[4],join(K[1],K[5],.38),K[2],K[0],K[3],K[1],K[5],join(K[2],K[4],.42)]
build2('koto_long',seq,[3.4,3.9,3.2,4.3,3.5,3.7,3.1,4.0,3.4,3.8,3.3],seed=21)
x,sr=mono('../ono21/raw/TK_v1.wav');W=words_of(x,sr);t=[cutw(x,sr,a,b) for a,b in [W[i] for i in (2,3,4,5)]]
seq=[t[0],t[1],t[2],t[3],t[1],join(t[0],t[2],.45),t[3],t[1],t[0],t[2],t[3],join(t[1],t[0],.5)]
build2('teku_long',seq,[3.1,3.5,2.9,3.8,3.2,3.6,3.0,3.9,3.3,3.5,3.1],seed=22)
