# アイコン：輪郭はすべて白、塗れる形はテーマに合う色で塗る。塗れない線だけのアイコンは、白い線の下に色の帯を敷く。
# 歩く音のシリーズは、同じ歩く人に、場所ごとの小さな目印（木・ベンチ・葉・枝・雪・砂・砂利）だけを変える
import json
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
PER='<g transform="translate(-3.6 .2) scale(.9)"><path d="M12 4a1 1 0 1 0 2 0a1 1 0 1 0 -2 0Z"/><path d="M7 21l3 -4"/><path d="M16 21l-2 -4l-3 -3l1 -6"/><path d="M6 12l2 -3l4 -1l3 3l3 1"/></g>'
MOT={
 'wk_forest':'<path d="M19.5 10.5l3.3 6h-6.6Z"/><path d="M19.5 16.5v3.5"/>',
 'wk_park':'<path d="M15.6 16.2h7.2"/><path d="M16.2 16.2v3.6"/><path d="M22.2 16.2v3.6"/><path d="M15.6 13.8h7.2v2.4h-7.2Z"/>',
 'wk_leaf':'<path d="M15.8 20.5c0 -4.2 3 -6.8 6.8 -6.8c0 3.8 -2.7 6.8 -6.8 6.8Z"/><path d="M15.8 20.5l4.2 -4.2"/>',
 'wk_twig':'<path d="M15 20l8 -3.2"/><path d="M18.4 18.6l1.4 -2.4"/><path d="M20.9 17.6l.9 1.7"/><path d="M19.8 16.2c.3 -1.5 1.5 -2.2 2.8 -2c-.2 1.4 -1.3 2.2 -2.8 2Z"/>',
 'wk_snow':'<path d="M19.5 11.5v8"/><path d="M16 13.5l7 4"/><path d="M16 17.5l7 -4"/><path d="M18.5 15.5a1 1 0 1 0 2 0a1 1 0 1 0 -2 0Z"/>',
 'wk_snowforest':'<path d="M19.5 10.5l3.3 6h-6.6Z"/><path d="M19.5 16.5v3.5"/><path d="M16.2 9.6a.7 .7 0 1 0 1.4 0a.7 .7 0 1 0 -1.4 0Z"/><path d="M21.8 8.8a.7 .7 0 1 0 1.4 0a.7 .7 0 1 0 -1.4 0Z"/>',
 'wk_beach':'<path d="M15 19.6c1.2 -1 2.3 -1 3.5 0s2.3 1 3.5 0"/><path d="M18.2 12.4a1.9 1.9 0 1 0 3.8 0a1.9 1.9 0 1 0 -3.8 0Z"/>',
 'wk_gravel':'<path d="M15.6 20a1 1 0 1 0 2 0a1 1 0 1 0 -2 0Z"/><path d="M18.4 19.6a1.2 1.1 0 1 0 2.4 0a1.2 1.1 0 1 0 -2.4 0Z"/><path d="M21.2 20.4a.9 .9 0 1 0 1.8 0a.9 .9 0 1 0 -1.8 0Z"/><path d="M17.4 17.4a.8 .8 0 1 0 1.6 0a.8 .8 0 1 0 -1.6 0Z"/><path d="M20.4 17.2a.7 .7 0 1 0 1.4 0a.7 .7 0 1 0 -1.4 0Z"/>',
}
COL={'wk_forest':'#6fb38a','wk_park':'#8cc46a','wk_leaf':'#e0904c','wk_twig':'#b08a60','wk_snow':'#b8d4ee','wk_snowforest':'#8fc3d6','wk_beach':'#e6c27a','wk_gravel':'#aaa49a','tb_plant_2':'#6fb38a'}
IDS={'s22':'wk_forest','p11':'wk_park','p51':'wk_leaf','s26':'wk_twig','s106':'wk_snow','n18_fs558215':'wk_snowforest','n18_fs383490':'wk_beach','n18_fs411206':'wk_gravel'}
I={k:PER+v for k,v in MOT.items()}
# 塗れない線のアイコン：白い線の下に色の帯（.du）
a="  I[k]=h;ICON_FILL[k]=any}})();"
b="  if(!any)h='<g class=\"du\">'+h+'</g>'+h;I[k]=h;ICON_FILL[k]=any}})();"
rep(a,b)
rep("const ICON_FILL={};","/* 歩く音のシリーズ：同じ歩く人＋場所の目印（人の形は Tabler Icons の walk をもとに） */\nObject.assign(I,"+json.dumps(I,ensure_ascii=False,separators=(',',':'))+");\nconst ICON_FILL={};")
a="const ICON_UNQ="
i=s.index(a)+len(a);u,end=json.JSONDecoder().raw_decode(s[i:]);u.update(IDS)
assert len(set(u.values()))==len(u)
s=s[:i]+json.dumps(u,separators=(',',':'))+s[i+end:]
# 色：ICON_COL に（ICON_UNQ の適用より前に）
a="Object.assign(ICON_COL,{campfire:"
rep(a,"Object.assign(ICON_COL,"+json.dumps(COL)+");"+a)
css=r"""
/* アイコン：輪郭は白で統一、中は色で塗る。線だけのアイコンは線の下に色の帯 */
.tile .tag.nofill .dot svg,.mini.ico.nofill .dot svg,.tile .tag .dot svg{stroke:#fff!important}
.du{display:none}
.tag .dot svg .du,.mini.ico .dot svg .du,.nwico svg .du{display:inline;stroke:color-mix(in srgb,var(--ic2) 80%,transparent)!important;stroke-width:3.2!important;opacity:.5}
.tag .dot svg .du .f,.mini.ico .dot svg .du .f{fill:none!important}
html.light .du{display:none!important}
"""
i=s.rfind('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
