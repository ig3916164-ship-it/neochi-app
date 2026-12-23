# 第18弾の◎（40音）を、アプリ用の FLAC に（R2 に上げる名前 n18_*.flac）
import re,json,os,subprocess,sys,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/work/b18')
L=open('/mnt/user-data/uploads/b5fc8fec-attachment.txt').read().splitlines()[1:]
W='/home/claude/work/b18/wav/';F='/home/claude/work/b18/flac/';os.makedirs(F,exist_ok=True)
first={'465262':'ホタルの川辺','672330':'草原を渡る風','558215':'雪の森を歩く','844504':'ネコの寝息','234552':'鍋のことこと','551997':'サクサク食べる','180475':'ポテチを食べる','446748':'チョコを食べる','619900':'ゼロ距離の吐息'}
# 1〜25番の◎は、もとの録音から作り直す（fsproc2 と同じ手順。ネコの寝息と吐息は雑音を下げる）
src=open('/home/claude/work/b18/fsproc2.py').read()
ns={};exec(src[:src.index('meta=[]')].replace("from picks2 import P",""),ns)
for fid in first:
    out=W+f'b18_fs{fid}.wav'
    if os.path.exists(out):continue
    import glob;f=glob.glob(f'/mnt/user-data/uploads/Downloads/{fid}__*')[0]
    if fid in('844504','619900'):
        tmp=f'/tmp/dn_{fid}.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af','afftdn=nr=14:nf=-50,highpass=f=40','-ar','48000',tmp],check=True);f=tmp
    x=ns['load'](f);SR=48000;dur=len(x)/SR;a=int(min(1.0,dur*.05)*SR);x=x[a:len(x)-a]
    if len(x)>100*SR:x=x[:100*SR]
    xf=2*SR
    while len(x)<62*SR:
        r=np.linspace(0,1,xf)[:,None];y=x.copy();x=np.concatenate([y[:-xf],y[-xf:]*np.sqrt(1-r)+y[:xf]*np.sqrt(r),y[xf:]])
    r=np.linspace(0,1,xf)[:,None];x=np.concatenate([x[:xf]*np.sqrt(r)+x[-xf:]*np.sqrt(1-r),x[xf:-xf]])
    Lu=ns['meter'].integrated_loudness(x);x=x*10**((-27-Lu)/20);pk=np.abs(x).max()
    if pk>.89:x*=.89/pk
    sf.write(out,x.astype(np.float32),SR,subtype='PCM_24');print('made',fid)
K={'サーッ':'saa','ザー':'za','シャリシャリ':'sh','ゴーッ':'goo','ブーン':'boon','キーン':'kiin'}
res=[]
for l in L:
    m=re.match(r'(\d+)．(\S+) (.+?)（(b18_\w+)）: (\S)(.*)',l)
    if not m or m.group(5)!='◎':continue
    name,fn,rest=m.group(3),m.group(4),m.group(6)
    g=re.search(r'音量 ([+-]\d+)dB',rest);aj={}
    if g:aj['g']=int(g.group(1))
    for k,v in re.findall(r'(サーッ|ザー|シャリシャリ|ゴーッ|ブーン|キーン)(\d+)',rest):aj[K[k]]=int(v)
    sec=m.group(2).split('・')[0]
    nid='n18_'+fn[4:]
    subprocess.run(['ffmpeg','-v','error','-y','-i',W+fn+'.wav','-c:a','flac','-sample_fmt','s16',F+nid+'.flac'],check=True)
    res.append(dict(id=nid,n=name,sec0=sec,src=fn,aj=aj,note=rest.strip(),size=os.path.getsize(F+nid+'.flac')))
json.dump(res,open('/home/claude/work/b18/fin18.json','w'),ensure_ascii=False,indent=0)
print(len(res),sum(r['size'] for r in res)/1e6,'MB')
