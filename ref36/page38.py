import json,re,shutil
P='/home/claude/work/nz28/site/index.html';s=open(P,encoding='utf8').read();R=json.load(open('/home/claude/work/ref36/len.json'))
i=s.index('const D=')+8;D,e=json.JSONDecoder().raw_decode(s[i:]);bon=[d for d in D if d['id']=='B37_bonten'];assert len(bon)==1
O='自分の声（Noiz「夜凪 栞 クリア」・ささやき・感情0.3・速さ0.7）で新しく作ったもの。息だけにする加工は使っていない。語と語の間の息つぎは、これまでの「ふつう」の大きさをやめて、小さいものだけ'
W=[('toron','とろ〜ん'),('uto','うと、うと'),('kokkuri','こっくり、こっくり'),('munya','むにゃ、むにゃ'),('suya','すや、すや'),('suu','すー、すー')]
N=[dict(id='N38_'+k+'E',cat='ねんねのことば 作り直し：別のボイス・吐息少なめ（耳元・右耳）',name=n+'（耳元・右耳）',mood='◎だった「むにゃ・すや」と同じく、右耳のそばに寄せた形。イヤホンで聞いてください。',orig=O+'。右耳に寄せて、高い音を少しだけへらした',len=round(R[k+'E']),file=f'a/N38_{k}E.mp3') for k,n in W]
N+=[dict(id='N38_'+k+'M',cat='ねんねのことば 作り直し：別のボイス・吐息少なめ（まん中）',name=n+'（まん中）',mood='同じ声を、左右に寄せずにそのまま鳴らしたもの。',orig=O,len=round(R[k+'M']),file=f'a/N38_{k}M.mp3') for k,n in W]
for d in N:shutil.copy(f"/home/claude/work/ref36/out/{d['id'][4:]}.mp3",f"/home/claude/work/nz28/site/{d['file']}")
D=N+bon;s=s[:i]+json.dumps(D,ensure_ascii=False)+s[i+e:]
s=re.sub(r'<p class="lead">.*?</p>','<p class="lead">【12/26 夜】ねんねのことばを、<b>別のボイス（夜凪 栞 クリア）で吐息を減らして</b>一から作り直しました。上の6つが耳元（右耳）、次の6つが同じ声のまん中です。<b>イヤホンで</b>聞いてください。前回の14個は判定が終わったので外しました（◎の「むにゃ・すや（耳元）」は合格として別に保管しています）。いちばん下の「梵天（録音）」は、のちほどで大丈夫です。◎○△×とメモをつけて「結果をコピー」で送ってください。</p>',s,flags=re.S)
s=re.sub(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="ねおちレシピの判定待ちの音（ねんねのことばの作り直し12個と、梵天の録音）を試聴して◎○△×で評価するチェックページ。">',s)
open(P,'w',encoding='utf8').write(s);print(len(D),[d['id'] for d in D])
