# 吐息「ふぅ」：発音を「は」→「ふ」に寄せる、もっと儚く、吐く前にごく小さな吸う息を入れる
import sys,subprocess,random,numpy as np,soundfile as sf,scipy.signal as ss,pyloudnorm as pyln
sys.path.insert(0,'.')
from proc10 import mono,units_m,bank,BANK_SRC
SR=48000
def ff(x,af):
    sf.write('/tmp/f_in.wav',x,SR);subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/f_in.wav','-af',af,'-ar',str(SR),'/tmp/f_out.wav'],check=True);return sf.read('/tmp/f_out.wav')[0]
def rms(v):return np.sqrt((v**2).mean()+1e-12)
def env(n,att,dec_from,power=1.6):
    e=np.ones(n);a=int(SR*att);e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2;d=int(n*dec_from);e[d:]*=np.linspace(1,0,n-d)**power;return e
def bp(x,f,q,g=1.0):
    b,a=ss.iirpeak(f,q,fs=SR);return ss.lfilter(b,a,x)*g
def puff(rnd,dur=.13):
    # くちびるをすぼめて出る「ふ」の出だし：低めでこもった短い空気の音
    n=int(SR*dur);w=rnd.standard_normal(n);b,a=ss.butter(2,[180,1100],'band',fs=SR);v=ss.lfilter(b,a,w);v*=np.hanning(n*2)[:n]**.7*np.linspace(1,.2,n);return v/rms(v)
def synth_fu(rnd,dur=2.1):
    # 声を使わず、空気の音だけで作った「ふぅ」：出だしのくちびるの音 → 「う」の口の形の息 → すーっと消える
    n=int(SR*dur);w=rnd.standard_normal(n);b,a=ss.butter(1,600,'low',fs=SR);src=ss.lfilter(b,a,w)+.12*w
    v1=bp(src,340,3.5)+bp(src,1250,5,.42)+bp(src,2450,6,.10)
    v2=bp(src,300,3.5)+bp(src,1100,5,.30)+bp(src,2300,6,.06)
    k=np.linspace(0,1,n)**.8;v=v1*(1-k)+v2*k
    fl=1+.10*ss.lfilter(*ss.butter(1,3,'low',fs=SR),rnd.standard_normal(n))*30   # ごくゆっくりした強さのゆらぎ
    v*=np.clip(fl,.75,1.25);v*=env(n,.22,.22,1.9);v/=rms(v[:int(n*.5)])
    p=puff(rnd);v[:len(p)]+=p*.55*np.linspace(1,0,len(p));return v
def synth_in(rnd,dur=1.5):
    # 吸う息：吐く息より明るくて細い音。だんだん大きくなって、すっと止まる
    n=int(SR*dur);w=rnd.standard_normal(n);b,a=ss.butter(1,[500,5000],'band',fs=SR);src=ss.lfilter(b,a,w)
    v=bp(src,650,3)+bp(src,1700,4,.7)+bp(src,2900,5,.35)
    e=np.linspace(0,1,n)**1.4;f=int(SR*.28);e[-f:]*=np.linspace(1,0,f)**1.2;v*=e;return v/rms(v[int(n*.5):])
def to_fu(seg,strong):
    # 「は」に聞こえる原因＝700〜1800Hzが強い（口が開いた音）。そこを下げ、300〜400Hz（口をすぼめた「う」）を持ち上げる
    if strong:af='equalizer=f=350:t=q:w=1.3:g=12,equalizer=f=780:t=q:w=1.1:g=-15,equalizer=f=1450:t=q:w=1.2:g=-9,lowpass=f=2800,lowpass=f=2800,highpass=f=130'
    else:af='equalizer=f=350:t=q:w=1.3:g=8,equalizer=f=780:t=q:w=1.1:g=-10,equalizer=f=1450:t=q:w=1.2:g=-5,lowpass=f=3400,lowpass=f=3400,highpass=f=130'
    return ff(seg,af)
def cycle(exh,inh,in_db,cyc=17.0,n=4):
    out=[np.zeros(int(SR*1.0))]
    for i in range(n):
        e=exh[i%len(exh)];b=inh[i%len(inh)]*rms(e[:len(e)//2])*10**(in_db/20)
        if i>0:out.append(np.zeros(max(0,int(SR*(cyc-len(e)/SR-len(b)/SR-.45)))))
        out+=[b,np.zeros(int(SR*.45)),e]
    out.append(np.zeros(int(SR*3)));return np.concatenate(out)
def fin(y,dst,lufs):
    L=pyln.Meter(SR).integrated_loudness(y);y=y*10**((lufs-L)/20);sf.write(dst+'.wav',y,SR,subtype='PCM_16')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'],check=True);return round(len(y)/SR,1),round(20*np.log10(np.abs(y).max()+1e-9),1)
def src_units(f,n=4):
    x,sr=mono(f);assert sr==SR;U=[u for u in units_m(x,sr,.2,minlvl=6) if (u[1]-u[0])/sr>=.5][:n]
    return [x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.15))].copy() for a,b in U]
def bank_in(rnd,B,stretch=1.8):
    v=B[rnd.randrange(len(B))][2];v=ff(v,f'atempo={1/stretch:.3f},lowpass=f=4500,highpass=f=200');f=int(SR*.12);v[:f]*=np.linspace(0,1,f)**1.5;g=int(SR*.2);v[-g:]*=np.linspace(1,0,g);return v/rms(v)
if __name__=='__main__':
    B=bank(BANK_SRC);R={}
    S=src_units('../ono17/raw/F_yawa_w_v1.wav')
    for k,strong,dec,lufs in (('fuA',False,.30,-37),('fuB',True,.25,-38)):
        rnd=random.Random(3 if strong else 1);g=np.random.default_rng(5);E=[]
        for s in S:
            v=to_fu(s,strong);v=v[:int(len(v)*(.9 if strong else 1))];v*=env(len(v),.26,dec,1.8)
            if strong:
                p=puff(g)*rms(v[:len(v)//2])*.8;v[:len(p)]+=p*np.linspace(1,0,len(p))
            E.append(v)
        I=[bank_in(rnd,B) for _ in range(4)]
        R[k]=fin(cycle(E,I,-15),f'out/{k}',lufs)
    g=np.random.default_rng(11);E=[synth_fu(g,d) for d in (2.1,1.9,2.2,2.0)];I=[synth_in(g,d) for d in (1.5,1.4,1.6,1.5)]
    R['fuC']=fin(cycle(E,I,-17),'out/fuC',-37)
    print(R)
