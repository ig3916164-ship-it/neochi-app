# FREEチップは画面に固定しない／睡眠の記録の行はアップデートまで隠す／前回のつづきの▶を真ん中に
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
rep("#v-home>.hplan{position:fixed!important;top:calc(env(safe-area-inset-top) + 16px)!important;","#v-home>.hplan{position:absolute!important;top:calc(var(--ext,0px) + 16px)!important;")
rep("  rb.innerHTML=`<button class=\"recrow\" id=\"recCard\"","  rb.innerHTML='';rb.hidden=true;return;/* 睡眠の記録はアップデート後に作り直す */\n  rb.innerHTML=`<button class=\"recrow\" id=\"recCard\"")
rep('<i><svg viewBox="0 0 24 24"><path d="M8.9 5.6v12.8L19.2 12z"/></svg></i></small></button>','<i><svg viewBox="0 0 24 24"><path d="M8.2 5.8v12.4L18.6 12z"/></svg></i></small></button>')
rep(".recent .rc small i svg{width:11px;height:11px;fill:#151b34;margin-left:2px}",".recent .rc small i svg{width:11px;height:11px;fill:#151b34;margin-left:0}")
open(p,'w').write(s);print('ok')
