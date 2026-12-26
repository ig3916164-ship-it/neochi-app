# 参考の音（聞くだけ用）を文字にする＋声の高さ・ささやきかどうかを測る。右耳がわの音だけを見る
import numpy as np,soundfile as sf,sherpa_onnx,parselmouth,sys
D='/home/claude/work/asr/sherpa-onnx-zipformer-ja-reazonspeech-2024-08-01/'
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'encoder-epoch-99-avg-1.int8.onnx',decoder=D+'decoder-epoch-99-avg-1.int8.onnx',joiner=D+'joiner-epoch-99-avg-1.int8.onnx',tokens=D+'tokens.txt',num_threads=2,sample_rate=16000,feature_dim=80)
x,sr=sf.read('ref.wav');R=x[:,1]
import scipy.signal as ss
r16=ss.resample_poly(R,160,441).astype(np.float32);r16=r16/(np.abs(r16).max()+1e-9)*.9
for t in range(0,int(len(r16)/16000),20):
    a=r16[t*16000:(t+20)*16000];g=.25/(np.sqrt(np.mean(a**2))+1e-6);a=np.clip(a*min(g,30),-1,1)
    s=rec.create_stream();s.accept_waveform(16000,a);rec.decode_stream(s)
    snd=parselmouth.Sound(R[t*sr:(t+20)*sr],sr);p=snd.to_pitch(time_step=.02,pitch_floor=90,pitch_ceiling=450);f=p.selected_array['frequency'];v=f[f>0]
    print(t,'|',s.result.text,'| 声帯のふるえ',round(len(v)/max(len(f),1),2),'高さ',int(np.median(v)) if len(v)>5 else '-')
