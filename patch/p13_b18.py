# 第18弾：合格40音をダウンロード式で追加（NEW）。アイコンは重ならないように、空いている形と Tabler Icons から
import json,re,os,math,sys
sys.path.insert(0,'/home/claude/work/tools')
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
d=json.load(open('/home/claude/work/b18/fin18.json'))
F='/home/claude/work/b18/flac/'
SEC={'生き物':('添い寝','soine'),'水辺':('水辺','nature'),'雨':('雨','nature'),'咀嚼':('音だけ','object'),'乗りもの':('乗りもの','env'),'家の中':('家の中','env'),
 '虫':('虫・カエル','animal'),'街':('街','env'),'音だけ':('音だけ','object'),'世界観':('世界観','world'),'メロディー':('メロディー','melody'),
 '冬':('森・風','nature'),'耳元':('ささやき','soine'),'日本らしさ':('水辺','nature'),'森':('森・風','nature'),'鳥':('鳥','animal'),'添い寝':('添い寝','soine')}
SPEC={'ホタルの川辺':('虫・カエル','animal'),'草原を渡る風':('森・風','nature'),'ネコの寝息':('添い寝','soine')}
# アイコン：base＝色のもとになる形、tb＝Tabler（無ければ base そのまま）
IC={'ホタルの川辺':('bug','bulb'),'草原を渡る風':('wind','windsock'),'雪の森を歩く':('snow','footsteps'),'ネコの寝息':('under_blanket',None),
 '鍋のことこと':('cup','cooker'),'サクサク食べる':('grains','cookie-man'),'ポテチを食べる':('paper',None),'チョコを食べる':('cup','chocolate'),
 'ゼロ距離の吐息':('mic_foam',None),'ししおどし':('pour',None),'濡れた道路の小雨':('city_rain',None),'葉に落ちる小雨':('tree_rain',None),
 '南国の森の小雨':('rain_gentle',None),'やわらかい雨と雨どい':('eaves_drip',None),'夜の川辺の小舟':('wave','sailboat-2'),'森の小さな流れ':('murmur',None),
 '湖畔のさざ波':('lake',None),'小石の浜の波':('sea','circles'),'夜の浜辺の波':('sea','sunset-2'),'遠くの滝':('mist_fine',None),'岸辺に寄せる水':('foam_water',None),
 '京都・鴨川の流れ':('wave','torii'),'深い海の底':('underwater',None),'真夜中の森':('owl',None),'カエルとコオロギの夜':('frog','haze-moon'),'夜の湖畔':('moon','tent'),
 '夜明けの小鳥たち':('pigeon',None),'扇風機':('wind','windmill'),'寝台列車':('bed',None),'夜のドライブ（車内）':('car','steering-wheel'),'山手線の車内':('train','bus-stop'),
 '夜の港':('city','ship'),'静かな夜の街':('alley2',None),'子犬のいびき':('snore',None),'りんごをかじる':('grains','apple'),'トーストを食べる':('grains','bread'),
 '砂浜を歩く':('steps','beach-bag'),'森の砂利道を歩く':('steps','walk'),'やさしいオルゴール':('bell','music-spark'),'竹のウィンドチャイム':('bell','bell-ringing')}
NEAR={'サクサク食べる','ポテチを食べる','チョコを食べる','ゼロ距離の吐息','りんごをかじる','トーストを食べる','ネコの寝息','子犬のいびき'}
CH=3400000
from gen_icons_lib import conv
ent=[];parts={};unq={};Iadd={};ids=[]
for x in d:
  n=x['n'];sec,c=SPEC[n] if n in SPEC else SEC[x['sec0']];base,tb=IC[n]
  sz=os.path.getsize(F+x['id']+'.flac')
  e={'id':x['id'],'n':n,'sec':sec,'c':c,'p':0,'icon':base,'file':'r:e/'+x['id'],'ok':1,'nw':1,'rz':[sz,0]}
  if n not in NEAR:e['d']='std'
  if x['aj']:e['aj']=x['aj']
  ent.append(e);ids.append(x['id'])
  if sz>CH:parts['e/'+x['id']]=math.ceil(sz/CH)
  if tb:
    k='tb_'+tb.replace('-','_');unq[x['id']]=k
    if ('"'+k+'":') not in s and k not in Iadd:Iadd[k]=conv(tb)
assert len(set(unq.values()))==len(unq)
def rep(a,b,cnt=1):
  global s
  assert s.count(a)==cnt,(s.count(a),a[:80]);s=s.replace(a,b)
i=s.index('const CATALOG=')+14;cat,end=json.JSONDecoder().raw_decode(s[i:])
assert not any(c['id'].startswith('n18_') for c in cat)
s=s[:i]+json.dumps(cat+ent,ensure_ascii=False,separators=(',',':'))+s[i+end:]
m=re.search(r'const RPARTS=(\{[^}]*\})',s);rp=json.loads(m.group(1));rp.update(parts)
s=s[:m.start(1)]+json.dumps(rp,ensure_ascii=False)+s[m.end(1):]
m=re.search(r'const ICON_UNQ=(\{[^}]*\})',s);u=json.loads(m.group(1));
assert not (set(unq.values())&set(u.values())),set(unq.values())&set(u.values())
u.update(unq);s=s[:m.start(1)]+json.dumps(u,separators=(',',':'))+s[m.end(1):]
rep("const ICON_FILL={};","/* 第18弾のアイコン：Tabler Icons（MIT License） */\nObject.assign(I,"+json.dumps(Iadd,ensure_ascii=False,separators=(',',':'))+");\nconst ICON_FILL={};")
m=re.search(r"const NEWB='([^']*)';const RECENT_ADD=(\[[^\]]*\]);",s);old=json.loads(m.group(2))
s=s[:m.start()]+"const NEWB='t1221';const RECENT_ADD="+json.dumps(ids+[k for k in old if k not in ids],ensure_ascii=False)+";"+s[m.end():]
for nm in ('WINTER_IDS',):
  pass
m=re.search(r'const WINTER_IDS=(\[[^\]]*\])',s);w=json.loads(m.group(1))+['n18_fs558215']
s=s[:m.start(1)]+json.dumps(w,ensure_ascii=False)+s[m.end(1):]
m=re.search(r'const JAPAN_IDS=(\[[^\]]*\])',s);j=json.loads(m.group(1))+['n18_ai_shishi','n18_fs22097']
s=s[:m.start(1)]+json.dumps(j,ensure_ascii=False)+s[m.end(1):]
open(p,'w').write(s);print('ok',len(ent),len(parts),len(Iadd))
json.dump(parts,open('/home/claude/work/b18/parts18.json','w'))
