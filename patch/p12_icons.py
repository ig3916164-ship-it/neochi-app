# 重なっていたアイコンを Tabler Icons（MIT）で描き分け。閉じた形は塗り、色もつける。クレジットに Tabler Icons
import json
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
G=json.load(open('/home/claude/work/icons_gen.json'))
rep("const ICON_FILL={};","/* 描き分け用：Tabler Icons（MIT License） */\nObject.assign(I,"+json.dumps(G['I'],ensure_ascii=False,separators=(',',':'))+");\nconst ICON_FILL={};")
a="ALLS.forEach(s=>{if(typeof ICON_ID!=='undefined'&&ICON_ID[s.id])s.icon=ICON_ID[s.id];if(typeof ICON_BY_NAME!=='undefined'&&ICON_BY_NAME[s.n0||s.n])s.icon=ICON_BY_NAME[s.n0||s.n]});"
rep(a,"const ICON_UNQ="+json.dumps(G['unq'],separators=(',',':'))+";\n"+a[:-3]+";if(typeof ICON_UNQ!=='undefined'&&ICON_UNQ[s.id]){const nk=ICON_UNQ[s.id];if(!ICON_COL[nk])ICON_COL[nk]=ICON_COL[s.icon]||(s.bgm?'#f3c242':'#8fb0c8');s.icon=nk}});")
rep("ノイズ・脳波系の音はアプリ内で作成しています。一部の効果音・音楽は AI（ElevenLabs）で生成しています。</p>`",
    "ノイズ・脳波系の音はアプリ内で作成しています。一部の効果音・音楽は AI（ElevenLabs）で生成しています。</p>\n  <h3 class=\"row-h\">アイコン</h3><p class=\"cr-n\">一部のアイコンは Tabler Icons（MIT License, Copyright (c) 2020-2024 Paweł Kuna）を使っています。</p>`")
i=s.rfind('</style>');s=s[:i]+".tile .tag.nofill .dot svg,.mini.ico.nofill .dot svg{stroke:color-mix(in srgb,var(--ic2) 72%,#fff)!important}\n"+s[i:]
open(p,'w').write(s);print('ok')
