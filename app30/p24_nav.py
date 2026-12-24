# 12/24 23:06 下のメニュー：ほかの項目をタップした瞬間に、前の項目の光を消す
#  ・前の項目の色（文字・アイコン・まん中の丸の光）は、ゆっくり消さずにすぐ消す。新しい項目だけ、ふわっとつく
#  ・すべる光は、前の場所からすぐ消して、新しい場所にふわっと出す
#  ・タップしたら先にメニューの見た目を変えて、画面の切りかえ（重い処理）はその直後に回す
P='/home/claude/neochi-app/www/index.html';s=open(P,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
rep("document.querySelectorAll('nav.tabs button').forEach(b=>b.onclick=()=>go(b.dataset.tab));",
    "document.querySelectorAll('nav.tabs button').forEach(b=>b.onclick=()=>{const t=b.dataset.tab;if(!curTab||t===curTab){go(t);return}\n  /* 先に光だけ切りかえて1コマ描かせ、そのあとで画面を切りかえる */\n  document.querySelectorAll('nav.tabs button').forEach(x=>x.setAttribute('aria-current',x===b?'page':'false'));requestAnimationFrame(()=>requestAnimationFrame(()=>go(t)))});")
rep("const mv=()=>{const b=inn.querySelector('button[aria-current=\"page\"]');if(!b){g.style.opacity='0';return}g.style.opacity='';g.classList.toggle('oncenter',b.classList.contains('center'));g.style.width=(b.offsetWidth-8)+'px';g.style.transform=`translateX(${b.offsetLeft+4}px)`};",
    "let last=null;const mv=()=>{const b=inn.querySelector('button[aria-current=\"page\"]');if(!b){g.style.opacity='0';return}const ch=b!==last;last=b;\n    if(ch){g.style.transition='none';g.style.opacity='0'}/* 前の場所の光は、すぐ消す */\n    g.classList.toggle('oncenter',b.classList.contains('center'));g.style.width=(b.offsetWidth-8)+'px';g.style.transform=`translateX(${b.offsetLeft+4}px)`;\n    if(ch){void g.offsetWidth;g.style.transition='opacity .26s ease';g.style.opacity=''}else g.style.opacity=''};")
CSS='''<style>
/* ===== 12/24夜：下のメニュー。前に選んでいた項目の光は、ほかをタップした瞬間に消す（つくほうだけ、ふわっと） ===== */
nav.tabs button,nav.tabs svg{transition:none!important}
nav.tabs button[aria-current="page"]{transition:color .26s ease!important}
nav.tabs button[aria-current="page"] svg{transition:fill .26s ease,stroke .26s ease!important}
nav.tabs button.center .ic{transition:transform .55s cubic-bezier(.22,.61,.36,1)!important}
nav.tabs button.center[aria-current="page"] .ic{transition:transform .55s cubic-bezier(.22,.61,.36,1),box-shadow .26s ease,background-color .26s ease!important}
</style>
'''
k=s.rindex('</body>');s=s[:k]+CSS+s[k:];open(P,'w',encoding='utf8').write(s);print('ok')
