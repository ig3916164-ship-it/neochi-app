# 確認ページ用に、アプリのシーン描画だけを取り出す：ENG_OLD（いままで）と ENG_NEW（直した版）
import re,os,shutil
from patch_engine import patch
W='/home/claude/neochi-app/www/';E=open('engine_full.js',encoding='utf8').read().split('\n')
a=next(i for i,x in enumerate(E) if x.startswith("const FSC="));b=next(i for i,x in enumerate(E) if x.startswith("let raf=0;"));code='\n'.join(E[a:b])
pre="(()=>{const Z=window.Z2||(window.Z2={kick(){}}),active=window.__active||(window.__active=new Map()),byId={},store={get:(k,d)=>d,set(){}},$=s=>document.querySelector(s);window._sid=window._sid||(n=>n);\n"
OUT='page/';os.makedirs(OUT,exist_ok=True)
def ren(s):
    s=s.replace('AQUA3D','AQUA3D_OLD').replace('__AQ','__AQO')
    for k in('SUNRISE','TIDE','PARK','UFOCAT','SENKO'):s=re.sub(r'\bwindow\.%s\b'%k,'window.%s_OLD'%k,s)
    return s
open(OUT+'eng_old.js','w',encoding='utf8').write(pre+ren(code)+"\nwindow.ENG_OLD=sceneDraw})();")
open(OUT+'eng_new.js','w',encoding='utf8').write(pre+patch(code)+"\nwindow.ENG_NEW=sceneDraw})();")
s2=open(W+'scenes2.js',encoding='utf8').read();i=s2.rindex('window.');print(s2[s2.rindex('window.SUNRISE')-60:][:300])
open(OUT+'scenes2_old.js','w',encoding='utf8').write(ren(s2));open(OUT+'aqua3d_old.js','w',encoding='utf8').write(ren(open(W+'aqua3d.js',encoding='utf8').read()))
shutil.copy('scenes2_new.js',OUT+'scenes2.js');shutil.copy('aqua3d_new.js',OUT+'aqua3d.js');shutil.copy('scenes3.js',OUT+'scenes3.js');shutil.copy(W+'three.min.js',OUT+'three.min.js')
shutil.copytree('sc3',OUT+'sc3',dirs_exist_ok=True);os.makedirs(OUT+'scn',exist_ok=True)
for f in ['firebase.webp','cloud0.webp','cloud1.webp','cloud2.webp','wing.webp','lunar.webp','forest.webp','lp_cafe.webp','lp_cafe_m.png','lp_drive.webp','lp_drive_m.png','lp_drive_f.webp','lp_drive_ws.png','lp_glass.webp']:shutil.copy(W+'scn/'+f,OUT+'scn/'+f)
