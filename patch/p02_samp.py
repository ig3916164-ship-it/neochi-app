# 5秒ずつ聴く：全画面の選ぶ画面＋一時停止で音も止まる・ささやきは言葉の切れ目で次へ・前の音が残らない
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
a=s.index("function sampSheet(fromMix){");b=s.index("function sampStart(){")
s=s[:a]+open('/home/claude/work/patch/p02_sheet.js').read()+s[b:]
rep("let spSet=Object.assign({th:'ear',sec:5,wh:true},store.get('spSet',{}));",
    "let spSet=Object.assign({th:'ear',sec:5,wh:false},store.get('spSet',{}));if(!spSet.v2){spSet.wh=false;spSet.v2=1;store.set('spSet',spSet)}")
rep("L=L.sort(()=>Math.random()-.5).slice(0,40).map(x=>x.id);initAudio();stopAll(true);",
    "L=L.sort(()=>Math.random()-.5).slice(0,40).map(x=>x.id);initAudio();if(SP){clearTimeout(SP.tm);spGapStop();SP=null}if(typeof VP!=='undefined'&&VP)vcStop(.3);stopAll(true);if(paused)resume();")
rep("""function spStep(){if(!SP)return;clearTimeout(SP.tm);const id=SP.i<0?SP.w:SP.L[SP.i];if(!id){spEnd();return}spPlay(id);SP.t0=Date.now();spDraw();
  if(SP.run)SP.tm=setTimeout(()=>{if(!SP)return;SP.i++;if(SP.i>=SP.L.length){spEnd();return}spStep()},(SP.i<0?4:spSet.sec)*1000)}""",
"""const spDur=()=>SP&&SP.i<0?4:spSet.sec;
const spIsWh=id=>!!(id&&byId[id]&&(byId[id].sec==='ささやき'||SP&&id===SP.w));
function spNext(){if(!SP)return;SP.i++;if(SP.i>=SP.L.length){spEnd();return}spStep()}
/* ささやきは言葉の途中で切らない：決めた秒数が過ぎたら、声がとぎれた瞬間に次へ（最大 +6秒） */
function spGapStop(){if(SP&&SP.gap){clearInterval(SP.gap.iv);try{SP.gap.an.disconnect();SP.gap.z.disconnect()}catch(_){}SP.gap=null}}
function spWaitGap(){const a=active.get(SP.cur);if(!a||!ctx){spNext();return}spGapStop();
  const an=ctx.createAnalyser();an.fftSize=1024;const z=ctx.createGain();z.gain.value=0;a.g.connect(an);an.connect(z);z.connect(ctx.destination);
  const buf=new Float32Array(an.fftSize),t0=Date.now();let q=0,peak=1e-4;
  const iv=setInterval(()=>{if(!SP||!SP.run)return;an.getFloatTimeDomainData(buf);let e=0;for(let i=0;i<buf.length;i++)e+=buf[i]*buf[i];e=Math.sqrt(e/buf.length);peak=Math.max(peak*.995,e);
    q=e<peak*.12?q+1:0;if(q>=3||Date.now()-t0>6000){spGapStop();spNext()}},40);SP.gap={iv,an,z}}
function spArm(ms){if(!SP)return;clearTimeout(SP.tm);SP.tm=setTimeout(()=>{if(!SP)return;if(paused){SP.run=false;SP.left=0;spDraw();return}if(spIsWh(SP.cur))spWaitGap();else spNext()},Math.max(0,ms))}
function spStep(){if(!SP)return;clearTimeout(SP.tm);spGapStop();const id=SP.i<0?SP.w:SP.L[SP.i];if(!id){spEnd();return}spPlay(id);SP.t0=Date.now();SP.left=null;spDraw();
  if(SP.run)spArm(spDur()*1000)}""")
rep("function spEnd(){if(!SP)return;clearTimeout(SP.tm);",
    "function spEnd(){if(!SP)return;clearTimeout(SP.tm);spGapStop();if(!SP.run&&paused)resume();")
rep("function spPlay(id){const prev=SP.cur;if(prev&&prev!==id){manual.delete(prev);stopSound(prev,.6)}SP.cur=id;if(!active.has(id)){manual.add(id);startSound(id,{fade:.5})}if(paused)resume();syncTiles();refresh()}",
    "function spPlay(id){const prev=SP.cur;if(prev&&prev!==id){manual.delete(prev);stopSound(prev,.6)}SP.cur=id;if(!active.has(id)){manual.add(id);startSound(id,{fade:.5})}if(paused){SP.run=true;resume()}syncTiles();refresh()}")
rep("""<div class="spbar"><i style="animation-duration:${dur}s;animation-play-state:${SP.run?'running':'paused'}"></i></div>""",
    """<div class="spbar"><i style="animation-duration:${dur}s;animation-delay:-${Math.min(dur,((SP.left!=null?dur*1000-SP.left:Date.now()-SP.t0)/1000)).toFixed(2)}s;animation-play-state:${SP.run?'running':'paused'}"></i></div>""")
rep("$('#spPause').onclick=()=>{SP.run=!SP.run;if(SP.run)spStep();else{clearTimeout(SP.tm);spDraw()}};",
    """$('#spPause').onclick=()=>{if(SP.run){SP.run=false;clearTimeout(SP.tm);SP.left=Math.max(0,spDur()*1000-(Date.now()-SP.t0));if(ctx&&!paused){paused=true;ctx.suspend();bgEl&&bgEl.pause();refresh()}spDraw()}
    else{SP.run=true;if(paused)resume();const left=SP.left!=null?SP.left:spDur()*1000;SP.t0=Date.now()-(spDur()*1000-left);SP.left=null;if(!SP.gap)spArm(left);spDraw()}};""")
rep("$('#spKeep').onclick=()=>{clearTimeout(SP.tm);SP=null;spClose();toast('この音を流しつづけます')};",
    "$('#spKeep').onclick=()=>{clearTimeout(SP.tm);spGapStop();if(!SP.run&&paused)resume();SP=null;spClose();refresh();toast('この音を流しつづけます')};")
css=open('/home/claude/work/patch/p02.css').read()
i=s.rfind('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
