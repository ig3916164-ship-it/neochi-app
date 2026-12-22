# 同じ声・同じ感情・同じ速さの合格テイクを、間を約2秒にしてそのままつなぐ（並べ替えない）
import soundfile as sf,numpy as np,pyloudnorm as pyln,subprocess,sys
def trim(x,sr,th=-50):
    e=np.abs(x)>10**(th/20);i=np.argmax(e);j=len(x)-np.argmax(e[::-1]);return x[max(0,i-int(sr*.05)):min(len(x),j+int(sr*.15))]
def join(srcs,dst,gap=2.2):
    parts=[];sr0=None
    for s in srcs:
        x,sr=sf.read(s);x=x if x.ndim==1 else x.mean(1);sr0=sr0 or sr;assert sr==sr0
        if parts:parts.append(np.zeros(int(sr*gap)))
        parts.append(trim(x,sr))
    y=np.concatenate([np.zeros(int(sr0*.6))]+parts+[np.zeros(int(sr0*1.2))])
    L=pyln.Meter(sr0).integrated_loudness(y);y*=10**((-26-L)/20);y*=min(1,.89/abs(y).max())
    sf.write(dst+'.wav',y,sr0,subtype='PCM_16');subprocess.run(['ffmpeg','-loglevel','error','-y','-i',dst+'.wav','-b:a','192k',dst+'.mp3'])
    return round(len(y)/sr0,1)
if __name__=='__main__':
    O='/home/claude/work/ono3/';U='/home/claude/work/ono6/out/'
    print('D_suya_e03',join([O+'s_neochiD_suya_e03v1.wav',O+'s_neochiD_suya_e03v2.wav'],'out/J_D_suya_e03'))
    print('Y_suya_e02',join([O+'s_yonagi_suya_e02v1.wav',O+'s_yonagi_suya_e02v2.wav'],'out/J_Y_suya_e02'))
    print('Y_uto_e02',join([U+'Y_uto1_e02v1.wav',U+'Y_uto1_e02v2.wav'],'out/J_Y_uto_e02'))
