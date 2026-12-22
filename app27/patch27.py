# 第27弾のアプリ変更（12/23）：羊500匹（間・息遣い）、オノマトペ差し替え＋NEW、5秒カード削除、新しいカード4つ
import json,re
P='/home/claude/neochi-app/www/index.html';s=open(P).read();n0=len(s)
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(s.count(old),old[:80]);s=s.replace(old,new)
SHE=json.load(open('out/sheep.json'))
# ---- 1. 声の一覧に「まどろみの声」（部品式）
rep("const VC_LIST=[\n {k:'vc_sheepA'","const VC_LIST=[\n {k:'vc_sheepE',g:'sheep',t:'まどろみの声',d:'落ちついた声で、500匹までゆっくり',img:'one2',min:0,c:'#8fd0c8',c2:'#2f5f66',units:1,nw:1},\n {k:'vc_sheepA'")
rep("return Object.assign({bgm:'m7',bv:.33,vv:.45},c)}","return Object.assign({bgm:'m7',bv:.33,vv:.45,gap:4,br:true},c)}")
ENG=r'''/* ===== 羊（部品式）：1匹ずつの音を、設定した間でつないで流す。間（1〜10秒）と息遣いの有無を途中でも変えられる ===== */
const SHE=__SHE__;
const sheGap=()=>Math.min(10,Math.max(1,+vcSet().gap||4)),sheBr=()=>vcSet().br!==false;
async function sheBuf(u){const r=await fetch(u);if(!r.ok)throw new Error('dl '+r.status);const ab=await r.arrayBuffer();return await new Promise((ok,ng)=>{try{const p=ctx.decodeAudioData(ab,ok,ng);if(p&&p.catch)p.catch(ng)}catch(e){ng(e)}})}
async function vcPlayU(k){vcStop(.6);initAudio();try{ctx.resume()}catch(_){}
  const v=VC_LIST.find(x=>x.k===k),N=SHE.idx.length,suf=new Float64Array(N+1);for(let j=N-1;j>=0;j--)suf[j]=suf[j+1]+SHE.idx[j][1];
  const o={k,dl:0,loading:true,i:0,run:false,ch:{},brs:[],nodes:[],curAt:0,curEnd:0};VP=o;vcSync();refresh();
  const chunk=c=>o.ch[c]||(o.ch[c]=sheBuf('snd/sheepE/c'+String(c).padStart(2,'0')+'.m4a'));
  const gnode=()=>{if(o.gc!==ctx||!o.g){o.g=ctx.createGain();o.g.gain.value=vcGain(vcSet().vv);o.g.connect(volGain);o.gc=ctx}return o.g};
  const play1=(buf,at,off,dur,gain)=>{const sn=ctx.createBufferSource();sn.buffer=buf;let dst=gnode();if(gain!=null){const g=ctx.createGain();g.gain.value=gain;g.connect(dst);dst=g}sn.connect(dst);sn.start(at,off,dur);o.nodes.push(sn);sn.onended=()=>{const x=o.nodes.indexOf(sn);if(x>=0)o.nodes.splice(x,1)}};
  const remain=()=>{const i=Math.min(o.i,N),g=sheGap();let r=suf[i]+g*Math.max(0,N-1-i);if(o.run&&i<N&&ctx.currentTime>o.curAt)r-=Math.min(SHE.idx[i][1],ctx.currentTime-o.curAt);return Math.max(0,r)};
  const step=async at=>{if(VP!==o||!o.run)return;if(o.i>=N){o.run=false;vcSync();vcStop(4);return}
    const i=o.i,c=Math.floor(i/10);let buf;try{buf=await chunk(c)}catch(e){dlog('sheep NG c'+c+' '+(e&&e.message));delete o.ch[c];clearTimeout(o.tm);o.tm=setTimeout(()=>step(ctx.currentTime+.3),3000);return}
    if(VP!==o||!o.run||o.i!==i)return;const st=SHE.idx[i][0],du=SHE.idx[i][1],off=Math.max(0,st-.1),lead=st-off,now=ctx.currentTime;if(at<now+.05)at=now+.08;
    play1(buf,at,off,lead+du+.25);o.curAt=at+lead;o.curEnd=at+lead+du;
    if(i%10>=6&&c+1<Math.ceil(N/10))chunk(c+1).catch(()=>{delete o.ch[c+1]});if(o.ch[c-1])delete o.ch[c-1];
    vcSync();clearTimeout(o.tm);o.tm=setTimeout(()=>{if(VP!==o||!o.run)return;o.i=i+1;const t2=Math.max(ctx.currentTime+.1,o.curEnd+sheGap()-.1);
      if(o.i<N&&sheBr()&&o.brs.length){const b=o.brs[(Math.random()*o.brs.length)|0],bs=t2+.1-b.duration;if(bs>=o.curEnd+.05&&bs>ctx.currentTime+.02)play1(b,bs,0,b.duration,Math.pow(10,(-5+Math.random()*6)/20))}
      step(t2)},Math.max(30,(o.curEnd-ctx.currentTime)*1000+60))};
  o.el={get paused(){return !o.run},get duration(){return suf[0]+sheGap()*(N-1)},get currentTime(){return Math.max(0,this.duration-remain())},src:'',addEventListener(){},
    pause(){o.run=false;clearTimeout(o.tm);o.nodes.splice(0).forEach(n=>{try{n.onended=null;n.stop()}catch(_){}})},
    play(){if(!o.run){o.run=true;step(ctx.currentTime+.25)}return Promise.resolve()}};
  try{await chunk(0);if(VP!==o)return;o.dl=.7;vcSync();o.brs=(await Promise.all(SHE.br.map((_,j)=>sheBuf('snd/sheepE/br'+j+'.m4a').catch(()=>null)))).filter(Boolean);if(VP!==o)return;o.loading=false;gnode();
    o.iv2=setInterval(()=>{if(VP!==o){clearInterval(o.iv2);return}if(o.run)vcSync()},1000);
    if(paused)resume();vcBgmStart();const d=o.bgm?VC_DELAY[v.g]:0;o.wait=d>0;o.t0=Date.now();o.d=d;
    const go=o.go=async()=>{if(VP!==o||o.hold)return;o.wait=false;try{await o.el.play()}catch(e){dlog('vc play NG '+(e&&e.name))}vcSync()};
    if(d){o.tm=setTimeout(go,d*1000);o.iv=setInterval(()=>{if(VP!==o||!o.wait){clearInterval(o.iv);return}if(!o.hold)vcSync()},500)}else go();
    try{if('mediaSession'in navigator)navigator.mediaSession.metadata=new MediaMetadata({title:'羊をかぞえる（'+v.t+'）',artist:'ねおちレシピ'})}catch(_){}vcSync()}
  catch(e){dlog('vc NG '+k+' '+(e&&e.message));if(VP===o)VP=null;vcSync();toast('羊の声を読みこめませんでした')}}
'''.replace('__SHE__',json.dumps(dict(idx=SHE['idx'],br=SHE['br']),separators=(',',':')))
rep("async function vcPlay(k){if(VP&&VP.k===k){vcToggle();return}\n",ENG+"async function vcPlay(k){if(VP&&VP.k===k){vcToggle();return}\n  if((VC_LIST.find(x=>x.k===k)||{}).units)return vcPlayU(k);\n")
# ---- 2. 設定：数える間・息遣い
rep("function vcSetHTML(){const c=vcSet(),","function vcSetHTML(nc){const c=vcSet(),")
rep('''<circle cx="7" cy="18" r="2"/><circle cx="17" cy="16" r="2"/>')}</div></div></div>`}''','''<circle cx="7" cy="18" r="2"/><circle cx="17" cy="16" r="2"/>')}</div>${nc?'':`
   <div class="vcsh2"><b>数え方</b><small>「まどろみの声」で使えます</small></div>
   <div class="vcvol"><div class="vcrow2"><span class="vcri"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/></svg></span><span class="vcrl vcrl2">間</span><input type="range" class="vcrng" min="1" max="10" step="1" value="${c.gap}" id="vcGap" aria-label="羊と羊のあいだの長さ" style="--p:${(c.gap-1)/9*100}%"><output class="vcro">${c.gap}秒</output></div>
   <div class="vcrow2"><span class="vcri"><svg viewBox="0 0 24 24"><path d="M4 9h9a3 3 0 1 0-3-3M4 14h13a3 3 0 1 1-3 3M4 11.5h5"/></svg></span><span class="vcrl vcrl2">息遣い</span><small class="vcbrs">数える前に、かすかな息の音</small><button class="switch" role="switch" aria-checked="${c.br!==false}" id="vcBr" aria-label="息遣いを入れる"></button></div></div>`}</div></div>`}''')
rep("if(VP&&VP.bgm&&active.has(VP.bgm))setUi(VP.bgm,v)}}\nfunction voiceSheet(){",'''if(VP&&VP.bgm&&active.has(VP.bgm))setUi(VP.bgm,v)};vcBindCnt(z)}
function vcBindCnt(S){const g=S.querySelector('#vcGap'),b=S.querySelector('#vcBr');
  if(g){const f=()=>{const v=+g.value;g.style.setProperty('--p',((v-1)/9*100)+'%');g.parentNode.querySelector('.vcro').textContent=v+'秒'};g.oninput=()=>{f();vcSave({gap:+g.value})};f()}
  if(b)b.onclick=e=>{e.stopPropagation();const on=b.getAttribute('aria-checked')!=='true';b.setAttribute('aria-checked',String(on));vcSave({br:on})}}
function voiceSheet(){''')
rep("if(VP&&VP.bgm&&active.has(VP.bgm))setUi(VP.bgm,x)};\n  vcFullSync()}","if(VP&&VP.bgm&&active.has(VP.bgm))setUi(VP.bgm,x)};vcBindCnt(S);\n  vcFullSync()}")
rep("画面をタップすると、声とBGMの大きさを変えられます</small></div>","画面をタップすると、声とBGMの大きさ、数える間を変えられます</small></div>")
rep("z.querySelectorAll('[data-vb]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.vb===(c.bgm||''))))}\n  refresh()}","z.querySelectorAll('[data-vb]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.vb===(c.bgm||''))));const gp=z.querySelector('#vcGap');if(gp){gp.value=c.gap;gp.oninput&&gp.oninput()}const bb=z.querySelector('#vcBr');if(bb)bb.setAttribute('aria-checked',String(c.br!==false))}\n  refresh()}")
# カード
rep('<span class="vcclab">羊をかぞえる</span><b class="vcct">','<span class="vcclab">羊をかぞえる${v.nw?\'<i class="nwnew vcnew">NEW</i>\':\'\'}</span><b class="vcct">')
rep('<em class="vcm">400匹・約${v.min}分</em>','<em class="vcm">${v.units?\'500匹・間と息遣いを変えられます\':`400匹・約${v.min}分`}</em>')
rep('初めて流すときだけダウンロードします（1つの声で約20MB）。カードをタップすると全画面になり、画面をタップすると声とBGMの大きさを変えられます。','「まどろみの声」は500匹まで数え、歯車から「間」と「息遣い」を変えられます（ダウンロード不要）。ほかの声は、初めて流すときだけダウンロードします（1つの声で約20MB）。カードをタップすると全画面になります。')
# ---- 3. 睡眠プログラムのカード：5秒を消し、オノマトペ×音・ノイズ・瞑想・朗読を追加
i=s.index(" {k:'samp',t:'5秒ずつ聴く'");j=s.index("}];",i);s=s[:i].rstrip().rstrip(',')+s[j+1:]
i=s.index("  const HP=[['sheep'");j=s.index("\n",i)
L=lambda f:'`<img class="pgl pgimg" src="img/pg/%s_line.svg" alt="">`'%f
HP="  const HP=[['sheep','羊を数える','やさしい声が、<br>羊を1匹ずつかぞえます。','img/pg/sheep.jpg',"+L('sheep')+",'声をえらぶ','睡眠プログラム - やさしい声, BGM'],['ono','オノマトペと音','ささやく言葉に、<br>ぴったりの音を重ねました。','img/pg/samp.jpg',"+L('ono')+",'組み合わせをえらぶ','睡眠プログラム - ささやき, 音'],['noise','ノイズコレクション','ホワイト、ピンク、ブラウン。<br>色のちがうノイズを集めました。','img/pg/sheep4.jpg',"+L('noise')+",'ノイズをえらぶ','睡眠プログラム - ノイズ'],['medi','瞑想','声にしたがって、<br>からだの力をぬいていきます。','img/pg/samp2.jpg',"+L('medi')+",'時間をえらぶ','睡眠プログラム - 声, BGM・お試し版'],['story','朗読','静かな声で読む、<br>短いおはなし。','img/pg/sheep3.jpg',"+L('story')+",'おはなしをえらぶ','睡眠プログラム - 声, BGM・お試し版']];"
s=s[:i]+HP+s[j:]
rep("pb.querySelectorAll('[data-pk]').forEach(b=>b.onclick=()=>{b.dataset.pk==='samp'?sampSheet():voiceSheet()});","pb.querySelectorAll('[data-pk]').forEach(b=>b.onclick=()=>pgTap(b.dataset.pk));")
NEWF=r'''/* ===== 睡眠プログラム：オノマトペと音／ノイズコレクション／瞑想・朗読（お試し版） ===== */
function pgTap(k){if(k==='ono')onoSheet();else if(k==='noise')noiseSheet();else if(k==='story'||k==='medi')vcListSheet(k);else voiceSheet()}
const ONOMIX=[['暖炉のまえで、とろ〜ん','v_toron','n16_fs484338'],['雨の夜に、すやすや','v_suyasuya','s6'],['波にゆられて、ぷかぷか','v_pukapuka','qfs339517'],['ストーブのそばで、ぽかぽか','v_pokapoka','n16_fs620007'],['お鍋が、ことこと','v_kotokoto','n18_fs234552'],['雪の森を、てくてく','v_tekuteku','n18_fs558215'],['ネコといっしょに、にゃんにゃん','v_nyannyan','c_purr'],['電車にゆられて、うとうと','v_utouto','s35'],['雪の夜に、ふかふか','v_fukafuka','n16_snow'],['時計の音で、こっくり','v_kokkuri','s37']];
function onoSheet(){const L=ONOMIX.map(([t,a,b])=>({t,a:byId[a],b:byId[b]})).filter(x=>x.a&&x.b&&!x.a.missing&&!x.b.missing&&!x.a.hid&&!x.b.hid);
  openZen(`<div class="vch"><img class="pgshead" src="img/pg/ono_line.svg" alt=""><h2 class="sh-t">オノマトペと音</h2><p class="sub">ささやく言葉に、ぴったりの音を重ねました</p></div>
   <div class="onol">${L.map((x,i)=>`<button class="onoc" data-om="${i}" style="--c1:${iconCol(x.a)};--c2:${iconCol(x.b)}"><span class="onoi"><i>${svg(x.a.icon)}</i><i>${svg(x.b.icon)}</i></span><span class="onot"><b>${x.t}</b><small>${dispName(x.a).replace('（ふわ息）','')} ＋ ${dispName(x.b)}</small></span><span class="onop"></span></button>`).join('')}</div>
   <p class="note" style="margin-top:14px">タップすると、2つの音がいっしょに流れます。もう一度タップすると止まります。それぞれの大きさは、下に出るバーから変えられます。</p>`,'kei');
  const z=$('#zenIn'),isOn=x=>active.has(x.a.id)&&active.has(x.b.id),sync=()=>z.querySelectorAll('[data-om]').forEach(b=>{const on=isOn(L[+b.dataset.om]);b.classList.toggle('on',on);const h=on?VC_PAUSE:VC_PLAY,p=b.querySelector('.onop');if(p.innerHTML!==h)p.innerHTML=h});
  z.querySelectorAll('[data-om]').forEach(b=>b.onclick=()=>{const x=L[+b.dataset.om],on=isOn(x);stopAll(true);
    if(!on)setTimeout(()=>{[x.a.id,x.b.id].forEach(id=>{if(!active.has(id))toggleSound(id)});setTimeout(()=>{try{if(active.has(x.b.id))setUi(x.b.id,.32)}catch(_){}sync()},160);sync()},140);setTimeout(sync,60)});sync()}
function noiseSheet(){pickSheet('ノイズコレクション','ホワイト、ピンク、ブラウン。色のちがうノイズを集めました',SOUNDS.filter(x=>x.sec==='ノイズ').map(x=>x.id))}
function vcListSheet(g){const L=VC_LIST.filter(v=>v.g===g),T=g==='story'?['朗読','静かな声で読む、短いおはなし','story','おはなしをえらぶ']:['瞑想','声にしたがって、からだの力をぬいていく時間','medi','時間をえらぶ'];
  openZen(`<div class="vch"><img class="pgshead" src="img/pg/${T[2]}_line.svg" alt=""><h2 class="sh-t">${T[0]}</h2><p class="sub">${T[1]}</p></div>
   <section class="vcs"><div class="vcsh"><b>${T[3]}</b><small>お試し版・これから増やします</small></div>
   <div class="vclist">${L.map(v=>`<button class="vcrow" data-vc="${v.k}" style="--vc:${v.c}"><span class="vcp"></span><span class="vcrt"><b>${v.t}</b><small>${v.d}</small><span class="vcbar"><i></i></span><em class="vct"></em></span><em class="vcrm">約${v.min}分</em></button>`).join('')}</div>${vcSetHTML(1).replace('class="vcset','class="vcset open')}</section>
   <p class="note" style="margin-top:14px">初めて流すときだけダウンロードします。はじめはBGMだけが流れ、しばらくして声が入ります。</p>`,'voice');
  $('#zenIn').querySelectorAll('[data-vc]').forEach(b=>b.onclick=()=>vcPlay(b.dataset.vc));vcBindSet();vcSync()}
'''
rep("function pgOpen(k){let w=$('#pgx');",NEWF+"function pgOpen(k){let w=$('#pgx');")
CSS=r'''/* ===== 第27弾：睡眠プログラムの新しいカード（オノマトペと音・瞑想・朗読）と、羊の数え方の設定 ===== */
.pgshead{display:block;width:116px;height:87px;object-fit:contain;margin:6px auto 4px;opacity:.95;filter:drop-shadow(0 0 12px rgba(255,255,255,.22))}
.onol{display:flex;flex-direction:column;gap:10px;margin-top:14px}
.onoc{display:flex;align-items:center;gap:12px;width:100%;padding:12px 14px;border-radius:18px;background:rgba(255,255,255,.05);border:1.5px solid rgba(255,255,255,.08);color:#fff;font:inherit;text-align:left;cursor:pointer;transition:background .2s,border-color .2s}
.onoc.on{background:rgba(255,255,255,.1);border-color:color-mix(in srgb,var(--c1) 70%,#fff)}
.onoi{display:flex;flex:none}.onoi i{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--c1) 26%,#14161f);border:1.5px solid #14161f}.onoi i+i{margin-left:-10px;background:color-mix(in srgb,var(--c2) 26%,#14161f)}
.onoi svg{width:21px;height:21px;fill:none;stroke:#fff;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.onot{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}.onot b{font-size:14.5px;font-weight:700;line-height:1.35}.onot small{font-size:11px;opacity:.6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.onop{flex:none;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14)}.onop svg{width:18px;height:18px;fill:#fff}.onoc.on .onop{background:#fff}.onoc.on .onop svg{fill:#14161f}
.vclist{display:flex;flex-direction:column;gap:10px;margin-bottom:6px}
.vcrow{display:flex;align-items:center;gap:12px;width:100%;padding:13px 14px;border-radius:18px;background:rgba(255,255,255,.05);border:1.5px solid rgba(255,255,255,.08);color:#fff;font:inherit;text-align:left;cursor:pointer}
.vcrow.on{border-color:color-mix(in srgb,var(--vc) 70%,#fff);background:rgba(255,255,255,.09)}
.vcrow .vcp{flex:none;width:40px;height:40px}.vcrow .vcp svg{width:19px;height:19px;fill:#fff}.vcrow.on .vcp svg{fill:#14161f}
.vcrt{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}.vcrt b{font-size:14.5px}.vcrt small{font-size:11px;opacity:.62}.vcrt .vct{font-size:10.5px;font-style:normal;opacity:.75;min-height:0}.vcrow:not(.on) .vcbar{opacity:0}
.vcrm{flex:none;font-size:11px;font-style:normal;opacity:.6}
.vcrl.vcrl2{width:44px}.vcbrs{flex:1;font-size:10.5px;opacity:.55;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vcnew{display:inline-block;margin-left:8px;font-style:normal;letter-spacing:.1em;vertical-align:1px}
'''
rep("/* ===== 羊をかぞえる：BGMと大きさ ===== */",CSS+"/* ===== 羊をかぞえる：BGMと大きさ ===== */")
# ---- 4. オノマトペ14語を合格した音に差し替え、NEWに
ONO=json.load(open('out/ono.json'));ids=list(ONO)
i=s.index('const CATALOG=')+len('const CATALOG=');C,end=json.JSONDecoder().raw_decode(s,i);orig=s[i:end]
assert json.dumps(C,ensure_ascii=False,separators=(',',':'))==orig,'catalog format'
for x in C:
    if x['id'] in ONO:
        x['file']='snd/o2_'+x['id'][2:]+'.m4a';x.pop('rz',None);x.pop('aj',None);x['nw']=1;x.pop('hid',None);x.pop('missing',None)
assert sum(1 for x in C if x.get('file','').startswith('snd/o2_'))==14
s=s[:i]+json.dumps(C,ensure_ascii=False,separators=(',',':'))+s[end:]
rep("const NEWB='t1222';const RECENT_ADD=[","const NEWB='t1223';const RECENT_ADD=["+', '.join(json.dumps(k) for k in ids)+', ')
m=re.search(r"let ADJ=store\.get\('adj',\{\}\);const ADJ_DEF=\{[^}]*\};",s);assert m
s=s[:m.end()]+"\n/* 第27弾：声を入れ替えたオノマトペは、前の音に合わせた個別の調整をいったん消す（1回だけ） */\ntry{if(!store.get('ono1223',false)){"+json.dumps(ids)+".forEach(k=>{delete ADJ[k]});store.set('adj',ADJ);store.set('ono1223',true)}}catch(_){}"+s[m.end():]
open(P,'w').write(s);print('ok',n0,'→',len(s))
