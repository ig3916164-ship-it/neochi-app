# 第21弾：残りのオノマトペ8語を、合格した「とろ〜ん」と同じ作り方（柔らかい声・ささやき・感情0.3・速さ0.7・4回）で作る
import sys,json,re,shutil,soundfile as sf;sys.path.insert(0,'.')
from proc10 import *
HERE='/home/claude/work/ono21';YB=bank(BANK_SRC);D=[]
def add(k,cat,name,mood,orig):
    shutil.copy(f'out/{k}.mp3',f'site/a/{k}.mp3');D.append(dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=round(sf.info(f'out/{k}.wav').duration),file=f'a/{k}.mp3'))
C1='新しく作ったオノマトペ（柔らかい声）';C2='よし、よし（吐息を抑えた加工）'
OG='Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.7'
DE='highshelf=f=5000:g=-8'   # 「し」「す」のシャーという息の音を下げる
W=[('munya','raw/MU_v1.wav',[0,1,2,3],None,'むにゃ、むにゃ','「むにゃ、むにゃ。」と書いた回です。後半は声質が変わっていたので、前の4回だけ使いました。'),
   ('fukafuka','raw/FK_v2.wav',[0,1,2,3],None,'ふかふか','4回とも同じ生成の中の声で、順番も入れ替えていません。'),
   ('torotoro','raw/TR_v2.wav',[0,1,2,3],None,'とろとろ','4回とも同じ生成の中の声で、順番も入れ替えていません。'),
   ('nyannyan','raw/NY_v2.wav',[0,2,3,4],None,'にゃんにゃん','5回のうち、極端に小さかった1回を外しました。'),
   ('kotokoto','raw/KU_v1.wav',[0,1,2,3,4,5,6,7],None,'こと、こと','「ことこと」と続けて書くと地声になってしまったので、「こと、こと」と分けて書いた回です。「こと」を1つずつ、8回。'),
   ('goshigoshi','raw/GS_v2.wav',[0,1,2,3],DE,'ごしごし','「し」のシャーという息の音が強かったので、高い音を下げています。'),
   ('suusuu','raw/SU_v2.wav',[2,3,4,5],DE,'す〜、す〜','伸ばし棒だと雑音になりやすいので「す〜、す〜」と書いた回です。出だしの小さい2回と、声質が変わった最後の1回は外しました。シャーという息の音を下げています。'),
   ('tekuteku','raw/TK_v1.wav',[2,3,4,5],None,'てくてく','6回のうち、極端に小さかった最初の2回を外しました。')]
for k,f,ix,post,nm,md in W:
    x,sr=mono(f);U=words_of(x,sr);U=[U[i] for i in ix];g=[3.0,3.2,2.9,3.3,3.0,3.4,3.0]
    L=assemble([(cutw(x,sr,a,b),0) for a,b in U],f'out/{k}',YB,g,seed=len(k),post=post);print(k,len(U),L,[round((b-a)/sr,2) for a,b in U])
    add(k,C1,nm,md+' 語の間は約3秒、言い終わりの息の伸びを短く切り、語のあとにかすかな息継ぎ、-26LUFS（合格した「とろ〜ん」と同じ仕上げ）。',OG)
x,sr=mono('../ono20/raw/Y5_v2.wav');U=words_of(x,sr)[1:5]
def cut2(a,b):
    seg=x[max(0,a-int(sr*.03)):min(len(x),b+int(sr*.1))].copy();f=int(sr*.02);seg[:f]*=np.linspace(0,1,f);seg,_=trim_tail(seg,sr,drop=7,fade=.1);return seg
L=assemble([(cut2(a,b),0) for a,b in U],'out/yoshiD',YB,[3.0,3.3,2.9],seed=9,lufs=-28,post='highshelf=f=4500:g=-10,lowpass=f=9000');print('yoshiD',L)
add('yoshiD',C2,'よし、よし　吐息を抑えた加工','前回5番（感情0.5）と同じ声です。測ると「し」のシャーという息の音がとても強かったので（合格した「とろ〜ん」より約17デシベル強い）、高い音を大きく下げ、言い終わりの息の伸びをもっと短く切りました。声の出し方そのものは変えていません。','Noiz AI・柔らかい声・ささやき・感情0.5・速さ0.6（加工あり）')
cats=[C1,C2]
src=open('/home/claude/work/ono20/site/index.html').read()
lead='吐息「ふぅ」は保留にして、残りのオノマトペ8語を作りました。合格した「とろ〜ん」と同じ声・同じ設定・同じ仕上げです。まずは短い版（15〜30秒）で、言い方が合っているかを確かめてください。合格したものを40秒以上にのばします。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>残りのオノマトペ 8語</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck21'" in src;src=src.replace("'onocheck21'","'onocheck22'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
assert '（羊・よし、よし・ふぅ）' in src;src=src.replace('（羊・よし、よし・ふぅ）','（残りの8語）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),'items',[(x['id'],x['len']) for x in D])
