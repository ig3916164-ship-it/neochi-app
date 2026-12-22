import sys;sys.argv=['x']
exec(open('build_v27.py').read())
C1='羊カウント：男性の声（8種・低い声から順に）';C2='羊カウント：女性の声（Ellisとちがう声質・6種）';C3='朗読のサンプル（Ellisの声）';C4='瞑想のサンプル（Ellisの声）'
def hz(v):return 'かなり低い声' if v<=95 else '低い声' if v<=105 else '低めの声' if v<=115 else 'ふつうの高さの声' if v<=135 else '少し高めの声'
M=sorted(['Kai','Yann','Chris','Hugo','Reid','Hope','Gray','Noah'],key=lambda v:f0(load('m_'+v)))
for v in M:
    h=f0(load('m_'+v));add('m_'+v,C1,f'{v}（{hz(h)}）','3匹だけの試し聞きです。指示は全員同じ（低く落ち着いたやさしい声で、とてもゆっくり）。','音読さん Beta・'+v)
F=[('f_LunaS','Luna　眠たげにやさしく','前に◎をもらった「すっきり版」と同じ指示です（耳元で静かに、眠たげにやさしく。声を少し低く）。声色は今回あらためて引いたものです。','Luna'),('f_LunaY','Luna　低めでミステリアス','前に◎をもらった「夜凪さん風」と同じ指示です（落ち着いた低めの声で、少しミステリアスに）。','Luna'),('f_Sophie','Sophie　大人っぽく落ち着いた','指示：低めの落ち着いた大人の女性の声で、とてもゆっくり、やわらかく。語尾は静かに下げて。','Sophie'),('f_Anna','Anna　大人っぽく落ち着いた','Sophieと同じ指示です。','Anna'),('f_Misa','Misa　大人っぽく落ち着いた','Sophieと同じ指示です。','Misa'),('f_Iris','Iris　大人っぽく落ち着いた','Sophieと同じ指示です。','Iris')]
for k,nm,md,v in F:add(k,C2,nm,md,'音読さん Beta・'+v)
T={'E_s1':('朗読①　月の郵便屋さん','眠りの手紙を届ける郵便屋さんの、短いおはなし（約40秒）。合格の羊と同じEllisの声・同じ声色です。読み方の指示は「眠る前の読み聞かせ。静かに、とてもゆっくり、文と文のあいだに間をあけて」。'),'E_s2':('朗読②　森の小さな図書館','フクロウの司書さんがページをめくる、短いおはなし（約35秒）。'),'E_d1':('瞑想①　呼吸をととのえる','吸って、吐いて、肩の力を抜いていく導入（約30秒）。読み方の指示は「瞑想のガイド。一文ごとに長い間をあけて、相手の呼吸を待つように」。'),'E_d2':('瞑想②　足先からゆるめる','足先からあたたかさが上がってくる、からだの感覚に目を向ける導入（約30秒）。')}
for k in ('E_s1','E_s2'):add(k,C3,*T[k],'音読さん Beta・Ellis')
for k in ('E_d1','E_d2'):add(k,C4,*T[k],'音読さん Beta・Ellis')
cats=[C1,C2,C3,C4]
src=open('/home/claude/work/ono26/site/index.html').read()
lead='羊カウントの声ちがい（男性8・女性6、どれも3匹だけ）と、朗読・瞑想の短いサンプルです。気に入った声があれば、その声で500匹や長い朗読・瞑想を作ります。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>声のサンプル（羊・朗読・瞑想）</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];',lambda m:'const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck27'" in src;src=src.replace("'onocheck27'","'onocheck28'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
print(re.findall(r'[^\s<>"]{0,14}（5回目）[^\s<>"]{0,6}',src));src=src.replace('ささやきオノマトペ（5回目）チェック結果','声のサンプル チェック結果').replace('（5回目）','')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),[(x['id'],x['len']) for x in D])
