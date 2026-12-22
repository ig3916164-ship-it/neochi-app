import os
src=open('/home/claude/work/ono25/site/index.html').read()
D0=json.loads(re.search(r'const D=(\[.*?\]);',src,flags=re.S).group(1))
CS='羊を数える 500匹（音読さん・Ellis）'
for d in D0:
    if d['cat']==CS:
        if not os.path.exists('site/'+d['file']):shutil.copy('/home/claude/work/ono25/site/'+d['file'],'site/'+d['file'])
        D.append(d)
C1='よし、よし（12番・13番と同じ声）';C2='にゃんにゃん（12番・13番と同じ声）';C3='てくてく（「てく」だけの回入り）';C4='ふか、ふか　柔らかい声（リズムを不規則に）'
ON='Noiz AI・夜凪 栞 クリア・ささやき・感情0.3・速さ0.7';OI='Noiz AI・癒し手（优花）・ささやき・感情0.3・速さ0.7';OGW='Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.7'
SAME='◎の「ふか、ふか」12番・13番と同じ声・同じ指示（ささやき、感情0.3、速さ0.7、4回）で作り、声が自分で言ったままを切らずに使っています。仕上げ（音量・高い息の音の下げ幅・間・不規則な息継ぎ）も同じです。'
# --- よし、よし
x,U=fine('raw/YSy_v1.wav',.8);u=[deess(flt(span(x,a,b),MU),maxcut=12) for a,b in U];assert len(u)==4
build3('yoshiY',[u[1],u[2],u[3],u[0],u[2],u[1]],[3.3,4.0,3.1,4.3,3.6],seed=41)
add('yoshiY',C1,'よし、よし　夜凪 栞 クリア（自分の声）',SAME+'「し」のシャーという音だけ、出ている間だけ下げました（声の部分は変えていません）。',ON)
x,U=fine('raw/YSi_v1.wav',.8);u=[deess(flt(span(x,a,b),MU),maxcut=9) for a,b in U];assert len(u)==4
build3('yoshiI',[u[1],u[2],u[3],u[0],u[2],u[1]],[3.5,3.1,4.2,3.3,3.9],seed=42)
add('yoshiI',C1,'よし、よし　癒し手（优花）',SAME+'「し」のシャーという音だけ、出ている間だけ下げました。この声は、声よりも息が多めの回でした。',OI)
# --- にゃんにゃん
x,U=fine('raw/NNy_v2.wav',.7);u=[flt(span(x,a,b,.25),MU) for a,b in U];assert len(u)==5
build3('nyanY',[u[0],u[1],u[2],u[3],u[4],u[1]],[3.4,3.9,3.1,4.2,3.5],seed=43)
add('nyanY',C2,'にゃんにゃん　夜凪 栞 クリア（自分の声）',SAME+'出だしに「はー」はついていません（声の立ち上がりが0.1秒ほど）。最後の「ん」まで言えているかは、私の側の測り方でははっきり確かめられませんでした。',ON)
x,U=fine('raw/NNi_v1.wav',.7);u=[flt(span(x,a,b,.25),MU) for a,b in U[:3]]
build3('nyanI',[u[0],u[1],u[2],u[1],u[0],u[2]],[3.6,3.2,4.1,3.4,3.8],seed=44)
add('nyanI',C2,'にゃんにゃん　癒し手（优花）',SAME+'5回のうち、1回が1秒以上ある（短く終わっていない）3回だけを使っています。',OI)
x,U=fine('raw/NCy_v1.wav',.2);P=[(2,3),(4,5),(6,7)];u=[flt(span(x,U[i][0],U[j][1],.25),MU) for i,j in P];print('nyan2Y',[round(len(v)/SR,2) for v in u])
build3('nyan2Y',[u[0],u[1],u[2],u[1],u[0],u[2]],[3.4,4.0,3.2,4.3,3.6],seed=45)
add('nyan2Y',C2,'にゃん、にゃん（間をあけて言う）　夜凪 栞 クリア','「にゃんにゃ」に聞こえないように、書き方を「にゃん、にゃん。」に替えた回です。1つずつ区切って言うので、「ん」まで言い切りやすくなります。声が自分であけた間（0.4〜0.7秒）のままです。'+SAME,ON)
x,U=fine('raw/NCi_v2.wav',.2);P=[(1,2),(3,4),(5,6)];u=[flt(span(x,U[i][0],U[j][1],.25),MU) for i,j in P];print('nyan2I',[round(len(v)/SR,2) for v in u])
build3('nyan2I',[u[0],u[1],u[2],u[1],u[0],u[2]],[3.5,3.1,4.2,3.3,3.9],seed=46)
add('nyan2I',C2,'にゃん、にゃん（間をあけて言う）　癒し手（优花）','書き方を「にゃん、にゃん。」に替えた回です。声が自分であけた間のままなので、間は回によって0.2〜0.8秒とばらつきます。'+SAME,OI)
# 2回目は最後の「く」が小さく、いつもの基準だと切れてしまうので、基準をゆるめて最後まで残す
# --- てくてく：「てく」だけの回を声自身に言わせた回（合格のときと同じ声・同じ指示・同じ切り出し）
x,sr=mono('raw/TKm_v2.wav');W=words_of(x,sr);assert len(W)==6;w=[trim_tail(cutw(x,sr,a,b,tail=False),sr,drop=18)[0] for a,b in W];t=[w[1],w[2],w[3],w[5]];s=w[4];print('teku',[round(len(v)/SR,2) for v in w])
seq=[t[0],t[1],t[2],s,t[3],t[1],t[0],join(t[2],t[3],.45),t[1],s,t[0],t[3],t[2]]
build3('teku_mix',seq,[3.2,2.8,3.9,3.0,3.6,2.7,4.1,3.3,2.9,3.8,3.1,3.5],seed=47,wts={'n':3,'s':4,'t':3})
add('teku_mix',C3,'てくてく（約1分・「てく」だけ入り）','合格の声を切って「てく」だけにすると切れた音になるので、同じ声・同じ指示で「てくてく」と「てく」を混ぜて言わせた回を新しく作りました。13回のうち4回目と10回目が「てく」だけ、8回目が2回続けてです。間は2.7〜4.1秒でばらばらにし、息継ぎは弱いものを増やしました（ごく小さい息が3割ほど）。合格の4回とは別の回なので、声の感じが変わっていないか聞いてください。',OGW)
# --- ふか、ふか（柔らかい声）：◎の3回のまま、間と息継ぎを不規則に
x,U=fine('../ono22/raw/FK2_v1.wav',.3);P=[(1,2),(3,4),(5,6)];assert len(U)==7;u=[flt(span(x,U[i][0],U[j][1]),MU) for i,j in P]
seq=[u[0],u[1],u[2],u[0],u[2],u[1],u[0],u[1],u[2],u[1]]
build3('fukaY2',seq,[3.1,4.4,2.8,3.7,4.6,3.0,3.9,2.9,4.2],seed=48,wts={'n':3,'s':4,'t':3})
add('fukaY2',C4,'ふか、ふか　柔らかい声（約45秒）','◎の声はそのままに、くり返し感を減らしました。間を2.8〜4.6秒でばらばらにし、息継ぎの大きさも3段階で不規則にしています。同じ言い方が同じ順番でくり返さないように並べかえました。ただし、もとの声が3回ぶんしかないので、言い方そのものは3種類です。',OGW)
cats=[CS,C1,C2,C3,C4]
lead='◎の12番・13番は、ほかの声と同じ指示・同じ仕上げで作っていて、ちがいは声そのものでした。そこで、その2つの声で「よし、よし」と「にゃんにゃん」を同じ作り方で作りました。「てくてく」は「てく」だけの回を入れ、「ふか、ふか（柔らかい声）」はリズムを不規則にしています。羊500匹もそのまま置いてあります。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>オノマトペ（5回目）</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];',lambda m:'const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck26'" in src;src=src.replace("'onocheck26'","'onocheck27'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
assert src.count('（4回目）')>=1;src=src.replace('（4回目）','（5回目）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),'items',[(x['id'],x['len']) for x in D])
