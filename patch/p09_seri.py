# さがす：雨と水→シーン、〇〇系はシリーズとひとつに（新しい画面）。おすすめの「シーン」→「けしきシーン」
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
rep("function seriSheet(){KSET=SERI;KLBL=['シリーズ','同じ仲間の音を聴きくらべる',''];keiSel=0;keiSheet()}","")
rep("function keiHome(){if(KSET!==KEI)keiSel=0;KSET=KEI;KLBL=['〇〇系','音の手ざわりでさがす','系'];keiSheet()}","")
rep("const keiOpen=i=>{KSET=KEI;KLBL=['〇〇系','音の手ざわりでさがす','系'];keiSel=i;keiSheet()};","const keiOpen=i=>seriSheet('kei',i);\n"+open('/home/claude/work/patch/seri.js').read())
rep("['sound','music','kei','water','winter','fav'].map(k=>CATS.find(c=>c[0]===k))","['sound','music','seri','scene','winter','fav'].map(k=>CATS.find(c=>c[0]===k))")
rep("if(k==='scene'){go('scene');return}if(k==='voice')","if(k==='scene'){go('scene');try{setOfSeg('scene')}catch(_){}return}if(k==='voice')")
rep("const OFSEG=[['mix','公式ミックス'],['scene','シーン']];","const OFSEG=[['mix','公式ミックス'],['scene','けしきシーン']];")
# 5秒ずつ聴く：好きな一覧で始められるように
rep("function sampStart(){","function sampStartIds(name,ids){initAudio();if(SP){clearTimeout(SP.tm);spGapStop();SP=null}if(typeof VP!=='undefined'&&VP)vcStop(.3);stopAll(true);if(paused)resume();\n  const L=ids.slice().sort(()=>Math.random()-.5).slice(0,40);SP={t:{k:'ids',n:name},L,i:0,w:null,cur:null,run:true,tm:0,t0:0};spOpen();spStep()}\nfunction sampStart(){")
css=open('/home/claude/work/patch/p09.css').read()
i=s.rfind('</style>');s=s[:i]+css+s[i:]
open(p,'w').write(s);print('ok')
