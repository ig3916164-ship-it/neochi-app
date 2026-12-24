import json,re
P='/home/claude/work/nz28/site/index.html';s=open(P,encoding='utf8').read();m=json.load(open('/home/claude/work/mimi32/out/meta.json'))
C='耳圧 その3（お手本を測って作り直し）';C2='羊を数える Ellis（終わりが切れていた分の直し）';O='お手本の音は使わず、25〜40Hzのとても低い音を主役にして合成・左右べつべつ・ステレオ・MP3 320kbps'
L=[('G1_otehon','① お手本に寄せた基準【作り直し】','まずこれを。低い「ゴゴゴ…」が不規則にゆれて、途中で一度、手を離します。'),('G2_atsumi','② 少し高めの低音に厚み【作り直し】','①の低音が聞こえにくいイヤホン向け。40〜80Hzを足したもの。'),('G3_katamimi','③ 片耳ずつ、最後に両耳【作り直し】','右耳→左耳→両耳の順にふさぎます。'),('G4_te','④ 手のこすれる音を多めに【作り直し】','ふさぐ・離すときの、手がふれる音をはっきり。3回くり返します。'),('G5_zutto','⑤ ずっとふさいだまま【作り直し】','1分間、離さずにふさぎ続けます。')]
D=[dict(id=i,cat=C,name=n,mood=d,orig=O,len=m[i]['len'],file=f'a/{i}.mp3') for i,n,d in L]+[dict(id='S6_naoshi',cat=C2,name='直した8匹（47・125・175・270・340・360・475・476）',mood='最後の「ひき」「ぴき」まで聞こえるかを確かめる用。',orig='アプリに入れたものと同じ音',len=__import__('sys').argv[1] and int(__import__('sys').argv[1]),file='a/S6_naoshi.mp3')]
i=s.index('const D=')+8;_,e=json.JSONDecoder().raw_decode(s[i:]);s=s[:i]+json.dumps(D,ensure_ascii=False)+s[i+e:]
s=re.sub(r'<p class="lead">.*?</p>','<p class="lead">判定待ちの音だけを並べています（判定が終わった耳圧その2と、羊の聞きくらべは外しました）。上が耳圧の作り直し5つ、下が直した羊です。とても低い音なので、<b>耳圧はイヤホンで</b>聞いてください（スマホのスピーカーではほとんど鳴りません）。◎○△×とメモをつけて「結果をコピー」で送ってください。音は私には聞こえません。</p>',s)
s=re.sub(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="ねおちレシピの耳圧の作り直し5つと、直した羊の声を試聴して◎○△×で評価するチェックページ。">',s)
open(P,'w',encoding='utf8').write(s);print(len(D))
