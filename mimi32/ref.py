import subprocess,numpy as np,scipy.signal as ss
y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/mnt/user-data/uploads/3ef39c7b-__.mp3','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float);SR=48000
fc=[25,31.5,40,50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1600,2500,4000,8000]
def oct3(x):
    f,p=ss.welch(x,SR,nperseg=16384);d=f[1];return [round(float(10*np.log10(p[(f>=c/2**(1/6))&(f<c*2**(1/6))].sum()*d+1e-15)),1) for c in fc]
print('1/3oct',fc)
for n,a,b in(('ふさぎ1',7,18),('ふさぎ2',26,36),('ふさぎ3',39,47),('はなし',2.5,4.5),('はなし2',21.5,22.5),('おわり',50,54)):
    s=y[int(a*SR):int(b*SR)];print(n,'L',oct3(s[:,0]));print('   R',oct3(s[:,1]))
def env(x,b,a,w=.1):
    s=ss.sosfiltfilt(ss.butter(3,[b,a],'band',fs=SR,output='sos'),x);k=int(w*SR);return np.array([20*np.log10(np.sqrt(np.mean(s[i:i+k]**2))+1e-9) for i in range(0,len(s)-k+1,k)])
for c,n in((0,'L'),(1,'R')):
    e=env(y[:,c],20,80);h=env(y[:,c],800,6000);print(n,'低20-80 0.2秒ごと',[int(round(v)) for v in e[::2]]);print(n,'高0.8-6k',[int(round(v)) for v in h[::2]])
s=y[int(26*SR):int(36*SR)];e=env(s[:,0],20,80,.05);e=e-e.mean();f,p=ss.welch(e,20,nperseg=100);print('ゆらぎ 標準dB',round(e.std(),1),'速さHz',[(round(float(a),1),round(float(b),1)) for a,b in zip(f,p)][:26:2])
print('全体LUFSっぽさ',round(float(20*np.log10(np.sqrt(np.mean(y**2)))),1))
