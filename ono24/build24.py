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
C0='合格済み';C1='作り直し（3回目）';OGW='Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.7';BR=' 息継ぎは、ときどき小さくしています。'
shutil.copy('../ono23/out/munya.wav','out/munya.wav');shutil.copy('../ono23/out/munya.mp3','out/munya.mp3')
add('munya',C0,'むにゃ、むにゃ','12/22に◎をもらった音です。ほかの語も、この音と同じバランス（小さめの音量・高い息の音をひかえめ・同じ間）にそろえていきます。',OGW,ok=True)
MU='highshelf=f=5500:g=-4'
# こと：むにゃと同じバランス（音量-29、高い息の音-4dB、間3.3〜4.2秒）
x,U=fine('../ono21/raw/KU_v1.wav',.5);k=[flt(span(x,a,b),MU) for a,b in U[:8]]
build('koto',[k[0],k[1],k[4],k[5],k[1],k[7],k[2],k[4]],[3.4,3.8,3.3,4.2,3.5,3.7,3.4],lufs=-29,seed=3)
add('koto',C1,'こと、こと','合格の「むにゃ、むにゃ」と同じバランスにしました。音量を同じ小ささに、高い息の音を同じだけ下げ、間も同じ3.3〜4.2秒です。「ことこと」と続ける所はやめて、1つずつにしています。'+BR,OGW)
# てくてく：合格をもらったときの音に戻す（別の回は混ぜない）。音量だけ小さく
x,sr=mono('../ono21/raw/TK_v1.wav');W=words_of(x,sr);t=[cutw(x,sr,a,b) for a,b in [W[i] for i in (2,3,4,5)]]
build('teku',[t[0],t[1],t[2],t[3],t[1],t[0]],[3.0,3.2,2.9,3.3,3.0],lufs=-29,seed=8)
add('teku',C1,'てくてく（合格の音に戻しました）','別の回を混ぜたせいで「別人みたい」になり、言い終わりの「はー」も残っていました。合格をもらったときの4回の声だけに戻し、言い終わりの息は合格のときと同じ処理で切っています。変えたのは、音量を小さくしたことと、息継ぎをときどき小さくしたことだけです。「てく、てく」や1回だけの言い方は、同じ声でうまく作れなかったので入れていません。',OGW)
# ふか、ふか：生成のままの「ふか、ふか」（自分で小さな間をあけて言った回）
x,U=fine('../ono22/raw/FK2_v1.wav',.3);P=[(2,3),(4,5),(6,7)] if len(U)>=8 else [(1,2),(3,4),(5,6)];print('FK2_v1 units',len(U),[(round(a/SR,2),round(b/SR,2)) for a,b in U])
u=[flt(span(x,U[i][0],U[j][1]),MU) for i,j in P]
build('fuka',[u[0],u[1],u[2],u[1],u[0]],[3.4,3.8,3.3,4.2],lufs=-29,seed=5)
add('fuka',C1,'ふか、ふか','「ふかぁふか」はやめて、「ふか、ふか」と書いた回の中から、声が自分で小さな間（0.1秒ほど）をあけて言っている3回を、切らずにそのまま使いました。バランスは「むにゃ、むにゃ」と同じです。3回ぶんを並べかえて5回にしています。'+BR,OGW)
cats=[C0,C1]
src=open('/home/claude/work/ono23/site/index.html').read()
lead='「むにゃ、むにゃ」が合格になったので、合格済みとして残しました。こと・てくてく・ふかふかは、今ある音から作り直せたので先にのせます。にゃんにゃん・よし・とろ・ごし・すぅは新しく生成が必要なので、羊500匹の生成が終わってから作ってここに足します。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>オノマトペの作り直し（3回目）</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck24'" in src;src=src.replace("'onocheck24'","'onocheck25'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
assert '（作り直し2回目）' in src;src=src.replace('（作り直し2回目）','（作り直し3回目）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),'items',[(x['id'],x['len']) for x in D])
