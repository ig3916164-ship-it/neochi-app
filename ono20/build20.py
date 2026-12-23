# 第20弾：羊（Ellis合格の表示＋前回ページの音読さん3本をもう一度）、よし、よし作り直し、ふぅ作り直し
import sys,json,re,shutil,os,subprocess,random,numpy as np,soundfile as sf,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
import fu
HERE='/home/claude/work/ono20';YB=bank(BANK_SRC);D=[]
def add(k,cat,name,mood,orig,ok=False,src=None):
    src=src or f'out/{k}';shutil.copy(src+'.mp3',f'site/a/{k}.mp3');d=dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=round(sf.info(src+'.wav').duration),file=f'a/{k}.mp3')
    if ok:d['ok']=True
    D.append(d)
C1='羊を数える（音読さん）';C2='よし、よし（作り直し）';C3='吐息「ふぅ」（作り直し）'
add('S_Ellis',C1,'羊 1〜20匹　Ellis（エリス）','12/22に◎をもらった声です。この声・この読み方で進めます（有料プランに入ったあと、同じ設定で作り直します）。声Ellis、速さ0.7倍、ピッチ0、高品質、読み上げスタイル「眠りにつく人のそばで、静かに、とてもゆっくり、落ち着いたやさしい声で…」、間4秒。','音読さん Beta・Ellis',ok=True,src='../ono19/out/S_Ellis')
P1='ひとつ前のページの音です。つけてもらった◎は私には届いていないので（ページの中だけに残る仕組みで、「結果をコピー」で送られた分しか受け取れません）、お手数ですがもう一度つけてください。'
for k,nm in (('O_luna','すっきり版'),('O_yonagi','夜凪さん風'),('O_dd','ねおち Dさん風')):
    add(k,C1,f'羊 1〜20匹　Luna・{nm}（前回のページ）',P1,'音読さん Beta・Luna・速さ0.7倍',src=f'../ono18/out/{k}')
def U_of(f,mg=.25):
    x,sr=mono(f);return x,sr,[u for u in units_m(x,sr,mg,minlvl=6) if (u[1]-u[0])/sr>=.35]
# よし、よし
for k,f,post,lufs,nm,md,og in (
    ('yoshiA','raw/Y5_v2.wav',None,-27,'よし、よし　感情0.5（新しい回）','イントネーションが合っていた感情0.5で作り直した回です。4組とも同じ生成の中の声で、順番も入れ替えていません。組の間は約3秒、かすかな息継ぎ入り。','Noiz AI・柔らかい声・ささやき・感情0.5・速さ0.6'),
    ('yoshiB','raw/Y4_v2.wav',None,-27,'よし、よし　感情0.4','力みを減らすため、感情を0.5と0.3のあいだの0.4にした回です。','Noiz AI・柔らかい声・ささやき・感情0.4・速さ0.6'),
    ('yoshiC','raw/Y5_v2.wav','lowshelf=f=170:g=6,equalizer=f=3200:t=q:w=1.2:g=-3,highshelf=f=6500:g=-5',-30,'よし、よし　感情0.5・耳元に寄せた加工','1つ目と同じ声に、耳のすぐそばで話したときの響き（低い音がふくらみ、高い音がやわらぐ）をつけ、全体を小さくしました。声の出し方そのものは変えていません。','Noiz AI・柔らかい声・ささやき・感情0.5・速さ0.6（加工あり）')):
    x,sr,U=U_of(f);U=[u for u in U if (u[1]-u[0])/sr>=1.1][:4];print(k,[round((b-a)/sr,2) for a,b in U])
    assemble([(cutw(x,sr,a,b),0) for a,b in U],f'out/{k}',YB,[3.0,3.3,2.9],seed=5,lufs=lufs,post=post);add(k,C2,nm,md,og)
# ふぅ：生成のままの音を使う（前回のような音の作り変えはしない）。語の回だけを選び、吐く前にごく小さな吸う息
def fuu(k,picks,lufs,nm,md,og,indb=-16):
    rnd=random.Random(len(k)+len(picks));E=[]
    for f,i in picks:
        x,sr,U=U_of(f);a,b=U[i];v=x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.15))].copy();v=fu.ff(v,'lowpass=f=8000,highpass=f=110');v*=fu.env(len(v),.12,.55,1.5);E.append(v)
    lv=np.median([fu.rms(e) for e in E]);E=[e*lv/fu.rms(e) for e in E]
    I=[fu.bank_in(rnd,YB) for _ in E];print(k,fu.fin(fu.cycle(E,I,indb,n=len(E)),f'out/{k}',lufs));add(k,C3,nm,md+' 吐く前にごく小さな吸う息（吐く息より約16デシベル小さい）。深呼吸の間（1周17秒）。',og)
fuu('fuV',[('raw/F2_v1.wav',5),('raw/F3_v2.wav',0),('raw/F2_v1.wav',7),('raw/F1_v2.wav',6)],-31,'ふぅ　声がほんの少し入った回','Noizは、息だけで言わせると「は」に近い音になり（測ると、口を開いたときの音が強い）、声が少し入った回だけ「ふ」の口の形の音になっていました。その「ふ」になっている回だけを集めた版です。息だけではなく、小さな声まじりのため息に近いはずです。','Noiz AI・柔らかい声・感情0.3・速さ0.6（「ふぅ〜」「ふ〜」と書いた回から）')
fuu('fuK',[('raw/F3_v2.wav',i) for i in (0,1,2,3)],-31,'ふぅ　息まじり指定','ささやきの代わりに「息混じり」という話し方を指定して「ふぅ〜」と書いた回です。生成のまま、順番も入れ替えていません。','Noiz AI・柔らかい声・息混じり・感情0.3・速さ0.6')
fuu('fuW',[('raw/F2_v2.wav',i) for i in (1,3,5)],-32,'ふぅ　ささやきで「ふ」に近い回だけ','ささやき指定で「ふぅ〜」と書いた回のうち、測った数字で「は」より「ふ」に近かった3回だけを使いました。息だけの音です。','Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.6')
cats=[C1,C2,C3]
src=open('/home/claude/work/ono19/site/index.html').read()
lead='羊はEllisの声に決まりました（合格済みの印をつけています）。ひとつ前のページの音読さんの羊3本は、つけてもらった◎が私に届いていないので、もう一度のせました。「よし、よし」と吐息の「ふぅ」は作り直しです。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>羊（Ellisに決定）・よし、よし・ふぅ</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck20'" in src;src=src.replace("'onocheck20'","'onocheck21'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
assert '（音読さんの羊・ふぅ）' in src;src=src.replace('（音読さんの羊・ふぅ）','（羊・よし、よし・ふぅ）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),'items',[(x['id'],x['len']) for x in D])
