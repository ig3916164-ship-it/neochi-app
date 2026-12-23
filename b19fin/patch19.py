# 第19弾の合格16音をアプリに追加（合成5音＝サウンド、BGM11曲＝ミュージック）。NEWを第19弾に切りかえ
import json,re,sys
sys.path.insert(0,'/home/claude/work/tools');from gen_icons_lib import conv
sys.path.insert(0,'/home/claude/work/patch')
src=open('/home/claude/work/patch/p17_series.py').read();ns={'conv':conv}
exec(src[src.index('CUSTOM={'):src.index('S={}')],ns)
comp=ns['comp']
p='/home/claude/neochi-app/www/index.html';s=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:120]);s=s.replace(a,b)
E=json.load(open('enc.json'))
SND=[('n19_noise_swell','ゆっくり揺れるノイズ','ノイズ','noise','noise'),
     ('n19_noise_softpink','やわらかピンクノイズ','ノイズ','noise','noise2'),
     ('n19_noise_pcfan','パソコンのファン','ノイズ','noise','noise'),
     ('n19_mel_bowl','シンギングボウル（ゆっくり）','メロディー','melody','bell'),
     ('n19_mel_kalimba','カリンバ','メロディー','melody','bell')]
cat=[dict(id=i,n=n,sec=sec,c=c,p=0,icon=ic,file='snd/%s.m4a'%i,ok=1,nw=1,d='std') for i,n,sec,c,ic in SND]
MU=[('m43','しずかな空気','アンビエント','睡眠用','sine'),('m44','やすらぎ','アンビエント','睡眠用','sine'),
    ('m45','ゆっくりピアノ','ピアノ','睡眠用','piano'),('m46','深夜のピアノ','ピアノ','睡眠用','piano'),
    ('m47','くらしのビート','チル','集中用','keys'),('m48','ローファイ・ループ','ローファイ','集中用','keys'),
    ('m49','もこもこシンセ','ローファイ','集中用','keys'),('m50','夕暮れの散歩','チル','集中用','keys'),
    ('m51','低いピアノのくり返し','ピアノ','集中用','piano'),('m52','もうすぐ夏','チル','集中用','keys'),
    ('m53','バニラ・ローファイ','ローファイ','集中用','keys'),
    ('m54','さまよう夜霧','アンビエント','睡眠用','sine'),('m55','しずくの夜','アンビエント','集中用','sine'),
    ('m56','ミオの夢','アンビエント','睡眠用','sine'),('m57','天使のねむり','ヒーリング','睡眠用','sine'),
    ('m58','ピアノの休み時間','ピアノ','集中用','piano'),('m59','洋館のジャズピアノ','ジャズ','集中用','piano'),
    ('m60','鍵盤のひととき','ピアノ','集中用','piano')]
bgm=[dict(id=i,n=n,sec=sec,use=u,c='music',bgm=1,icon=ic,spec='piano',dur=E[i]['dur'],file='snd/%s.mp4'%i,p=0,fs=E[i]['fid'],nw=1) for i,n,sec,u,ic in MU]
# 1) カタログ末尾と BGM 末尾に追加
i=s.index('];const BGM=[');rep_at=i
s=s[:i]+','+','.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in cat)+s[i:]
j=s.index('const BGM=[');d,end=json.JSONDecoder().raw_decode(s[j+len('const BGM='):]);k=j+len('const BGM=')+end-1
assert s[k]==']'
s=s[:k]+', '+', '.join(json.dumps(x,ensure_ascii=False) for x in bgm)+s[k:]
# 2) MUSIC_JA
rep('const MUSIC_JA={"b1": "星空の子守歌",','const MUSIC_JA={'+''.join('"%s": "%s", '%(i,n) for i,n,*_ in MU)+'"b1": "星空の子守歌",')
# 3) アイコン（すべて別の形）：ノイズはシリーズ（同じ波＋色の丸）
m=re.search(r'const ICON_UNQ=(\{[^}]*\})',s);u=json.loads(m.group(1));used=set(u.values())
def tb(*names):
    for n in names:
        k='tb_'+n.replace('-','_')
        if k in used:continue
        try:svg=conv(n)
        except Exception:continue
        used.add(k);return k,svg
    raise SystemExit('no icon '+str(names))
I={};COL={};UNQ={}
for i,motif,c in [('n19_noise_swell','ripple','#8fb3e0'),('n19_noise_softpink','feather','#f2a7c3'),('n19_noise_pcfan','propeller','#c9ced8')]:
    k='ser_nz_'+i;I[k]=comp('wave-sine',motif);COL[k]=c;UNQ[i]=k
for i,base,motif in [('n19_mel_bowl','bowl','wave-sine'),('n19_mel_kalimba','piano','hand-finger')]:
    k='ser_mel_'+i;I[k]=comp(base,motif);UNQ[i]=k
PICK={'m43':['mist'],'m44':['leaf-2'],'m45':['music'],'m46':['meteor'],
      'm47':['home-heart'],'m48':['repeat'],'m49':['cloud-heart'],'m50':['walk'],
      'm51':['repeat-once'],'m52':['ice-cream'],'m53':['headphones'],
      'm54':['haze'],'m55':['droplet-half-2'],'m56':['sparkles'],'m57':['butterfly'],
      'm58':['clock-pause'],'m59':['building-castle'],'m60':['writing']}
for i,c in PICK.items():
    k,svg=tb(*c);I[k]=svg;UNQ[i]=k
u.update(UNQ);assert len(set(u.values()))==len(u)
s=s[:m.start(1)]+json.dumps(u,separators=(',',':'))+s[m.end(1):]
rep("const ICON_FILL={};","/* 第19弾のアイコン：Tabler Icons（MIT License） */\nObject.assign(I,"+json.dumps(I,ensure_ascii=False,separators=(',',':'))+");\nconst ICON_FILL={};")
a="Object.assign(ICON_COL,{campfire:";rep(a,"Object.assign(ICON_COL,"+json.dumps(COL)+");"+a)
# 4) NEW を第19弾へ
NEW=[x['id'] for x in cat]+[x['id'] for x in bgm]
rep("const NEWB='t1221';const RECENT_ADD=[","const NEWB='t1222';const RECENT_ADD=["+''.join('"%s", '%k for k in NEW))
rep('const NEWRE=RECENT_ADD.filter(k=>k.startsWith("n18_"));/* 12/21：第18弾（合格した40音）に NEW を付ける。追加した音は「最近追加された音」にも出す */',
    'const NEWRE=%s;/* 12/22：第19弾（合格した16音：サウンド5・ミュージック18）に NEW を付ける。追加した音は「最近追加された音」にも出す */'%json.dumps(NEW))
# 5) 曲の出どころの説明とクレジット
rep('曲はElevenLabsで作ったオリジナルです。','曲はElevenLabsで作ったオリジナルと、Freesound で CC0（パブリックドメイン）として公開されている曲です。')
rep('このほか約150の音は、Freesound で CC0（パブリックドメイン）として公開されている素材です。','このほか約150の音と、ミュージックの18曲は、Freesound で CC0（パブリックドメイン）として公開されている素材です。')
open(p,'w',encoding='utf-8').write(s);print('ok',UNQ)
