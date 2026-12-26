import json,re,shutil
P='/home/claude/work/nz28/site/index.html';s=open(P,encoding='utf8').read();R=json.load(open('/home/claude/work/ono39/len.json'))
i=s.index('const D=')+8;D,e=json.JSONDecoder().raw_decode(s[i:]);bon=[d for d in D if d['id']=='B37_bonten'];assert len(bon)==1
C='自分の声（Noiz「夜凪 栞 クリア」・%s・感情0.3・速さ0.7）。息つぎは小さいものだけ'
C1='作り直し（マイボイスでの合格がまだないもの）';C2='ねんねのことば：ほしい音（新しい4つ）'
N=[('yoshiA',C1,'よし、よし　①眠そうな小声','「ささやき」だと息だけになっていたので、「眠い」という話し方に替えました。前に合格した「癒し手」版と、声の出方が一番近いものです。',C%'眠い'),
('yoshiB',C1,'よし、よし　②ささやき（別の声）','この言葉ではまだ試していなかった「夜凪 栞」の声です。①より息が多めです。','自分の声（Noiz「夜凪 栞」・ささやき・感情0.3・速さ0.7）。息つぎは小さいものだけ'),
('nyanA',C1,'にゃん、にゃん　①眠そうな小声','前に合格した「癒し手」版と、声の出方が近いものです。',C%'眠い'),
('nyanB',C1,'にゃん、にゃん　②息がほとんどない声','同じ指定で作った別の回です。息がほとんど入らず、小さな声だけで言っています。',C%'眠い'),
('supii',C2,'すぴー、すぴー','寝息のことば。',C%'ささやき'),
('kuu',C2,'くぅ、くぅ','寝息のことば。同じ指定の2回のうち、息が少ないほうです。',C%'ささやき'),
('nuku',C2,'ぬく、ぬく','「ぬく」とちゃんと聞こえるかを、特に確かめてください（「ねこ」に近く聞こえる回があったので外しました）。使えた回が2つだけなので、くり返しに聞こえるかもしれません。',C%'ささやき'),
('fuwa',C2,'ふわぁ（あくび）','同じ指定の2回のうち、息が少ないほうです。',C%'ささやき')]
A=[]
for k,c,n,m,o in N:
    shutil.copy(f'/home/claude/work/ono39/out/{k}.mp3',f'/home/claude/work/nz28/site/a/N39_{k}.mp3');A.append(dict(id='N39_'+k,cat=c,name=n,mood=m,orig=o,len=round(R[k]),file=f'a/N39_{k}.mp3'))
s=s[:i]+json.dumps(A+bon,ensure_ascii=False)+s[i+e:]
s=re.sub(r'<p class="lead">.*?</p>','<p class="lead">判定待ちは9個です。上の4つは、マイボイスでの合格がまだない「よしよし・にゃんにゃん」の作り直し（2つずつ）。次の4つは、公式レシピ「ねんねのことば」のほしい音です。声はすべてマイボイスで、吐息は少なめ、左右はまん中です。一番下の「梵天（録音）」は、のちほどで大丈夫です。◎○△×とメモをつけて「結果をコピー」で送ってください。</p>',s,flags=re.S)
s=re.sub(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="ねおちレシピの判定待ちの音（よしよし・にゃんにゃんの作り直し、すぴー・くぅ・ぬくぬく・ふわぁ、梵天の録音）を試聴して◎○△×で評価するチェックページ。">',s)
open(P,'w',encoding='utf8').write(s);print([d['id'] for d in A+bon])
