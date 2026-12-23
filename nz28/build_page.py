import re,json,os
HERE='/home/claude/work/nz28';M=json.load(open('meta.json'));F=json.load(open('fs_raw/meta_fs.json'))
FSI={'737409':('Brown Noise','tracyradio'),'365932':('Brown Noise (Medium)','OldSlowVideogamer'),'242513':('brownnoise.aiff','Hinoirocks'),'165058':('White noise','theundecided'),'165395':('White Noise.wav','ShawnyBoy'),'165057':('Pink Noise','theundecided'),'249314':('Pink Noise -20dBFS 30 Seconds','JarredGibb'),'186708':('blue noise.ogg','qubodup'),'874357':('10min blue noise ST','Sadiquecat'),'874356':('10min Violet noise ST','Sadiquecat'),'882002':('noise-violet-stereo-minus20dbfs','AudioLab.tools'),'186706':('gray noise.ogg','qubodup'),'874355':('10min ST Grey ish noise','Sadiquecat')}
CAT={'brown':'ブラウンノイズ（低くて深いゴーッ）','white':'ホワイトノイズ（サーッ・シャーッ）','pink':'ピンクノイズ（やわらかいサーッ、雨に近い）','green':'グリーンノイズ（中くらいの高さ、滝や森に近い）','grey':'グレーノイズ（耳に同じ大きさで聞こえるよう調整したもの）','blue':'ブルーノイズ（高い音が多い、シャーッ）','violet':'バイオレットノイズ（いちばん高い、チーッ）'}
CZ='参考：圧縮のちがい（ブラウンのAを、今のアプリと同じ強さで圧縮したもの）'
def bd(b):return f"低音 {b['20-80']:+.0f}・中低音 {b['80-250']:+.0f}・中音 {b['250-1k']:+.0f}・高音 {max(b['1k-4k'],b['4k-20k']):+.0f}（全体を0とした目安）"
D=[]
def add(k,cat,name,mood,orig,ln=60,file=None):D.append(dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=ln,file=file or f'a/{k}.mp3'))
OURS='作り直し（計算で作成・ステレオ・MP3 320kbps）・'
B=CAT['brown']
add('A_sunao',B,'A　素直なブラウン【作り直し】','教科書どおりのブラウンノイズ。まずこれを基準に。',OURS+bd(M['A_sunao']['bands']))
add('B_fukame',B,'B　深め【作り直し】','高い音をさらに落として、低いゴーッだけを残した版。イヤホン向き。',OURS+bd(M['B_fukame']['bands']))
add('C_yawaraka',B,'C　やわらか【作り直し】','ピンクとブラウンのあいだ。スマホのスピーカーでも聞こえやすい。',OURS+bd(M['C_yawaraka']['bands']))
add('D_futome',B,'D　太め・スマホのスピーカー向け【作り直し】','スピーカーで出ない一番低い音を減らし、中低音を厚くした版。',OURS+bd(M['D_futome']['bands']))
add('E_yuragi',B,'E　ゆらぎ入り【作り直し】','Aに、とてもゆっくりした大きさのゆらぎ（±1.2dB）を足した版。',OURS+bd(M['E_yuragi']['bands']))
add('F_kinai',B,'F　機内ふう【作り直し】','飛行機の機内のような、こもった低いゴーッ。',OURS+bd(M['F_kinai']['bands']))
NOTE={'737409':'深めのブラウン。左右がまったく別の音（広がりが強い）。','365932':'素直なブラウン。モノラル。','242513':'素直なブラウン。モノラル・34秒と短め。','165058':'教科書どおりのホワイト。モノラル。','165395':'名前はホワイトですが、測ると形はピンクノイズです。モノラル。','165057':'教科書どおりのピンク。モノラル。','249314':'教科書どおりのピンク。モノラル・30秒と短め。','186708':'教科書どおりのブルー。モノラル。','874357':'教科書どおりのブルー。左右が別の音（広がりが強い）。','874356':'教科書どおりのバイオレット。左右が別の音。','882002':'教科書どおりのバイオレット。左右が別の音・30秒と短め。','186706':'低音が強く、中音がへこんだ形。大きさに少しゆれがあります。モノラル。','874355':'低音が強く、中音が大きくへこんだ形。左右が別の音。'}
def fs(col):
    for k,v in F.items():
        i,c=k[2:].split('_')
        if c==col:add(k,CAT[col],f'Freesound「{FSI[i][0]}」',NOTE[i]+'（試聴用の音質です。採用するなら元の高音質ファイルを取り寄せます）',f'Freesound・{FSI[i][1]} さん・CC0（商用可・表示不要）・id {i}・{bd(v["bands"])}',round(v['sec']))
fs('brown')
for k,col,nm,md in [('W_white','white','ホワイト【作り直し】','教科書どおりのホワイトノイズ。'),('P_pink','pink','ピンク【作り直し】','教科書どおりのピンクノイズ。'),('N_green','green','グリーン【作り直し】','500Hzあたりを中心にした、こもりすぎない「ザーッ」。無料で商用可のグリーンノイズは、Freesoundでは見つかりませんでした。'),('Y_grey','grey','グレー【作り直し】','耳の感度に合わせて、低い音と高い音を持ち上げた形。'),('U_blue','blue','ブルー【作り直し】','教科書どおりのブルーノイズ。'),('V_violet','violet','バイオレット【作り直し】','教科書どおりのバイオレットノイズ。')]:
    add(k,CAT[col],nm,md,OURS+bd(M[k]['bands']));
    if col in('white','pink','grey','blue','violet'):fs(col)
add('G_mp3_64k',CZ,'G　Aを MP3 64kbps にしたもの','今のアプリのノイズは、ファイルの大きさから見て MP3 64kbps です。Aとくらべて、濁りやこもりが聞こえるかを確かめてください。','A と同じ音・MP3 64kbps・ステレオ')
add('H_mp3_64k_mono',CZ,'H　Aを MP3 64kbps・モノラルにしたもの','Gをさらにモノラル（左右同じ音）にしたもの。','A と同じ音・MP3 64kbps・モノラル')
cats=[CAT[c] for c in ('brown','white','pink','green','grey','blue','violet')]+[CZ]
src=open('site/index.html').read()
lead='ノイズ各色の聞きくらべです。【作り直し】は私が計算で作った候補、Freesound は無料で商用に使える（CC0）ものです。どれも大きさをそろえてあります。高い音のノイズ（ブルー・バイオレット）は耳にきついので、音量を下げてから再生してください。イヤホンとスマホのスピーカーの両方で聞いて、◎○△×とメモをつけて「結果をコピー」で送ってください。音は私には聞こえません。今のアプリの音そのものは入っていないので、アプリと聞きくらべてください。'
src=re.sub(r'<title>.*?</title>','<title>ノイズの聞きくらべ</title>',src)
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',lambda m:f'<h1>ノイズの聞きくらべ（各色）</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];',lambda m:'const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
src=src.replace("'ブラウンノイズ チェック結果","'ノイズ チェック結果")
open('site/index.html','w').write(src)
for x in D:assert os.path.exists('site/'+x['file']),x['file']
new=[x for x in D if x['id'] not in('A_sunao','B_fukame','C_yawaraka','D_futome','E_yuragi','F_kinai','G_mp3_64k','H_mp3_64k_mono')]
json.dump([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in new],open('files2.json','w'),ensure_ascii=False)
print(len(D),len(new),sum(os.path.getsize('site/'+x['file']) for x in new)//1024,'KB');print(open('files2.json').read())
