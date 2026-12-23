# 第19弾：音読さんBetaの「睡眠向けの声」で羊1〜20匹、声の聞きくらべ12人、吐息「ふぅ」の発音直し
import struct,sys,json,re,shutil,os,subprocess,random,numpy as np,soundfile as sf,scipy.signal as ss,pyloudnorm as pyln;sys.path.insert(0,'.');sys.path.insert(0,'../clone2')
from proc10 import *
import fu
HERE='/home/claude/work/ono19'
for p in ('ondoku_audition_pack.bin','ondoku_sleep_pack.bin'):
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
def tempo(v,r):
    sf.write('/tmp/t_in.wav',v,48000);subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/t_in.wav','-filter:a',f'atempo={r:.4f}','/tmp/t_out.wav'],check=True);return sf.read('/tmp/t_out.wav')[0]
C1='音読さんの羊（睡眠向けの落ち着いた声）1〜20匹';C2='声の聞きくらべ（女性12人・3匹ずつ）';C3='吐息「ふぅ」（発音を直した版）'
STYLE='眠りにつく人のそばで、静かに、とてもゆっくり、落ち着いたやさしい声で。ささやき声にはせず、息の音や口の音は立てない。一匹ずつ同じ調子で、間をあけて'
VO=dict(Lena=('Lena（レナ）','測った数字では、12人の中で声が低めで、息の雑音と無音部分のノイズがいちばん少ない組です。'),Emma=('Emma（エマ）','測った数字では、声がいちばんクリアで、シャーという高い雑音がいちばん少ない声です。高さはふつう。'),Ellis=('Ellis（エリス）','測った数字では、クリアで、話す速さがゆっくりめの声です。高さはふつう。'))
for k,(nm,why) in VO.items():
    CH=[]
    for h in range(4):
        x,sr=load48(f'raw/fs_{k}_{h}.wav');cand=None
        for m in (1.2,1.0,.8,.6,.5,.4,.3):
            best=[u for u in segs(x,sr,-45,m,.1) if (u[1]-u[0])/sr>=.5]
            M=[];i=0
            while i<len(best):
                a,b=best[i]
                if i+1<len(best) and (b-a)/sr<1.6 and (best[i+1][0]-b)/sr<1.2 and (best[i+1][1]-a)/sr<3.8:M.append((a,best[i+1][1]));i+=2
                else:M.append((a,b));i+=1
            if cand is None or abs(len(M)-5)<abs(len(cand)-5):cand=M
        U=[cutw(x,sr,a,b,tail=False) for a,b in cand];CH.append(U)
        print(k,h,len(U),round(len(x)/sr,1),[round(len(u)/sr,1) for u in U],'rms',round(rmsdb(np.concatenate(U)),1))
    # かたまり（5匹）ごとの速さと音量の差をならす：速さは全体のまん中に寄せる（±15%まで）、音量はそろえる
    med=[np.median([len(u) for u in U]) for U in CH];tgt=np.median(med);lv=[rmsdb(np.concatenate(U)) for U in CH];tl=np.median(lv);seq=[];adj=[]
    for U,m,l in zip(CH,med,lv):
        r=float(np.clip(m/tgt,.87,1.15));adj.append(round(r,2))
        for u in U:
            v=tempo(u,r) if abs(r-1)>.05 else u;seq.append((v,tl-l))
    print(k,'tempo',adj,'units',len(seq))
    assemble(seq,f'out/S_{k}',YB,[4.0],seed=1,breath=False)
    note='' if len(seq)==20 else f'【注意】切り分けた区切りが{len(seq)}個で、20になっていません。'
    add(f'S_{k}',C1,f'羊 1〜20匹　{nm}',f'{note}{why}読み上げスタイル：「{STYLE}」。速さ0.7倍、ピッチはそのまま（0）、高品質。5匹ずつ4回に分けて作り、同じ声色値（声を固定する番号）でそろえ、かたまりごとの速さと音量の差をならして、間を4秒にしました。数え方が正しいかは耳で確かめてください。',f'音読さん Beta・{k}')
# 聞きくらべ：測った数字を言葉に
from hnr import measure
def f0(x,sr):
    x=ss.resample_poly(x,16000,sr);sr=16000;N=int(sr*.04);H=int(sr*.01);out=[]
    for j in range(0,len(x)-N,H):
        w=x[j:j+N]*np.hanning(N)
        if (w**2).sum()<1e-3:continue
        ac=np.correlate(w,w,'full')[N-1:];ac/=ac[0]+1e-12;lo,hi=int(sr/400),int(sr/90);p=lo+int(np.argmax(ac[lo:hi]))
        if ac[p]>.5:out.append(sr/p)
    return np.median(out) if out else 0
for v in ['Lena','Emma','Ellis','Sophie','Luna','Ruby','Iris','Anna','Tina','Chloe','Misa','Flora']:
    x,sr=load48(f'raw/au_{v}.wav');h,hf,_=measure(f'raw/au_{v}.wav');p=f0(x,sr)
    hi='低め' if p<168 else ('高め' if p>192 else 'ふつう');br='少ない（クリア）' if h>=13 else ('多め（ささやき寄り）' if h<7 else 'ふつう')
    U=segs(x,sr,-45,.3,.1);y=x[max(0,U[0][0]-int(sr*.3)):min(len(x),U[-1][1]+int(sr*.5))];y=np.concatenate([np.zeros(int(sr*.4)),y,np.zeros(int(sr*.6))])
    L=pyln.Meter(sr).integrated_loudness(y);y=y*10**((-26-L)/20);y*=min(1,.89/abs(y).max());sf.write(f'out/au_{v}.wav',y,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/au_{v}.wav','-b:a','192k',f'out/au_{v}.mp3'],check=True)
    full='（上に20匹版あり）' if v in VO else ''
    add(f'au_{v}',C2,f'{v}{full}',f'羊1〜3匹だけの試し聞きです。測った数字：声の高さ＝{hi}、息っぽさ＝{br}。読み上げスタイルと速さは上の20匹版と同じ。気に入った声があれば名前を教えてください。20匹版を作ります。',f'音読さん Beta・{v}')
# 吐息「ふぅ」
B=YB;S=fu.src_units('../ono17/raw/F_yawa_w_v1.wav')
for k,strong,dec,lufs in (('fuA',False,.30,-37),('fuB',True,.25,-38)):
    rnd=random.Random(3 if strong else 1);g=np.random.default_rng(5);E=[]
    for s in S:
        v=fu.to_fu(s,strong);v=v[:int(len(v)*(.9 if strong else 1))];v*=fu.env(len(v),.26,dec,1.8)
        if strong:
            p=fu.puff(g)*fu.rms(v[:len(v)//2])*.8;v[:len(p)]+=p*np.linspace(1,0,len(p))
        E.append(v)
    I=[fu.bank_in(rnd,B) for _ in range(4)];print(k,fu.fin(fu.cycle(E,I,-15),f'out/{k}',lufs))
g=np.random.default_rng(11);E=[fu.synth_fu(g,d) for d in (2.1,1.9,2.2,2.0)];I=[fu.synth_in(g,d) for d in (1.5,1.4,1.6,1.5)];print('fuC',fu.fin(fu.cycle(E,I,-17),'out/fuC',-37))
# 音読さんの「ふぅ」（Lena）：息だけで吐く指示で作ったもの
x,sr=load48('raw/fu_Lena.wav');U=[u for u in segs(x,sr,-60,.35,.1) if (u[1]-u[0])/sr>=.6][:4];print('fu_Lena units',[(round(a/sr,2),round(b/sr,2)) for a,b in U])
rnd=random.Random(7);E=[]
for a,b in U:
    v=x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.15))].copy();v=fu.ff(v,'lowpass=f=5000,highpass=f=120');v*=fu.env(len(v),.2,.35,1.6);E.append(v)
I=[fu.bank_in(rnd,B) for _ in range(4)];print('fuD',fu.fin(fu.cycle(E,I,-15),'out/fuD',-37))
IN='吐く前に、ごく小さな吸う息を入れています（吐く息より約15デシベル小さい音）。深呼吸の間（1周17秒）、4周ぶん。'
add('fuA',C3,'ふぅ　発音直し・やさしめ','前回6番をもとに、「は」に聞こえる原因の音（口を開いたときに出る700〜1800Hz）を下げ、口をすぼめた「う」の音（300〜400Hz）を持ち上げました。出だしをもっとふわっと、早めに消えるようにして、さらに小さくしています。'+IN,'Noiz AI・柔らかい声（前回の音を加工）')
add('fuB',C3,'ふぅ　発音直し・強め','上よりも強く「う」の口の形に寄せ、出だしに、くちびるをすぼめた「ふ」の短い空気の音を足しました。少し短めです。'+IN,'Noiz AI・柔らかい声（前回の音を加工）')
add('fuC',C3,'ふぅ　声を使わない版','人の声を使わず、空気の音だけを計算で作った「ふぅ」です。くちびるの「ふ」→「う」の口の形の息→すーっと消える、という形にしています。雑音は入りませんが、作りものっぽく聞こえるかもしれません。吸う息も同じ方法で、もっと小さく入れています。1周17秒、4周ぶん。','計算で作った音（どのサービスの声も使っていません）')
add('fuD',C3,'ふぅ　音読さん版','音読さんBetaのLenaに「声は出さず、息だけをそっと吐く。ほっと力がぬけた小さなため息のように」と指示して作った「ふぅ」です。出だしと消え方をやわらかくして小さくしました。'+IN,'音読さん Beta・Lena')
cats=[C1,C2,C3]
src=open('/home/claude/work/ono18/site/index.html').read()
lead='Noizの羊はやめて、音読さんBetaの声だけで羊を作りました。睡眠向けに落ち着いた声を3人選んだ20匹版と、女性12人ぶんの短い聞きくらべがあります。吐息の「ふぅ」は、「は」に聞こえる発音を直し、もっと儚くして、ごく小さな吸う息を足した版を4つ作りました。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>音読さんの羊（睡眠向けの声）・ふぅ</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck19'" in src;src=src.replace("'onocheck19'","'onocheck20'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
src=src.replace('（音読さんの羊・18匹・ふぅ）','（音読さんの羊・ふぅ）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),'items')
