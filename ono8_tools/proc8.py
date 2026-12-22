# 第8弾：オノマトペはうと◎の手順（間2秒・息-14dB・-26LUFS）。こっくりは「っ」で切れないよう語のつなぎを長めに見る
# 吐息はゼロ距離向けに低音を少し持ち上げ、-28LUFS
import sys,subprocess,glob,os
sys.path.insert(0,'/home/claude/work/ono3')
import gap2,breathsoft
orig=gap2.segs
def run(f,merge):
    gap2.segs=lambda x,sr,th=-45,merge_=None,minlen=.1,**kw: orig(x,sr,th,max(kw.get("merge",.2),merge),minlen);breathsoft.segs=gap2.segs
    k=os.path.basename(f)[:-4]
    if k.startswith('toiki'):
        r=gap2.build(f,f'out/{k}_g.wav',gap=2.5)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}_g.wav','-af','lowshelf=f=160:g=5,highshelf=f=9000:g=-2,loudnorm=I=-28:TP=-3:LRA=11','-ar','48000',f'out/{k}.wav'])
    else:
        r=gap2.build(f,f'out/{k}_g.wav',gap=2.0);breathsoft.soften(f'out/{k}_g.wav',f'out/{k}.wav')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-b:a','192k',f'out/{k}.mp3']);return k,r
import soundfile as sf
def choose(f):
    # 語の途中（っ・無声の子音）で切れないよう、語が長くなりすぎない範囲で一番大きなつなぎ幅を選ぶ
    x,sr=sf.read(f);x=x if x.ndim==1 else x.mean(1)
    for m in (.45,.35,.28,.2):
        if max((b-a)/sr for a,b in orig(x,sr,-45,m,.1))<=2.8:return m
    return .2
for f in sorted(glob.glob('raw/*.wav')):
    k=os.path.basename(f)[:-4]
    if k.startswith('tb'):continue
    m=choose(f);print(m,*run(f,m))
