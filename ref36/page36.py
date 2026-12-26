import json,re,shutil
P='/home/claude/work/nz28/site/index.html';s=open(P,encoding='utf8').read();R=json.load(open('/home/claude/work/ref36/len.json'))
C1='ねんねのことば：耳元のかすかなささやき（息だけ＋右耳）';C2='ねんねのことば：息だけのささやき（まん中）';C3='とろ〜ん：比べる用'
O='自分の声（Noiz「ねおち ささやき1」・ささやき・感情0.3・速さ0.7）で作り、合格した作り方（間・息つぎ）で並べたあと、声帯のふるえ（声の高さ）を抜いて息だけにしたもの'
W=[('toron','とろ〜ん'),('uto','うと…うと…'),('kokkuri','こっくり、こっくり'),('munya','むにゃ…むにゃ…'),('suya','すや…すや…'),('suu','すーすー')]
D=[dict(id='N36_'+k+'D',cat=C1,name=n+'（耳元・右耳）',mood='息だけのささやきを、右耳のすぐそばに寄せて、少しこもらせたもの。イヤホンで聞いてください。',orig=O+'。そのあと低い音を少し足し、高い音を少しへらし、右耳に寄せた',len=round(R[k+'D']),file=f'a/N36_{k}D.mp3') for k,n in W]
D+=[dict(id='N36_'+k+'C',cat=C2,name=n+'（息だけ）',mood='声の成分を全部ぬいて、息だけで言っているささやきにしたもの。左右まん中。',orig=O,len=round(R[k+'C']),file=f'a/N36_{k}C.mp3') for k,n in W]
D+=[dict(id='N36_toronB',cat=C3,name='とろ〜ん（声をかすかにのこす）',mood='息だけにした上に、もとの声をほんの少しだけ残したもの。',orig=O+'（もとの声を約3割のこした）',len=round(R['toronB']),file='a/N36_toronB.mp3'),
    dict(id='N36_toronA',cat=C3,name='とろ〜ん（今までの作り方のまま）',mood='加工なし。これまで合格を出してもらった作り方そのまま。ちがいを比べる用。',orig='自分の声（Noiz「ねおち ささやき1」・ささやき・感情0.3・速さ0.7）＋合格した作り方（間・息つぎ）',len=round(R['toronA']),file='a/N36_toronA.mp3')]
for d in D:shutil.copy(f"/home/claude/work/ref36/out/{d['id'][4:]}.mp3",f"/home/claude/work/nz28/site/{d['file']}")
i=s.index('const D=')+8;_,e=json.JSONDecoder().raw_decode(s[i:]);s=s[:i]+json.dumps(D,ensure_ascii=False)+s[i+e:]
s=re.sub(r'<p class="lead">.*?</p>','<p class="lead">【12/26】ねんねのことば（6つの言葉）を「かすかなささやき」で試作しました。全部で14個です。上の6つが一番ねらいに近い「耳元」版なので、まずそこから<b>イヤホンで</b>聞いてください。声は自分の声（ねおち ささやき1）で、添付してもらった参考の声そのものは使っていません（話し方の特ちょうを測って寄せただけです）。◎○△×とメモをつけて「結果をコピー」で送ってください。音は私には聞こえません。</p>',s,flags=re.S)
s=re.sub(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="ねおちレシピの判定待ちの音（ねんねのことばの、かすかなささやきの試作14個）を試聴して◎○△×で評価するチェックページ。">',s)
open(P,'w',encoding='utf8').write(s);print(len(D),[d['id'] for d in D])
