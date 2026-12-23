# Freesound（CC0）の試聴用MP3をまとめた束をほどき、60秒・同じ大きさにそろえる
import sys,struct,re,os,subprocess,json,numpy as np,soundfile as sf,pyloudnorm as pyln
SRC,RAW,OUT=sys.argv[1],sys.argv[2],sys.argv[3];d=open(SRC,'rb').read();i=0;keys=[]
while i<len(d):
    k=d[i:i+24].rstrip(b'\0').decode('ascii');i+=24;L=struct.unpack('<I',d[i:i+4])[0];i+=4;assert re.fullmatch(r'fs\d+_[a-z]+',k),k;open(f'{RAW}/{k}.mp3','wb').write(d[i:i+L]);i+=L;keys.append(k)
meta={}
for k in keys:
    w=f'{RAW}/{k}.wav';subprocess.run(['ffmpeg','-v','error','-y','-t','60','-i',f'{RAW}/{k}.mp3','-ar','48000',w],check=True)
    y,sr=sf.read(w,always_2d=True);y=y[int(sr*.3):]  # 頭の0.3秒はすてる
    lu=pyln.Meter(sr).integrated_loudness(y);g=10**((-24-lu)/20);y=y*g;pk=np.abs(y).max()
    if pk>.84:y=y*(.84/pk)
    f=np.fft.rfftfreq(len(y),1/sr);S=np.abs(np.fft.rfft(y.mean(1)))**2;band=lambda a,b:10*np.log10(S[(f>=a)&(f<b)].sum()+1e-20);ref=band(20,20000)
    # 時間ごとの大きさのゆれ（1秒ごと）
    n=sr;rms=[20*np.log10(np.sqrt((y[j:j+n]**2).mean())+1e-9) for j in range(0,len(y)-n,n)]
    meta[k]=dict(sec=round(len(y)/sr,1),ch=y.shape[1],lufs_in=round(lu,1),corr=(round(float(np.corrcoef(y[:,0],y[:,1])[0,1]),2) if y.shape[1]>1 else 1.0),wob=round(float(np.ptp(rms)),1),
        bands={nm:round(band(a,b)-ref,1) for nm,a,b in [('20-80',20,80),('80-250',80,250),('250-1k',250,1000),('1k-4k',1000,4000),('4k-20k',4000,20000)]})
    sf.write(w,y,sr,subtype='PCM_16');subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-c:a','libmp3lame','-b:a','160k',f'{OUT}/{k}.mp3'],check=True);os.remove(w)
json.dump(meta,open(f'{RAW}/meta_fs.json','w'),indent=1)
for k,v in meta.items():print(k,v['sec'],'ch',v['ch'],'in',v['lufs_in'],'corr',v['corr'],'wob',v['wob'],v['bands'])
