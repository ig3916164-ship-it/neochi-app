import sys,numpy as np,soundfile as sf,sherpa_onnx,scipy.signal as ss
D='/home/claude/work/asr/sherpa-onnx-zipformer-ja-reazonspeech-2024-08-01/'
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'encoder-epoch-99-avg-1.int8.onnx',decoder=D+'decoder-epoch-99-avg-1.int8.onnx',joiner=D+'joiner-epoch-99-avg-1.int8.onnx',tokens=D+'tokens.txt',num_threads=2,sample_rate=16000,feature_dim=80)
def asr(x,sr):
    if x.ndim>1:x=x[:,np.argmax((x**2).mean(0))]
    a=ss.resample_poly(x,16000,sr).astype(np.float32);a=np.clip(a*(.2/(np.sqrt(np.mean(a**2))+1e-6)),-1,1);s=rec.create_stream();s.accept_waveform(16000,a);rec.decode_stream(s);return s.result.text
if __name__=='__main__':
    for f in sys.argv[1:]:
        x,sr=sf.read(f);print(f.split('/')[-1],'|',asr(x,sr))
