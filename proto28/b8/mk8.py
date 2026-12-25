# 飛び出す絵本・16レシピ版（12/25夜）：build7.py をもとに、レシピを16個に入れかえ、レシピごとに「立つ絵」を出し分ける → build8.py → site8/index.html
import json,os,re,shutil,sys
sys.path.insert(0,'b8');from recipes import data;from layout import LAY,WAIT
from PIL import Image
s=open('build7.py',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
os.makedirs('site8',exist_ok=True)
for d in('ph','fonts','tex','img'):
    if os.path.isdir('site/'+d):shutil.copytree('site/'+d,'site8/'+d,dirs_exist_ok=True)
os.makedirs('site8/pop',exist_ok=True)
R=data();PTS=[];miss=[]
def size(n):
    f=f'site/pop/{n}.webp' if n.startswith('pt_') else f'b8/parts/{n}.webp'
    if not os.path.exists(f):return None
    if not os.path.exists(f'site8/pop/{n}.webp') or os.path.getmtime(f)>os.path.getmtime(f'site8/pop/{n}.webp'):shutil.copy(f,f'site8/pop/{n}.webp')
    return Image.open(f).size
for q in R:
    L=LAY.get(q['key']) or WAIT;q['ready']=q['key'] in LAY;out=[]
    for e in L:
        if e[0]=='P':
            _,n,cx,by,w,dl,rot,kind=e;z=size(n)
            if not z:miss.append(n);continue
            out.append([n,round(cx-w/2,1),round(by-w*z[1]/z[0],1),w,dl,rot,kind])
        else:
            if len(e[0])>2 and not size(e[0]):miss.append(e[0]);continue
            out.append(list(e))
    PTS.append(out)
if miss:print('まだない部品',miss)
a=s.index("D=json.load(open(");b=s.index("HTML=r'''");s=s[:a]+"R=__R__\n"+s[b:]
s=s.replace("R=__R__",'R='+repr(R),1)
r('<title>公式レシピの見せ方 試作</title>','<title>公式レシピの飛び出す絵本</title>')
r('<small>見せ方の試作</small>','<small>飛び出す絵本（28レシピ）</small>')
r("src=\"img/oc${i}.jpg\"","src=\"img/oc${i%10}.jpg\"")
r("open('site/index.html','w')","open('site8/index.html','w')")
CSS='''.seg{display:none}
.drop{width:1.5px;margin:0 auto;border-radius:1px;background:linear-gradient(rgba(200,222,255,0),rgba(214,232,255,.95));animation:fall var(--d,1s) linear var(--o,0s) infinite}
@keyframes fall{0%{transform:translateY(0);opacity:0}15%{opacity:1}80%{opacity:1}100%{transform:translateY(var(--h,70px));opacity:0}}
.flk{aspect-ratio:1;border-radius:50%;background:#f6eedb;animation:drift var(--d,7s) linear var(--o,0s) infinite}
.flk.leaf{border-radius:0 80% 0 80%;background:#c9995a}.flk.leaf2{border-radius:0 80% 0 80%;background:#a8683c}.flk.fluff{background:radial-gradient(closest-side,rgba(255,250,238,.95),rgba(255,250,238,0))}
@keyframes drift{0%{transform:translate(0,0) rotate(0);opacity:0}10%{opacity:1}50%{transform:translate(6px,calc(var(--h,60px)*.5)) rotate(90deg)}90%{opacity:1}100%{transform:translate(-3px,var(--h,60px)) rotate(200deg);opacity:0}}
.rip{aspect-ratio:1;border-radius:50%;border:1.2px solid rgba(236,213,146,.85);animation:rip var(--d,3.4s) ease-out var(--o,0s) infinite}
@keyframes rip{0%{transform:scale(.15);opacity:0}15%{opacity:.9}100%{transform:scale(1);opacity:0}}
.wd{white-space:nowrap;color:#f3e7c9;font-family:ZM,NS,sans-serif;font-weight:700;letter-spacing:.06em;animation:wd var(--d,7s) ease-in-out var(--o,0s) infinite}
@keyframes wds{0%,100%{opacity:1}50%{opacity:.55}}.wd.still{animation:wds 5s ease-in-out infinite}
@keyframes wd{0%{transform:translateY(8px);opacity:0}20%{opacity:.95}70%{opacity:.95}100%{transform:translateY(-14px);opacity:0}}
.eq{width:100%;border-radius:2px;background:linear-gradient(#ecd592,#c9a765);transform-origin:50% 100%;animation:eq var(--d,1.2s) ease-in-out var(--o,0s) infinite}
@keyframes eq{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}
.stm{animation:stm var(--d,5s) ease-in-out var(--o,0s) infinite}
@keyframes stm{0%{transform:translateY(8px) scaleX(.8);opacity:0}30%{opacity:.9}100%{transform:translateY(-10px) scaleX(1.15);opacity:0}}
.bobi{animation:bob 5.5s ease-in-out infinite}
@media (prefers-reduced-motion:reduce){.drop,.flk,.rip,.wd,.eq,.stm,.bobi{animation:none}}
.pops{position:absolute;'''
r('.pops{position:absolute;',CSS)
a=s.index("  const PT=[");b=s.index("  /* 下の説明 */")
JS=r'''  /* レシピごとの立つ絵。[名前,左,上,幅,出る順,傾き,動き,追加] */
  const PTS=__PTS__;
  const pops=$('#pops'),pshd=$('#pshd'),DU=.3;let PC=[];
  function mkp(a,k){const[n,x,y,w,dl,rot,kind,ex]=a,e=document.createElement('div'),K=' '+(kind||'')+' ',o=(m,q)=>(k*m%q).toFixed(2);e.className='pc';e.style.cssText=`left:${x}px;top:${y}px;width:${n==='w'?'auto':w+'px'}`;
    if(n==='s')e.innerHTML=`<div class="star" style="--d:${(2.4+k%3*.7).toFixed(1)}s;--o:-${o(.37,2)}s">${SP}</div>`;
    else if(n==='b')e.innerHTML=`<div class="bub" style="--d:${(4.2+k%4*.6).toFixed(1)}s;--o:-${o(.83,4)}s"></div>`;
    else if(n==='r')e.innerHTML=`<div class="drop" style="height:11px;--h:${ex||70}px;--d:${(.95+k%5*.12).toFixed(2)}s;--o:-${o(.31,1.4)}s"></div>`;
    else if(n==='f')e.innerHTML=`<div class="flk ${kind||''}" style="--h:${ex||60}px;--d:${(6+k%5*1.1).toFixed(1)}s;--o:-${o(1.7,7)}s"></div>`;
    else if(n==='rp')e.innerHTML=`<div class="rip" style="--o:-${o(1.13,3.4)}s"></div>`;
    else if(n==='w')e.innerHTML=`<div class="wd${kind==='still'?' still':''}" style="font-size:${w}px;color:${ex[1]};--d:${7+k%3}s;--o:-${o(2.3,7)}s">${ex[0]}</div>`;
    else if(n==='eq')e.innerHTML=`<div class="eq" style="height:${ex}px;--d:${(1.1+k%4*.23).toFixed(2)}s;--o:-${o(.37,1.2)}s"></div>`;
    else if(n==='st')e.innerHTML=`<svg class="stm" viewBox="0 0 20 60" style="--d:${5+k%3}s;--o:-${o(1.9,5)}s"><path d="M10 58c-7-9 7-14 0-24s7-14 0-24" fill="none" stroke="rgba(255,244,224,.55)" stroke-width="2.2" stroke-linecap="round"/></svg>`;
    else{const im=`<img class="${K.includes(' sway ')?'sway':K.includes(' bobi ')?'bobi':''}" src="pop/${n}.webp" alt="" draggable="false" style="position:relative;display:block;width:100%">`;e.innerHTML=(K.includes(' glow ')?'<i class="pgl"></i>':'')+(K.includes(' flip ')?`<span style="position:relative;display:block;transform:scaleX(-1)">${im}</span>`:im)}
    pops.appendChild(e);return{e,dl:dl*(1-DU)/.92,rot:rot||0,ty:n.length<3?8:16}}
  const spring=t=>{const c=2.6;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
  /* a＝0（たたまれている）〜1（全部出ている）。rise＝出るとき（はずむ）／たたむとき（すっと消える） */
  function pop(a,rise){PC.forEach(p=>{const t=cl((a-p.dl)/DU),u=rise?spring(t):io(t);p.e.style.transform=`translateY(${((1-u)*p.ty).toFixed(1)}px) scale(${(.2+.8*u).toFixed(3)}) rotate(${((1-u)*p.rot).toFixed(1)}deg)`;p.e.style.opacity=cl(t*3.2).toFixed(2)});pshd.style.opacity=(cl(a*2.5)*.8).toFixed(2)}
  let PSI=-1;function popSet(i){if(i===PSI)return;PSI=i;PC.forEach(p=>p.e.remove());PC=PTS[i].map(mkp);pop(0,true)}
  window.__go=i=>{cur=((i%N)+N)%N;popSet(cur);pop(1,true);show()};
'''.replace('__PTS__',json.dumps(PTS,ensure_ascii=False,separators=(',',':')))
s=s[:a]+JS+s[b:]
r("  cover(1);pop(0,true);show()})();","  popSet(0);cover(1);pop(0,true);show()})();")
open('build8.py','w',encoding='utf8').write(s);print('build8 ok',len(PTS))
