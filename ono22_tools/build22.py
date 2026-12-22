# 第22弾：12/22 22:59の感想を反映（残りのオノマトペ8語＋よし、よし）
#  ・語の中に小さな間（ワンクッション）を入れる／1回だけ言う／続けて言う、を混ぜる
#  ・息継ぎは今の大きさを上限に、ときどきもっと小さく（大きくはしない）
#  ・むにゃ・にゃん・す〜は息の割合が少ない回（声が少し入った回）を使う
import sys,json,re,shutil,random,subprocess,numpy as np,soundfile as sf,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
import fu
HERE='/home/claude/work/ono22';YB=bank(BANK_SRC);D=[];SR=48000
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
C1='作り直したオノマトペ（柔らかい声）';C2='よし、よし';OGW='Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.7'
BR=' 息継ぎは今までの大きさを上限に、ときどきもっと小さくしています（大きくはしていません）。'
# むにゃ：息の割合が少ない回。出だしの「はー」がつきやすい1回目は使わない
x,U=fine('raw/MU2_v1.wav',1.0);u=[flt(cut(x,a,b),'highshelf=f=5500:g=-4') for a,b in U[1:]];print('munyaA',len(u))
build('munyaA',[u[0],u[1],u[2],u[1],u[0],u[2]],[3.4,3.8,3.3,4.2,3.5],lufs=-29,seed=3)
add('munyaA',C1,'むにゃ、むにゃ　静かな声（ささやき指定）','同じ設定でもう一度作った中から、測った数字で息の割合がいちばん少なく、小さな声が入っている回を選びました。出だしに「はー」がつきやすい1回目は外し、「むにゃ、むにゃ」から始まります。間は3.5秒前後、音量は他より小さめです。3回ぶんの声を並べかえて6回にしています。'+BR,OGW)
x,U=fine('raw/MUs_v2.wav',1.0);u=[cut(x,a,b) for a,b in U[1:]];print('munyaB',len(u))
build('munyaB',[u[0],u[1],u[2],u[1],u[0],u[2]],[3.4,3.8,3.3,4.2,3.5],lufs=-29,seed=4)
add('munyaB',C1,'むにゃ、むにゃ　眠そうな小さな声（眠い指定）','ささやきの代わりに「眠い」という話し方を指定した回です。息の音はほとんどなく、小さな地声に近い声です。1回目は外しています。'+BR,'Noiz AI・柔らかい声・眠い・感情0.3・速さ0.7')
# ふかふか：ふか、ふか（あいだに小さな間）。高い音を少し下げて穏やかに
x,U=fine('raw/FK2_v2.wav',.8);u=[flt(cut(x,a,b),'highshelf=f=5000:g=-3.5') for a,b in U];print('fuka',len(u))
build('fukafuka',[cush(u[0],.24),cush(u[1],.28),cush(u[2],.22),cush(u[3],.3),cush(u[1],.24),cush(u[2],.27)],[3.2,3.5,3.1,4.0,3.3],lufs=-27,seed=5)
add('fukafuka',C1,'ふか、ふか','作り直した回です。「ふか」と「ふか」のあいだに0.2〜0.3秒の小さな間を入れました。高い音を少し下げて、音量も少し小さくしています。'+BR,OGW)
# とろとろ：声はそのまま、とろ、とろ
x,U=fine('../ono21/raw/TR_v2.wav',.6);u=[cut(x,a,b) for a,b in U];print('toro',len(u))
build('torotoro',[cush(u[0],.26),cush(u[1],.3),cush(u[2],.24),cush(u[3],.32),cush(u[1],.26),cush(u[0],.3)],[3.2,3.5,3.0,4.1,3.3],seed=6)
add('torotoro',C1,'とろ、とろ','声は前回のままです。「とろ」と「とろ」のあいだに0.25〜0.3秒の間を入れました。'+BR,OGW)
# にゃんにゃん：息の少ない回
x,U=fine('raw/NY2_v1.wav',.8);u=[flt(cut(x,a,b),'highshelf=f=5500:g=-4') for a,b in U[2:5]];print('nyan',len(u))
build('nyannyan',[u[0],u[1],u[2],u[1],u[0]],[3.2,3.6,3.1,3.9],seed=7)
add('nyannyan',C1,'にゃんにゃん','作り直した中から、息の割合が少ない回（小さな声が入っている回）だけを使い、高い息の音も少し下げました。3回ぶんを並べかえて5回にしています。'+BR,OGW)
# こと：たまに「ことこと」と続ける
x,U=fine('../ono21/raw/KU_v1.wav',.5);k=[cut(x,a,b) for a,b in U[:8]];print('koto',len(k))
build('kotokoto',[k[0],k[1],join(k[2],k[3],.07),k[4],k[5],join(k[6],k[7],.09),k[1],k[3]],[3.0,3.3,3.2,2.9,3.5,3.3,3.0],seed=8)
add('kotokoto',C1,'こと、こと','声は前回のままです。「こと」1つずつの中に、ときどき「ことこと」と続ける所を2回入れました。'+BR,OGW)
# ごし：ごし、ごし（一息つかない程度の間）／1つだけ／続けて
x,U=fine('raw/GS2_v1.wav',.4);h=[flt(cut(x,a,b,tail=False,post=.06),'highshelf=f=5000:g=-8') for a,b in U[:8]];print('goshi',len(h))
build('goshigoshi',[join(h[0],h[1],.28),h[2],join(h[4],h[5],.06),join(h[6],h[7],.32),join(h[2],h[3],.26),h[5],join(h[0],h[1],.3),join(h[6],h[7],.06)],[3.0,2.6,3.3,3.1,2.8,3.6,3.0],seed=9)
add('goshigoshi',C1,'ごし、ごし','声が裏返っていた前回の回は使わず、作り直しました。「ごし、ごし」（あいだは0.3秒ほどで、息はつきません）を基本に、「ごし」1つだけの所と、「ごしごし」と続ける所を混ぜ、間の長さも変えています。'+BR,OGW)
# す〜：息だけにならないよう、声が入った回
x,U=fine('raw/SUs_v1.wav',1.5);u=[flt(cut(x,a,b),'highshelf=f=5000:g=-6') for a,b in U if a/SR>8];print('suu',len(u))
build('suusuu',u[:5],[3.4,3.8,3.3,4.0],lufs=-27,seed=10)
add('suusuu',C1,'す〜、す〜　声の入った回','ささやきだと息を吐くだけの音になるので、「眠い」という話し方を指定して、声が入った回を使いました。シャーという息の音は下げています。'+BR,'Noiz AI・柔らかい声・眠い・感情0.3・速さ0.7')
# てくてく（合格）：声はそのまま。音量を下げ、てく、てく／てく1回 を混ぜる
x,U=fine('../ono21/raw/TK_v1.wav',.8);t=[flt(cut(x,a,b),'highshelf=f=6000:g=-2') for a,b in U];print('teku',len(t))
build('tekuteku',[t[0],cush(t[1],.22),single(t[2]),t[3],cush(t[0],.28),t[1],single(t[3]),cush(t[2],.2)],[3.0,3.3,2.7,3.5,3.1,3.6,2.8],lufs=-29,seed=11)
add('tekuteku',C1,'てくてく（合格の声のまま）','合格をもらった声をそのまま使い、「てくてく」「てく、てく」「てく」1回だけ、を混ぜました。測ったところ音量は他と同じでしたが、高い音の成分が他の語より多かったので（カ行・タ行の音）、全体を3デシベル下げ、高い音を少しだけ抑えています。'+BR,OGW,ok=False)
# よし、よし：前回9番をもとに、息継ぎが聞こえるようにし、こもりを減らす
x,sr=mono('../ono20/raw/Y5_v2.wav');W=words_of(x,sr)[1:5]
def cut2(a,b):
    seg=x[max(0,a-int(sr*.03)):min(len(x),b+int(sr*.1))].copy();f=int(sr*.02);seg[:f]*=np.linspace(0,1,f);seg,_=trim_tail(seg,sr,drop=7,fade=.1);return fu.ff(seg,'highshelf=f=5000:g=-6')
y=[cut2(a,b) for a,b in W]
build('yoshiE',y,[3.0,3.4,2.9],lufs=-28,seed=12)
add('yoshiE',C2,'よし、よし　息継ぎあり','前回9番は、高い音を下げる加工を息継ぎにもかけてしまい、息継ぎが聞こえなくなっていました。今回は声だけを加工し（下げ幅も少し弱めて、こもった感じを減らしています）、息継ぎはそのまま聞こえるようにしました。','Noiz AI・柔らかい声・ささやき・感情0.5・速さ0.6（加工あり）')
cats=[C1,C2]
src=open('/home/claude/work/ono21/site/index.html').read()
lead='いただいた感想をもとに作り直しました。語の中に小さな間を入れる、1回だけ言う、続けて言う、を混ぜています。息継ぎは今の大きさを上限に、ときどき小さくしました。むにゃ・にゃんにゃん・す〜は、息の割合が少ない回に替えています。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>オノマトペ 8語の作り直し</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck22'" in src;src=src.replace("'onocheck22'","'onocheck23'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
assert '（残りの8語）' in src;src=src.replace('（残りの8語）','（8語の作り直し）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),'items',[(x['id'],x['len']) for x in D])
