# サウンド／ミュージック／マイミックス：指に吸いつく本物の横スクロール（scroll-snap）に作り直す。速くはらっても止まらない
import re
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
rep('  <div id="soundList"></div>\n</div></section>',
    '  <div class="hspager" id="hsPager"><div class="hsPage" data-m="sound"><div class="hsList" id="soundList"></div></div><div class="hsPage" data-m="music"><div class="hsList"></div></div><div class="hsPage" data-m="mix"><div class="hsList"></div></div></div>\n</div></section>')
# CSS の #soundList は、どのページの一覧にも効くように（強さはそのまま）
out=[];pos=0
for m in re.finditer(r'<style[^>]*>(.*?)</style>',s,re.S):
    out.append(s[pos:m.start(1)]);out.append(m.group(1).replace('#soundList',':is(#soundList,.hsList)'));pos=m.end(1)
out.append(s[pos:]);s=''.join(out)
rep("function renderSound(){\n  if(!window.__hsB&&window.__hsDrop&&curTab==='sound')setTimeout(window.__hsDrop,0);",
    "function renderSound(){\n  if(!window.__hsB&&window.__hpEnsure)window.__hpEnsure();\n  if(!window.__hsB&&window.__hsDrop&&curTab==='sound')setTimeout(window.__hsDrop,0);")
rep("renderSound=function(){clearTimeout(lzT);if(window.scrollY>40)return _rs.apply(this,arguments);",
    "renderSound=function(){if(window.__hsB)return _rs.apply(this,arguments);clearTimeout(lzT);if(window.scrollY>40)return _rs.apply(this,arguments);")
# 古い指ドラッグの横スワイプは使わない
rep("if(!g.bad&&!g.edge&&!hs&&curTab==='sound'&&hsM.includes(mode)&&","if(!g.bad&&!g.edge&&!hs&&!window.__hpOn&&curTab==='sound'&&hsM.includes(mode)&&")
rep("const NO='#mix,#mixDel,#mixEdit,","const NO='#hsPager,#mix,#mixDel,#mixEdit,")
js=open('/home/claude/work/patch/pager.js').read()
a="  setInterval(fabSync,500);fabSync();"
rep(a,a+"\n"+js)
rep("const r=c.apply(this,arguments);if(prev!==m){const t=SP[m]||0;","const r=c.apply(this,arguments);if(prev!==m&&!window.__hpSet){const t=SP[m]||0;")
css=open('/home/claude/work/patch/p11.css').read()
i=s.rfind('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
