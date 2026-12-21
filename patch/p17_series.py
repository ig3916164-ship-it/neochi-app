# アイコンの統一：シリーズごとに「同じ土台の形」＋右下の小さな丸い目印（中身だけ変える）でそろえる
import json,sys,re
sys.path.insert(0,'/home/claude/work/tools')
from gen_icons_lib import conv
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
CUSTOM={
 'stick':'<path d="M5 19L15.5 8.5"/><path d="M14.5 6a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0 -5 0Z"/>',
 'zigzag':'<path d="M3 15l3 -5l3 5l3 -5l3 5l3 -5l3 5"/>',
 'swab':'<path d="M7.5 16.5l9 -9"/><path d="M3.6 20.4a2.4 1.6 -45 1 0 3.4 -3.4a2.4 1.6 -45 1 0 -3.4 3.4Z"/><path d="M17 7a2.4 1.6 -45 1 0 3.4 -3.4a2.4 1.6 -45 1 0 -3.4 3.4Z"/>',
}
def part(n):return CUSTOM[n] if n in CUSTOM else conv(n)
DEEP='<path d="M11.6 10.4a1.1 1.1 0 1 0 2.2 0a1.1 1.1 0 1 0 -2.2 0Z"/>'
SLOW='<path d="M2 22.4c1.3 -1.2 2.7 -1.2 4 0s2.7 1.2 4 0"/>'
def comp(base,motif=None,extra=''):
    b=part(base)+extra
    if motif is None and not extra: return b
    if motif is None: return b
    out='<g transform="scale(.8)" stroke-width="1.56">'+b+'</g><circle cx="17.9" cy="17.9" r="6"/>'
    if motif!='':out+='<g transform="translate(13.1 13.1) scale(.4)" stroke-width="3.1">'+part(motif)+'</g>'
    return out
S={}
# 耳かき・耳のシリーズ（土台＝耳。耳の奥は耳の中に点）
E=[('n_pick','ear','stick',''),('n_pick_deep','ear','stick',DEEP),('n_pickA_deep','ear','sparkles',DEEP),('n_pickB_deep','ear','rotate',DEEP),
   ('n_pickC_deep','ear','zigzag',DEEP),('n_pickD_deep','ear','feather',DEEP),('r8_bamboo_deep','ear','arrows-left-right',DEEP),('r8_swab_deep','ear','swab',DEEP),
   ('s135','ear','droplet',''),('s135_deep','ear','droplet',DEEP),('p129_deep','ear','hand-stop',DEEP),('n_cup','ear','volume-off',''),('n_cupA','ear','cloud',''),
   ('n_cupB','ear','hand-grab',''),('v_mimifu','ear','wind',''),('x_hs_earoil','ear','bottle',''),('x_hs_earoil_deep','ear','bottle',DEEP),
   ('s57_deep','ear','droplet-heart',DEEP),('n_powder_deep','ear','brush',DEEP)]
for i,b,m,x in E:S[i]=('ser_ear_'+i,comp(b,m,x),None)
# キーボード
K=[('s91',None),('n_kb_silent','volume-off'),('n_kb_laptop','device-laptop'),('n_kb_thock2','circle-dot'),('n_kb_thock','wave-sine'),('n_kb_glass2','glass'),
   ('n_kb_wood2','leaf'),('n_kb_shizuka','cloud'),('n_kb_marsh','cookie'),('n_kb_gummy','candy'),('n_kb_ice','snowflake'),('n_kb_bubble','droplets'),('n_kb_type','pencil')]
for i,m in K:S[i]=('ser_kb_'+i,comp('keyboard',m),None)
# ノイズ（同じ波＋その色の丸）
N=[('s113','','#e8eef5'),('s114','','#f2a7c3'),('s116','','#7fcf8f'),('p54','','#6fa8f0'),('s117','','#a3a8b3'),('p55','','#b48cf0'),('s115','','#b07a4f'),
   ('qbrown_2','arrow-down','#b07a4f'),('qbrown_4','minus','#b07a4f'),('n16_fs83517','chevrons-down','#8a5a36'),('p98','','#4a4f5c'),('p56','flask','#e0bf62')]
for i,m,c in N:S[i]=('ser_nz_'+i,comp('wave-sine',m),c)
# 低音ドローン
D=[('p95',None),('qdrone_2','music'),('qdrone_3','mountain'),('qdrone_4','arrow-down'),('n16_syn_lowdrone','chevrons-down')]
for i,m in D:S[i]=('ser_dr_'+i,comp('volume',m),None)
# シャンプー・ヘッドスパ（土台＝頭）
H=[('n_shampoo_wash','sparkles'),('r8_shampoo','ear'),('r8_shampoo_f','grain'),('r8_foam','bubble'),('r8_foam_slow','feather'),('r8_shower','droplets'),('r8_towel','wind')]
for i,m in H:S[i]=('ser_hs_'+i,comp('user',m),None)
# 指でたたく（ゆっくりは下に波）
T=[('s67','circle',''),('s66','triangle',''),('s64','glass',''),('n16_fs716591','box',''),('p81','arrows-left-right',''),
   ('r9_tapfinger','circle',SLOW),('r9_tapnail','triangle',SLOW),('r9_tapglass','glass',SLOW)]
for i,m,x in T:S[i]=('ser_tap_'+i,comp('hand-finger',m,x),None)
# 手の音
for i,m in [('r8_hand',None),('r9_hands','microphone'),('r9_rub','arrows-left-right'),('n_pat','user')]:S[i]=('ser_hand_'+i,comp('hand-stop',m),None)
# 食べる音
for i,m in [('n18_fs551997','cookie'),('n18_fs180475','paper-bag'),('n18_fs446748','chocolate'),('n18_fs182861','apple'),('n18_fs488624','bread')]:S[i]=('ser_eat_'+i,comp('mood-tongue',m),None)
# ふわ息（ささやき）のオノマトペ：吹き出し＋目印
W=[('v_toron','mood-happy'),('v_suyasuya','bed-flat'),('v_utouto','eye-closed'),('v_kokkuri','mood-empty'),('v_munya','mood-tongue'),('v_yoshiyoshi','hand-love-you'),
   ('v_fukafuka','pillow'),('v_torotoro','droplet-half'),('v_pukapuka','lifebuoy'),('v_pokapoka','sun'),('v_nyannyan','cat'),('v_kotokoto','teapot'),('v_goshigoshi','brush'),
   ('v_kochokocho','mood-crazy-happy'),('v_suusuu','wind'),('v_mochimochi','circle-dashed'),('v_tekuteku','shoe')]
for i,m in W:S[i]=('ser_wh_'+i,comp('message-circle',m),None)
# 形だけだったもの
FROG='<path d="M3.5 15.5c0 -3.3 3.8 -5.5 8.5 -5.5s8.5 2.2 8.5 5.5s-3.8 4.5 -8.5 4.5s-8.5 -1.2 -8.5 -4.5Z"/><path d="M5.5 8.5a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0 -5 0Z"/><path d="M13.5 8.5a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0 -5 0Z"/><path d="M9 16c1.8 1 4.2 1 6 0"/>'
CRICKET='<path d="M5 15.5c0 -2.2 3 -4 7 -4s6.5 1.6 6.5 3.4s-2.6 3.1 -6.5 3.1s-7 -.3 -7 -2.5Z"/><path d="M18.3 13.6c1.3 -2.6 2.2 -5.6 2.2 -9"/><path d="M17.5 13c.2 -2.8 -.4 -5.8 -1.8 -8.5"/><path d="M8 17.6l-2 3"/><path d="M12 18l.5 3"/><path d="M9.5 11.8l-3.5 -2.3l-3 4.5"/>'
S['n_kaeru']=('ser_x_kaeru',FROG,'#7cc47a');S['p24']=('ser_x_cricket',CRICKET,'#9fb86a');S['p52']=('ser_x_wheel',conv('wheel'),'#e0b07a')
I={};COL={};UNQ={}
for i,(k,svg,c) in S.items():
    I[k]=svg;UNQ[i]=k
    if c:COL[k]=c
m=re.search(r'const ICON_UNQ=(\{[^}]*\})',s);u=json.loads(m.group(1))
known=set(re.findall(r'"id":"([^"]+)"',s))
miss=[i for i in UNQ if i not in known];assert not miss,miss
u.update(UNQ);assert len(set(u.values()))==len(u)
s=s[:m.start(1)]+json.dumps(u,separators=(',',':'))+s[m.end(1):]
rep("const ICON_FILL={};","/* シリーズでそろえたアイコン（Tabler Icons をもとに組み合わせ） */\nObject.assign(I,"+json.dumps(I,ensure_ascii=False,separators=(',',':'))+");\nconst ICON_FILL={};")
a="Object.assign(ICON_COL,{campfire:"
rep(a,"Object.assign(ICON_COL,"+json.dumps(COL)+");"+a)
open(p,'w').write(s);print('ok',len(S))
