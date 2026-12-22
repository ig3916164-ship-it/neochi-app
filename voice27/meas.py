import sys;sys.argv=['x','/mnt/user-data/uploads/Downloads/ondoku_v27.bin']
exec(open('build_v27.py').read())
import glob
for f in sorted(glob.glob('raw/*.wav')):
    k=f[4:-4];x=load(k);S=segs(x,SR,-45,.3,.08);sp=sum((b-a) for a,b in S)/SR
    print('%-9s %5.1fs 区切り%2d 声の高さ %3.0fHz 声の長さ %4.1fs'%(k,len(x)/SR,len(S),f0(x),sp))
