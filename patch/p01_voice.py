# 羊をかぞえる：見出し・カード画像・声の名前・朗読/瞑想を外す＋全画面・下の再生バー・音量の初期値
import sys
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
rep(""" {k:'vc_sheepA',g:'sheep',t:'声 A',d:'やわらかく、ゆっくり数えます',min:41,c:'#8fa6ee',c2:'#3b4a86'},
 {k:'vc_sheepD',g:'sheep',t:'声 D',d:'低めの、落ちついた声',min:41,c:'#b49af0',c2:'#4a3a82'},
 {k:'vc_sheepY',g:'sheep',t:'夜凪 栞',d:'息まじりの、ささやく声',min:44,c:'#f0a8c4',c2:'#7a3a5c'},""",
""" {k:'vc_sheepA',g:'sheep',t:'ひだまりの声',d:'やわらかく、ゆっくり数えます',img:'one2',min:41,c:'#8fa6ee',c2:'#3b4a86'},
 {k:'vc_sheepD',g:'sheep',t:'夜更けの低い声',d:'低めで、落ちついた声が数えます',img:'one8',min:41,c:'#b49af0',c2:'#4a3a82'},
 {k:'vc_sheepY',g:'sheep',t:'耳もとのささやき',d:'夜凪 栞・息まじりの、ささやく声',img:'one7',min:44,c:'#f0a8c4',c2:'#7a3a5c'},""")
# card: image instead of jumping svgs
rep("""    <span class="vccsheep">${[0,1,2,3,4].map(i=>`<svg viewBox="0 0 24 24" style="--i:${i}">${VC_IC.sheep}</svg>`).join('')}<i class="vcfence"></i></span>""",
    """    <img class="vccone" src="img/vc/${v.img||'one2'}.png" alt=""><span class="vccsp"></span>""")
a=s.index("""  openZen(`<div class="vch"><div class="vcmoon">""");b=s.index("""`,'voice');""",a)
s=s[:a]+"""  openZen(`<div class="vch"><div class="vcflock"><img src="img/vc/flock.png" alt=""></div><h2 class="sh-t">羊を数える</h2><p class="sub">やさしい声が、1匹ずつ数えてくれます</p></div>
  <section class="vcs"><div class="vcsh"><b>声をえらぶ</b><small>横にすべらせて</small></div>
   <div class="vcrail" id="vcRail">${Array.from({length:R}).flatMap(()=>sheep).map(card).join('')}</div>
   <div class="vcdots">${sheep.map((v,i)=>`<i style="--vc:${v.c}" data-vd="${i}"></i>`).join('')}</div>${vcSetHTML()}</section>
  <p class="note" style="margin-top:14px">初めて流すときだけダウンロードします（1つの声で約20MB）。カードをタップすると全画面になり、画面をタップすると声とBGMの大きさを変えられます。</p>"""+s[b:]
# volume defaults
rep("const vcSet=()=>Object.assign({bgm:'m7',bv:.45,vv:.9},store.get('vcSet',{}));",
"const vcSet=()=>{let c=store.get('vcSet',{});if(!c.v2){c=Object.assign({},c,{vv:.45,bv:.33,v2:1});store.set('vcSet',c)}return Object.assign({bgm:'m7',bv:.33,vv:.45},c)};\nconst vcGain=v=>v*2;/* 声はバーの半分弱で、これまでと同じ大きさ */")
rep("o.g.gain.value=vcSet().vv;","o.g.gain.value=vcGain(vcSet().vv);")
rep("if(VP&&VP.g)try{VP.g.gain.setTargetAtTime(v,ctx.currentTime,.05)}catch(_){}","if(VP&&VP.g)try{VP.g.gain.setTargetAtTime(vcGain(v),ctx.currentTime,.05)}catch(_){}")
rep("async function vcPlay(k){if(VP&&VP.k===k){if(VP.wait){vcStop(.4);return}if(VP.el.paused){VP.el.play()}else VP.el.pause();vcSync();return}",
"""const vcPaused=()=>!!(VP&&!VP.loading&&(VP.hold||(!VP.wait&&VP.el.paused)));
function vcToggle(){const o=VP;if(!o||o.loading)return;
  if(vcPaused()){o.hold=false;if(paused)resume();if(o.wait){o.t0=Date.now()-(o.d*1000-o.left);clearTimeout(o.tm);o.tm=setTimeout(o.go,o.left)}else o.el.play().catch(()=>{})}
  else{o.hold=true;if(o.wait){clearTimeout(o.tm);o.left=Math.max(300,o.d*1000-(Date.now()-o.t0))}else o.el.pause();if(!paused&&ctx){if(rp&&rp.ev){rp.pp=rpPos();rp.st.forEach(clearTimeout);rp.st=[]}paused=true;ctx.suspend();bgEl&&bgEl.pause()}}
  vcSync();refresh()}
async function vcPlay(k){if(VP&&VP.k===k){vcToggle();return}""")
rep("const go=async()=>{if(VP!==o)return;o.wait=false;","o.d=d;const go=o.go=async()=>{if(VP!==o||o.hold)return;o.wait=false;")
rep("o.iv=setInterval(()=>{if(VP!==o||!o.wait){clearInterval(o.iv);return}vcSync()},500)","o.iv=setInterval(()=>{if(VP!==o||!o.wait){clearInterval(o.iv);return}if(!o.hold)vcSync()},500)")
rep("vcBgmStart();const d=o.bgm?VC_DELAY[v.g]:0;","if(paused)resume();vcBgmStart();const d=o.bgm?VC_DELAY[v.g]:0;")
rep("function vcSync(){document.querySelectorAll('[data-vc]').forEach(b=>{const k=b.dataset.vc,on=VP&&VP.k===k,pl=on&&!VP.loading&&(VP.wait||!VP.el.paused);",
"function vcSync(){vcFullSync();vcMixSync();document.querySelectorAll('[data-vc]').forEach(b=>{const k=b.dataset.vc,on=VP&&VP.k===k,pl=on&&!VP.loading&&!vcPaused();")
rep("left=Math.max(0,VC_DELAY[v.g]-(Date.now()-VP.t0)/1000);bar.style.width='0';","left=VP.hold?VP.left/1000:Math.max(0,VC_DELAY[v.g]-(Date.now()-VP.t0)/1000);bar.style.width='0';")
rep("z.querySelectorAll('[data-vc]').forEach(b=>b.onclick=e=>{if(e.target.closest('[data-vgear]')){vcOpenSet=!vcOpenSet;$('#vcSet').classList.toggle('open',vcOpenSet);return}vcPlay(b.dataset.vc)});",
"z.querySelectorAll('[data-vc]').forEach(b=>b.onclick=e=>{if(e.target.closest('[data-vgear]')){vcOpenSet=!vcOpenSet;$('#vcSet').classList.toggle('open',vcOpenSet);return}const k=b.dataset.vc;if(!(VP&&VP.k===k))vcPlay(k);vcFull(k)});")
rep("setTimeout(()=>{try{o.el.pause();URL.revokeObjectURL(o.el.src);o.src&&o.src.disconnect()}catch(_){}},fade*1000+200);vcSync()}",
    "setTimeout(()=>{try{o.el.pause();URL.revokeObjectURL(o.el.src);o.src&&o.src.disconnect()}catch(_){}},fade*1000+200);vcSync();try{refresh()}catch(_){}}")
rep("const o={k,el:new Audio(),dl:0,loading:true};VP=o;vcSync();","const o={k,el:new Audio(),dl:0,loading:true};VP=o;vcSync();refresh();")
FULL=open('/home/claude/work/patch/p01_full.js').read()
rep("\n/* ===== ホーム：いまの気分に合わせる", FULL+"\n/* ===== ホーム：いまの気分に合わせる")
rep("const all=[...active.keys()],ids=all.filter(i=>rp?!byId[i].bgm:true),show=all.length>0||!!rp;",
    "const all=[...active.keys()],ids=all.filter(i=>rp?!byId[i].bgm:true),vcOn=typeof VP!=='undefined'&&!!VP,show=all.length>0||!!rp||vcOn;")
rep("  if(paused)sub+='・一時停止中';\n  if(timerEnd)",
    "  const ms=$('#mixSub');ms.dataset.vc='';\n  if(vcOn){const v=VC_LIST.find(x=>x.k===VP.k);title='羊をかぞえる（'+v.t+'）';sub=vcRemain()+(bgmId?'・♪ '+(MUSIC_JA[bgmId]||byId[bgmId].n):'');ms.dataset.vc='1';$('#stack').innerHTML=`<span class=\"mini ico vcstk\" style=\"--ic2:${v.c}\"><span class=\"dot\"><img src=\"img/vc/${v.img||'one2'}.png\" alt=\"\"></span></span>`}\n  if(paused||(vcOn&&vcPaused()))sub+='・一時停止中';\n  if(timerEnd)")
rep("$('#mixTitle').textContent=title;$('#mixSub').textContent=sub;try{const mb=$('#mixBars'),L=rp?[]:ids",
    "$('#mixTitle').textContent=title;$('#mixSub').textContent=sub;try{const mb=$('#mixBars'),L=rp||vcOn?[]:ids")
rep("$('#playIcon').innerHTML=paused?ICON_PLAY:ICON_PAUSE;$('#playBtn').setAttribute('aria-label',paused?'再生':'一時停止');",
    "{const pz=paused||(vcOn&&vcPaused());$('#playIcon').innerHTML=pz?ICON_PLAY:ICON_PAUSE;$('#playBtn').setAttribute('aria-label',pz?'再生':'一時停止')}")
rep("$('#playBtn').onclick=()=>{if(!ctx)return;if(paused)resume();",
    "$('#playBtn').onclick=()=>{if(typeof VP!=='undefined'&&VP){vcToggle();return}if(!ctx)return;if(paused)resume();")
rep("$('#openMix').onclick=()=>{if(Date.now()-(window._noClick||0)<600)return;if(mixSwiped){closeSwipe();return}drawMix()};",
    "$('#openMix').onclick=()=>{if(Date.now()-(window._noClick||0)<600)return;if(mixSwiped){closeSwipe();return}if(typeof VP!=='undefined'&&VP){vcFull(VP.k);return}drawMix()};")
rep("$('#mixDel').onclick=()=>{closeSwipe();stopAll();","$('#mixDel').onclick=()=>{closeSwipe();vcStop(.4);stopAll();")
css=open('/home/claude/work/patch/p01.css').read()
i=s.rfind('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
