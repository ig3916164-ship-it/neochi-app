# 羊500匹（音読さんBeta・Ellis・声色値1118064403・5匹ずつ100回）を切り分けて、間4秒でつなぐ
import struct,sys,json,subprocess,numpy as np,soundfile as sf,scipy.signal as ss,pyloudnorm as pyln;sys.path.insert(0,'.')
from proc10 import *
SR=48000
for p in (1,2,3,4):
    d=open(f'/mnt/user-data/uploads/Downloads/ondoku_e500_{p}.bin','rb').read();i=0
    while i<len(d):
        k=d[i:i+24].rstrip(b'\0').decode();i+=24;L=struct.unpack('<I',d[i:i+4])[0];i+=4;open(f'raw/{k}.wav','wb').write(d[i:i+L]);i+=L
def load48(f):
    x,sr=mono(f)
    if sr!=SR:x=ss.resample_poly(x,SR,sr)
    return x
units=[];bad=[];info=[]
for c in range(100):
    x=load48(f'raw/e{c:03d}.wav');S=[u for u in segs(x,SR,-45,.15,.08)]
    S=[u for u in S if (u[1]-u[0])/SR>=.12 or rmsdb(x[u[0]:u[1]])>-35]
    gaps=[(S[j+1][0]-S[j][1])/SR for j in range(len(S)-1)];order=sorted(range(len(gaps)),key=lambda j:-gaps[j])
    if len(gaps)<4:bad.append((c,'区切りが足りない',len(S)));cut=sorted(order)
    else:
        cut=sorted(order[:4]);g4=gaps[order[3]];g5=gaps[order[4]] if len(gaps)>4 else 0
        if g4<.45 or (g5>0 and g4<g5*1.35):bad.append((c,'区切りがあいまい',round(g4,2),round(g5,2)))
    b=[0]+[j+1 for j in cut]+[len(S)];U=[(S[b[j]][0],S[b[j+1]-1][1]) for j in range(len(b)-1)]
    segu=[cutw(x,SR,a,e,tail=False) for a,e in U];lv=rmsdb(np.concatenate(segu));info.append((c,round(len(x)/SR,1),[round((e-a)/SR,1) for a,e in U],round(lv,1)))
    units.append((segu,lv))
tl=np.median([lv for _,lv in units])
allu=[u*10**((tl-lv)/20) for segu,lv in units for u in segu]
print('units',len(allu),'bad',bad)
dur=[i[1] for i in info];print('chunk sec min/med/max',min(dur),np.median(dur),max(dur))
ud=[len(u)/SR for u in allu];print('unit sec',round(min(ud),2),round(float(np.median(ud)),2),round(max(ud),2),'short<1.2:',[i+1 for i,v in enumerate(ud) if v<1.2][:30],'long>6:',[i+1 for i,v in enumerate(ud) if v>6][:30])
json.dump(dict(info=info,bad=bad,ud=[round(v,2) for v in ud]),open('out/info.json','w'),ensure_ascii=False)
# 全体の音量を1つのゲインでそろえる（100匹ごとに分けても大きさが変わらないように）
def asm(us):
    out=[np.zeros(int(SR*.6))]
    for i,u in enumerate(us):
        if i>0:out.append(np.zeros(int(SR*4.0)))
        out.append(u)
    out.append(np.zeros(int(SR*1.5)));return np.concatenate(out)
probe=asm(allu[:100]);g=10**((-26-pyln.Meter(SR).integrated_loudness(probe))/20)
pk=max(abs(u).max() for u in allu)*g;g*=min(1,.89/pk)
for p in range(5):
    y=asm(allu[p*100:(p+1)*100])*g;f=f'out/E_{p*100+1:03d}_{(p+1)*100:03d}'
    sf.write(f+'.wav',y,SR,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f+'.wav','-ac','1','-b:a','96k',f+'.mp3'],check=True)
    print(f,round(len(y)/SR/60,1),'分')
