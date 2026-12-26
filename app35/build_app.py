# 12/26夜：決まったUIをアプリに入れる。git の 772480b を元に、いつでも同じものを作り直せる： python3 build_app.py [出す場所]
import subprocess,sys,os,shutil,json,re
A='/home/claude/neochi-app/';W=sys.argv[1] if len(sys.argv)>1 else A+'www/'
sys.path[:0]=['/home/claude/work/scn33','/home/claude/work/proto28/b8']
import icol,mk_book
from patch_engine import patch as eng
from recipes import data
s=subprocess.run(['git','-C',A,'show','772480b:www/index.html'],capture_output=True,check=True).stdout.decode('utf8')
def r(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(c,a[:120]);s=s.replace(a,b)
s=eng(s);s=icol.patch(s)
# ───────── けしきシーン ─────────
S3='/home/claude/work/scn33/'
OPT=dict(fire='R1',moon='A',plane='H1',drive='K',aurora='N',tide='C',deep='U',train='B',hearth='D',riverfire='C',engawa='M',koi='N')
SC3='moon.webp ncl0.webp sakura.webp'.split()
r('<script defer src="scenes2.js?v=6"></script>','<script defer src="scenes2.js?v=7"></script><script defer src="scenes3.js?v=1"></script><script defer src="popbook.js?v=1"></script>')
r('src="aqua3d.js?v=4"','src="aqua3d.js?v=5"')
s=s.replace('.jpg?v=10','.jpg?v=11')
r("const HIDE_LAND=['riverfire'];","const HIDE_LAND=[];")
r(" ['deep','クジラの海','海の底から、クジラを見上げる',"," ['engawa','夜の風鈴の縁側','満月の縁側で、風鈴が小さくゆれる',['風鈴','鈴虫','虫の声','葉ずれ','風']],\n ['deep','クジラの海','海の底から、クジラを見上げる',")
r("const ok=x=>{try{return byId[id(x)]}catch(_){return false}};const ss=","const ok=x=>{const z=byName[x];return z&&!z.missing};/* 今ない音は、シーンに出さない */const ss=")
r("'窓の外を、星が流れていく'","'翼のむこうを、夜がゆっくり流れていく'")
r("'灯ろう流し'];\nconst ANI_ORD","'灯ろう流し','流れ星','クジラの海','夜の電車','暖炉','海辺の部屋','川辺の焚き火','夜の風鈴の縁側'];\nconst ANI_ORD")
r('const LAND_LINE={"fire":','const LAND_LINE={"engawa": [["#bfe6f7", "#6fa6e0"], "<path d=\\"M16 3v3\\"/><path d=\\"M7.5 16.500a8.500 8.500 0 1 1 17 0z\\"/><path d=\\"M16 16.500v5\\"/><rect x=\\"13.200\\" y=\\"21.500\\" width=\\"5.600\\" height=\\"7.500\\" rx=\\"1\\"/>", "<path d=\\"M12 11.500c1.500-1.800 3.200-1.800 4.200 0s2.700 1.800 3.800 0\\" stroke=\\"#ff9a86\\"/>"], "fire":')
r('"</g>"]};' if 0 else 'const LAND_LINE={"engawa":','const LAND_LINE={"meteor":[["#fff0b8","#8fb4f0"],"<path d=\\"M20 9l1.500 3.300 3.500.500-2.600 2.500.700 3.600-3.100-1.700-3.100 1.700.700-3.600L15 12.800l3.500-.500z\\"/><path d=\\"M13.500 17.500L5 26M11.500 13.500L6.500 18.500M17.500 21.500L12.500 26.500\\"/>",""],"deep":[["#9fdcf5","#4a86d8"],"<path d=\\"M4 17c0-5 5-8 11-8 5.500 0 8.500 2.500 9.500 6 .8.300 2-.200 3-2.500M24.500 15c1.200 0 2.800.500 3.500 2.500M4 17c1.500 4 6 6 11 5.500 5-.500 8.500-3 9.500-7.500\\"/><path d=\\"M4.500 18.500c4 1.500 8 1.200 11-1\\"/><circle cx=\\"9.500\\" cy=\\"14.500\\" r=\\".6\\"/>",""],"train":[["#ffd98a","#7a9be0"],"<rect x=\\"7\\" y=\\"4\\" width=\\"18\\" height=\\"19\\" rx=\\"4\\"/><path d=\\"M7 14.500h18M16 7.500v7\\"/><circle cx=\\"11.500\\" cy=\\"18.700\\" r=\\"1.100\\"/><circle cx=\\"20.500\\" cy=\\"18.700\\" r=\\"1.100\\"/><path d=\\"M11.500 23.500L8.500 28M20.500 23.500l3 4.500\\"/>",""],"hearth":[["#f0c8a0","#c0744a"],"<path d=\\"M4 8h24M6 8v20M26 8v20M4 28h24\\"/><path d=\\"M10.500 28V18a5.500 5.500 0 0 1 11 0v10\\"/>","<path d=\\"M16 17.500c1.800 2.400 3 4 3 6.300a3 3 0 0 1-6 0c0-1.500.700-2.600 1.700-3.600\\" stroke=\\"#ff8a4a\\"/>"],"searoom":[["#cfe4ff","#6f98d8"],"<rect x=\\"5\\" y=\\"5\\" width=\\"22\\" height=\\"18\\" rx=\\"2\\"/><path d=\\"M16 5v18M3.500 27h25\\"/><path d=\\"M7.500 18.500c1.400-1.200 2.800-1.200 4.200 0M20 18.500c1.400-1.200 2.800-1.200 4.200 0\\"/>","<circle cx=\\"21.500\\" cy=\\"11\\" r=\\"2.300\\" stroke=\\"#ffe2a0\\"/>"],"riverfire":[["#ffd36a","#f0603a"],"<path d=\\"M16 4c2.500 3.600 5.500 6 5.500 10a5.500 5.500 0 0 1-11 0c0-2.500 1.400-4.200 3-5.600 0 1.500.700 2.600 1.700 3 0-3.200.100-5 .800-7.400z\\"/>","<path d=\\"M4 23c3-1.800 5-1.800 8 0s5 1.800 8 0 5-1.800 8 0M4 27.500c3-1.800 5-1.800 8 0s5 1.800 8 0 5-1.800 8 0\\" stroke=\\"#5fb0f0\\"/>"],"engawa":')
r("const STRIP_SHORT={","const STRIP_SHORT={'夜の風鈴の縁側':'縁側','クジラの海':'クジラ','海辺の部屋':'海辺','川辺の焚き火':'川辺','雨の水たまり':'水たまり','朝焼けの海':'朝焼け','早朝の公園':'公園',")
r("t:'公式レシピは、タップで中身を見る',d:'カードをタップすると、流れる音と長さがわかります。「再生する」で始まり、下のバーからいつでも止められます。'","t:'公式レシピは、絵本をめくって選ぶ',d:'左右にスワイプすると、ページがめくれて次のレシピへ。「このコースを流す」で始まり、下のバーからいつでも止められます。'")
r("const LAND_SHORT={","const LAND_SHORT={meteor:'流れ星',deep:'クジラ',train:'電車',hearth:'暖炉',searoom:'海辺',riverfire:'川辺',engawa:'縁側',")
r("const LAND_FOCUS={","const LAND_FOCUS={engawa:.4,meteor:.35,deep:.4,train:.45,hearth:.55,searoom:.4,riverfire:.6,")
r("const SCTL={fire:[['a','火の強さ',.55]],","const SCTL={fire:[['a','火の強さ',.55]],hearth:[['a','火の強さ',.55]],riverfire:[['a','火の強さ',.55]],")
r("c==='a'&&/fire|candle/.test(sc.land)","c==='a'&&/fire|candle|hearth/.test(sc.land)")
# 雨や火のシーンで、主役の音が消えていたもの：今ある近い音を足す
for x,y in (("'月あかりの水面に、雨がしずかに落ちる',[","'小雨',"),("'月あかりのプールに、雨の輪がひろがる',[","'小雨',"),("'月を映す水たまりに、雨の輪と桜の花びら',[","'水たまりの雨',"),("'助手席から、雨の夜道をながめる',[","'車の中で聞く雨','車のワイパー',"),("'ぱちぱち燃える、石づくりの暖炉',[","'暖炉（小さな火）','薪ストーブ',")):r(x,x+y)
r("const RAIN_LV={'小雨':.35,","const RAIN_LV={'小雨':.35,'水たまりの雨':.5,'車の中で聞く雨':.55,")
r("function placeOrbit(){const el=$(\"#homeOrbit\");if(!el)return;","function placeOrbit(){const el=$(\"#homeOrbit\");if(!el||!$('#orbName'))return;")
# 見た目を選べるシーン（焚き火6つ・夜間飛行2つ）。選んだものを覚える
r("/* けしきのアイコン：線だけのシンプルな絵","""/* 見た目を選べるけしき：焚き火（6つとも採用）・夜間飛行（夜明け前と夜景） */
const LVAR={fire:['薪と場所',[['R1','乾いた薪'],['R2','白樺'],['R3','流木'],['R4','川原'],['R5','雪'],['R6','炭']]],plane:['時間',[['H1','夜明け前'],['J3','夜景']]]};
const LOPT="""+json.dumps(OPT)+""";
function lvarOf(k){const v=store.get('lvar',{})[k];return LVAR[k]&&LVAR[k][1].some(x=>x[0]===v)?v:LOPT[k]}
function lvarSet(k,v){const m=store.get('lvar',{});m[k]=v;store.set('lvar',m);if(window.SCN3)SCN3.opt[k]=v;document.querySelectorAll(`canvas.fsc[data-sc="${k}"]`).forEach(c=>{c._s=null;c._c=null;c._L=null});document.querySelectorAll(`[data-lv^="${k}:"]`).forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.lv===k+':'+v)));try{Z2.kick()}catch(_){}}
const lvThumb=k=>LVAR[k]&&lvarOf(k)!==LVAR[k][1][0][0]?`land_${k}_${lvarOf(k)}`:'land_'+k;
addEventListener('DOMContentLoaded',()=>{if(!window.SCN3)return;Object.keys(LOPT).forEach(k=>SCN3.opt[k]=lvarOf(k));delete SCN3.SC.sunrise;/* 朝焼けの海は、新しい雲がまだ決まっていないので前のまま */});
/* けしきのアイコン：線だけのシンプルな絵""")
r("""`<label class="svol srain"><svg viewBox="0 0 24 24">${c==='a'&&/fire|candle|hearth/""","""`<label class="svol srain"><svg viewBox="0 0 24 24">${c==='a'&&/fire|candle|hearth/""")
r("""aria-label="音量"></label>${(SCTL[sc.land]||[])""","""aria-label="音量"></label>${LVAR[sc.land]?`<div class="lvar" role="group" aria-label="${LVAR[sc.land][0]}をえらぶ">${LVAR[sc.land][1].map(([v,n])=>`<button type="button" data-lv="${sc.land}:${v}" aria-pressed="${lvarOf(sc.land)===v}">${n}</button>`).join('')}</div>`:''}${(SCTL[sc.land]||[])""")
r("    sl.querySelector('.spanel')?.addEventListener('click',e=>e.stopPropagation());","    sl.querySelectorAll('[data-lv]').forEach(b=>b.onclick=e=>{e.stopPropagation();const [k,v]=b.dataset.lv.split(':');lvarSet(k,v)});\n    sl.querySelector('.spanel')?.addEventListener('click',e=>e.stopPropagation());")
# 一覧：カード＝2列のタイル（B）、一覧＝帯（K）
a=s.index("  if(sv==='list')$('#sceneCards').innerHTML=show.map(");b=s.index("  document.querySelectorAll('#sceneCards [data-sc]').forEach(b=>{if(SCENES",a)
s=s[:a]+r'''  if(sv==='list')$('#sceneCards').innerHTML=show.map((i,q)=>{const sc=SCENES[i],lk=sc.locked&&!unl(sc),on=alive&&sceneIdx===i;
    return `<button class="kband${lk?' locked':''}${on?' on':''}" data-sc="${i}"><span class="kim" style="background-image:url(scn/${lvThumb(sc.land)}.jpg?v=11);background-position:50% ${Math.round((LAND_FOCUS[sc.land]||.45)*100)}%"></span><span class="kt"><small>${String(q+1).padStart(2,'0')}${on?'　再生中':lk?'　プレミアム':''}</small><b>${sc.name}</b><span>${sc.desc}</span></span><span class="kpl"><svg viewBox="0 0 24 24"><path d="M8.9 5.6v12.8L19.2 12z"/></svg></span></button>`}).join('');
  else $('#sceneCards').innerHTML=show.map(i=>{const sc=SCENES[i],lk=sc.locked&&!unl(sc),on=alive&&sceneIdx===i;
    return `<button class="btile${lk?' locked':''}${on?' on':''}" data-sc="${i}" style="background-image:url(scn/${lvThumb(sc.land)}.jpg?v=11);background-position:50% ${Math.round((LAND_FOCUS[sc.land]||.45)*100)}%">${sceneFavs.has(i)?'<span class="sfh">'+ICON_HEART+'</span>':''}${on?'<span class="pill on">再生中</span>':lk?'<span class="pill">プレミアム</span>':''}<span class="t"><b>${sc.name}</b><span>${sc.desc}</span></span></button>`}).join('');
'''+s[b:]
# ───────── 下のタブ「おすすめ」→「けしきシーン」、公式ミックスはサウンドの4つめへ ─────────
r("""['scene','おすすめ','<path d="M12 3.5l2.5 5.2 5.6.8-4.1 3.9 1 5.6-5-2.7-5 2.7 1-5.6-4.1-3.9 5.6-.8z"/>']""","""['scene','けしきシーン','<path d="M3 18l5-6.500 4 4.500 3-3.500 6 5.500z"/><circle cx="16.500" cy="7" r="2"/>']""")
r('<button data-mode="mix" aria-pressed="false">マイミックス</button>','<button data-mode="mix" aria-pressed="false">マイミックス</button><button data-mode="omix" aria-pressed="false">公式ミックス</button>')
r('<div class="hsPage" data-m="mix"><div class="hsList"></div></div>','<div class="hsPage" data-m="mix"><div class="hsList"></div></div><div class="hsPage" data-m="omix"><div class="hsList"></div></div>')
r("else if(k==='of'){ofSeg='mix';store.set('ofSeg','mix');go('scene')}","else if(k==='of'){setMode('omix')}")
r("if(st)st.classList.toggle('mixm',m==='mix')}{const qf","if(st)st.classList.toggle('mixm',m==='mix'||m==='omix')}{const qf")
r("  if(mode==='mix'){renderMixes();return}","  if(mode==='mix'){renderMixes();return}\n  if(mode==='omix'){renderOmixes();return}")
a=s.index("const OFSEG=[['mix'");b=s.index("/* 公式ミックスを流しているときの画面",a)
s=s[:a]+r'''let ofSeg='scene';/* 12/26：公式ミックスはサウンドのタブへ移したので、このタブはけしきシーンだけ */
function renderMixTab(){const v=$('#v-scene');if(v)v.dataset.seg='scene';try{renderScenes()}catch(e){dlog('scene NG '+e.message)}}
function setOfSeg(){}
/* 公式ミックス（サウンドのタブの4つめ） */
function renderOmixes(){const el=$('#soundList');if(!el)return;if(!active.size)omPlay='';const mk=OMIX_MONTH[new Date().getMonth()+1]||'snow',M=OMIX.find(o=>o.k===mk);
  el.innerHTML=`<div class="omhero">${omCard(M,true)}</div><h3 class="row-h">すべてのミックス<small class="omsub">${OMIX.length}種類</small></h3><div class="omgrid">${OMIX.filter(o=>o.k!==mk).map(o=>omCard(o)).join('')}</div>`;
  el.querySelectorAll('[data-om]').forEach(c=>c.onclick=()=>{const o=OMIX.find(x=>x.k===c.dataset.om);if(omPlay===o.k&&active.size){openOmx(o);return}initAudio();playMix({items:omItems(o)});omPlay=o.k;omSync();openOmx(o)})}
/* 流れているミックスの印を、出ている分だけつけかえる */
function omSync(){document.querySelectorAll('.hsList [data-om]').forEach(c=>{const on=omPlay===c.dataset.om&&active.size>0;if(c.classList.contains('on')===on)return;c.classList.toggle('on',on);const p=c.querySelector('.omp');if(p)p.innerHTML=on?CD_STOP:CD_PLAY})}
setInterval(()=>{if(curTab==='sound'&&mode==='omix'){if(!active.size)omPlay='';omSync()}},900);
'''+s[b:]
r("syncTiles();refresh();closeOmx();if(curTab==='scene')renderMixTab()}","syncTiles();refresh();closeOmx();omSync()}")
r("url(${cvUrl(o.k)})\">${big?","url(${o.img||cvUrl(o.k)})\">${big?");r('<div class="omx-bg" style="background-image:url(${cvUrl(o.k)})"></div>','<div class="omx-bg" style="background-image:url(${o.img||cvUrl(o.k)})"></div>')
r(" {k:'home',n:'ひだまりの部屋',d:'小さな火と時計の音。外は小雨',m:[['暖炉（小さな火）',.4],['小雨',.3],['時計の針',.2]]}];",""" {k:'home',n:'ひだまりの部屋',d:'小さな火と時計の音。外は小雨',m:[['暖炉（小さな火）',.4],['小雨',.3],['時計の針',.2]]},
 /* 12/26：公式レシピから移した4つ（同時に流すほうが合うもの） */
 {k:'rainnight',n:'雨の夜に深く眠る',d:'屋根の雨音に、遠くの雷と暖炉。朝まで雨が続きます',img:'img/cd/lonely2.jpg',m:[['屋根に落ちる雨',.5],['窓に当たる雨',.3],['遠雷',.25],['暖炉（小さな火）',.25]]},
 {k:'camp',n:'焚き火と虫の声',d:'森の焚き火のそばで、虫とカエルの声',img:'img/cv/fire2.jpg',m:[['焚き火のパチパチ',.5],['田の虫',.3],['カエル',.2],['葉ずれ',.2]]},
 {k:'library',n:'夜の図書館',d:'静かな図書館で、ページをめくる音と羽ペン',img:'img/cd/focus3.jpg',m:[['古い本をめくる',.4],['羽ペンで書く',.25],['時計の針',.2]]},
 {k:'beside',n:'隣の寝息で眠る',d:'小雨の夜、となりの寝息と心音',img:'img/cd/lonely1.jpg',m:[['小雨',.35],['寝息',.4],['心音',.25]]}];""")
# 公式ミックスの中で、名前が変わって／消えて鳴らなくなっていた音を、今ある音につなぎ直す
a=s.index('const OMIX=[');b=s.index('/* 今月の公式ミックス',a);o=s[a:b]
for x,y in(("['虫',","['田の虫',"),("['冬の風 2',","['冬の風',"),("['宇宙 2',","['宇宙',")):o=o.replace(x,y)
s=s[:a]+o+s[b:]
# go('sound',{mode}) と横スクロール
r("const m0=opt.mode==='mix'?'mix':'sound';","const m0=opt.mode==='mix'||opt.mode==='omix'?opt.mode:'sound',mx0=m0!=='sound';")
r("$('#chips').style.display=m0==='mix'?'none':'';","$('#chips').style.display=mx0?'none':'';");r("st.classList.toggle('mixm',m0==='mix')}const q=","st.classList.toggle('mixm',mx0)}const q=")
r("const M=['sound','music','mix'],pages=","const M=['sound','music','mix','omix'],pages=");r("const mem=[null,null,null];","const mem=[null,null,null,null];");r("const sigs=[null,null,null],","const sigs=[null,null,null,null],")
r(":['x',JSON.stringify(mixes)].join('|')}",":k===2?['x',JSON.stringify(mixes)].join('|'):'o'}")
r("      const m=shifted&&(m0==='mix'||cur===2)?'music':m0;","      const m=shifted&&!keep&&(m0==='mix'||m0==='omix'||cur===2)?'music':m0;")
r("if(st)st.classList.toggle('mixm',m==='mix')}};\n    let hxH=0;","if(st)st.classList.toggle('mixm',m==='mix'||m==='omix')}};\n    let hxH=0;")
r("let cur=0,shifted=false,","let cur=0,keep=false,/* マイミックス⇄公式ミックス：どちらも検索をたたむので、上の部分は動かさない */shifted=false,")
r("    function shift(){","    function shift(f){keep=cur===3||(cur===2&&f>cur);")
r("      if(st){st.classList.add('hxm');if(cur===2)","      if(st&&keep){st.classList.add('hxm');hxH=0}else if(st){st.classList.add('hxm');if(cur===2)")
r("k===cur?(k===2?-hxH:0):(mem[k]!=null?mem[k]-pt:off-(k===2?hxH:0))","k===cur?(k>=2?-hxH:0):(mem[k]!=null?mem[k]-pt:off-(k>=2?hxH:0))")
r("if(!shifted&&Math.abs(f-cur)>.01)shift();","if(!shifted&&Math.abs(f-cur)>.01)shift(f);")
r("st.classList.toggle('mixm',mode==='mix');","st.classList.toggle('mixm',mode==='mix'||mode==='omix');")
r("shifted=false;off=0;hxH=0;setH();","shifted=false;keep=false;off=0;hxH=0;setH();")
r("if(i===cur)return;if(dirty.has(M[i]))renderAt(i);P.scrollTo(","if(i===cur)return;if((cur===3&&i<2)||(cur<2&&i===3)){setMode(M[i]);scrollTo(0,0);return}if(dirty.has(M[i]))renderAt(i);P.scrollTo(")
r("    else if(curTab==='scene'){const k=OFSEG.findIndex(x=>x[0]===ofSeg),n=k+(dx<0?1:-1);if(n>=0&&n<OFSEG.length&&!(ofSeg==='scene'&&typeof pagerOpen!=='undefined'&&pagerOpen))setOfSeg(OFSEG[n][0])}\n","")
r("if(curTab==='sound'){const M=['sound','music','mix'];","if(curTab==='sound'){const M=['sound','music','mix','omix'];")
r("サウンド・おすすめと同じ","サウンド・けしきシーンと同じ")
# ───────── 公式レシピ：飛び出す絵本・30レシピ ─────────
R=data()
for q in R:
    for x in q['steps']:
        if x[0]=='手をさする音':x[0]='手をさする音（自分で録った音）'
a=s.index("const OFFICIAL=[\n");b=s.index("/* ---------- テスト用：今回の新しい音（NEW）と公式レシピ（仮） ---------- */")
J=json.dumps([[q['key'],q['name'],q['desc'],q['base'],q['tier'],q['bg'],q['steps']] for q in R],ensure_ascii=False,separators=(',',':'))
s=s[:a]+'''/* 公式レシピ30（12/25・26 採用。飛び出す絵本）：[キー, 名前, 説明, 朝まで残る音, 区分（仮）, 色, [[音, 分]…]]。まだ音のない項目は、絵本では「準備中」と出し、流すときは飛ばす */
const OFFICIAL_SRC='''+J+''';
const OFFICIAL=OFFICIAL_SRC.map(([k,n,d,b,t,c,st],i)=>{const has=x=>byName[x]&&!byName[x].missing;const q=RC(n,d,'c'+(i%5+1),t!=='free',b,st.filter(x=>has(x[0])).map(x=>[x[0],x[1],'C']),{bgm:''});return Object.assign(q,{key:k,tier:t,col:c,book:st.map(x=>[x[0],x[1],!has(x[0])]),baseN:b})});
const OFFICIAL_PREP=[];
'''+s[b:]
i=s.index("const OC_ART={0:");j=s.index("\n",i);s=s[:i]+"const OC_ART=Object.fromEntries(OFFICIAL.map((r,i)=>[i,`pb/art/${r.key}.jpg`]));"+s[j:]
i=s.index("const OC_BG={0:");j=s.index("\n",i);s=s[:i]+"const OC_BG=Object.fromEntries(OFFICIAL.map((r,i)=>[i,r.col]));"+s[j:]
i=s.index('  <div class="myhero"><div class="myhero-t"><small>OFFICIAL RECIPES');j=s.index('<div class="ogrid" id="officialRecipes"></div>',i);s=s[:i]+'  <div id="officialRecipes"></div>'+s[j+len('<div class="ogrid" id="officialRecipes"></div>'):]
r("  try{renderOffCands()}catch(e){}\n","")
i=s.index("  $('#officialRecipes').innerHTML=OFFICIAL.map(");j=s.index("\n",i);s=s[:i]+"  try{bookSync()}catch(e){dlog('book NG '+e.message)}"+s[j:]
r("function renderRecipe(){\n","""/* 公式レシピの絵本。タブを開いたら、もう本がひらいていて、絵がひとつずつ飛び出す */
let BK=null;
function bookSync(){const el=$('#officialRecipes');if(!el||!window.PopBook)return;if(BK){BK.show();return}
  BK=PopBook.mount(el,OFFICIAL.map(r=>({name:r.name,desc:r.desc,mins:r.book.reduce((a,x)=>a+x[1],0),steps:r.book.map(x=>[x[0].replace(/（自分で録った音）/,''),x[1],x[2]]),base:r.baseN,bg:r.col})),{start:Math.min(store.get('bookPos',0),OFFICIAL.length-1),moved:i=>store.set('bookPos',i),
    lock:i=>{const r=OFFICIAL[i];return r.locked&&!unl(r)?r.tier:''},
    play:i=>{const r=OFFICIAL[i];if(r.locked&&!unl(r)){paywall(undefined,r);return}if(!r.steps.length){toast('このレシピの音は準備中です');return}playRecipe(r)},
    copy:i=>{const r=OFFICIAL[i];if(r.locked&&!unl(r)){paywall(undefined,r);return}recCopy(r)}})}
function recCopy(r){if(myLimitHit())return;const c=JSON.parse(JSON.stringify(r));['official','locked','tier','key','col','book','baseN'].forEach(k=>delete c[k]);c.official=false;c.name=r.name+'（自分用）';editRecipe(c,null)}
function bookPop(){if(BK&&rmode==='official')requestAnimationFrame(()=>BK.popIn())}
function renderRecipe(){
""")
r("document.querySelectorAll('nav [data-tab=\"recipe\"]').forEach(b=>b.addEventListener('click',()=>setRMode('official')));","document.querySelectorAll('nav [data-tab=\"recipe\"]').forEach(b=>b.addEventListener('click',()=>{setRMode('official');bookPop()}));")
r("const NO='#npf,#vcf,#hsPager,","const NO='#npf,#vcf,#hsPager,#pb_scene,")
r("const COND_X={sleep:['vc:vc_sheepE','vc:vc_medi40','rc:0'],relax:['vc:vc_medi30','rc:5'],calm:['vc:vc_medi10','vc:vc_story10'],stress:['vc:vc_medi30','rc:2'],think:['vc:vc_medi10','vc:vc_sheepE'],lonely:['vc:vc_story30','rc:7'],wake:['vc:vc_medi10','vc:vc_sheepL'],nap:['vc:vc_story10'],focus:['rc:3']};",
  "const RCI=k=>'rc:'+OFFICIAL.findIndex(r=>r.key===k);const COND_X={sleep:['vc:vc_sheepE','vc:vc_medi40',RCI('spa')],relax:['vc:vc_medi30',RCI('salon')],calm:['vc:vc_medi10','vc:vc_story10'],stress:['vc:vc_medi30',RCI('calm')],think:['vc:vc_medi10','vc:vc_sheepE'],lonely:['vc:vc_story30',RCI('lull')],wake:['vc:vc_medi10','vc:vc_sheepL'],nap:['vc:vc_story10'],focus:[RCI('write')]};")
r("vcFull(k)}else playRecipe(OFFICIAL[+k])}","vcFull(k)}else{const r=OFFICIAL[+k];if(r.locked&&!unl(r)){paywall(undefined,r);return}playRecipe(r)}}")
r('Z.FSV=FSV;Z.kick=','Z.FSV=FSV;Z.draw=sceneDraw;Z.kick=')
# ───────── CSS ─────────
CSS='''<style>
/* ===== 12/26夜：けしきシーンの一覧（カード＝2列のタイル／一覧＝帯） ===== */
#v-scene #mixTab{display:none!important}
.btile{position:relative;aspect-ratio:3/4;border:0;padding:0;border-radius:16px;overflow:hidden;background:#0b1424 center/cover no-repeat;color:#fff;text-align:left;cursor:pointer;font:inherit}
.btile::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 52%,rgba(10,12,26,.86) 100%)}
.btile .t{position:absolute;left:12px;right:10px;bottom:11px;z-index:2}.btile .t b{display:block;font:700 15px/1.3 var(--font-display)}.btile .t span{display:block;margin-top:3px;font-size:11px;color:#cfccc2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.btile .pill{position:absolute;top:9px;left:9px;z-index:2;font-size:10.5px;padding:3px 8px;border-radius:999px;background:rgba(0,0,0,.5);color:#fff}.btile .pill.on{background:var(--mint);color:#1c2230;font-weight:700}
.btile.on{box-shadow:0 0 0 2px var(--mint)}.btile .sfh{position:absolute;top:8px;right:8px;z-index:2;width:26px;height:26px;border-radius:50%;background:rgba(10,16,28,.55);display:grid;place-items:center}.btile .sfh svg{width:14px;height:14px;fill:#f2768b;stroke:none}
#sceneCards{gap:10px}#sceneCards.slist{gap:10px}
.kband{position:relative;width:100%;height:92px;border:0;padding:0;border-radius:18px;overflow:hidden;display:flex;align-items:center;text-align:left;background:#1b2038;color:#f1ecdf;cursor:pointer;font:inherit}
.kband .kim{position:absolute;right:0;top:0;bottom:0;width:64%;background-size:cover;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 46%);mask-image:linear-gradient(90deg,transparent 0,#000 46%)}
.kband .kt{position:relative;z-index:2;padding-left:18px;width:58%;box-sizing:border-box}.kband .kt small{font-size:10px;color:var(--mint);letter-spacing:.12em}.kband .kt b{display:block;font:700 16px/1.3 var(--font-display);margin-top:3px;white-space:nowrap}.kband .kt span{display:block;font-size:11px;color:#a9adbf;margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kband .kpl{position:absolute;right:14px;top:50%;margin-top:-20px;z-index:2;width:40px;height:40px;border-radius:50%;background:rgba(241,236,223,.94);display:grid;place-items:center}.kband .kpl svg{width:16px;height:16px;fill:#1b2038;margin-left:2px}
.kband.on{box-shadow:0 0 0 2px var(--mint)}
/* 見た目を選ぶ（焚き火・夜間飛行） */
.lvar{display:flex;gap:7px;overflow-x:auto;scrollbar-width:none;margin:10px -18px 0;padding:0 18px}.lvar::-webkit-scrollbar{display:none}
.lvar button{flex:none;height:36px;padding:0 14px;border-radius:18px;border:1px solid rgba(255,255,255,.28);background:rgba(10,14,28,.42);color:#fff;font:600 12.5px var(--font-body);cursor:pointer}.lvar button[aria-pressed=true]{background:var(--mint);border-color:var(--mint);color:#1c2230}
/* 下のメニュー・サウンドの上の並び：文字が増えたぶん、はみ出さないように */
nav.tabs button[data-tab="scene"]{white-space:nowrap;letter-spacing:-.02em}
#v-sound .modes button{font-size:12px!important;padding-left:0;padding-right:0}
</style>
'''
assert s.count('</head>')==1;s=s.replace('</head>','</head>');k=s.rindex('</body>');s=s[:k]+CSS+s[k:]
os.makedirs(W,exist_ok=True)
if os.path.islink(W+'index.html'):os.unlink(W+'index.html')
open(W+'index.html','w',encoding='utf8').write(s)
for a,b in(('scenes3.js','scenes3.js'),('scenes2_new.js','scenes2.js'),('aqua3d_new.js','aqua3d.js')):
    if os.path.islink(W+b):os.unlink(W+b)
    shutil.copy(S3+a,W+b)
os.makedirs(W+'sc3',exist_ok=True)
if not os.path.islink(W+'sc3'):
    for f in json.load(open('/home/claude/work/app35/sc3_use.json'))+['moon.webp']:shutil.copy(S3+'sc3/'+f,W+'sc3/'+f)
for f in os.listdir('/home/claude/work/app35/land'):shutil.copy('/home/claude/work/app35/land/'+f,W+'scn/'+f)
print('book',mk_book.build(W));os.makedirs(W+'pb/art',exist_ok=True)
for f in os.listdir('/home/claude/work/app35/art'):shutil.copy('/home/claude/work/app35/art/'+f,W+'pb/art/'+f)
print('index',len(s))
