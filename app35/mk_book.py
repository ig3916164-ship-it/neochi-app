# 飛び出す絵本（proto28/site8）を、アプリ用の部品 www/popbook.js と www/pb/ に作り替える
import re,os,json,shutil,sys
P='/home/claude/work/proto28/'
s=open(P+'site8/index.html',encoding='utf8').read()
CLS='scene stage mv fade pops pshd pc pgl bub star sway bobi drop flk leaf leaf2 fluff rip wd still eq stm binfo sw rchips rbar rgrid rafter under play links link rcnav rnb'.split()
IDS='scene mv ph_open ph_t1 ph_t2 ph_t3 pgc pops pshd bInfo bName bDesc bChips bBar bSt bAfter bPlay bPlayT bCopy bPrev bNext bPos'.split()
def css():
    c=s[s.index('/* ---------- ② 飛び出す絵本'):s.index('.toast{')];c=re.sub(r'\.cmp\{.*\n','',c);c=re.sub(r'\.seg\{display:none\}\n','',c)
    c=re.sub(r'\.sarr[^\n]*\n','',c);c=re.sub(r'\.bst[^\n]*\n','',c)
    c=re.sub(r'\.([a-z][a-z0-9]*)(?=[\s,{.:>\[])',lambda m:'.pb-'+m.group(1) if m.group(1) in CLS else m.group(0),c)
    c=c.replace('#bPos','#pb_bPos')
    ks=set(re.findall(r'@keyframes (\w+)',c))
    for k in ks:c=re.sub(r'(@keyframes |animation:)%s\b'%k,r'\1pb_'+k,c)
    c=c.replace('var(--gold)','var(--mint)').replace('var(--ink)','#1c2230').replace('var(--mu)','var(--muted)').replace('var(--tx)','var(--text)')
    c=re.sub(r'ZM,(NS,)?sans-serif','var(--font-display)',c).replace('NS,"Noto Sans JP",sans-serif','var(--font-body)')
    # 台のまわり：色でかぶせず、ふちを透かして、どのテーマの背景にもなじませる
    c=re.sub(r'\.pb-fade\{[^}]*\}','.pb-mv>img{-webkit-mask-image:linear-gradient(180deg,transparent 4%,#000 48%,#000 84%,transparent),linear-gradient(90deg,transparent 0,#000 20px,#000 370px,transparent 390px);-webkit-mask-composite:source-in;mask-image:linear-gradient(180deg,transparent 4%,#000 48%,#000 84%,transparent),linear-gradient(90deg,transparent 0,#000 20px,#000 370px,transparent 390px);mask-composite:intersect}',c)
    c+='''
#pbk{margin:0 -16px;padding-bottom:18px}#pbk .pb-scene{margin-top:-24px;height:calc(280px*var(--k,1));overflow:hidden}#pbk .pb-rcnav{margin-bottom:3px}#pbk .pb-binfo{min-height:236px}#pbk .pb-rchips{margin:7px 0 10px}#pbk .pb-rgrid{margin:6px 0 3px}#pbk .pb-rgrid div{height:29px}#pbk .pb-under{margin-top:8px}#pbk .pb-play{height:54px}
#pbk button{font:inherit;color:inherit;border:0;background:none;padding:0;cursor:pointer}
#pbk .pb-rnb{border:1px solid rgba(255,255,255,.18)}#pbk .pb-play{background:var(--mint);color:#1c2230;font:700 17px/1 var(--font-display)}#pbk .pb-link{height:44px;padding:0 14px;font-size:12.5px;color:var(--muted);text-decoration:underline;text-underline-offset:3px}
.pb-rgrid .pp b{color:var(--muted)}.pb-rgrid .pp small{font-size:10px}
html.light #pbk .pb-binfo p,html.light #pbk .pb-rchips span{color:var(--text)}html.light #pbk .pb-rchips span{background:rgba(0,0,0,.07)}html.light #pbk .pb-rnb{border-color:rgba(0,0,0,.2)}html.light #pbk #pb_bPos,html.light #pbk .pb-rafter{color:var(--text)}
'''
    return re.sub(r'\n+','\n',c)
def js():
    a=s.index('function dragX(');b=s.index('/* ---------- ① 扇のカード',a);drag=s[a:b]
    a=s.index('(function(){const sc=$');b=s.index('/* 見せ方の切りかえ */');j=s[a:b].rstrip()
    def r(x,y,n=1):
        nonlocal j
        assert j.count(x)==n,(j.count(x),x[:90]);j=j.replace(x,y)
    r('(function(){const sc=$','const N=R.length;const sc=$');assert j.endswith('})();');j=j[:-5]
    for i in sorted(IDS,key=len,reverse=True):
        if i.startswith('ph_'):continue
        j=re.sub(r"\$\('#%s'\)"%i,"$('#pb_%s')"%i,j)
    r("$('#ph_'+n)","$('#pb_ph_'+n)")
    j=j.replace("$('#bClose').onclick=closeBook;",'')
    for c in sorted(CLS,key=len,reverse=True):
        j=re.sub(r'class="%s(?=[" $])'%c,'class="pb-'+c,j)
    r("className='pc'","className='pb-pc'");r("${kind||''}\" style=\"--h","${kind?'pb-'+kind:''}\" style=\"--h");r("still'?' still':''","still'?' pb-still':''")
    r("K.includes(' sway ')?'sway':K.includes(' bobi ')?'bobi':''","K.includes(' sway ')?'pb-sway':K.includes(' bobi ')?'pb-bobi':''")
    r("info.classList.add('sw')","info.classList.add('pb-sw')");r("info.classList.remove('sw')","info.classList.remove('pb-sw')")
    r("'ph/pg_r.jpg'","'pb/pg_r.jpg'");r("'ph/pg_l.jpg'","'pb/pg_l.jpg'");r('src="pop/','src="pb/pop/')
    r("function sheet(e){","function sheet(e){return set({open:[1,1]});")
    # 説明・ボタン：アプリの鍵・再生・コピーにつなぐ
    a=j.index('  function show(){');b=j.index('  function swapInfo()')
    j=j[:a]+r'''  function show(){const r=R[cur],RP=ramp(r.bg,r.steps.length),L=o.lock(cur);
    $('#pb_bPos').textContent=two(cur+1)+' / '+two(N);$('#pb_bName').textContent=r.name;$('#pb_bDesc').textContent=r.desc;
    $('#pb_bChips').innerHTML=[r.steps.length+'つの音','約'+r.mins+'分','朝まで'].concat(L?[L==='ad'?'広告で開く':'プレミアム']:[]).map(t=>`<span>${t}</span>`).join('');
    $('#pb_bBar').innerHTML=r.steps.map((z,k)=>`<i style="flex:${z[1]} 1 0;background:${RP[k]}"></i>`).join('');
    $('#pb_bSt').innerHTML=r.steps.map((z,k)=>`<div${z[2]?' class="pp"':''}><i style="background:${RP[k]}">${k+1}</i><b>${z[0]}</b><small>${z[2]?'準備中':z[1]+'分'}</small></div>`).join('');
    $('#pb_bAfter').innerHTML=MOON+`<span>おわったあとは、${r.base}が朝まで</span>`;
    $('#pb_bPlayT').textContent=L?(L==='ad'?'広告を見て開く':'プレミアム開放'):'このコースを流す'}
'''+j[b:]
    a=j.index("  document.querySelectorAll('[data-cm]')");b=j.index("  addEventListener('resize',()=>sheetNew(null));");j=j[:a]+j[b:]
    r("$('#pb_bPrev').onclick=()=>turn(-1);","$('#pb_bPrev').onclick=()=>turn(-1);") 
    a=j.index("  $('#pb_bCopy').onclick=()=>toast");b=j.index("  popSet(0);cover(1);")
    j=j[:a]+r'''  $('#pb_bCopy').onclick=()=>{if(!busy)o.copy(cur)};$('#pb_bPlay').onclick=()=>{if(!busy)o.play(cur)};
  /* となりのレシピの絵を先に読んでおく（めくった直後に絵が欠けないように） */
  const PL=new Set();function pre(){[cur-1,cur+1].forEach(i=>PTS[(i+N)%N].forEach(p=>{if(p[0].length>2&&!PL.has(p[0])){PL.add(p[0]);const m=new Image();m.src='pb/pop/'+p[0]+'.webp'}}))}
  popIn=()=>{if(busy)return;fit();busy=true;pop(0,true);tween(1700,t=>pop(t,true),()=>{pop(1,true);busy=false;pre()})};
  goTo=i=>{if(busy)return;cur=((i%N)+N)%N;popSet(cur);pop(1,true);show();pre()};
'''+j[b:]
    r("()=>{pop(1,true);busy=false})}\n  function turn","()=>{pop(1,true);busy=false;pre()})}\n  function turn");r("finish(n){cur=n;","finish(n){cur=n;o.moved&&o.moved(n);")
    r("popSet(0);cover(1);pop(0,true);show()","cur=o.start||0;popSet(cur);cover(1);pop(1,true);show()")
    r("  window.__go=i=>{cur=((i%N)+N)%N;popSet(cur);pop(1,true);show()};\n","")
    r('  let NEWCOL=true;\n','')
    H='''<div class="pb-scene" id="pb_scene"><div class="pb-stage"><div class="pb-mv" id="pb_mv">'''+''.join(f'<img id="pb_ph_{n}" src="pb/{n}.jpg" alt="" draggable="false">' for n in ('open',))+'''<canvas id="pb_pgc" width="10" height="10"></canvas><div class="pb-pops" id="pb_pops"><div class="pb-pshd" id="pb_pshd"></div></div></div></div></div>
<div class="pb-rcnav"><button class="pb-rnb" type="button" id="pb_bPrev" aria-label="まえのレシピ"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><span id="pb_bPos"></span><button class="pb-rnb" type="button" id="pb_bNext" aria-label="つぎのレシピ"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div>
<div class="pb-binfo" id="pb_bInfo"><h3 id="pb_bName"></h3><p id="pb_bDesc"></p><div class="pb-rchips" id="pb_bChips"></div><span class="pb-rbar" id="pb_bBar"></span><div class="pb-rgrid" id="pb_bSt"></div><div class="pb-rafter" id="pb_bAfter"></div></div>
<div class="pb-under"><button class="pb-play" type="button" id="pb_bPlay"><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg><span id="pb_bPlayT"></span></button><div class="pb-links"><button class="pb-link" type="button" id="pb_bCopy">自分用にコピーして編集</button></div></div>'''
    j=re.sub(r'const IM=\{\};\[[^\]]*\]','const IM={};["open"]',j)
    j=re.sub(r'  const SEQ=\[[^\]]*\];\n','  const SEQ=["open"];\n',j)
    return '''/* 公式レシピ：飛び出す絵本（12/24 採用、12/26 アプリに組みこみ）。work-tools の app35/mk_book.py が作る。直すときは、そちらを直して作りなおす */
(()=>{'use strict';
const $=q=>document.querySelector(q),two=v=>(v<10?'0':'')+v;
const CSS=%s;
%s
window.PopBook={mount(root,R,o){if(!document.getElementById('pbCss')){const st=document.createElement('style');st.id='pbCss';st.textContent=CSS;document.head.appendChild(st)}
  root.innerHTML='<div id="pbk">'+%s+'</div>';let popIn=null,goTo=null;
%s
  return {popIn:()=>popIn(),go:i=>goTo(i),show,cur:()=>cur}}}})();
'''%(json.dumps(css(),ensure_ascii=False),drag,json.dumps(H,ensure_ascii=False),j)
def build(W):
    os.makedirs(W+'pb/pop',exist_ok=True)
    for f in('open','pg_l','pg_r'):shutil.copy(P+f'site8/ph/{f}.jpg',W+f'pb/{f}.jpg')
    J=js();use=set(re.findall(r'\["([a-z]\w{2,})",',J))
    for n in sorted(use):
        f=P+f'site8/pop/{n}.webp'
        if os.path.exists(f):shutil.copy(f,W+f'pb/pop/{n}.webp')
        elif n not in('open',):print('部品なし',n)
    open(W+'popbook.js','w',encoding='utf8').write(J);return len(use)
if __name__=='__main__':os.makedirs('/tmp/w1/',exist_ok=True);print(build('/tmp/w1/'))
