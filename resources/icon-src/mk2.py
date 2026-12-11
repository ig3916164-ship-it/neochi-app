import numpy as np, json, sys
from PIL import Image, ImageDraw, ImageFilter
P=json.load(open(sys.argv[1])); out=sys.argv[2]
H=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)
T=lambda h:tuple(int(v) for v in H(h))
S=4;N=1024*S
yy,xx=np.mgrid[0:N,0:N].astype(np.float32);t=(yy/N)[...,None]
img=H(P['bgTop'])*(1-t)+H(P['bgBot'])*t
m=P['moon'];mx,my,mr=m['x']*S,m['y']*S,m['r']*S
d=np.sqrt((xx-(mx+P['glowOff'][0]*S))**2+(yy-(my+P['glowOff'][1]*S))**2)/(P['glowR']*S)
g=np.clip(1-d,0,1)**2.1
img=img+(H(P['glowColor'])-img)*(g[...,None]*P['glow'])
del d,g,t
im=Image.fromarray(np.clip(img,0,255).astype(np.uint8),'RGB');del img
mask=Image.new('L',(N,N),0);dm=ImageDraw.Draw(mask)
dm.ellipse([mx-mr,my-mr,mx+mr,my+mr],fill=255)
cx,cy=mx+mr*m['cutX'],my-mr*m['cutY'];dm.ellipse([cx-mr,cy-mr,cx+mr,cy+mr],fill=0)
im.paste(Image.new('RGB',(N,N),T(m['color'])),(0,0),mask)
ds=ImageDraw.Draw(im)
for x,y,r in (P['stars'] if P.get('showStars',True) else []): ds.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=T(P['starColor']))
def cr(p0,p1,p2,p3,n=80):
    o=[]
    for i in range(n+1):
        u=i/n;u2=u*u;u3=u2*u
        o.append(tuple(0.5*((2*p1[k])+(-p0[k]+p2[k])*u+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*u2+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*u3) for k in (0,1)))
    return o
L=P['line'];ext=[L['start']]+[n[:2] for n in P['nodes']]+[L['end']]
curve=[]
for i in range(1,len(ext)-2): curve+=cr(ext[i-1],ext[i],ext[i+1],ext[i+2])
line=Image.new('L',(N,N),0);dl=ImageDraw.Draw(line);W=int(L['w']*S)
dl.line([(x*S,y*S) for x,y in curve],fill=255,width=W,joint='curve')
for x,y in (curve[0],curve[-1]): dl.ellipse([x*S-W/2,y*S-W/2,x*S+W/2,y*S+W/2],fill=255)
gold=H(L['color']);arr=np.asarray(im,np.float32)
if L['blur']>0:
    gl=np.asarray(line.resize((1024,1024)).filter(ImageFilter.GaussianBlur(L['blur'])).resize((N,N),Image.BILINEAR),np.float32)/255
    arr=arr+(gold-arr)*(gl[...,None]*L['glow']);del gl
la=np.asarray(line,np.float32)/255
arr=arr+(gold-arr)*(la[...,None]*0.95);del la
halo=Image.new('L',(1024,1024),0);dh=ImageDraw.Draw(halo)
for x,y,r,on in P['nodes']:
    if on: dh.ellipse([x-r*2.1,y-r*2.1,x+r*2.1,y+r*2.1],fill=150)
h=np.asarray(halo.filter(ImageFilter.GaussianBlur(20)).resize((N,N),Image.BILINEAR),np.float32)/255
arr=arr+(H(P['haloColor'])-arr)*(h[...,None]*P['halo']);del h
im=Image.fromarray(np.clip(arr,0,255).astype(np.uint8),'RGB');del arr
dn=ImageDraw.Draw(im);bg=T(P['nodeBg']);k9=P['ring']
for x,y,r,on in P['nodes']:
    dn.ellipse([(x-r-k9)*S,(y-r-k9)*S,(x+r+k9)*S,(y+r+k9)*S],fill=bg)
    if on: dn.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=T(P['litColor']))
    else:
        dn.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=T(L['color']))
        k=max(0,r-k9);dn.ellipse([(x-k)*S,(y-k)*S,(x+k)*S,(y+k)*S],fill=bg)
o=im.resize((1024,1024),Image.LANCZOS);o.save(out)
