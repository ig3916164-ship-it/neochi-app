# 第9弾：語のあとに必ず小さな息継ぎ（生成に息が無いすき間には、同じ声系統の自然な息を「かすかに」足す）
# 手順：語を切り出す→間を約2秒→自然な息は-14dB→息の無いすき間に息バンクから1つ（語の音量-22〜-27dB）→-26LUFS
import sys,subprocess,glob,os,random,soundfile as sf,numpy as np,pyloudnorm as pyln
sys.path.insert(0,'/home/claude/work/ono3');from gap2 import segs
def mono(f):
    x,sr=sf.read(f);return (x if x.ndim==1 else x.mean(1)),sr
def rmsdb(v):return 20*np.log10(np.sqrt((v**2).mean())+1e-9)
def voiced(v,sr):
    N=int(sr*.04);best=0
    for i in range(0,max(1,len(v)-N),N//2):
        w=v[i:i+N]
        if len(w)<N:break
        w=w*np.hanning(N);ac=np.correlate(w,w,'full')[N-1:]
        if ac[0]<=0:continue
        ac=ac/ac[0];best=max(best,ac[int(sr/400):int(sr/80)].max())
    return best
def bank(files):
    B=[]
    for f in files:
        x,sr=mono(f);S=segs(x,sr,th=-50,merge=.12,minlen=.08);lv=[rmsdb(x[a:b]) for a,b in S]
        med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>.7] or lv)
        for (a,b),l in zip(S,lv):
            d=(b-a)/sr
            if .3<=d<=.75 and med-14<l<med-3 and a/sr>1 and voiced(x[a:b],sr)<.65:
                v=x[max(0,a-int(sr*.03)):b+int(sr*.05)].copy();f_=int(sr*.04);v[:f_]*=np.linspace(0,1,f_);v[-f_:]*=np.linspace(1,0,f_);B.append((os.path.basename(f),round(a/sr,1),v/np.sqrt((v**2).mean())))
    return B
def choose(x,sr):
    for m in (.45,.35,.28,.2):
        if max((b-a)/sr for a,b in segs(x,sr,-45,m,.1))<=2.8:return m
    return .2
def build(src,dst,B,gap=2.0,seed=0,maxwords=7,skip_first=False,head_dip=True):
    rnd=random.Random(seed);x,sr=mono(src);m=choose(x,sr);S=segs(x,sr,-45,m,.1);lv=[rmsdb(x[a:b]) for a,b in S]
    med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.7] or lv)
    U=[];pend=None
    for (a,b),l in zip(S,lv):
        if (b-a)/sr<.75 and l<med-4: pend=(a,b);continue
        U.append(dict(b=pend,w=(a,b)));pend=None
    if skip_first:U=U[1:]
    U=U[:maxwords];wr=np.sqrt(np.mean(np.concatenate([x[a:b] for a,b in [u['w'] for u in U]])**2))
    out=[np.zeros(int(sr*.6))];nat=add=head=0;last=None
    for i,u in enumerate(U):
        wa,wb=max(0,u['w'][0]-int(sr*.04)),min(len(x),u['w'][1]+int(sr*.12))
        seg=x[wa:wb].copy()
        # 語の頭にくっついた吸う息も-14dB（合格した作り方と同じ）
        w_=int(sr*.02);e=20*np.log10(np.sqrt(np.convolve(seg**2,np.ones(w_)/w_,'same'))+1e-9);core=np.where(e>np.percentile(e,90)-8)[0]
        if head_dip and len(core) and .15<core[0]/sr<.9:
            on=core[0]-int(sr*.03);r=int(sr*.03);A=10**(-14/20);seg[:on]*=A;seg[on:on+r]*=np.linspace(A,1,r);head+=1
        f=int(sr*.01);seg[:f]*=np.linspace(0,1,f);f2=int(sr*.05);seg[-f2:]*=np.linspace(1,0,f2)
        if i>0:
            g=gap+rnd.uniform(-.15,.35)
            if u['b']:
                ba,bb=u['b'];br=x[max(0,ba-int(sr*.03)):bb+int(sr*.05)].copy()*10**(-14/20);nat+=1
            else:
                c=[k for k in range(len(B)) if k!=last] or [0];last=rnd.choice(c);br=B[last][2]*wr*10**(rnd.uniform(-27,-22)/20);add+=1
            f_=int(sr*.03);br[:f_]*=np.linspace(0,1,f_);br[-f_:]*=np.linspace(1,0,f_)
            tail=rnd.uniform(.25,.4);pre=max(.3,g-len(br)/sr-tail)
            out+=[np.zeros(int(sr*pre)),br,np.zeros(int(sr*tail))]
        out.append(seg)
    out.append(np.zeros(int(sr*1.2)));y=np.concatenate(out)
    L=pyln.Meter(sr).integrated_loudness(y);y*=10**((-26-L)/20);y*=min(1,.89/abs(y).max())
    sf.write(dst+'.wav',y,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'])
    return dict(merge=m,words=len(U),natural=nat,added=add,head=head,len=round(len(y)/sr,1))
BANK_SRC=['/home/claude/work/ono6/raw/Y_uto1_e02v1.wav','/home/claude/work/ono6/raw/Y_uto1_e03v1.wav','/home/claude/work/ono8/raw/goshi_v2.wav','/home/claude/work/ono8/raw/mochi_v2.wav','/home/claude/work/ono8/raw/teku_v1.wav','/home/claude/work/ono8/raw/munya_v1.wav','/home/claude/work/ono7/raw/tg6v2.wav']
def add_breaths(src,dst,B,seed=0):
    # 合格済みの音はそのまま。息の無いすき間にだけ、かすかな息を足す（もとから息があるすき間には足さない）
    rnd=random.Random(seed);y,sr=mono(src);S=segs(y,sr,-45,.45,.1);lv=[rmsdb(y[a:b]) for a,b in S];med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.7] or lv)
    isb=[(b-a)/sr<.75 and l<med-4 for (a,b),l in zip(S,lv)];W=[s_ for s_,b_ in zip(S,isb) if not b_]
    wr=np.sqrt(np.mean(np.concatenate([y[a:b] for a,b in W])**2));out=y.copy();add=keep=0;last=None
    for i in range(1,len(W)):
        g0,g1=W[i-1][1]+int(sr*.15),W[i][0]-int(sr*.1)
        if g1-g0<int(sr*1.0):continue
        if rmsdb(y[g0:g1])>-62 or any(b_ and g0<=a<g1 for (a,b),b_ in zip(S,isb)):keep+=1;continue
        c=[k for k in range(len(B)) if k!=last];last=rnd.choice(c);br=B[last][2]*wr*10**(rnd.uniform(-27,-22)/20)
        e=W[i][0]-int(sr*rnd.uniform(.25,.4));out[e-len(br):e]+=br;add+=1
    sf.write(dst+'.wav',out,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'])
    return dict(words=len(W),kept_natural=keep,added=add,len=round(len(out)/sr,1))

# ---- 第10弾 ----
def words_of(x,sr):
    m=choose(x,sr);S=segs(x,sr,-45,m,.1);lv=[rmsdb(x[a:b]) for a,b in S];med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.7] or lv)
    return [(a,b) for (a,b),l in zip(S,lv) if not((b-a)/sr<.75 and l<med-4)]
def score(f):
    x,sr=mono(f);d=np.array([(b-a)/sr for a,b in words_of(x,sr)]);skip=len(d)>2 and d[0]>1.35*np.median(d[1:])
    if skip:d=d[1:]
    cv=d.std()/d.mean() if len(d)>=4 else 9
    return cv,skip,len(d)
def widen(src,dst,extra=.9,seed=0,keep_words=None):
    # 合格した音の間だけを広げる（声・息はそのまま）。息は次の語の直前に残す
    rnd=random.Random(seed);y,sr=mono(src);S=segs(y,sr,-45,.45,.1);lv=[rmsdb(y[a:b]) for a,b in S];med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.7] or lv)
    W=[(a,b) for (a,b),l in zip(S,lv) if not((b-a)/sr<.75 and l<med-4)]
    if keep_words and len(W)>keep_words:
        y=y[:W[keep_words-1][1]+int(sr*1.3)];f=int(sr*.3);y[-f:]*=np.linspace(1,0,f);W=W[:keep_words]
    out=[];p=0;n=0
    for i in range(len(W)-1):
        cut=W[i][1]+int(sr*.25)
        if rmsdb(y[cut:cut+int(sr*.2)])>-65:continue
        out+=[y[p:cut],np.zeros(int(sr*(extra+rnd.uniform(-.1,.25))))];p=cut;n+=1
    out.append(y[p:]);z=np.concatenate(out)
    sf.write(dst+'.wav',z,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'])
    return dict(words=len(W),widened=n,len=round(len(z)/sr,1))
def toiki(src,dst,B,cycle=17.0,n=4,stretch=1.25,seed=0):
    # ゼロ距離吐息：深呼吸の間（吸う4・止める5・吐く8＝1周17秒）で、吐く息を1周に1回
    rnd=random.Random(seed);x,sr=mono(src);W=[(a,b) for a,b in words_of(x,sr) if (b-a)/sr>=1.1][:n];wr=np.sqrt(np.mean(np.concatenate([x[a:b] for a,b in W])**2));out=[np.zeros(int(sr*1.0))]
    for i,(a,b) in enumerate(W):
        seg=x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.15))].copy();sf.write('/tmp/t_in.wav',seg,sr)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/t_in.wav','-filter:a',f'atempo={1/stretch:.4f}','/tmp/t_out.wav']);seg=sf.read('/tmp/t_out.wav')[0]
        f=int(sr*.03);seg[:f]*=np.linspace(0,1,f);f2=int(sr*.15);seg[-f2:]*=np.linspace(1,0,f2)
        br=B[rnd.randrange(len(B))][2]*wr*10**(rnd.uniform(-26,-22)/20)
        rest=cycle-len(seg)/sr-len(br)/sr-.35
        if i>0:out.append(np.zeros(int(sr*rest)))
        out+=[br,np.zeros(int(sr*.35)),seg]
    out.append(np.zeros(int(sr*3)));y=np.concatenate(out);sf.write(dst+'_raw.wav',y,sr)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'_raw.wav','-af','lowshelf=f=160:g=5,highshelf=f=9000:g=-2,loudnorm=I=-28:TP=-3:LRA=11','-ar','48000',dst+'.wav'])
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3']);return dict(exhales=len(W),len=round(len(y)/sr,1))

# ---- 第13弾：生成の途中で声質が変わる（ささやき→地声寄り）語を外す ----
def wfeat(v,sr):
    N=2048;S=np.zeros(N//2+1);n=0
    for i in range(0,len(v)-N,N//2):S+=np.abs(np.fft.rfft(v[i:i+N]*np.hanning(N)))**2;n+=1
    f=np.fft.rfftfreq(N,1/sr);tot=S.sum()+1e-12;hi=10*np.log10(S[f>5000].sum()/tot+1e-12)
    w=int(sr*.04);best=[]
    for i in range(0,len(v)-w,w):
        s=v[i:i+w]*np.hanning(w);ac=np.correlate(s,s,'full')[w-1:]
        if ac[0]>0:best.append((ac[int(sr/400):int(sr/80)]/ac[0]).max())
    return float(np.median(best)),float(hi),float(rmsdb(v))
def good_run(x,sr,W):
    # 出だしの声質を基準に、変わる手前までを使う
    F=[wfeat(x[a:b],sr) for a,b in W];b0=np.median([f[0] for f in F[:2]]);h0=np.median([f[1] for f in F[:2]]);l0=np.median([f[2] for f in F[:2]]);n=0
    for v,h,l in F:
        if v>b0+.08 or abs(h-h0)>7 or l>l0+3.5:break
        n+=1
    return n,F

# ---- 第15弾 ----
def trim_tail(seg,sr,drop=10,fade=.16):
    # 語を言い終えたあとの「スー」という息の伸びを短く切る
    w=int(sr*.02);e=20*np.log10(np.sqrt(np.convolve(seg**2,np.ones(w)/w,'same'))+1e-9);core=np.where(e>np.percentile(e,90)-drop)[0]
    if not len(core):return seg,0
    end=core[-1];n=int(sr*fade);cut=min(len(seg),end+n);out=seg[:cut].copy();m=cut-end
    if m>0:out[end:cut]*=np.linspace(1,0,m)**2
    return out,(len(seg)-cut)/sr
def build2(src,dst,B,gap=3.0,seed=0,maxwords=7,skip_first=False,tail=True,pair=None,wsel=None):
    # build と同じ。語尾の息を切る／「よし、よし」のように2つ1組で言う(pair=組の中の間)に対応
    rnd=random.Random(seed);x,sr=mono(src);m=choose(x,sr) if not pair else .2;S=segs(x,sr,-45,m,.1);lv=[rmsdb(x[a:b]) for a,b in S]
    med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.7] or lv)
    W=[(a,b) for (a,b),l in zip(S,lv) if not((b-a)/sr<.75 and l<med-4)]
    if wsel:W=[w for w in W if wsel[0]<=(w[1]-w[0])/sr<=wsel[1]]
    if skip_first:W=W[1:]
    W=W[:maxwords];wr=np.sqrt(np.mean(np.concatenate([x[a:b] for a,b in W])**2));out=[np.zeros(int(sr*.6))];cutsum=0;last=None
    for i,(a,b) in enumerate(W):
        seg=x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.12))].copy();f=int(sr*.01);seg[:f]*=np.linspace(0,1,f)
        if tail:seg,c=trim_tail(seg,sr);cutsum+=c
        else:f2=int(sr*.05);seg[-f2:]*=np.linspace(1,0,f2)
        if i>0:
            if pair and i%2==1:out.append(np.zeros(int(sr*(pair+rnd.uniform(-.05,.1)))))
            else:
                g=gap+rnd.uniform(-.15,.35);c=[k for k in range(len(B)) if k!=last] or [0];last=rnd.choice(c);br=B[last][2]*wr*10**(rnd.uniform(-27,-22)/20)
                tl=rnd.uniform(.25,.4);out+=[np.zeros(int(sr*max(.3,g-len(br)/sr-tl))),br,np.zeros(int(sr*tl))]
        out.append(seg)
    out.append(np.zeros(int(sr*1.2)));y=np.concatenate(out);L=pyln.Meter(sr).integrated_loudness(y);y*=10**((-26-L)/20);y*=min(1,.89/abs(y).max())
    sf.write(dst+'.wav',y,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'])
    return dict(words=len(W),tail_cut_ms=round(1000*cutsum/max(1,len(W))),len=round(len(y)/sr,1))
def extend(src,dst,target=42,seed=0):
    # 合格した音をそのまま使って長くする：同じ語の並びをくり返す（言い方は変えず、順番・間・音量だけ少し変える）
    rnd=random.Random(seed);y,sr=mono(src);S=segs(y,sr,-45,.45,.1);lv=[rmsdb(y[a:b]) for a,b in S];med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.7] or lv)
    W=[(a,b) for (a,b),l in zip(S,lv) if not((b-a)/sr<.75 and l<med-4)];cuts=[W[i][1]+int(sr*.25) for i in range(len(W)-1)]
    end=min(len(y),W[-1][1]+int(sr*.25));blocks=[y[cuts[i-1]:(cuts[i] if i<len(cuts) else end)] for i in range(1,len(W))]
    out=[y[:end]];tot=end/sr;prev=len(blocks)-1;n=0
    while tot<target and blocks:
        order=list(range(len(blocks)));rnd.shuffle(order)
        if len(order)>1 and order[0]==prev:order=order[1:]+order[:1]
        for k in order:
            if tot>=target:break
            b=blocks[k]*10**(rnd.uniform(-2.5,0)/20);pad=np.zeros(int(sr*rnd.uniform(0,.4)));out+=[pad,b];tot+=(len(b)+len(pad))/sr;prev=k;n+=1
    out.append(np.zeros(int(sr*1.2)));z=np.concatenate(out)
    sf.write(dst+'.wav',z,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'])
    return dict(words=len(W),added=n,len=round(len(z)/sr,1))

# ---- 第16弾 ----
def units_m(x,sr,merge,minlvl=8):
    S=segs(x,sr,-45,merge,.1);lv=[rmsdb(x[a:b]) for a,b in S];med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.6] or lv)
    return [(a,b) for (a,b),l in zip(S,lv) if l>med-minlvl and (b-a)/sr>=.45]
def cutw(x,sr,a,b,tail=True):
    seg=x[max(0,a-int(sr*.04)):min(len(x),b+int(sr*.12))].copy();f=int(sr*.01);seg[:f]*=np.linspace(0,1,f)
    if tail:seg,_=trim_tail(seg,sr)
    else:f2=int(sr*.05);seg[-f2:]*=np.linspace(1,0,f2)
    return seg
def assemble(words,dst,B,gaps,seed=0,lufs=-26,breath=True,post=None):
    # words: [(音,音量dB)], gaps: 語の間の秒数のリスト（足りなければくり返す）
    rnd=random.Random(seed);sr=48000;wr=np.sqrt(np.mean(np.concatenate([w for w,_ in words])**2));out=[np.zeros(int(sr*.6))];last=None
    for i,(w,g_) in enumerate(words):
        if i>0:
            g=gaps[(i-1)%len(gaps)]
            if breath:
                c=[k for k in range(len(B)) if k!=last] or [0];last=rnd.choice(c);br=B[last][2]*wr*10**(rnd.uniform(-27,-22)/20);tl=rnd.uniform(.25,.4);out+=[np.zeros(int(sr*max(.3,g-len(br)/sr-tl))),br,np.zeros(int(sr*tl))]
            else:out.append(np.zeros(int(sr*g)))
        out.append(w*10**(g_/20))
    out.append(np.zeros(int(sr*1.2)));y=np.concatenate(out)
    if post:
        sf.write(dst+'_raw.wav',y,sr);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'_raw.wav','-af',post,'-ar','48000',dst+'_p.wav']);y,_=sf.read(dst+'_p.wav')
    L=pyln.Meter(sr).integrated_loudness(y);y*=10**((lufs-L)/20);y*=min(1,.89/abs(y).max())
    sf.write(dst+'.wav',y,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3']);return round(len(y)/sr,1)
def extend2(src,dst,target=43,seed=0):
    # ループ感を減らす版：くり返す分は、順番を変え、間を大きくゆらし（ときどき長い間）、音量と長さも少し変える
    rnd=random.Random(seed);y,sr=mono(src);S=segs(y,sr,-45,.45,.1);lv=[rmsdb(y[a:b]) for a,b in S];med=np.median([l for (a,b),l in zip(S,lv) if (b-a)/sr>=.7] or lv)
    W=[(a,b) for (a,b),l in zip(S,lv) if not((b-a)/sr<.75 and l<med-4)];cuts=[W[i][1]+int(sr*.25) for i in range(len(W)-1)]
    end=min(len(y),W[-1][1]+int(sr*.25));blocks=[y[cuts[i-1]:(cuts[i] if i<len(cuts) else end)] for i in range(1,len(W))]
    out=[y[:end]];tot=end/sr;prev=len(blocks)-1;n=0
    while tot<target and blocks:
        order=list(range(len(blocks)));rnd.shuffle(order)
        if len(order)>1 and order[0]==prev:order=order[1:]+order[:1]
        for k in order:
            if tot>=target:break
            b=blocks[k];r=rnd.choice([.94,.97,1.0,1.03,1.06])
            if r!=1.0:
                sf.write('/tmp/e_in.wav',b,sr);subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/e_in.wav','-filter:a',f'atempo={r}','/tmp/e_out.wav']);b=sf.read('/tmp/e_out.wav')[0]
            b=b*10**(rnd.uniform(-3,0)/20);pad=np.zeros(int(sr*(rnd.uniform(0,1.0)+(1.6 if rnd.random()<.25 else 0))));out+=[pad,b];tot+=(len(b)+len(pad))/sr;prev=k;n+=1
    out.append(np.zeros(int(sr*1.2)));z=np.concatenate(out)
    sf.write(dst+'.wav',z,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'])
    return dict(words=len(W),added=n,len=round(len(z)/sr,1))
