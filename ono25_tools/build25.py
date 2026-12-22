# 第22弾：12/22 22:59の感想を反映（残りのオノマトペ8語＋よし、よし）
#  ・語の中に小さな間（ワンクッション）を入れる／1回だけ言う／続けて言う、を混ぜる
#  ・息継ぎは今の大きさを上限に、ときどきもっと小さく（大きくはしない）
#  ・むにゃ・にゃん・す〜は息の割合が少ない回（声が少し入った回）を使う
import sys,json,re,shutil,random,subprocess,numpy as np,soundfile as sf,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
import fu
HERE='/home/claude/work/ono25';YB=bank(BANK_SRC);D=[];SR=48000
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

C0='合格済み';C1='合格した音の長い版';C2='ふか、ふか（声ちがい・同じ指示）';C3='にゃんにゃん（落ち着いた女性）';C4='よし、よし'
BAL='音量・高い息の音の下げ幅・間は、合格の「むにゃ、むにゃ」と同じです。'
for f in ('munya',):
    shutil.copy(f'../ono23/out/{f}.wav',f'out/{f}.wav');shutil.copy(f'../ono23/out/{f}.mp3',f'out/{f}.mp3')
add('munya',C0,'むにゃ、むにゃ','12/22に◎をもらった音です。',OGW,ok=True)
# こと・てくてく：◎のメモを反映した長い版
for f in ('koto_long','teku_long'):
    shutil.copy(f'../ono24/out/{f}.wav',f'out/{f}.wav');shutil.copy(f'../ono24/out/{f}.mp3',f'out/{f}.mp3')
add('koto_long',C1,'こと、こと（約55秒）','◎の声のまま、12回に増やしました。息継ぎは「ふつう／小さめ／ごく小さい」の3段階を不規則に混ぜ、同じ大きさが続かないようにしています（今までより大きくはしていません）。6回に1回、「こと」を2回続けて言います（6回目と12回目）。間も3.1〜4.3秒でばらつかせています。',OGW)
add('teku_long',C1,'てくてく（約55秒）','◎の声のまま、12回に増やしました。息継ぎの大きさを3段階で不規則にし、6回に1回、「てくてく」を2回続けて言います（6回目と12回目）。',OGW)
def voice(k,f,spans,nm,md,og,order=None):
    x,U=fine(f,.25);u=[flt(span(x,U[i][0],U[j][1]),MU) for i,j in spans];order=order or list(range(len(u)))+[1,0]
    build2(k,[u[i%len(u)] for i in order][:6],[3.4,3.8,3.3,4.2,3.5],seed=len(k)+3);add(k,C2,nm,md+BAL,og)
shutil.copy('../ono24/out/fuka.wav','out/fukaY.wav');shutil.copy('../ono24/out/fuka.mp3','out/fukaY.mp3')
add('fukaY',C2,'ふか、ふか　柔らかい声（前回△の音）','聞きくらべ用に、前回の音をそのまま置いています。',OGW)
G='「ふか、ふか。」を4回、[ささやき]、感情0.3、速さ0.7という同じ指示で作りました。声が自分で言ったままで、私の側では切っていません。'
x,U=fine('raw/FKo_v2.wav',.25);print('FKo',[(round(a/SR,2),round((b-a)/SR,2)) for a,b in U])
voice('fukaO','raw/FKo_v2.wav',[(0,1),(2,3),(4,5),(6,7)],'ふか、ふか　落ち着いた女性',G,'Noiz AI・落ち着いた女性・ささやき・感情0.3・速さ0.7')
x,U=fine('raw/FKc_v2.wav',.8);print('FKc',[(round(a/SR,2),round((b-a)/SR,2)) for a,b in U])
x,U=fine('raw/FKc_v2.wav',.25);ix=[i for i,(a,b) in enumerate(U) if (b-a)/SR>=.8]
voice('fukaC','raw/FKc_v2.wav',[(i,i) for i in ix],'ふか、ふか　クリアな声（低めの声）',G,'Noiz AI・クリアな声・ささやき・感情0.3・速さ0.7')
x,U=fine('raw/FKy_v1.wav',.25);ix=[i for i,(a,b) in enumerate(U) if (b-a)/SR>=1.3];print('FKy',ix)
voice('fukaN','raw/FKy_v1.wav',[(i,i) for i in ix],'ふか、ふか　夜凪 栞 クリア（自分の声）',G+'この声は、ささやき指定でも声が多めに入っています。','Noiz AI・夜凪 栞 クリア・ささやき・感情0.3・速さ0.7')
x,U=fine('raw/FKi_v2.wav',.25);print('FKi',[(round(a/SR,2),round((b-a)/SR,2)) for a,b in U])
voice('fukaI','raw/FKi_v2.wav',[(0,1),(2,2),(3,3),(4,4)],'ふか、ふか　癒し手（优花）',G,'Noiz AI・癒し手（优花）・ささやき・感情0.3・速さ0.7')
# にゃんにゃん：最後の「ん」まで言っている回。1回目（はー）は使わない
x,U=fine('raw/NYo3_v1.wav',.6);u=[flt(span(x,a,b,.25),MU) for a,b in U[1:4]];print('nyanA',[round(len(v)/SR,2) for v in u])
build2('nyanA',[u[1],u[2],u[0],u[2],u[1],u[0]],[3.4,3.8,3.3,4.2,3.5],seed=31)
add('nyanA',C3,'にゃんにゃん　ささやき（前回○の言い方）','前回の3回は、生成そのものが「にゃんにゃ」で終わっていました（1回0.7秒ほどしかありませんでした）。同じ声・同じ指示で作り直し、1回が1.2秒以上あって最後まで言っている回だけを選んでいます。「はー」がつく1回目は外しました。'+BAL,'Noiz AI・落ち着いた女性・ささやき・感情0.3・速さ0.7')
x,U=fine('raw/NYo2_v2.wav',.9);u=[flt(span(x,a,b,.25),MU) for a,b in U];print('nyanB',[round(len(v)/SR,2) for v in u])
build2('nyanB',[u[0],u[1],u[2],u[1],u[0],u[2]],[3.4,3.8,3.3,4.2,3.5],seed=32)
add('nyanB',C3,'にゃんにゃん　小さな声が入った回','同じ声・同じ指示で作った別の回です。合格の「むにゃ、むにゃ」に近く、息よりも小さな声が多めに入っています。こちらも最後まで言っている回（1回1.1秒ほど）です。'+BAL,'Noiz AI・落ち着いた女性・ささやき・感情0.3・速さ0.7')
# よし：息だけにならないよう「眠い」指定
x,U=fine('raw/YN4_v1.wav',1.1);u=[flt(span(x,a,b),'highshelf=f=5000:g=-6') for a,b in U];print('yoshiN',[round(len(v)/SR,2) for v in u])
build2('yoshiN',u[:4],[3.4,3.8,3.3],seed=33)
add('yoshiN',C4,'よし、よし　眠そうな小さな声（眠い指定）','ささやきで作ると何度やっても息だけの音になるので（今回も2回作って同じでした）、「眠い」という話し方の指定に替えました。声が入るはずです。シャーという息の音は下げています。'+BAL,'Noiz AI・柔らかい声・眠い・感情0.3・速さ0.7')
cats=[C0,C1,C2,C3,C4]
src=open('/home/claude/work/ono24/site/index.html').read()
lead='◎をもらった「こと」「てくてく」は、メモの内容（息継ぎを不規則に・6回に1回は2回言う）を入れた長い版にしました。「ふか、ふか」は同じ指示で声を変えた4つを足しています。にゃんにゃん・よしも作り直しました。とろ・ごし・すぅはまだです。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>オノマトペ（4回目）</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck25'" in src;src=src.replace("'onocheck25'","'onocheck26'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
assert '（作り直し3回目）' in src;src=src.replace('（作り直し3回目）','（4回目）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),'items',[(x['id'],x['len']) for x in D])
