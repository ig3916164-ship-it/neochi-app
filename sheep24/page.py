import json,re
P='/home/claude/work/nz28/site/index.html';s=open(P,encoding='utf8').read()
R=json.load(open('/home/claude/work/sheep24/clips.json'));C='羊を数える Ellis（外れていた羊と、7・8で終わる羊の作り直し）'
i=s.index('const D=')+8;D,e=json.JSONDecoder().raw_decode(s[i:])
D=[x for x in D if not re.match(r'S\d_',x['id'])];N=[]
def a(id,name,mood,orig):N.append(dict(id=id,cat=C,name=name,mood=mood,orig=orig,len=R[id][2],file=f'a/{id}.mp3'))
O='匹と匹の間は、確認しやすいように1.5秒に縮めています'
for q in (1,2,3):
    x,y=R[f'S{q}_mae'][:2]
    a(f'S{q}_mae',f'{x}〜{y}匹【前】','今アプリに入っている声。',O);a(f'S{q}_ato',f'{x}〜{y}匹【作り直し後】','外れていた羊と、7・8の羊を入れかえたもの。',O)
a('S4_ato','1〜50匹を通しで【作り直し後】','入れかえた羊が、前からの羊の中で浮いていないかを確かめる用。',O)
a('S5_ato','7・8で終わる羊だけ（7〜198匹）【作り直し後】','「ななひき」「はっぴき」の読みを確かめる用。40匹ぶん。','間は1秒')
D=N+D;s=s[:i]+json.dumps(D,ensure_ascii=False)+s[i+e:]
s=re.sub(r'<p class="lead">.*?</p>','<p class="lead">判定待ちの音だけを並べています。上が今回の羊（Ellis）、下が耳圧の作り直し7つです。羊は、500匹のうち148匹を入れかえました。【前】と【作り直し後】を続けて聞いて、◎○△×とメモをつけて「結果をコピー」で送ってください。音は私には聞こえません。</p>',s)
s=re.sub(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="ねおちレシピの羊の声（Ellis）の作り直し前後と、耳圧の作り直し7つを試聴して◎○△×で評価するチェックページ。">',s)
s=re.sub(r"innerHTML=\[.*?\]\.map\(c=>\[c,c\]\)","innerHTML=[...new Set(D.map(x=>x.cat))].map(c=>[c,c])",s)
s=s.replace('メモ（例：低い音が足りない、サーッという音が気になる、スピーカーだと小さい）','メモ（例：47匹だけ声が高い、低い音が足りない）')
open(P,'w',encoding='utf8').write(s);print(len(D))
