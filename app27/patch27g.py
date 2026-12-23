# 12/23夜：カードの題名の上をそろえる／「Nつの音」をやめて、2つ以上のときだけアイコンの右下に「+1」「+2」
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
a="""<span class="nwnew rcb">${m.recipe?'レシピ':ids.length+'つの音'}</span>"""
assert s.count(a)==1;s=s.replace(a,"""${m.recipe?'<span class="nwnew rcb">レシピ</span>':''}""")
a="""<span class="nwico">${ico}</span><b>${nm}</b><small>${ago(x.at)}</small></button>`}).join('');"""
assert s.count(a)==1;s=s.replace(a,"""<span class="nwico">${ico}${!m.recipe&&ids.length>1?`<em class="rcn">+${ids.length-1}</em>`:''}</span><b>${nm}</b><small>${ago(x.at)}</small></button>`}).join('');""")
a="#recentList .rcb{position:absolute;right:10px;bottom:9px}"
assert s.count(a)==1;s=s.replace(a,a+"""
/* 12/23夜：題名の上をそろえる（1行でも2行でもアイコンのすぐ下から）。音が2つ以上なら、アイコンの右下に「+1」「+2」 */
#newBox .nwc b,#recentList .rcc b{margin-top:8px}
#newBox .nwc .nwico,#recentList .rcc .nwico{flex:none}
#newBox .nwc small,#recentList .rcc small{margin-top:auto}
#recentList .nwico{position:relative}
#recentList .rcn{position:absolute;right:-9px;bottom:-7px;min-width:22px;height:19px;padding:0 5px;box-sizing:border-box;border-radius:10px;background:#fff;color:#151b34;font:700 11px/19px var(--font-display);font-style:normal;text-align:center;box-shadow:0 2px 6px rgba(0,0,0,.3)}""")
open(p,'w').write(s);print('ok')
