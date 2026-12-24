# 音声ファイルのメモ（メタデータ）を全部調べる。映像由来の印・URL・配信サイト名などを探す
import os,sys,subprocess,json,re
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
R=sys.argv[1:];F=[os.path.join(d,f) for r in R for d,_,fs in os.walk(r) for f in fs if f.lower().endswith(('.mp3','.m4a','.mp4','.wav','.ogg','.aac','.flac'))]
def one(f):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',f],capture_output=True,text=True).stdout or '{}');t=dict((j.get('format') or {}).get('tags') or {})
    for s in j.get('streams',[]):
        for k,v in (s.get('tags') or {}).items():t['s:'+k]=v
    b=open(f,'rb').read();h=[w for w in(b'avc1',b'isomiso2avc1',b'youtu',b'YouTube',b'tiktok',b'http',b'yt-dlp') if w in b[:65536]+b[-65536:]]
    return f,t,h,[s.get('codec_type') for s in j.get('streams',[])]
with ThreadPoolExecutor(4) as e:X=list(e.map(one,F))
print('調べた数',len(X));C=Counter();
for f,t,h,c in X:
    for k,v in t.items():C[(k,str(v)[:60])]+=1
print('メモの種類',[(k,n) for k,n in C.most_common(45)])
print('見つかったもの');n=0
for f,t,h,c in X:
    if h or 'video' in c or 'avc1' in json.dumps(t):n+=1;print(f.replace('/home/claude/',''),h,c,{k:v for k,v in t.items() if 'avc' in str(v) or 'http' in str(v)})
print('件数',n)
