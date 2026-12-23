# 羊500匹の声ちがい（Kai・Luna・Hugo・Hope）：Ellisと同じ手順で部品にする
import sys,json,os,struct,re,subprocess,numpy as np,soundfile as sf,scipy.signal as ss,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
SR=48000;APP='/home/claude/neochi-app/www/snd'
def enc(wav,dst,br='64k'):subprocess.run(['ffmpeg','-loglevel','error','-y','-i',wav,'-ac','1','-ar','48000','-c:a','aac','-b:a',br,'-movflags','+faststart',dst],check=True)
def load48(f):
    x,sr=mono(f)
    if sr!=SR:x=ss.resample_poly(x,SR,sr)
    return x
def unpack(v,p=None):
    os.makedirs(f'raw_{v}',exist_ok=True);d=open(p or f'/mnt/user-data/uploads/Downloads/ondoku_{v}500.bin','rb').read();i=0;n=0
    while i<len(d):
        k=d[i:i+24].rstrip(b'\0').decode();i+=24;L=struct.unpack('<I',d[i:i+4])[0];i+=4;assert re.fullmatch(r'[a-zA-Z]+_\d{3}',k);vv=re.sub('[ABS]$','',k.split('_')[0]);os.makedirs(f'raw_{vv}',exist_ok=True);open(f'raw_{vv}/{k}.wav','wb').write(d[i:i+L]);i+=L;n+=1
    return n
def build(v,D):
    units=[];bad=[];used=[]
    def split(x):
        r=split1(x,False)
        return r if r[1] else (lambda r2:r2 if r2[1] else r)(split1(x,True))
    def split1(x,mg):
        # 切り方の候補：①「羊が」「N匹」が交互に10かたまりになる切り方 ②いちばん大きい間4つ。5匹とも「羊が」（0.5〜1.4秒）で始まり、声の長さがそろう方をえらぶ
        S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35]
        # ごく短い音（0.25秒未満の息や口の音）は、前の音にくっつけて考える（先頭にあるときは次の音に）
        M=[]
        for j,u in enumerate(S):
            if (u[1]-u[0])/SR<.25 and M:M[-1]=(M[-1][0],u[1])
            else:M.append(u)
        if len(M)>1 and (M[0][1]-M[0][0])/SR<.25:M=[(M[0][0],M[1][1])]+M[2:]
        if mg:S=M
        gaps=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];cands=[]
        for thr in (.45,.4,.5,.36,.55,.6,.32,.66):
            ph=[[0]]
            for j,g in enumerate(gaps):
                if g<thr:ph[-1].append(j+1)
                else:ph.append([j+1])
            if len(ph)==10:cands.append([ph[i][0]-1 for i in (2,4,6,8)])
        if len(gaps)>=4:cands.append(sorted(sorted(range(len(gaps)),key=lambda j:-gaps[j])[:4]))
        best=None
        for cut in cands:
            bb=[0]+[j+1 for j in cut]+[len(S)];vd=[(e-a)/SR for a,e in S];ul=[sum(vd[bb[j]:bb[j+1]]) for j in range(5)];hd=[vd[bb[j]] for j in range(5)];m=sorted(ul[:4])[1]
            ok=all(.5<=h<=1.8 for h in hd) and all(m*.7<=u<=m*1.4 for u in ul[:4]) and m*.3<=ul[4]<=m*1.4 and min(gaps[j] for j in cut)>=.5
            sc=(0 if ok else 1,-min(gaps[j] for j in cut))
            if best is None or sc<best[0]:best=(sc,cut,ok)
        if best is None:return None,False,S
        return best[1],best[2],S
    def split_n(x,n):
        S=[u for u in segs(x,SR,-45,.15,.08)];S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35];gaps=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)]
        cut=sorted(sorted(range(len(gaps)),key=lambda j:-gaps[j])[:n-1]);bb=[0]+[j+1 for j in cut]+[len(S)];return [cutw(x,SR,S[bb[j]][0],S[bb[j+1]-1][1],tail=False) for j in range(n)]
    for c in range(100):
        key=f'{v}_{c:03d}';pick=None
        fs=[f'raw_{v}/{v}S_{n:03d}.wav' for n in range(5*c+1,5*c+6)]
        if all(os.path.exists(f) for f in fs):   # 1匹ずつ作り直した回
            segu=[]
            for f in fs:
                x1=load48(f);S1=segs(x1,SR,-45,.15,.08);segu.append(cutw(x1,SR,S1[0][0],S1[-1][1],tail=False))
            units.append((segu,rmsdb(np.concatenate(segu)),0));used.append(c);print('  1匹ずつ作り直した回',key,[round(len(u)/SR,1) for u in segu]);continue
        fa,fb=f'raw_{v}/{v}A_{c:03d}.wav',f'raw_{v}/{v}B_{c:03d}.wav'
        if os.path.exists(fa) and os.path.exists(fb):   # 文を3匹＋2匹に分けて作り直した回
            xa,xb=load48(fa),load48(fb);segu=split_n(xa,3)+split_n(xb,2);units.append((segu,rmsdb(np.concatenate(segu)),round((len(xa)+len(xb))/SR,1)));used.append(c);print('  分けて作り直した回',key,[round(len(u)/SR,1) for u in segu]);continue
        for f in (f'raw_{v}/{key}.wav',f'raw_{v}/redo/{key}.wav',f'raw_{v}/redo2/{key}.wav'):
            if not os.path.exists(f):continue
            x=load48(f);cut,ok,S=split(x)
            if pick is None or (ok and not pick[2]):pick=(x,cut,ok,S,f)
            if ok:break
        x,cut,ok,S,f=pick
        if not ok:bad.append(c)
        if 'redo' in f:used.append(c)
        if cut is None:cut=list(range(min(4,len(S)-1)))
        b=[0]+[j+1 for j in cut]+[len(S)];U=[(S[b[j]][0],S[b[j+1]-1][1]) for j in range(len(b)-1)]
        segu=[cutw(x,SR,a,e,tail=False) for a,e in U];units.append((segu,rmsdb(np.concatenate(segu)),round(len(x)/SR,1)))
    tl=np.median([lv for _,lv,_ in units]);allu=[u*10**((tl-lv)/20) for segu,lv,_ in units for u in segu]
    ud=[len(u)/SR for u in allu];print(v,'units',len(allu),'確かめられなかった回',bad,'作り直しを使った回',used,'1匹の長さ 最短/中央/最長',round(min(ud),2),round(float(np.median(ud)),2),round(max(ud),2),'生成の長さ最大',max(d for _,_,d in units))
    if len(allu)!=500:return None
    def asm(us):
        out=[np.zeros(int(SR*.6))]
        for i,u in enumerate(us):
            if i>0:out.append(np.zeros(int(SR*4.0)))
            out.append(u)
        return np.concatenate(out+[np.zeros(int(SR*1.5))])
    g=10**((-26-pyln.Meter(SR).integrated_loudness(asm(allu[:100])))/20);g*=min(1,.89/(max(abs(u).max() for u in allu)*g));allu=[u*g for u in allu]
    os.makedirs(f'{APP}/sheep{D}',exist_ok=True);IDX=[];PAD=.4;LEAD=.2
    for c in range(50):
        out=[np.zeros(int(SR*LEAD))];t=LEAD
        for u in allu[c*10:(c+1)*10]:
            IDX.append([round(t,3),round(len(u)/SR,3)]);out+=[u,np.zeros(int(SR*PAD))];t+=len(u)/SR+PAD
        sf.write('out/_c.wav',np.concatenate(out),SR,subtype='PCM_16');enc('out/_c.wav',f'{APP}/sheep{D}/c{c:02d}.m4a')
    json.dump(dict(idx=IDX,bad=bad,ud=[round(x,2) for x in ud]),open(f'out/sheep_{v}.json','w'))
    # 聞いて確かめる用：1〜10匹（間4秒）
    sf.write(f'out/{v}_1_10.wav',asm(allu[:10]),SR,subtype='PCM_16')
    return sum(d for _,d in IDX)/60
if len(sys.argv)>2 and sys.argv[1]=='unpack':print('unpack',unpack('x',sys.argv[2]));sys.exit()
for v,D in [x for x in (('kai','K'),('luna','L'),('hugo','G'),('hope','P'),('chloe','C')) if len(sys.argv)<2 or x[0] in sys.argv[1:]]:
    if not os.path.isdir(f'raw_{v}') or len(os.listdir(f'raw_{v}'))<100:print(v,'unpack',unpack(v))
    r=build(v,D);print(v,'声の合計 %.1f分'%r if r else 'NG')
