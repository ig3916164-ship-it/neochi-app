# レシピ・ミックス・けしきの編集ページ用：試し聞きの音（12秒・つなぎ目なし）と、サムネイル
import json,os,subprocess,sys,numpy as np,pyloudnorm as pyln,warnings;warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
W='/home/claude/neochi-app/www/';D=json.load(open('/tmp/t31/dump.json'));V=[x for x in D['S'] if not x['miss'] and not x['hid'] and not x['bgm']];SR=48000;N=12
PK={}
def src(x):
    f=x['file']
    if f.startswith('pk:'):
        _,n,o,l=f.split(':')
        for e in('mp3','m4a'):
            q=f'{W}snd/k/{n}_{o}.{e}'
            if os.path.exists(q):return q
        raise FileNotFoundError(f)
    p=W+f if not f.startswith('r:') else '/home/claude/work/prev/c/'+f.split('/')[-1]+'.wav';return p
def one(x):
    r=subprocess.run(['ffmpeg','-v','error','-i',src(x),'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True);y=np.frombuffer(r.stdout,np.float32).reshape(-1,2).astype(float)
    if len(y)<SR*.3:return x['id'],0,'短い'
    X=int(1.2*SR);L=N*SR
    if len(y)<L+X:  # 短い音はくり返してつなぐ
        k=min(X,len(y)//4);f=np.linspace(0,1,k)[:,None];z=y.copy()
        while len(z)<L+X:z=np.concatenate([z[:-k],z[-k:]*np.sqrt(1-f)+y[:k]*np.sqrt(f),y[k:]])
        y=z
    m=y.mean(1);h=SR//2;e=np.array([np.mean(m[i:i+h]**2) for i in range(0,len(m)-h+1,h)]);n=(L+X)//h;s=[e[i:i+n].mean() for i in range(0,max(1,len(e)-n+1))];tot=np.median(s);i=int(np.argmin([abs(np.log(v+1e-12)-np.log(tot+1e-12)) for v in s]))*h;i=max(0,min(i,len(y)-L-X))
    c=y[i:i+L+X];f=np.linspace(0,1,X)[:,None];o=c[:L].copy();o[:X]=c[:X]*np.sqrt(f)+c[L:L+X]*np.sqrt(1-f)
    lu=pyln.Meter(SR).integrated_loudness(o)
    if np.isfinite(lu):o*=10**((-24-lu)/20)
    o*=min(1,.9/(abs(o).max()+1e-9));p=int(.25*SR);o=np.concatenate([o[-p:],o,o[:p]])
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar','48000','-i','pipe:0','-b:a','64k','-ar','44100',f'site/a/{x["id"]}.mp3'],input=o.astype(np.float32).tobytes(),check=True);return x['id'],len(y)/SR,''
with ThreadPoolExecutor(2) as ex:R=list(ex.map(one,V))
print(len(R),[r for r in R if r[2]],sum(os.path.getsize('site/a/'+f) for f in os.listdir('site/a'))//1024//1024,'MB')
def th(src,dst):
    im=Image.open(src).convert('RGB');w,h=im.size;s=min(w,h);t=(h-s)//2 if h<=w else int((h-s)*.45);im.crop(((w-s)//2,t,(w-s)//2+s,t+s)).resize((220,220),Image.LANCZOS).save(dst,quality=80)
for i in range(18):th(f'{W}scn/oc{i}.jpg',f'site/t/oc{i}.jpg')
for o in D['omix']:th(f'{W}img/cv/{o["k"]}.jpg',f'site/t/m_{o["k"]}.jpg')
for c in D['cond']:
    for i in range(len(c['m'])):th(f'{W}img/cd/{c["k"]}{i}.jpg',f'site/t/c_{c["k"]}{i}.jpg')
no=[]
for l in D['lands']:
    p=f'{W}scn/land_{l["k"]}.jpg'
    if os.path.exists(p):th(p,f'site/t/l_{l["k"]}.jpg')
    else:no.append((l['k'],l['n']))
print('絵なし',no,len(os.listdir('site/t')))
