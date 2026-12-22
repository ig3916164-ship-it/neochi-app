# 第27弾：アプリに入れる音の用意（12/23朝の依頼）
#  ・羊500匹（Ellis）：1匹ずつの部品にして10匹ごとのファイル50本＋位置の表。アプリ側で間（1〜10秒）と息遣いの有無を変えられるようにする
#  ・合格したオノマトペ14語：アプリ用のファイルにする（長さが短いものは同じ声の同じ回で40〜50秒に）
import sys,json,os,subprocess,shutil,numpy as np,soundfile as sf,scipy.signal as ss,pyloudnorm as pyln;sys.path.insert(0,'.')
from build26 import *
APP='/home/claude/neochi-app/www/snd';W='/home/claude/work'
def enc(wav,dst,br='96k'):
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',wav,'-ac','1','-ar','48000','-c:a','aac','-b:a',br,'-movflags','+faststart',dst],check=True)
def norm_to(src,dst,lufs=-28.0):
    y,sr=sf.read(src);assert sr==SR and y.ndim==1;y=y*10**((lufs-pyln.Meter(SR).integrated_loudness(y))/20);y*=min(1,.89/abs(y).max());sf.write('out/_t.wav',y,SR,subtype='PCM_16');enc('out/_t.wav',dst);return round(len(y)/SR,1)
R={}
# ---------- オノマトペ ----------
if 'ono' in sys.argv:
    ONO={'v_toron':W+'/ono16/out/A_toron_long.wav','v_suyasuya':W+'/ono16/out/F_Dsuya.wav','v_utouto':W+'/ono16/out/F_uto.wav','v_kokkuri':W+'/ono16/out/F_kokkuri.wav','v_pukapuka':W+'/ono16/out/F_puka.wav','v_mochimochi':W+'/ono16/out/F_mochi.wav','v_pokapoka':W+'/ono16/out/F_poka.wav','v_kochokocho':W+'/ono16/out/F_kocho.wav','v_kotokoto':W+'/ono24/out/koto_long.wav','v_tekuteku':W+'/ono26/out/teku_mix.wav'}
    # むにゃ：合格の3回（MU2_v1の2〜4回目）で約45秒に
    x,U=fine(W+'/ono22/raw/MU2_v1.wav',.8);assert len(U)==4;u=[flt(span(x,a,b,.22),MU) for a,b in U[1:4]]
    build3('v_munya',[u[0],u[1],u[2],u[1],u[0],u[2],u[0],u[1],u[2],u[1]],[3.4,4.1,3.0,3.8,4.4,3.2,3.9,2.9,4.2],seed=51);ONO['v_munya']='out/v_munya.wav'
    # ふか：夜凪 栞 クリア（自分の声）の4回で約50秒に
    x,U=fine(W+'/ono25/raw/FKy_v1.wav',.25);ix=[i for i,(a,b) in enumerate(U) if (b-a)/SR>=1.3];u=[flt(span(x,U[i][0],U[i][1]),MU) for i in ix];print('fukaN takes',len(u))
    o=[0,1,2,1,0,2,1,0,2,1] if len(u)==3 else [0,1,2,3,1,0,2,3,0,1]
    build3('v_fukafuka',[u[i] for i in o],[3.3,4.2,2.9,3.8,4.5,3.1,3.9,3.0,4.1],seed=52);ONO['v_fukafuka']='out/v_fukafuka.wav'
    # よし：癒し手の4回で約45秒に
    x,U=fine(W+'/ono26/raw/YSi_v1.wav',.8);u=[deess(flt(span(x,a,b),MU),maxcut=9) for a,b in U];assert len(u)==4
    build3('v_yoshiyoshi',[u[1],u[2],u[3],u[0],u[2],u[1],u[3],u[0],u[2],u[1]],[3.5,3.1,4.2,3.3,3.9,2.9,4.4,3.2,3.8],seed=53);ONO['v_yoshiyoshi']='out/v_yoshiyoshi.wav'
    # にゃん、にゃん：癒し手の3回で約45秒に
    x,U=fine(W+'/ono26/raw/NCi_v2.wav',.2);P=[(1,2),(3,4),(5,6)];u=[flt(span(x,U[i][0],U[j][1],.25),MU) for i,j in P]
    build3('v_nyannyan',[u[0],u[1],u[2],u[1],u[0],u[2],u[0],u[1],u[2]],[3.5,3.1,4.2,3.3,3.9,2.9,4.3,3.4],seed=54);ONO['v_nyannyan']='out/v_nyannyan.wav'
    for k,src in ONO.items():R[k]=norm_to(src,f'{APP}/o2_{k[2:]}.m4a')
    print('ono',R);json.dump(R,open('out/ono.json','w'))
# ---------- 羊 ----------
if 'sheep' in sys.argv:
    def load48(f):
        x,sr=mono(f)
        if sr!=SR:x=ss.resample_poly(x,SR,sr)
        return x
    units=[]
    for c in range(100):
        x=load48(f'{W}/sheep500/raw/e{c:03d}.wav');S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35]
        gaps=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];order=sorted(range(len(gaps)),key=lambda j:-gaps[j]);cut=sorted(order[:4])
        b=[0]+[j+1 for j in cut]+[len(S)];U=[(S[b[j]][0],S[b[j+1]-1][1]) for j in range(len(b)-1)]
        segu=[cutw(x,SR,a,e,tail=False) for a,e in U];units.append((segu,rmsdb(np.concatenate(segu))))
    tl=np.median([lv for _,lv in units]);allu=[u*10**((tl-lv)/20) for segu,lv in units for u in segu];assert len(allu)==500
    def asm(us):
        out=[np.zeros(int(SR*.6))]
        for i,u in enumerate(us):
            if i>0:out.append(np.zeros(int(SR*4.0)))
            out.append(u)
        return np.concatenate(out+[np.zeros(int(SR*1.5))])
    g=10**((-26-pyln.Meter(SR).integrated_loudness(asm(allu[:100])))/20);g*=min(1,.89/(max(abs(u).max() for u in allu)*g));allu=[u*g for u in allu]
    os.makedirs(APP+'/sheepE',exist_ok=True);IDX=[];PAD=.4;LEAD=.2
    for c in range(50):
        out=[np.zeros(int(SR*LEAD))];t=LEAD
        for u in allu[c*10:(c+1)*10]:
            IDX.append([round(t,3),round(len(u)/SR,3)]);out+=[u,np.zeros(int(SR*PAD))];t+=len(u)/SR+PAD
        sf.write('out/_c.wav',np.concatenate(out),SR,subtype='PCM_16');enc('out/_c.wav',f'{APP}/sheepE/c{c:02d}.m4a','64k')
    vr=np.sqrt(np.mean(np.concatenate(allu)**2))
    # 息継ぎ（かすかな吸う息）5つ：声の大きさより26dB小さくしておく（アプリ側で±の揺らぎをつける）
    BR=[]
    for j in range(min(5,len(YB))):
        b=YB[j][2].astype(float);b=b/np.sqrt(np.mean(b**2))*vr*10**(-26/20);sf.write('out/_b.wav',np.concatenate([np.zeros(int(SR*.05)),b,np.zeros(int(SR*.1))]),SR,subtype='PCM_16');enc('out/_b.wav',f'{APP}/sheepE/br{j}.m4a','64k');BR.append(round(len(b)/SR+.15,2))
    tot=sum(d for _,d in IDX);json.dump(dict(idx=IDX,br=BR,speech=round(tot,1)),open('out/sheep.json','w'))
    print('sheep units',len(IDX),'声の合計 %.1f分'%(tot/60),'息',BR,'size',sum(os.path.getsize(f'{APP}/sheepE/'+f) for f in os.listdir(APP+'/sheepE'))//1024,'KB')
    # 1〜500を1本にしたもの（間4秒）も作っておく
    y=asm(allu);sf.write('out/sheep_1_500.wav',y,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i','out/sheep_1_500.wav','-ac','1','-b:a','48k','out/sheep_1_500.mp3'],check=True);print('1本 %.1f分'%(len(y)/SR/60),os.path.getsize('out/sheep_1_500.mp3')//1024,'KB')
