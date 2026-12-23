# 12/23夕：ホームのカード2種を低く。最近追加された音＝NEWを右上へ／前回のつづき＝再生ボタンをアイコンの隣、「Nつの音」を右下（今日の隣）へ
P='/home/claude/neochi-app/www/index.html';s=open(P).read()
old="#recentList .rcc b{font:700 13px/1.3 var(--font-display)}\n"
assert s.count(old)==1
new=old+'''/* ===== 12/23夕：最近追加された音・前回のつづきのカードを低く（150→124px）。NEWは右上、再生ボタンはアイコンの隣、「Nつの音」は右下（今日の隣） ===== */
#newBox .nwc,#recentList .rcc{height:124px}
#newBox .nwc .nwico,#recentList .rcc .nwico{margin:0}
#newBox .nwc b,#recentList .rcc b{margin-top:auto}
#newBox .nwc>.nwnew{position:absolute;top:12px;right:11px}
#newBox .nweq{top:auto;bottom:13px}
#newBox .nwlk{position:static;margin-top:3px}#newBox .nwc.lk small{display:none}
#recentList .rcp{top:20px;right:11px;width:28px;height:28px}
#recentList .rcb{position:absolute;right:10px;bottom:9px}
'''
s=s.replace(old,new);open(P,'w').write(s);print('ok')
