import struct,sys,json,re,shutil,glob,os,soundfile as sf;sys.path.insert(0,'.')
from proc10 import *
d=open('/mnt/user-data/uploads/Downloads/noiz_sh_pack.bin','rb').read();i=0
while i<len(d):
    k=d[i:i+24].rstrip(b'\0').decode();i+=24;L=struct.unpack('<I',d[i:i+4])[0];i+=4;open(f'raw/{k}.wav','wb').write(d[i:i+L]);i+=L
YB=bank(BANK_SRC);D=[]
def add(k,cat,name,mood,orig):
    shutil.copy(f'out/{k}.mp3',f'site/a/{k}.mp3');D.append(dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=round(sf.info(f'out/{k}.wav').duration),file=f'a/{k}.mp3'))
C1='羊をかぞえる（作り直し）';C2='よし、よし（耳元で話す感じ）';C3='吐息「ふぅ」（深呼吸の間）'
# 羊：4匹ずつ生成したものから、声の出し方がそろう版を選んで20匹につなぐ
def phrases(f):
    x,sr=mono(f);U=units_m(x,sr,.45,minlvl=8);U=[(a,b) for a,b in U if (b-a)/sr>=.8];return x,sr,U
for v,vn in (('SY','夜凪 栞'),('SD','ねおち D')):
    ref=None;seq=[];log=[]
    for c in range(1,6):
        cand=[]
        for ver in (1,2):
            x,sr,U=phrases(f'raw/{v}{c}_v{ver}.wav');F=np.array([wfeat(x[a:b],sr) for a,b in U]) if U else np.zeros((0,3))
            cand.append((ver,x,sr,U,F))
        ok=[cd for cd in cand if len(cd[3])==4] or cand
        if ref is None:best=min(ok,key=lambda cd:cd[4][:,0].std()+abs(len(cd[3])-4));ref=best[4].mean(0)
        else:best=min(ok,key=lambda cd:abs(cd[4][:,0].mean()-ref[0])*20+abs(cd[4][:,1].mean()-ref[1])*.3+abs(len(cd[3])-4)*5)
        ver,x,sr,U,F=best;log.append((c,ver,len(U),[round((b-a)/sr,1) for a,b in U],F[:,0].round(2).tolist()))
        for a,b in U[:4]:
            w=cutw(x,sr,a,b,tail=False);seq.append(w)
    for l in log:print(v,l)
    tr=np.median([np.sqrt((w**2).mean()) for w in seq]);seq=[(w,float(np.clip(20*np.log10(tr/np.sqrt((w**2).mean())),-4,4))) for w in seq]
    L=assemble(seq,f'out/{v}_sheep',YB,[4.0],seed=3,breath=False);print(v,len(seq),L)
    add(f'{v}_sheep',C1,f'羊 1〜{len(seq)}匹（{vn}）',f'前回は20匹を1回でまとめて生成していたので、途中で声の出し方がずれていました。今回は4匹ずつ5回に分けて生成し、出し方が近いものを選んでつないでいます。数え方は「いっぴき・にひき・さんびき…」と読みを書いて指定しました。話す速さも落としています。間は4秒。','Noiz AI・'+vn+'・ささやき・感情0.3・速さ0.6')
shutil.copy('/home/claude/work/ono16/sheep/noiz_yonagi.mp3','site/a/old_yonagi.mp3')
D.append(dict(id='old_yonagi',cat=C1,name='（くらべる用）前回の21番：夜凪 栞 1〜20匹',mood='前回のものです。20匹を1回でまとめて生成して、あとから間を4秒にそろえていました。',orig='前のアカウントの夜凪 栞',len=118,file='a/old_yonagi.mp3'))
# よし、よし：ささやきを強める（感情0.5/0.7）＋耳元の近さ
for e in ('5','7'):
    best=None
    for ver in (1,2):
        x,sr=mono(f'raw/Yh{e}_v{ver}.wav');U=units_m(x,sr,.6);dd=[(b-a)/sr for a,b in U]
        if len(U)>2 and dd[0]>1.3*np.median(dd[1:]):U=U[1:]
        dd=[(b-a)/sr for a,b in U];sc=(np.std(dd)/np.mean(dd) if len(U)>=3 else 9)
        print('yoshi',e,ver,[round(t,2) for t in dd])
        if best is None or sc<best[0]:best=(sc,x,sr,U)
    _,x,sr,U=best;L=assemble([(cutw(x,sr,a,b),0) for a,b in U],f'out/yoshi_e{e}',YB,[3.0,3.3,2.9,3.4],seed=int(e),post='lowshelf=f=180:g=4,highshelf=f=9000:g=-1.5')
    add(f'yoshi_e{e}',C2,f'よし、よし　ささやき強め（感情0.{e}）',f'声をもっとひそめるために、ささやきのかかり具合（感情の強さ）を0.3→0.{e}に上げました。耳元の近さが出るよう、低い音も少し持ち上げています。{len(U)}組。最初の「はー」の組は外しています。',f'Noiz AI・柔らかい声・ささやき・感情0.{e}・速さ0.6')
# ふぅ：深呼吸の間
for t,tn in (('w','ささやき'),('t','ため息')):
    best=None
    for ver in (1,2):
        x,sr=mono(f'raw/F_yawa_{t}_v{ver}.wav');U=[u for u in units_m(x,sr,.2,minlvl=6) if (u[1]-u[0])/sr>=.5];print('fu',t,ver,[round((b-a)/sr,2) for a,b in U])
        if best is None or abs(len(U)-4)<abs(len(best[2])-4):best=(x,sr,U)
    x,sr,U=best;U=U[:4];rnd=random.Random(5);wr=np.sqrt(np.mean(np.concatenate([x[a:b] for a,b in U])**2));out=[np.zeros(int(sr*1.0))]
    for i,(a,b) in enumerate(U):
        seg=x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.15))].copy();sf.write('/tmp/t_in.wav',seg,sr);subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/t_in.wav','-filter:a','atempo=0.8','/tmp/t_out.wav']);seg=sf.read('/tmp/t_out.wav')[0]
        f=int(sr*.03);seg[:f]*=np.linspace(0,1,f);f2=int(sr*.2);seg[-f2:]*=np.linspace(1,0,f2);br=YB[rnd.randrange(len(YB))][2]*wr*10**(rnd.uniform(-26,-22)/20)
        if i>0:out.append(np.zeros(int(sr*(17-len(seg)/sr-len(br)/sr-.35))))
        out+=[br,np.zeros(int(sr*.35)),seg]
    out.append(np.zeros(int(sr*3)));y=np.concatenate(out);k=f'fu_{t}';sf.write(f'out/{k}_raw.wav',y,sr)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}_raw.wav','-af','lowshelf=f=160:g=5,highshelf=f=9000:g=-2,loudnorm=I=-28:TP=-3:LRA=11','-ar','48000',f'out/{k}.wav']);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-b:a','192k',f'out/{k}.mp3'])
    add(k,C3,f'ふぅ　{tn}（柔らかい声）',f'「ふぅ」だけにしました。深呼吸の間（吸う4秒・止める5秒・吐く8秒＝1周17秒）で、1周に1回。{len(U)}周ぶん。吐く息は少しゆっくりにのばし、直前にかすかな吸う息を入れています。',f'Noiz AI・柔らかい声・{tn}・感情0.3・速さ0.5')
cats=[C1,C2,C3]
src=open('/home/claude/work/ono16/site/index.html').read()
lead='羊はNoizの夜凪 栞とねおち Dで作り直しました（4匹ずつ分けて生成・数え方を指定・ゆっくり）。よしよしは、耳元でひそめて話す感じに寄せました。吐息は「ふぅ」だけにして、深呼吸の間で作っています。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>羊の作り直し・よしよし・ふぅ</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
src=src.replace("'onocheck17'","'onocheck18'")
i=src.index("document.getElementById('list').innerHTML=[");j=src.index("].map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)[:-1]+src[j:]
src=src.replace('（とろーん・よしよし・吐息・羊くらべ）','（羊の作り直し・よしよし・ふぅ）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':'/home/claude/work/ono17/site/index.html'}]+[{'as':x['file'],'path':'/home/claude/work/ono17/site/'+x['file']} for x in D]))
