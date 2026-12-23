import json,subprocess,os,concurrent.futures as cf
src=json.load(open('../prev_src.json'));d=json.load(open('../overview.json'))
CL=12.0
def dur(p):
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip() or 0)
def clip(sid):
    p=src.get(sid); p=p and (p if p.startswith('/') else '/home/claude/'+p)
    if not p: return sid,None
    D=dur(p); st=min(max(D*0.15,0),max(D-CL,0)); L=min(CL,D-st)
    out=f'c/{sid}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{st:.2f}','-t',f'{L:.2f}','-i',p,'-ac','1','-ar','44100','-af',f'loudnorm=I=-20:TP=-2,afade=t=in:d=0.4,afade=t=out:st={max(L-1,0):.2f}:d=1,apad=pad_dur=0.4','-c:a','pcm_s16le',out],check=True)
    return sid,L+0.4
os.makedirs('c',exist_ok=True)
with cf.ThreadPoolExecutor(4) as ex: res=dict(ex.map(clip,list(d['snd'])))
meta={}
for k,g in enumerate(d['groups']):
    ids=[i for i in g['ids'] if res.get(i)]
    if not ids: continue
    open(f'l{k}.txt','w').write(''.join(f"file 'c/{i}.wav'\n" for i in ids))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'l{k}.txt','-c:a','libmp3lame','-b:a','64k','-ar','44100','-ac','1',f'g{k}.mp3'],check=True)
    t=0.0
    for i in ids:
        meta[i]=[k,round(t,3),round(res[i]-0.4,3)]; t+=res[i]
json.dump(meta,open('meta.json','w'))
print(len(meta)); os.system('ls -la g*.mp3; du -ch g*.mp3|tail -1')
