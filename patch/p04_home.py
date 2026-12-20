# いまの気分を9つ・33ミックスに（背景はGeminiの絵）、閉じるときもなめらかに。最近追加された音をカードに
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
a=s.index("const COND=[");b=s.index("let condSel='',condPlay='';")
s=s[:a]+open('/home/claude/work/patch/cond.js').read()+"const CDBG=new Set(COND.flatMap(c=>c.m.map((_,i)=>c.k+i)));\nconst cdStyle=(k,i)=>CDBG.has(k+i)?`--cvbg:url(img/cd/${k}${i}.jpg);background:linear-gradient(180deg,rgba(8,10,22,.05) 0%,rgba(8,10,22,.35) 45%,rgba(8,10,22,.88) 100%),url(img/cd/${k}${i}.jpg) center/cover`:'';\n"+s[b:]
rep("""return `<div class="condc cv${condPlay===key?' on':''}" data-cm="${i}" role="button" tabindex="0" style="${cvStyle(S.map(([x])=>x.id))}">""",
    """return `<div class="condc cv cdimg${condPlay===key?' on':''}" data-cm="${i}" role="button" tabindex="0" style="${cdStyle(C.k,i)||cvStyle(S.map(([x])=>x.id))}">""")
# close animation
rep("box.querySelectorAll('[data-cd]').forEach(b=>b.onclick=()=>{const was=condSel;condSel=condSel===b.dataset.cd?'':b.dataset.cd;renderCond();",
    "box.querySelectorAll('[data-cd]').forEach(b=>b.onclick=()=>{const was=condSel;if(was&&was===b.dataset.cd){const r0=box.querySelector('.condrail');if(r0&&!r0._closing){/* 閉じるときも、ゆっくりたたむ */r0._closing=1;b.setAttribute('aria-pressed','false');r0.style.overflowY='hidden';r0.style.maxHeight=r0.scrollHeight+'px';void r0.offsetHeight;r0.style.transition='max-height .42s cubic-bezier(.4,0,.2,1),opacity .36s,transform .42s';r0.style.maxHeight='0px';r0.style.opacity='0';r0.style.transform='translateY(-6px)';setTimeout(()=>{condSel='';renderCond()},430)}return}condSel=condSel===b.dataset.cd?'':b.dataset.cd;renderCond();")
# recently added
rep("const NEWB='t1220b';const NEWRE=[","const NEWB='t1220b';const RECENT_ADD=[")
rep("const NEWIDS=ALLS.filter(s=>!s.missing&&!s.hid&&s.file&&NEWRE.includes(s.id)).map(s=>s.id);",
    "const NEWRE=[];/* 12/20：新しい音はすべて判定ずみ。追加した音は「最近追加された音」に出す */const NEWIDS=ALLS.filter(s=>!s.missing&&!s.hid&&s.file&&NEWRE.includes(s.id)).map(s=>s.id);")
a=s.index("function renderNewest(){");b=s.index("\n",s.index("bindTiles(box,toggleSound);try{syncTiles0()}catch(_){}}",a))
s=s[:a]+open('/home/claude/work/patch/newest.js').read().strip()+s[b:]
css=open('/home/claude/work/patch/p04.css').read()
i=s.rfind('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
