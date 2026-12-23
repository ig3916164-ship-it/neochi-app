# 第22弾：12/22 22:59の感想を反映（残りのオノマトペ8語＋よし、よし）
#  ・語の中に小さな間（ワンクッション）を入れる／1回だけ言う／続けて言う、を混ぜる
#  ・息継ぎは今の大きさを上限に、ときどきもっと小さく（大きくはしない）
#  ・むにゃ・にゃん・す〜は息の割合が少ない回（声が少し入った回）を使う
import sys,json,re,shutil,random,subprocess,numpy as np,soundfile as sf,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
import fu
HERE='/home/claude/work/ono23';YB=bank(BANK_SRC);D=[];SR=48000
def add(k,cat,name,mood,orig,ok=False):
    shutil.copy(f'out/{k}.mp3',f'site/a/{k}.mp3');d=dict(id=k,cat=cat,name=name,mood=mood,orig=orig,len=round(sf.info(f'out/{k}.wav').duration),file=f'a/{k}.mp3')
    if ok:d['ok']=True
    D.append(d)
def fine(f,minlen=.25):
    x,sr=mono(f);assert sr==SR;return x,[u for u in segs(x,sr,-45,.12,.08) if (u[1]-u[0])/sr>=minlen]
def cut(x,a,b,tail=True,pre=.03,post=.1):
    seg=x[max(0,a-int(SR*pre)):min(len(x),b+int(SR*post))].copy();f=int(SR*.012);seg[:f]*=np.linspace(0,1,f)
    if tail:seg,_=trim_tail(seg,SR)
    else:f2=int(SR*.05);seg[-f2:]*=np.linspace(1,0,f2)
    return seg
def halves(seg):
    # 語のまん中（いちばん音が小さい所＝「て」「と」「ご」の直前の一瞬の無音）で2つに分ける
    w=int(SR*.02);e=np.convolve(seg**2,np.ones(w)/w,'same');n=len(seg);lo,hi=int(n*.32),int(n*.68);c=lo+int(np.argmin(e[lo:hi]));f=int(SR*.015)
    h1=seg[:c].copy();h2=seg[c:].copy();h1[-f:]*=np.linspace(1,0,f);h2[:f]*=np.linspace(0,1,f);return h1,h2
def join(a,b,d):return np.concatenate([a,np.zeros(int(SR*d)),b])
def cush(seg,d):return join(*halves(seg),d)
def single(seg):
    h,_=halves(seg);f=int(SR*.06);h=h.copy();h[-f:]*=np.linspace(1,0,f)**1.5;return h
def flt(seg,af):return fu.ff(seg,af) if af else seg
def build(k,phr,gaps,lufs=-26,seed=1,brk=None):
    # phr: 言う音のリスト。あいだに gaps 秒。次の語の直前にかすかな吸う息（大きさは今までを上限に、ときどき小さく）
    rnd=random.Random(seed);wr=np.sqrt(np.mean(np.concatenate(phr)**2));out=[np.zeros(int(SR*.6))];last=None;lv=[]
    n=len(phr)-1;small=[True]*max(1,round(n*.4))+[False]*(n-max(1,round(n*.4)));rnd.shuffle(small)   # 息継ぎの約4割を小さく（必ず混ざるように）
    for i,w in enumerate(phr):
        if i>0:
            g=gaps[(i-1)%len(gaps)];c=[j for j in range(len(YB)) if j!=last] or [0];last=rnd.choice(c)
            L=rnd.uniform(-34,-28.5) if small[i-1] else rnd.uniform(-26.5,-23.5);lv.append(round(L));br=YB[last][2]*wr*10**(L/20);tl=rnd.uniform(.25,.42)
            out+=[np.zeros(int(SR*max(.3,g-len(br)/SR-tl))),br,np.zeros(int(SR*tl))]
        out.append(w)
    out.append(np.zeros(int(SR*1.2)));y=np.concatenate(out);L0=pyln.Meter(SR).integrated_loudness(y);y*=10**((lufs-L0)/20);y*=min(1,.89/abs(y).max())
    sf.write(f'out/{k}.wav',y,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-b:a','192k',f'out/{k}.mp3'],check=True)
    print(k,len(phr),round(len(y)/SR,1),'息',lv);return round(len(y)/SR,1)

def span(x,a,b,post=.18):
    # 生成のままの区間（切れ目を入れない）。言い終わりは切らずに、自然に消えるところまで
    seg=x[max(0,a-int(SR*.03)):min(len(x),b+int(SR*post))].copy();f=int(SR*.012);seg[:f]*=np.linspace(0,1,f);g=int(SR*.08);seg[-g:]*=np.linspace(1,0,g);return seg
C1='作り直したオノマトペ';C2='とろ、とろ（声ちがい）';C3='にゃんにゃん（落ち着いた声）';C4='よし、よし'
OGW='Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.7';BR=' 息継ぎは、ときどき小さくしています。'
NOCUT='言い終わりを途中で切らないようにしました（前回は、言い終わりの息を短く切る処理が、語の最後の音まで削っていました）。'
# 1 むにゃ：声は前回1番のまま、最後の「にゃ」まで
x,U=fine('../ono22/raw/MU2_v1.wav',1.0);u=[flt(span(x,a,b,.22),'highshelf=f=5500:g=-4') for a,b in U[1:]]
build('munya',[u[0],u[1],u[2],u[1],u[0],u[2]],[3.4,3.8,3.3,4.2,3.5],lufs=-29,seed=3)
add('munya',C1,'むにゃ、むにゃ','声は前回1番と同じです。'+NOCUT+BR,OGW)
# 2 ふかぁふか：切らずに、続けて言った回
x,U=fine('raw/FK3_v2.wav',.9);u=[flt(span(x,a,b),'highshelf=f=5000:g=-3.5') for a,b in U];print('fuka',len(u))
build('fukafuka',[u[0],u[1],u[2],u[3],u[1],u[2]],[3.2,3.5,3.1,4.0,3.3],lufs=-27,seed=5)
add('fukafuka',C1,'ふかぁふか','「ふか」で切って間を入れるのをやめ、「ふかぁふか」と書いて、つながったまま言った回に替えました。私の側では切ったり間を足したりしていません。'+BR,OGW)
# 3 とろ、とろ（柔らかい声）：言い切る
x,U=fine('../ono21/raw/TR_v2.wav',.6);u=[span(x,a,b,.2) for a,b in U]
build('toroY',[cush(u[0],.26),cush(u[1],.3),cush(u[2],.24),cush(u[3],.32),cush(u[1],.26),cush(u[0],.3)],[3.2,3.5,3.0,4.1,3.3],seed=6)
add('toroY',C2,'とろ、とろ　柔らかい声（前回の声）','前回と同じ声・同じ間です。'+NOCUT+BR,OGW)
# 4 とろ、とろ（落ち着いた女性）：生成のままの「とろ、とろ」
x,U=fine('raw/TRo_v2.wav',.3);P=[(1,2),(3,4),(5,6),(10,11)];u=[span(x,U[i][0],U[j][1]) for i,j in P];print('toroO',[round(len(v)/SR,2) for v in u])
build('toroO',[u[0],u[1],u[2],u[3],u[1],u[0]],[3.2,3.5,3.0,4.1,3.3],seed=7)
add('toroO',C2,'とろ、とろ　落ち着いた女性','Noizの別の声「落ち着いた女性」です。「とろ、とろ」と書いて、声が自分で間をあけて言った回をそのまま使いました（私の側では切っていません）。'+BR,'Noiz AI・落ち着いた女性・ささやき・感情0.3・速さ0.7')
# 5 とろとろ（クリアな声）
x,U=fine('raw/TRc_v2.wav',.6);u=[span(x,a,b) for a,b in U];print('toroC',len(u))
build('toroC',[u[0],u[1],u[2],u[3],u[1],u[2]],[3.2,3.5,3.0,4.1,3.3],seed=8)
add('toroC',C2,'とろとろ　クリアな声（低めの声）','Noizの別の声「クリアな声」です。この声は「とろ、とろ」と書いても間をあけずに「とろとろ」と続けて言いました。生成のままです。'+BR,'Noiz AI・クリアな声・ささやき・感情0.3・速さ0.7')
# 6,7 にゃんにゃん：落ち着いた大人の声
x,U=fine('raw/NYo_v1.wav',.5);u=[span(x,a,b) for a,b in U];print('nyanO',len(u))
build('nyanO',[u[0],u[1],u[2],u[1],u[0]],[3.2,3.6,3.1,3.9],seed=9)
add('nyanO',C3,'にゃんにゃん　落ち着いた女性','かわいすぎないよう、声を「落ち着いた女性」に替えました。測った数字では、息の高い音も柔らかい声の回より少なめです。3回ぶんを並べかえて5回にしています。'+BR,'Noiz AI・落ち着いた女性・ささやき・感情0.3・速さ0.7')
x,U=fine('raw/NYc_v2.wav',.6);u=[span(x,a,b) for a,b in U];print('nyanC',len(u))
build('nyanC',[u[1],u[2],u[3],u[0],u[2]],[3.2,3.6,3.1,3.9],seed=10)
add('nyanC',C3,'にゃんにゃん　クリアな声（低めの声）','もうひとつの候補です。声が低めの「クリアな声」で作りました。'+BR,'Noiz AI・クリアな声・ささやき・感情0.3・速さ0.7')
# 8 こと：理想と言ってもらった2回目に近い、力の入っていない回だけ
x,U=fine('../ono21/raw/KU_v1.wav',.5);k=[span(x,a,b) for a,b in U[:8]]
build('koto',[k[0],k[1],k[4],k[5],k[1],join(k[4],k[5],.09),k[7],k[1],k[2]],[3.0,3.3,3.2,2.9,3.5,3.3,3.0,3.2],seed=8)
add('koto',C1,'こと、こと','理想と言ってもらった2回目の「こと」を測ると、ほかの回より声が小さく（約3〜7デシベル）、力が入っていない回でした。同じように小さく言えている回だけを選び、強めに言っていた回は外しました。2回目の「こと」そのものも3回入っています。'+BR,OGW)
# 9 ごし：声が裏返っていない回だけ
x,U=fine('../ono22/raw/GS2_v1.wav',.4);DE='highshelf=f=5000:g=-8';h=[flt(span(x,a,b,.1),DE) for a,b in U[:8]];p3=flt(span(x,U[4][0],U[5][1],.1),DE);p4=flt(span(x,U[6][0],U[7][1],.1),DE)
build('goshi',[p3,h[1],p4,join(h[4],h[5],.06),h[3],p3,h[7],p4],[3.0,2.6,3.3,3.1,2.8,3.6,3.0],seed=9)
add('goshi',C1,'ごし、ごし','前回の8つの「ごし」を調べると、1つ目と3つ目にだけ一瞬高い声が混ざっていました（裏返りの原因とみています）。その2つを外し、残りで組み直しました。「ごし、ごし」は生成のままの間で、私の側では切っていません。'+BR,OGW)
# 10 すぅ：息だけでも棒読みでもない、力の抜けた回
x,U=fine('raw/SU3_v1.wav',.6);sel=[i for i,(a,b) in enumerate(U) if wfeat(x[a:b],SR)[1]<=-14 and wfeat(x[a:b],SR)[0]<.5][1:8];u=[span(x,*U[i]) for i in sel];print('suu',sel)
build('suu',u,[2.6,3.0,2.5,3.2,2.7,3.0],lufs=-28,seed=11)
add('suu',C1,'すぅ、すぅ','「息混じり」という話し方を指定して作り直しました。息を吐くだけの回（シャーという音が強い回）と、地声の回は外し、そのあいだの回だけを選んでいます。「すぅ」を1つずつ、間は3秒弱です。'+BR,'Noiz AI・柔らかい声・息混じり・感情0.3・速さ0.7')
# 11 てく：切らない。「てくぅてく」と続けて言った回＋合格の「てくてく」＋もともと1回だけ言っている「てく」
x,U=fine('../ono21/raw/TK_v1.wav',.8);HS='highshelf=f=6000:g=-2';t=[flt(span(x,a,b),HS) for a,b in U]
x1,U1=fine('../ono21/raw/TK_v1.wav',.45);s=[flt(span(x1,a,b),HS) for a,b in U1[:3]];tr=fu.rms(np.concatenate(t));s=[v*min(2.0,tr/fu.rms(v))*.8 for v in s]
xa,Ua=fine('raw/TK3_v1.wav',1.5);xb,Ub=fine('raw/TK3_v2.wav',1.3);kk=[flt(span(xa,a,b),HS) for a,b in Ua]+[flt(span(xb,a,b),HS) for a,b in Ub if wfeat(xb[a:b],SR)[0]<.75];print('teku',len(t),len(s),len(kk))
kk=[v*tr/fu.rms(v) for v in kk]
build('teku',[t[0],kk[0],s[0],t[3],kk[1],t[1],s[1],kk[2%len(kk)]],[3.0,3.3,2.7,3.5,3.1,3.6,2.8],lufs=-29,seed=11)
add('teku',C1,'てくてく','「てく」で切って間を入れるのをやめました。「てくぅてく」と書いて、つながったまま言った回を新しく作り、合格の「てくてく」と交互に入れています。「てく」1回だけの所は、もともと1回だけ言っている回を使いました。音量は前回と同じく小さめです。'+BR,OGW)
# 12 よし：息の少ない回
x,U=fine('raw/YS3_v1.wav',.6);u=[span(x,U[0][0],U[1][1]),span(x,U[2][0],U[3][1]),span(x,*U[4]),span(x,*U[5])];print('yoshi',[round(len(v)/SR,2) for v in u])
build('yoshi',u,[3.0,3.4,2.9],lufs=-28,seed=12)
add('yoshi',C4,'よし、よし','感情の強さを0.5から、「こと」と同じ0.3に下げて作り直しました。測ると、シャーという息の音が前回より大幅に少なく（約15デシベル）、「こと」の2回目に近い数字の回です。高い音を下げる加工はしていません。'+BR,'Noiz AI・柔らかい声・ささやき・感情0.3・速さ0.6')
cats=[C1,C2,C3,C4]
src=open('/home/claude/work/ono22/site/index.html').read()
lead='「切れている」「言い切っていない」と言われた所は、私の側で切るのをやめ、つながったまま言った回に替えました。「こと」の2回目を理想の基準にして、力が入っていない回・息の少ない回を選び直しています。とろ・にゃんにゃんは別の声の候補もあります。音は私には聞こえないので、聞いて確かめてください。◎○△×とメモをつけて「結果をコピー」で送ってください。'
src=re.sub(r'<h1>.*?</h1><p class="lead">.*?</p>',f'<h1>オノマトペの作り直し（2回目）</h1><p class="lead">{lead}</p>',src,flags=re.S)
src=re.sub(r'const D=\[.*?\];','const D='+json.dumps(D,ensure_ascii=False)+';',src,flags=re.S)
assert "'onocheck23'" in src;src=src.replace("'onocheck23'","'onocheck24'")
i=src.index("document.getElementById('list').innerHTML=");j=src.index(".map(c=>[c,c])",i)
src=src[:i]+"document.getElementById('list').innerHTML="+json.dumps(cats,ensure_ascii=False)+src[j:]
assert '（8語の作り直し）' in src;src=src.replace('（8語の作り直し）','（作り直し2回目）')
open('site/index.html','w').write(src)
open('files.json','w').write(json.dumps([{'as':'index.html','path':HERE+'/site/index.html'}]+[{'as':x['file'],'path':HERE+'/site/'+x['file']} for x in D]))
print(len(D),'items',[(x['id'],x['len']) for x in D])
