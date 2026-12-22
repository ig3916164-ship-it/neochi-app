import sys,json,re,shutil,glob,os,soundfile as sf;sys.path.insert(0,'.')
from proc10 import *
YB=bank(BANK_SRC);D=[]
def add(k,cat,name,mood,orig,ok=False):
    shutil.copy(f'out/{k}.mp3',f'site/a/{k}.mp3');d=dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=round(sf.info(f'out/{k}.wav').duration),file=f'a/{k}.mp3')
    if ok:d['ok']=True
    D.append(d)
C1='柔らかい声のとろーん';C2='柔らかい声の「よし、よし」';C3='ゼロ距離吐息の試し（4人）';C4='合格済み（ループ感を減らした版）';C5='羊のくらべ（音読さん と Noiz）'
shutil.copy('/home/claude/work/ono15/out/S_toron_nami.wav','out/A_toron_base.wav');shutil.copy('/home/claude/work/ono15/out/S_toron_nami.mp3','out/A_toron_base.mp3')
for f in ('/home/claude/work/ono15/out/S_toron_nami.mp3','/home/claude/work/ono15/raw/S_toron_nami_v2.wav'):shutil.copy(f,'/home/claude/work/approved/')
bx,sr=mono('/home/claude/work/ono15/raw/S_toron_nami_v2.wav');BW=words_of(bx,sr);b=[cutw(bx,sr,*w) for w in BW]
def ws(k,idx):
    x,sr=mono(f'raw/{k}.wav');W=words_of(x,sr);return [cutw(x,sr,*W[i]) for i in idx]
t3=ws('T3_v2',[0,1,2]);t2=ws('T2_v1',[0,2])
seq=[(b[0],0),(b[1],0),(b[2],0),(b[3],0),(t3[0],-1),(t3[1],-.5),(t3[2],-2),(b[1],-1.5),(b[3],-.5),(t2[0],-1),(t2[1],-2.5)]
L=assemble(seq,'out/A_toron_long',YB,[3.0,3.1,3.0,4.4,3.0,3.3,4.8,2.9,3.6,3.0],seed=5);print('toron long',L)
add('A_toron_base',C1,'とろーん　合格した4回（保管用）','「とろ〜ん」と書いて生成した、合格の音そのままです。もとの音声も別に保管しました。','Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.7',ok=True)
add('A_toron_long',C1,f'とろーん　のばした版（約{round(L)}秒）','合格した4回で始まり、同じ設定で生成し直した別の言い回しをあいだに入れています。合格の音も順番を変えて、また出てきます。間は約3秒を基本に、ときどき4〜5秒あけています。生成し直した分は、ささやきが地声寄りにずれていないものだけ選びました。','Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.7')
for n,k in enumerate(('Y1_v1','Y2_v1'),1):
    x,sr=mono(f'raw/{k}.wav');U=units_m(x,sr,.6);d=[(v-u)/sr for u,v in U]
    if n==1 or (len(U)>2 and d[0]>1.3*np.median(d[1:])):U=U[1:]
    L=assemble([(cutw(x,sr,u,v),0) for u,v in U],f'out/A_yoshi_{n}',YB,[3.0,3.3,2.9,3.4],seed=n);print(k,len(U),L)
    add(f'A_yoshi_{n}',C2,f'よし、よし　パターン{n}',f'話す速さを0.5→0.6に少し戻しました。最初に入っていた「はー」のある1組目は外しています。{len(U)}組。組のあいだは約3秒。','Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.6')
VN=dict(yawa='柔らかい声',ochi='落ち着いた女性',clear='クリアな声',yc='夜凪 栞 クリア');TN=dict(w='ささやき',t='ため息')
for k in ('B_yawa_w_v1','B_ochi_w_v2','B_clear_w_v2','B_yc_w_v1','B_yc_t_v2','B_ochi_t_v1'):
    x,sr=mono(f'raw/{k}.wav');U=units_m(x,sr,.2,minlvl=6)[:6];_,v,t,_=k.split('_');kk=f'A_toiki_{v}_{t}'
    L=assemble([(cutw(x,sr,a,b_,tail=False),0) for a,b_ in U],'out/'+kk,YB,[4.0],seed=1,lufs=-28,breath=False,post='lowshelf=f=160:g=5,highshelf=f=9000:g=-2')
    add(kk,C3,f'吐息　{VN[v]}・{TN[t]}',f'「はぁ・ふぅ・ふは・はー・ふー」の順に言わせたものです（生成によって数が増減します。今回は{len(U)}個）。どの声・どの言い方が近いかを見るための試しなので、間は短め（約4秒）です。決まったら深呼吸の間（1周17秒）で作ります。',f'Noiz AI・{VN[v]}・{TN[t]}・感情0.3・速さ0.5')
O='/home/claude/work/ono10/out/'
for i,(k,n,v) in enumerate([('W_toron','とろーん','夜凪 栞 クリア'),('W_Dsuya','すやすや','ねおち D'),('W_uto','うと、うと','夜凪 栞'),('W_kokkuri','こっくり','夜凪 栞'),('W_puka','ぷか','夜凪 栞'),('W_mochi','もちもち','夜凪 栞'),('W_kocho','こちょこちょ','夜凪 栞 クリア'),('W_poka','ぽかぽか','夜凪 栞')]):
    L0=sf.info(O+k+'.wav').duration;kk='F_'+k[2:]
    if L0>=40:shutil.copy(O+k+'.wav',f'out/{kk}.wav');shutil.copy(O+k+'.mp3',f'out/{kk}.mp3');m='もとから40秒以上あり、くり返しは使っていないので、そのままです。'
    else:extend2(O+k+'.wav','out/'+kk,seed=i+7);m='くり返す部分は、順番を変え、間を大きくゆらし（ときどき長い間）、音量と言う長さも少しずつ変えました。言い方そのものは合格のままです。'
    add(kk,C4,f'{n}（{v}）',m,'合格済み',ok=True)
for kk,n,m in [('ondoku_try','音読さん（Luna・ささやき）試し','今日の昼に作った試しです。'),('ondoku_5s','音読さん（Luna・ささやき）間5秒','1〜20匹のうち18匹ぶん入っています。'),('noiz_yonagi','Noiz 夜凪 栞　1〜20匹','間4秒。'),('noiz_A','Noiz ねおち A　1〜20匹','間4秒。前のアカウントの声です。'),('noiz_D','Noiz ねおち D　1〜20匹','間4秒。')]:
    shutil.copy(f'sheep/{kk}.mp3',f'site/a/H_{kk}.mp3');dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'sheep/{kk}.mp3'],capture_output=True,text=True).stdout)
    D.append(dict(id='H_'+kk,cat=C5,name=n,mood=m,orig='今日作ったものをそのまま',len=round(dur),file=f'a/H_{kk}.mp3'))
cats=[C1,C2,C3,C4,C5]
src=open('/home/claude/work/ono15/site/index.html').read()
lead='合格したとろーん（柔らかい声）を保管して、のばした版を作りました。よしよしは速さを少し戻して、最初の「はー」を外しました。ゼロ距離吐息は4人の声で試しています。合格済みの音は、ループ感を減らすように作り直しました。いちばん下に、羊のくらべ（音読さんとNoiz）も入れています。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>とろーん・よしよし・吐息・羊くらべ</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
src=src.replace("'onocheck16'","'onocheck17'")
i=src.index("document.getElementById('list').innerHTML=[");j=src.index("].map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)[:-1]+src[j:]
src=src.replace('（合格済みのばした版・柔らかい声）','（とろーん・よしよし・吐息・羊くらべ）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':'/home/claude/work/ono16/site/index.html'}]+[{'as':d['file'],'path':'/home/claude/work/ono16/site/'+d['file']} for d in D]))
print(len(D))
