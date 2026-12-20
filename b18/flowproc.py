# Flow（Veo）の8秒の動画の音を、60秒のループに（つぎはぎ／くり返し）
import subprocess,numpy as np,soundfile as sf,json,glob,os
import pyloudnorm as pyln
SR=48000;meter=pyln.Meter(SR);rng=np.random.default_rng(5)
D='/mnt/user-data/uploads/Downloads/';OUT='/home/claude/b18/site/a/';W='/home/claude/work/b18/wav/'
M=[('Wooden_boat_at_river_bank','b18_ai_kobune','夜の川辺の小舟','水辺','cont',0),
('Folding_towels_on_tatami','b18_ai_tatamu','洗濯物をたたむ','家の中','tile',1),
('Fingers_moving_beads_on_abacus','b18_ai_soroban','そろばん','日本らしさ','tile',1),
('Calligraphy_brush_writing','b18_ai_fude','筆で字を書く','日本らしさ','tile',1),
('Sleeper_train_moving','b18_ai_shindai','寝台列車','乗りもの','cont',0),
('Snow_falling_in_mountain_village','b18_ai_yukiyane','屋根から落ちる雪','日本らしさ','tile',0),
('Pouring_green_tea','b18_ai_sencha','急須でお茶をいれる','日本らしさ','tile',1),
('Cat_sleeping_inside_warm_kotatsu','b18_ai_kotatsuneko','こたつのネコ','添い寝','cont',1),
('Sleet_tapping_against_window','b18_ai_mizore','窓をたたくみぞれ','雨','cont',0),
('Oden_food_stall','b18_ai_oden','おでんの屋台','日本らしさ','cont',0),
('Cicadas_calling_in_mountain_forest','b18_ai_higurashi','ヒグラシの夕暮れ','虫・カエル','tile',0),
('Wind_bell_tinkling','b18_ai_furin','ガラスの風鈴','日本らしさ','tile',0),
('Pot_simmering_on_gas_burner','b18_ai_donabe','土鍋がことこと','家の中','cont',1),
('Hands_cupping_ears','b18_ai_mimifusagu','手で耳をふさぐ','耳かき','tile',1),
('Shoji_screen_sliding','b18_ai_shoji','障子の開け閉め','日本らしさ','tile',1),
('Footsteps_walking_on_tatami','b18_ai_tatami','畳を歩く','日本らしさ','tile',1),
('Hands_peeling_mandarin','b18_ai_mikan','みかんの皮をむく','音だけ','tile',1),
('Leather_gloves_rubbed','b18_ai_tebukuro','革手袋','音だけ','cont',1),
('Riding_inside_taxi','b18_ai_taxi','夜のタクシー','乗りもの','cont',0),
('Rain_falling_at_rural_station','b18_ai_eki','雨の駅のホーム','雨','cont',0),
('Bamboo_water_fountain_clacking','b18_ai_shishi','ししおどし','日本らしさ','tile',0)]
def load(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','2','-ar',str(SR),'-af','highpass=f=25','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def xcat(parts,xf):
    y=parts[0]
    for p in parts[1:]:
        r=np.linspace(0,1,xf)[:,None];y=np.concatenate([y[:-xf],y[-xf:]*np.sqrt(1-r)+p[:xf]*np.sqrt(r),p[xf:]])
    return y
def cont(x,T=62):
    a=int(.3*SR);x=x[a:len(x)-a];n=len(x);seg=int(2.5*SR);xf=int(.6*SR);parts=[];tot=0
    while tot<T*SR:
        s=rng.integers(0,max(1,n-seg));parts.append(x[s:s+seg]);tot+=seg-xf
    return xcat(parts,xf)
def tile(x,T=62):
    a=int(.25*SR);x=x[a:len(x)-a];xf=int(.8*SR);parts=[x]*int(np.ceil(T*SR/(len(x)-xf))+1);return xcat(parts,xf)[:int(T*SR)]
meta=[]
for key,fn,name,cat,mode,close in M:
    f=glob.glob(D+key+'*.mp4');f=[x for x in f if '(1)' not in x]
    if not f: print('miss',key);continue
    x=load(f[0]);y=cont(x) if mode=='cont' else tile(x)
    xf=2*SR;r=np.linspace(0,1,xf)[:,None];y=np.concatenate([y[:xf]*np.sqrt(r)+y[-xf:]*np.sqrt(1-r),y[xf:-xf]])
    L=meter.integrated_loudness(y);L=L if np.isfinite(L) else -40;y=y*10**((-27-L)/20);pk=np.abs(y).max()
    if pk>.89:y*=.89/pk
    sf.write(W+fn+'.wav',y.astype(np.float32),SR,subtype='PCM_24');subprocess.run(['ffmpeg','-v','error','-y','-i',W+fn+'.wav','-b:a','160k',OUT+fn+'.mp3'],check=True)
    meta.append(dict(fid=fn,name=name,cat=cat,close=bool(close),file=fn,src='AIで生成（Google Flow・Veo）'));print(name,flush=True)
json.dump(meta,open('/home/claude/work/b18/flow.json','w'),ensure_ascii=False)
