import struct,sys,json,re,shutil,glob,os,soundfile as sf,scipy.signal as ss;sys.path.insert(0,'.')
from proc10 import *
for p in ('ondoku_sheep3_pack.bin','noiz_e18_pack.bin'):
    d=open('/mnt/user-data/uploads/Downloads/'+p,'rb').read();i=0
    while i<len(d):
        k=d[i:i+24].rstrip(b'\0').decode();i+=24;L=struct.unpack('<I',d[i:i+4])[0];i+=4;open(f'raw/{k}.wav','wb').write(d[i:i+L]);i+=L
YB=bank(BANK_SRC);D=[]
def add(k,cat,name,mood,orig):
    shutil.copy(f'out/{k}.mp3',f'site/a/{k}.mp3');D.append(dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=round(sf.info(f'out/{k}.wav').duration),file=f'a/{k}.mp3'))
def load48(f):
    x,sr=mono(f)
    if sr!=48000:x=ss.resample_poly(x,48000,sr);sr=48000
    return x,sr
C1='音読さんBetaの羊（1〜20匹）';C2='Noizの羊：18匹の言い直し候補';C3='吐息「ふぅ」（力をぬいた版）'
ST=dict(luna=('すっきり版','耳元で静かにささやくように、とてもゆっくり、眠たげにやさしく。息の音や口の音は立てずに','やや低い(-0.5)'),yonagi=('夜凪さん風','落ち着いた低めの女性の声で、少しミステリアスに。耳元で静かにささやくように','低い(-1)'),dd=('ねおち Dさん風','やわらかくやさしいお姉さんの声で、寝かしつけるように。耳元で静かにささやくように','普通(0)'))
for k,(nm,st,pt) in ST.items():
    seq=[];cnt=[]
    for h in (0,1,2,3):
        x,sr=load48(f'raw/{k}_{h}.wav');cand=None
        for m in (1.2,1.0,.8,.6,.5,.4,.3):
            best=[u for u in segs(x,sr,-45,m,.1) if (u[1]-u[0])/sr>=.5]
            M=[];i=0
            while i<len(best):
                a,b=best[i]
                if i+1<len(best) and (b-a)/sr<1.6 and (best[i+1][0]-b)/sr<1.2 and (best[i+1][1]-a)/sr<3.8:M.append((a,best[i+1][1]));i+=2
                else:M.append((a,b));i+=1
            if cand is None or abs(len(M)-5)<abs(len(cand)-5):cand=M
        M=cand
        best=M;M=[]
        for a,b in best:
            if (b-a)/sr>5.5:
                w=int(sr*.05);e=np.convolve(x[a:b]**2,np.ones(w)/w,'same');lo,hi=int(sr*2),(b-a)-int(sr*2);c=a+lo+int(np.argmin(e[lo:hi]));th=e.max()*1e-4;on=np.where(e>th)[0];p1=on[on<c-a];p2=on[on>c-a];g=np.split(p2,np.where(np.diff(p2)>sr*.35)[0]+1);g=[q for q in g if (q[-1]-q[0])/sr>=.4] or g;p2=g[0];M+=[(a,a+int(p1[-1])+int(sr*.1)),(a+int(p2[0])-int(sr*.08),b)]
            else:M.append((a,b))
        best=M
        cnt.append(len(best));print(k,h,len(best),round(len(x)/sr,1),[round((b-a)/sr,1) for a,b in best]);seq+=[(cutw(x,sr,a,b,tail=False),0) for a,b in best]
    L=assemble(seq,f'out/O_{k}',YB,[4.0],seed=1,breath=False)
    add(f'O_{k}',C1,f'羊 1〜20匹　{nm}',f'（切り分けで数えた区切りは{len(seq)}個。20匹そろっているかは耳で確かめてください）読み上げスタイル：「{st}。一匹ずつ同じ調子で、間をあけて数えてください」。声はLuna、速さ0.7倍、ピッチ{pt}、高品質。5匹ずつ4回に分けて生成し、あとから間を4秒にそろえました。3本とも同じ声色値（声を固定する番号）で作っています。','音読さん Beta・Luna')
x,sr=mono('raw/E18_v1.wav');U=[u for u in units_m(x,sr,.45) if (u[1]-u[0])/sr>=.8];U=U[:3]+[(U[3][0],U[4][1])];print('E18',[round((b-a)/sr,1) for a,b in U])
L=assemble([(cutw(x,sr,a,b,tail=False),0) for a,b in U],'out/E18',YB,[3.0],seed=1,breath=False)
add('E18',C2,'夜凪 栞の「18匹」4通り','18匹の「は」が「わ」に聞こえる件の言い直しです。書き方を変えて4回言わせました。順番は ①「十八匹」②「18匹」③「じゅうはちひき」④「じゅう、はっぴき」。正しく聞こえる番号を教えてください。その1回を羊の18匹目に差し替えます。','Noiz AI・夜凪 栞・ささやき・感情0.3・速さ0.6')
def soft(k,src,lp,lufs,rate,nm,md):
    x,sr=mono(src);U=[u for u in units_m(x,sr,.2,minlvl=6) if (u[1]-u[0])/sr>=.5][:4];out=[np.zeros(int(sr*1.0))]
    for i,(a,b) in enumerate(U):
        seg=x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.15))].copy()
        if rate!=1:
            sf.write('/tmp/s_in.wav',seg,sr);subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/s_in.wav','-filter:a',f'atempo={rate}','/tmp/s_out.wav']);seg=sf.read('/tmp/s_out.wav')[0]
        n=len(seg);fi=int(sr*.18);seg[:fi]*=np.linspace(0,1,fi)**2;fo=int(n*.6);seg[-fo:]*=np.linspace(1,0,fo)**1.5
        if i>0:out.append(np.zeros(int(sr*(17-len(seg)/sr))))
        out.append(seg)
    out.append(np.zeros(int(sr*3)));y=np.concatenate(out);sf.write(f'out/{k}_raw.wav',y,sr)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}_raw.wav','-af',f'lowpass=f={lp},lowpass=f={lp},highpass=f=120','-ar','48000',f'out/{k}_p.wav']);y,_=sf.read(f'out/{k}_p.wav')
    L=pyln.Meter(sr).integrated_loudness(y);y*=10**((lufs-L)/20);sf.write(f'out/{k}.wav',y,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-b:a','192k',f'out/{k}.mp3'])
    add(k,C3,nm,md+' 深呼吸の間（1周17秒）、4周ぶん。','Noiz AI・柔らかい声・感情0.3・速さ0.5（前回の音を加工）')
soft('fu_soft1','raw/F_yawa_w_v1.wav',6000,-32,1.0,'ふぅ　やわらかめ','前回のささやきの「ふぅ」を、力をぬいた感じに加工しました。シャーという高い雑音を削り、出だしをふわっと、終わりをすーっと消えるようにして、音量も下げています。吸う息は入れていません。')
soft('fu_soft2','raw/F_yawa_w_v1.wav',4000,-36,1.1,'ふぅ　もっと儚く','上よりさらに高い音を削り、少し短く、もっと小さくしました。聞こえるか聞こえないかくらいです。')
soft('fu_soft3','raw/F_yawa_t_v1.wav',5000,-34,1.0,'ふぅ　ため息を力ぬき','前回のため息の「ふぅ」を同じように力をぬいた版です。')
cats=[C1,C2,C3]
src=open('/home/claude/work/ono17/site/index.html').read()
lead='音読さんのBeta版で、羊を1〜20匹まで作り直しました（スタイル3通り）。Noizの羊の「18匹」は言い直しの候補を4つ作りました。吐息の「ふぅ」は、力をぬいて儚くした版を3つ作りました。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>音読さんの羊・18匹の言い直し・ふぅ</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
src=src.replace("'onocheck18'","'onocheck19'")
i=src.index("document.getElementById('list').innerHTML=[");j=src.index("].map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)[:-1]+src[j:]
src=src.replace('（羊の作り直し・よしよし・ふぅ）','（音読さんの羊・18匹・ふぅ）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':'/home/claude/work/ono18/site/index.html'}]+[{'as':x['file'],'path':'/home/claude/work/ono18/site/'+x['file']} for x in D]))
