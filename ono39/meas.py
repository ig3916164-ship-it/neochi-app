import sys,glob;sys.path.insert(0,'/home/claude/work/ref36')
from seg import *;from feat import feat;from asr1 import asr
import os;os.chdir('/home/claude/work/ono39')
for f in sorted(glob.glob('raw/*.wav')):
    d='w48/'+os.path.basename(f);subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ar','48000','-ac','1',d],check=True);x,sr=mono(d);S=segs(x,sr,-48,.25,.08);ft=feat(d)
    print(d[4:-4],'|',asr(x,sr),'| 声%.2f HNR%s 中心%d hi%.0f air%.0f'%(ft['voiced'],ft['hnr'],ft['cen'],ft['hi'],ft['air']),[(round(a/SR,2),round((b-a)/SR,2),round(rmsdb(x[a:b]))) for a,b in S])
