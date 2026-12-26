import sys,os;sys.path.insert(0,'/home/claude/work/ono26');sys.path.insert(0,'/home/claude/work/ono27')
from build26 import *
os.chdir('/home/claude/work/ref36')
def phr(f,minlen=.3,merge=.6,th=-50):
    x,sr=mono(f);assert sr==SR;return x,[u for u in segs(x,sr,th,merge,.08) if (u[1]-u[0])/sr>=minlen]
if __name__=='__main__':
    import glob
    for f in sorted(glob.glob('r48/*.wav')):
        if 'TR_s_e1' in f:continue
        x,U=phr(f);print(f,round(len(x)/SR,1),'s',[(round(a/SR,2),round((b-a)/SR,2)) for a,b in U])
