# 【v3 12/25 22:31】決まった形 M を先頭に足した（上に横スクロールのアイコン → カード＝Bの2列タイル／一覧＝Kの帯 の切りかえ。いまのアプリと同じ並び）。前の版は build_v2.py・build_v1.py
# けしきシーン（下のタブ「おすすめ」→「シーン」）の見せ方の試作 v2：A〜D（12/25夜）＋E〜L（12/25深夜、カード型など）を切りかえて比べる
import json,re,shutil,os
L=json.load(open('list.json'));H=open('/home/claude/neochi-app/www/index.html',encoding='utf8').read()
i=H.index('const LANDS=[');blk=H[i:i+14000];DESC={};SND={}
for m in re.finditer(r"\['(\w+)','([^']+)','([^']+)',\[([^\]]*)\]",blk):
    DESC[m.group(1)]=m.group(3);SND[m.group(1)]=re.findall(r"'([^']+)'",m.group(4))
TH={'rain':'雨','glass':'雨','cafe':'雨','puddle':'雨','drive':'雨','storm':'雨','fire':'火','hearth':'火','riverfire':'火','moon':'空と星','lunar':'空と星','meteor':'空と星','aurora':'空と星','plane':'空と星','deep':'水辺','tide':'水辺','sunrise':'水辺','searoom':'水辺','kingyo':'水辺','koi':'水辺'}
FREE={'fire','moon','rain','snow','plane','lunar','glass','cafe','puddle'}
S=[dict(id=a,n=b,d=DESC.get(a,''),t=TH.get(a,'そのほか'),p=0 if a in FREE else 1,m=SND.get(a,[])[:4]) for a,b,_ in L]
os.makedirs('site/th',exist_ok=True)
for s in S:shutil.copy(f'th/{s["id"]}.jpg',f'site/th/{s["id"]}.jpg')
HTML=r'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>けしきシーンの見せ方 試作</title>
<style>
:root{--bg:#14182a;--bg2:#1b2038;--tx:#f1ecdf;--mu:#a9adbf;--gold:#ecd592;--ln:rgba(255,255,255,.1)}
*{box-sizing:border-box;margin:0;-webkit-tap-highlight-color:transparent}html,body{background:#0d1020;color:var(--tx);font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Noto Sans JP",sans-serif}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer;padding:0}
.wrap{max-width:430px;margin:0 auto;min-height:100vh;background:var(--bg);position:relative;padding-bottom:86px;overflow-x:hidden}
.pick{position:sticky;top:0;z-index:20;background:rgba(13,16,32,.94);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);padding:10px 12px 10px;border-bottom:1px solid var(--ln)}
.pick small{display:block;font-size:11px;color:var(--mu);margin-bottom:7px}
.pick div{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none}.pick div::-webkit-scrollbar{display:none}
.pick button{flex:none;height:36px;padding:0 13px;border-radius:18px;border:1px solid var(--ln);font-size:13px;color:var(--mu);white-space:nowrap}
.pick button[aria-pressed=true]{background:var(--gold);color:#2a2413;border-color:var(--gold);font-weight:700}
.pick i{font-style:normal;color:var(--gold);font-size:10px;margin-left:5px}.pick button[aria-pressed=true] i{color:#7a5b12}
.hd{padding:22px 20px 12px}.hd h1{font-size:22px;letter-spacing:.02em}.hd p{font-size:13px;color:var(--mu);margin-top:6px;line-height:1.6}
.pm{position:absolute;right:8px;top:8px;z-index:2;font-style:normal;font-size:10px;font-weight:700;color:#2a2413;background:var(--gold);border-radius:9px;padding:3px 7px;letter-spacing:.04em}
.im{background-size:cover;background-position:center}
.pl{display:grid;place-items:center}.pl svg{width:20px;height:20px;fill:#1b2038;margin-left:2px}
/* A：大きな1枚ずつ */
.A{padding:0 14px;display:flex;flex-direction:column;gap:14px}
.A .c{position:relative;height:min(66vh,520px);border-radius:22px;overflow:hidden;display:block;width:100%;text-align:left}
.A .c::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 45%,rgba(10,12,26,.88) 100%)}
.A .t{position:absolute;left:18px;right:74px;bottom:18px;z-index:2}.A .t b{display:block;font-size:22px}.A .t span{display:block;font-size:13px;color:#d9d6cc;margin-top:6px;line-height:1.5}
.A .pl{position:absolute;right:16px;bottom:18px;z-index:2;width:48px;height:48px;border-radius:50%;background:rgba(241,236,223,.94)}
.A .no{position:absolute;left:18px;top:16px;z-index:2;font-size:11px;letter-spacing:.14em;color:rgba(241,236,223,.8)}
/* B：2列のタイル */
.B{padding:0 14px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px}
.B .c{position:relative;aspect-ratio:3/4;border-radius:16px;overflow:hidden;text-align:left}
.B .c::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 52%,rgba(10,12,26,.86) 100%)}
.B .t{position:absolute;left:12px;right:10px;bottom:11px;z-index:2}.B .t b{font-size:15px;display:block}.B .t span{font-size:11px;color:#cfccc2;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden;margin-top:3px}
/* C：テーマごとの棚 */
.C h2{font-size:15px;padding:16px 20px 9px;display:flex;align-items:baseline;gap:8px}.C h2 small{font-size:11px;color:var(--mu);font-weight:400}
.C .row{display:flex;gap:10px;overflow-x:auto;padding:0 20px 4px;scroll-snap-type:x proximity;scrollbar-width:none}.C .row::-webkit-scrollbar{display:none}
.C .c{position:relative;flex:none;width:132px;scroll-snap-align:start;text-align:left}.C .c .im{height:176px;border-radius:14px;position:relative;overflow:hidden}
.C .c b{display:block;font-size:13px;margin-top:8px}.C .c span{display:block;font-size:11px;color:var(--mu);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* D：主役＋下のフィルム */
.D .hero{position:relative;margin:0 14px;height:min(58vh,470px);border-radius:22px;overflow:hidden;transition:background-image .35s}
.D .hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 50%,rgba(10,12,26,.9) 100%)}
.D .hero .t{position:absolute;left:18px;right:18px;bottom:74px;z-index:2}.D .hero .t b{font-size:22px;display:block}.D .hero .t span{font-size:13px;color:#d9d6cc;display:block;margin-top:6px}
.D .go{position:absolute;left:18px;right:18px;bottom:16px;z-index:2;height:46px;border-radius:23px;background:rgba(241,236,223,.95);color:#1b2038;font-weight:700;font-size:15px;display:flex;align-items:center;justify-content:center;gap:8px}.D .go svg{width:16px;height:16px;fill:#1b2038}
.D .film{display:flex;gap:8px;overflow-x:auto;padding:14px 14px 4px;scrollbar-width:none}.D .film::-webkit-scrollbar{display:none}
.D .film button{flex:none;width:62px;text-align:center}.D .film .im{height:84px;border-radius:12px;border:2px solid transparent;opacity:.6;transition:.2s}
.D .film button[aria-pressed=true] .im{border-color:var(--gold);opacity:1}.D .film small{display:block;font-size:10px;color:var(--mu);margin-top:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.D .film button[aria-pressed=true] small{color:var(--tx)}
/* ===== ここから 12/25 深夜の追加 ===== */
.thm{display:flex;gap:8px;overflow-x:auto;padding:0 20px 14px;scrollbar-width:none}.thm::-webkit-scrollbar{display:none}
.thm button{flex:none;height:34px;padding:0 15px;border-radius:17px;background:var(--bg2);color:var(--mu);font-size:13px;white-space:nowrap}
.thm button[aria-pressed=true]{background:var(--gold);color:#2a2413;font-weight:700}
.car{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;-webkit-overflow-scrolling:touch}.car::-webkit-scrollbar{display:none}
.car .c{flex:none;width:var(--cw,280px);scroll-snap-align:center;position:relative;overflow:hidden;will-change:transform;text-align:left}
.cnt{text-align:center;font-size:12px;color:var(--mu);letter-spacing:.14em;margin-top:2px}
/* E：めくるカード（参考の形）＋タップでひらく */
.E .car{gap:14px;padding-top:6px;padding-bottom:22px}
.E .car .c{height:min(58vh,460px);border-radius:28px;box-shadow:0 18px 36px rgba(0,0,0,.45);transform-origin:50% 60%}
.E .car .c::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 48%,rgba(10,12,26,.86) 100%)}
.E .car .t{position:absolute;left:16px;right:16px;bottom:22px;text-align:center;z-index:2}.E .car .t b{font-size:21px;display:block}.E .car .t span{font-size:12px;color:#d9d6cc;margin-top:6px;display:block;line-height:1.5}
/* F：カードの束 */
.F .deck{position:relative;height:min(58vh,460px);margin:10px 0 34px;touch-action:pan-y}
.F .deck .c{position:absolute;left:0;right:0;top:0;margin:0 auto;width:74%;max-width:310px;height:100%;border-radius:26px;overflow:hidden;box-shadow:0 16px 34px rgba(0,0,0,.5);transition:transform .36s cubic-bezier(.2,.8,.2,1),opacity .3s,filter .3s;will-change:transform}
.F .deck .c[data-p="1"]{transform:translateY(16px) scale(.94) rotate(-3.2deg);filter:brightness(.78)}
.F .deck .c[data-p="2"]{transform:translateY(31px) scale(.88) rotate(3.6deg);filter:brightness(.58)}
.F .deck .c[data-p="x"]{transform:translateY(34px) scale(.86);opacity:0;pointer-events:none}
.F .meta{display:flex;align-items:center;gap:10px;padding:0 20px}.F .meta div{flex:1;text-align:center;min-width:0}.F .meta b{display:block;font-size:20px}.F .meta span{display:block;font-size:12px;color:var(--mu);margin-top:5px}
.rnd{flex:none;width:46px;height:46px;border-radius:50%;border:1px solid var(--ln);display:grid;place-items:center}.rnd svg{width:18px;height:18px;fill:none;stroke:var(--tx);stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
/* G：縦にめくる全画面 */
.mG .hd,.mG .note{display:none}
.G{height:calc(100vh - 134px);height:calc(100dvh - 134px);overflow-y:auto;scroll-snap-type:y mandatory;scrollbar-width:none}.G::-webkit-scrollbar{display:none}
.G .c{height:100%;scroll-snap-align:start;scroll-snap-stop:always;position:relative;display:block;width:100%;text-align:left}
.G .c::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,.35) 0,rgba(10,12,26,0) 22%,rgba(10,12,26,0) 55%,rgba(10,12,26,.88) 100%)}
.G .no{position:absolute;left:22px;top:18px;z-index:2;font-size:11px;letter-spacing:.14em;color:rgba(241,236,223,.85)}
.G .t{position:absolute;left:22px;right:92px;bottom:30px;z-index:2}.G .t b{font-size:26px;display:block}.G .t span{font-size:13px;color:#d9d6cc;display:block;margin-top:8px;line-height:1.5}
.G .pl{position:absolute;right:20px;bottom:30px;z-index:2;width:56px;height:56px;border-radius:50%;background:rgba(241,236,223,.95)}
.G .hint{position:absolute;left:0;right:0;bottom:8px;z-index:2;text-align:center;font-size:10px;color:rgba(241,236,223,.6);letter-spacing:.1em}
/* H：立体にならぶカード */
.H .car{perspective:900px;padding-top:18px;padding-bottom:26px}
.H .car .c{height:min(50vh,400px);border-radius:18px;margin:0 -16px;box-shadow:0 14px 30px rgba(0,0,0,.55)}
.H .meta{text-align:center;padding:4px 24px 0}.H .meta b{display:block;font-size:21px}.H .meta span{display:block;font-size:12px;color:var(--mu);margin-top:6px}
.H .go{margin:16px auto 0;height:46px;padding:0 26px;border-radius:23px;background:var(--gold);color:#2a2413;font-weight:700;font-size:15px;display:flex;align-items:center;gap:8px}.H .go svg{width:16px;height:16px;fill:#2a2413}
/* I：窓の形 */
.I{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:26px 18px;padding:6px 26px 0}
.I .c{text-align:center}
.I .w{position:relative;aspect-ratio:3/4.3;border-radius:999px 999px 12px 12px;overflow:hidden;box-shadow:0 0 0 1px rgba(236,213,146,.55),0 0 0 7px #20264a,0 0 0 8px rgba(255,255,255,.09),0 16px 30px rgba(0,0,0,.5)}
.I .w::before,.I .w::after{content:"";position:absolute;background:rgba(18,22,44,.6);z-index:1}
.I .w::before{left:50%;top:0;bottom:0;width:2px;margin-left:-1px}.I .w::after{left:0;right:0;top:46%;height:2px}
.I .c b{display:block;margin-top:16px;font-size:14px}.I .c span{display:block;font-size:11px;color:var(--mu);margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* J：雑誌ふう（大小まぜ） */
.J{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);grid-auto-rows:88px;gap:10px;padding:0 14px;grid-auto-flow:dense}
.J .c{position:relative;border-radius:18px;overflow:hidden;grid-row:span 2;text-align:left}
.J .c.big{grid-column:span 2;grid-row:span 3}.J .c.tall{grid-row:span 3}
.J .c::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,0) 45%,rgba(10,12,26,.86) 100%)}
.J .t{position:absolute;left:14px;right:12px;bottom:12px;z-index:2}.J .t b{font-size:15px;display:block}.J .big .t b{font-size:21px}.J .t span{display:none;font-size:12px;color:#d9d6cc;margin-top:5px}.J .big .t span{display:block}
/* K：帯のリスト */
.K{padding:0 14px;display:flex;flex-direction:column;gap:10px}
.K .c{position:relative;height:92px;border-radius:18px;overflow:hidden;display:flex;align-items:center;gap:12px;text-align:left;background:var(--bg2);width:100%}
.K .c .im{position:absolute;right:0;top:0;bottom:0;width:64%;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 46%);mask-image:linear-gradient(90deg,transparent 0,#000 46%)}
.K .c .t{position:relative;z-index:2;padding-left:18px;width:58%}.K .c .t small{font-size:10px;color:var(--gold);letter-spacing:.12em}.K .c .t b{display:block;font-size:16px;margin-top:3px}.K .c .t span{display:block;font-size:11px;color:var(--mu);margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.K .pl{position:absolute;right:14px;top:50%;margin-top:-20px;z-index:2;width:40px;height:40px;border-radius:50%;background:rgba(241,236,223,.94)}.K .pl svg{width:16px;height:16px}
/* L：ふつうのカード（絵＋下に文字） */
.L{padding:0 16px;display:flex;flex-direction:column;gap:16px}
.L .c{background:var(--bg2);border-radius:22px;overflow:hidden;text-align:left;border:1px solid var(--ln);width:100%;display:block}
.L .c .im{height:196px;position:relative;display:block}
.L .bd{padding:14px 16px 16px;display:flex;gap:12px;align-items:center}.L .bd>span:first-child{flex:1;min-width:0;display:block}.L .bd b{font-size:17px;display:block}.L .bd .ds{font-size:12px;color:var(--mu);display:block;margin-top:4px;line-height:1.5}
.L .pl{flex:none;width:46px;height:46px;border-radius:50%;background:var(--gold)}.L .pl svg{fill:#2a2413}
.tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}.tags i{font-style:normal;font-size:11px;color:var(--mu);border:1px solid var(--ln);border-radius:10px;padding:3px 9px}
/* ひらいたとき（参考の形：絵が上へ、説明が下からせり上がる） */
.det{position:fixed;top:0;bottom:0;left:50%;width:100%;max-width:430px;transform:translateX(-50%);z-index:40;display:none;overflow:hidden}.det.on{display:block}
.det .bgd{position:absolute;inset:0;background:var(--bg);opacity:0;transition:opacity .32s}.det.in .bgd{opacity:1}
.det .hero{position:absolute;background-size:cover;background-position:center;transition:left .44s cubic-bezier(.2,.8,.2,1),top .44s cubic-bezier(.2,.8,.2,1),width .44s cubic-bezier(.2,.8,.2,1),height .44s cubic-bezier(.2,.8,.2,1),border-radius .44s}
.det .sheet{position:absolute;left:0;right:0;top:56%;bottom:0;padding:22px 22px 110px;transform:translateY(34px);opacity:0;transition:transform .42s .1s cubic-bezier(.2,.8,.2,1),opacity .3s .1s;overflow-y:auto}.det.in .sheet{transform:none;opacity:1}
.det .sheet small{font-size:11px;color:var(--gold);letter-spacing:.12em}.det .sheet h2{font-size:26px;margin-top:6px}.det .sheet p{font-size:14px;color:#d5d2c8;margin-top:10px;line-height:1.7}
.det .sheet h3{font-size:12px;color:var(--mu);font-weight:400;margin-top:20px}
.det .back{position:absolute;left:14px;top:14px;z-index:3;width:44px;height:44px;border-radius:50%;background:rgba(10,12,26,.5);display:grid;place-items:center;opacity:0;transition:opacity .3s}.det.in .back{opacity:1}.det .back svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.det .cta{position:absolute;left:20px;right:20px;bottom:calc(22px + env(safe-area-inset-bottom));z-index:3;height:54px;border-radius:27px;background:var(--gold);color:#2a2413;font-weight:700;font-size:16px;display:flex;align-items:center;justify-content:center;gap:8px;transform:translateY(90px);transition:transform .4s .16s cubic-bezier(.2,.8,.2,1)}.det.in .cta{transform:none}.det .cta svg{width:16px;height:16px;fill:#2a2413}
/* 下のタブ（見本） */
.tab{position:fixed;left:50%;transform:translateX(-50%);bottom:0;width:100%;max-width:430px;z-index:30;display:flex;background:rgba(20,24,42,.96);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-top:1px solid var(--ln);padding:8px 6px calc(10px + env(safe-area-inset-bottom))}
.tab span{flex:1;text-align:center;font-size:10px;color:var(--mu)}.tab svg{display:block;width:22px;height:22px;margin:0 auto 3px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}.tab .on{color:var(--gold)}
/* M：決まった形（いまのアプリと同じ並び：上に横スクロールのアイコン → カード／一覧の切りかえ） */
.M .strip{overflow-x:auto;scrollbar-width:none;padding:2px 14px 8px}.M .strip::-webkit-scrollbar{display:none}
.M .arow{display:flex;gap:10px;width:max-content}.M .arow.r2{margin:9px 0 0 37px}
.M .av{flex:none;width:64px;display:flex;flex-direction:column;align-items:center;gap:5px}
.M .av .ic{width:58px;height:58px;border-radius:50%;border:1.5px solid rgba(236,213,146,.42);box-shadow:0 4px 12px rgba(0,0,0,.35)}
.M .av .an{font-size:10.5px;color:var(--mu);white-space:nowrap;max-width:64px;overflow:hidden;text-overflow:ellipsis}
.M .sech{display:flex;align-items:center;justify-content:space-between;padding:16px 18px 12px}.M .sech b{font-size:16px}
.M .vsw{display:flex;gap:2px;background:rgba(255,255,255,.06);border-radius:13px;padding:3px}
.M .vsw button{width:44px;height:38px;border-radius:10px;display:grid;place-items:center}
.M .vsw svg{width:19px;height:19px;fill:none;stroke:var(--mu);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.M .vsw button[aria-pressed=true]{background:rgba(236,213,146,.16)}.M .vsw button[aria-pressed=true] svg{stroke:var(--gold)}
.M .vsw [data-mv=fav] svg{stroke:#e2546b}.M .vsw [data-mv=fav][aria-pressed=true] svg{fill:#e2546b}
.M .emp{margin:4px 18px 0;padding:24px 16px;border:1px dashed var(--ln);border-radius:16px;font-size:13px;color:var(--mu);line-height:1.8;text-align:center}
/* 流しているとき（見本） */
.full{position:fixed;inset:0;z-index:50;display:none;background-size:cover;background-position:center}.full.on{display:block}
.full::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,12,26,.25) 0,rgba(10,12,26,0) 30%,rgba(10,12,26,0) 60%,rgba(10,12,26,.8) 100%)}
.full .x{position:absolute;left:14px;top:calc(14px + env(safe-area-inset-top));z-index:2;width:44px;height:44px;border-radius:50%;background:rgba(10,12,26,.45);display:grid;place-items:center}.full .x svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:2;stroke-linecap:round}
.full .t{position:absolute;left:22px;right:22px;bottom:calc(40px + env(safe-area-inset-bottom));z-index:2}.full .t b{font-size:24px;display:block}.full .t span{font-size:13px;color:#d9d6cc;display:block;margin-top:8px}.full .t small{display:block;margin-top:14px;font-size:11px;color:var(--mu)}
.note{font-size:12px;color:var(--mu);padding:14px 20px 0;line-height:1.7}
@media (prefers-reduced-motion:reduce){.det .hero,.det .sheet,.det .cta,.F .deck .c{transition:none}}
</style></head><body><div class="wrap" id="wrap">
<div class="pick" id="pick"><small>先頭が決まった形です。ほかの案も残してあります（試作。絵は止まっています）</small><div id="pk"></div></div>
<div class="hd"><h1>今夜は、どこで眠る？</h1><p>えらんだ景色の音が、そのまま流れます</p></div>
<div id="vs"></div>
<p class="note" id="nt"></p>
<nav class="tab" aria-label="下のタブ（見本）">__TAB__</nav>
<div class="det" id="det"><div class="bgd"></div><div class="hero" id="dh"></div><button class="back" id="db" aria-label="もどる"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
 <div class="sheet"><small id="dk"></small><h2 id="dn"></h2><p id="dd"></p><h3>このけしきで流れる音</h3><div class="tags" id="dm"></div></div>
 <button class="cta" id="dgo"><svg viewBox="0 0 24 24"><path d="M8 5.500v13L19 12z"/></svg>このけしきで眠る</button></div>
<div class="full" id="full"><button class="x" id="fx" aria-label="とじる"><svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></button><div class="t"><b id="fn"></b><span id="fd"></span><small>（試作なので、動きと音は出ません）</small></div></div>
</div>
<script>
const S=__S__,$=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],PL='<svg viewBox="0 0 24 24"><path d="M8 5.500v13L19 12z"/></svg>',im=s=>`background-image:url(th/${s.id}.jpg)`,pm=s=>s.p?'<i class="pm">プレミアム</i>':'',two=n=>String(n).padStart(2,'0');
const ARL='<svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>',ARR='<svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>';
const THEMES=['すべて',...new Set(S.map(s=>s.t))];
const P=[['M','決まった形','【12/25 決定】いまのアプリと同じ並びです。上のアイコンは横にスクロールできます。その下のボタンで、カード（Bの2列タイル）と一覧（Kの帯）を切りかえます。アイコンは試作なので絵を丸く切ったものです（アプリでは、いまのアイコンのままにします）。',2],
 ['E','E めくるカード','【新・参考に近い形】大きなカードを横にめくります。上のテーマで絞りこめます。まん中のカードをタップすると、絵が上に広がって、説明が下からせり上がります。',1],
 ['F','F カードの束','【新】重ねたカードを左右にはらうと、次のけしきが出てきます。1枚ずつじっくり選ぶ形です。カードをタップでひらきます。',1],
 ['G','G 縦にめくる','【新】1画面に1つ。上にスワイプで次のけしきへ。絵を画面いっぱいに見せられます。',1],
 ['H','H 立体にならぶ','【新】まん中が正面、左右はななめ。レコードやアルバムを選ぶような感じです。',1],
 ['I','I 窓の形','【新】窓からのぞくけしき、という見せ方。アーチ形の窓を2列に並べます。タップでひらきます。',1],
 ['J','J 雑誌ふう','【新】大きいカードと小さいカードをまぜて並べます。おすすめを大きく見せられます。タップでひらきます。',1],
 ['K','K 帯のリスト','【新】横長の帯を縦に並べます。名前で探しやすく、たくさんあっても軽く見えます。',1],
 ['L','L ふつうのカード','【新】絵が上、名前と説明と音が下。中身がいちばん伝わる、すなおなカードです。',1],
 ['A','A 大きな1枚ずつ','1つの景色を大きく見せます。上下にスクロールして、気に入った絵をタップ。絵の良さがいちばん伝わりますが、全部を見るには長くスクロールします。'],
 ['B','B 2列のタイル','一度にたくさん見わたせます。目当ての景色をすぐ探せますが、1枚ずつは小さくなります。'],
 ['C','C テーマごとの棚','「雨」「火」「空と星」「水辺」などに分けて、横にめくって選びます。数が増えても探しやすい形です。'],
 ['D','D 主役＋下の小さな絵','上に大きく1枚、下の小さな絵をタップすると入れかわります。スクロールせずに全部を見比べられます。']];
let cur='M',hi=0,flt='すべて',mv='grid';
const SHORT={'月から見た宇宙':'宇宙','雨のカフェ':'カフェ','雨のドライブ':'ドライブ','雨の窓ガラス':'窓ガラス','雨の水たまり':'水たまり','夜明けの浅瀬':'夜明け','朝焼けの海':'朝焼け','早朝の公園':'公園','鯉ともみじ':'鯉','クジラの海':'クジラ','川辺の焚き火':'川辺','海辺の部屋':'海辺','雨のしずく':'しずく','金魚すくい':'金魚'};
const tags=s=>s.m.map(x=>`<i>${x}</i>`).join('');
const V={
 M:()=>{const A=S.map((s,i)=>[s,i]),av=([s,i])=>`<button class="av" data-i="${i}" aria-label="${s.n}"><span class="ic im" style="display:block;${im(s)}"></span><span class="an">${SHORT[s.n]||s.n}</span></button>`;
  return `<div class="M"><div class="strip" id="mstrip"><div class="arow">${A.filter((_,k)=>k%2===0).map(av).join('')}</div><div class="arow r2">${A.filter((_,k)=>k%2===1).map(av).join('')}</div></div>
  <div class="sech"><b id="mt"></b><span class="vsw" role="group" aria-label="並べ方"><button data-mv="grid" aria-label="カード表示"><svg viewBox="0 0 24 24"><rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/></svg></button><button data-mv="list" aria-label="一覧表示"><svg viewBox="0 0 24 24"><path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/></svg></button><button data-mv="fav" aria-label="お気に入りのシーン"><svg viewBox="0 0 24 24"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg></button></span></div><div id="mbody"></div></div>`},
 A:()=>`<div class="A">${S.map((s,i)=>`<button class="c im" data-i="${i}" style="${im(s)}"><span class="no">${two(i+1)} / ${S.length}</span>${pm(s)}<span class="t"><b>${s.n}</b><span>${s.d}</span></span><span class="pl">${PL}</span></button>`).join('')}</div>`,
 B:()=>`<div class="B">${S.map((s,i)=>`<button class="c im" data-i="${i}" style="${im(s)}">${pm(s)}<span class="t"><b>${s.n}</b><span>${s.d}</span></span></button>`).join('')}</div>`,
 C:()=>{const T=[...new Set(S.map(s=>s.t))];return `<div class="C">${T.map(t=>{const L=S.map((s,i)=>[s,i]).filter(x=>x[0].t===t);return `<h2>${t}<small>${L.length}つ</small></h2><div class="row">${L.map(([s,i])=>`<button class="c" data-i="${i}"><span class="im" style="display:block;${im(s)}">${pm(s)}</span><b>${s.n}</b><span>${s.d}</span></button>`).join('')}</div>`}).join('')}</div>`},
 D:()=>`<div class="D"><div class="hero im" id="hero"><div class="t"><b id="hn"></b><span id="hd"></span></div><button class="go" id="hgo">${PL}このけしきで眠る</button></div><div class="film" id="film">${S.map((s,i)=>`<button data-f="${i}" aria-pressed="${i===0}"><span class="im" style="display:block;${im(s)}"></span><small>${s.n}</small></button>`).join('')}</div></div>`,
 E:()=>`<div class="E"><div class="thm" id="thm">${THEMES.map(t=>`<button data-t="${t}" aria-pressed="${t===flt}">${t}</button>`).join('')}</div><div class="car" id="car"></div><div class="cnt" id="cnt"></div></div>`,
 F:()=>`<div class="F"><div class="deck" id="deck">${S.map((s,i)=>`<div class="c im" data-i="${i}" style="${im(s)}">${pm(s)}</div>`).join('')}</div><div class="meta"><button class="rnd" id="fPrev" aria-label="まえへ">${ARL}</button><div><b id="fn2"></b><span id="fd2"></span></div><button class="rnd" id="fNext" aria-label="つぎへ">${ARR}</button></div><div class="cnt" id="fc2" style="margin-top:12px"></div></div>`,
 G:()=>`<div class="G" id="vp">${S.map((s,i)=>`<button class="c im" data-i="${i}" style="${im(s)}"><span class="no">${two(i+1)} / ${S.length}</span>${pm(s)}<span class="t"><b>${s.n}</b><span>${s.d}</span></span><span class="pl">${PL}</span>${i===0?'<span class="hint">上にスワイプで次のけしき</span>':''}</button>`).join('')}</div>`,
 H:()=>`<div class="H"><div class="car" id="car">${S.map((s,i)=>`<button class="c im" data-i="${i}" style="${im(s)}">${pm(s)}</button>`).join('')}</div><div class="meta"><b id="hn2"></b><span id="hd2"></span></div><button class="go" id="hgo2">${PL}このけしきで眠る</button><div class="cnt" id="cnt" style="margin-top:14px"></div></div>`,
 I:()=>`<div class="I">${S.map((s,i)=>`<button class="c" data-d="${i}"><span class="w im" style="display:block;${im(s)}"></span><b>${s.n}</b><span>${s.d}</span></button>`).join('')}</div>`,
 J:()=>`<div class="J">${S.map((s,i)=>`<button class="c im ${['big','tall','','','tall',''][i%6]}" data-d="${i}" style="${im(s)}">${pm(s)}<span class="t"><b>${s.n}</b><span>${s.d}</span></span></button>`).join('')}</div>`,
 K:()=>`<div class="K">${S.map((s,i)=>`<button class="c" data-i="${i}"><span class="im" style="${im(s)}"></span><span class="t"><small>${two(i+1)}　${s.t}${s.p?'　プレミアム':''}</small><b>${s.n}</b><span>${s.d}</span></span><span class="pl">${PL}</span></button>`).join('')}</div>`,
 L:()=>`<div class="L">${S.map((s,i)=>`<button class="c" data-i="${i}"><span class="im" style="${im(s)}">${pm(s)}</span><span class="bd"><span><b>${s.n}</b><span class="ds">${s.d}</span><span class="tags">${tags(s)}</span></span><span class="pl">${PL}</span></span></button>`).join('')}</div>`};
/* 流しているとき（見本） */
function full(i){const s=S[i];$('#full').style.backgroundImage=`url(th/${s.id}.jpg)`;$('#fn').textContent=s.n;$('#fd').textContent=s.d;$('#full').classList.add('on')}
/* ひらく：もとのカードの位置から、絵が上へ広がる */
function detail(i,el){const s=S[i],D=$('#det'),W=$('#wrap').getBoundingClientRect(),r=el.getBoundingClientRect(),h=$('#dh');D._i=i;D._r=r;D._rad=getComputedStyle(el).borderRadius;
  h.style.transition='none';h.style.backgroundImage=`url(th/${s.id}.jpg)`;Object.assign(h.style,{left:(r.left-W.left)+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:D._rad});
  $('#dk').textContent=s.t+'のけしき'+(s.p?'　・　プレミアム':'');$('#dn').textContent=s.n;$('#dd').textContent=s.d;$('#dm').innerHTML=tags(s);D.classList.add('on');
  requestAnimationFrame(()=>requestAnimationFrame(()=>{h.style.transition='';D.classList.add('in');Object.assign(h.style,{left:'0px',top:'0px',width:'100%',height:'56%',borderRadius:'0px 0px 30px 30px'})}))}
function closeDet(){const D=$('#det'),h=$('#dh'),r=D._r,W=$('#wrap').getBoundingClientRect();if(!D.classList.contains('on'))return;D.classList.remove('in');Object.assign(h.style,{left:(r.left-W.left)+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px',borderRadius:D._rad});setTimeout(()=>D.classList.remove('on'),450)}
$('#db').onclick=closeDet;$('#dgo').onclick=()=>{const i=$('#det')._i;$('#det').classList.remove('in','on');full(i)};$('#fx').onclick=()=>$('#full').classList.remove('on');
/* 横にめくるカード（E・H共通）：まん中のカードを知らせ、位置に応じて形を変える */
function carousel(car,ratio,fx,onMid){const W=$('#wrap').clientWidth,cw=Math.min(310,Math.round(W*ratio)),cs=[...car.children];car.style.setProperty('--cw',cw+'px');car.style.paddingLeft=car.style.paddingRight=((W-cw)/2)+'px';let mid=-1,raf=0;
  const up=()=>{raf=0;const c0=car.scrollLeft+W/2;let best=0,bd=1e9;cs.forEach((c,k)=>{const d=(c.offsetLeft+c.offsetWidth/2-c0)/cw;fx(c,d);if(Math.abs(d)<bd){bd=Math.abs(d);best=k}});if(best!==mid){mid=best;onMid(cs[best],best)}};
  car.onscroll=()=>{if(!raf)raf=requestAnimationFrame(up)};car.scrollLeft=0;up();
  cs.forEach((c,k)=>c.onclick=()=>{if(k===mid)c._tap&&c._tap();else car.scrollTo({left:c.offsetLeft+c.offsetWidth/2-W/2,behavior:'smooth'})});return{mid:()=>mid}}
function drawE(){const L=S.map((s,i)=>[s,i]).filter(x=>flt==='すべて'||x[0].t===flt),car=$('#car');
  car.innerHTML=L.map(([s,i])=>`<button class="c im" data-i="${i}" style="${im(s)}">${pm(s)}<span class="t"><b>${s.n}</b><span>${s.d}</span></span></button>`).join('');
  [...car.children].forEach(c=>c._tap=()=>detail(+c.dataset.i,c));
  carousel(car,.72,(c,d)=>{const a=Math.min(1,Math.abs(d));c.style.transform=`scale(${(1-.1*a).toFixed(3)})`;c.style.opacity=(1-.38*a).toFixed(2)},(c,k)=>{$('#cnt').textContent=two(k+1)+' / '+two(L.length)})}
function initE(){$$('#thm button').forEach(b=>b.onclick=()=>{flt=b.dataset.t;$$('#thm button').forEach(z=>z.setAttribute('aria-pressed',String(z===b)));drawE()});drawE()}
function initH(){const car=$('#car');[...car.children].forEach(c=>c._tap=()=>detail(+c.dataset.i,c));
  const cz=carousel(car,.56,(c,d)=>{const a=Math.min(1.6,Math.abs(d)),sg=d<0?1:-1;c.style.transform=`translateZ(${(-150*Math.min(1,a)).toFixed(0)}px) rotateY(${(sg*52*Math.min(1,a)).toFixed(1)}deg)`;c.style.zIndex=String(100-Math.round(a*10));c.style.filter=`brightness(${(1-.45*Math.min(1,a)).toFixed(2)})`},(c,k)=>{const s=S[k];$('#hn2').textContent=s.n;$('#hd2').textContent=s.d;$('#cnt').textContent=two(k+1)+' / '+two(S.length)});
  $('#hgo2').onclick=()=>full(cz.mid())}
function initF(){const dk=$('#deck'),cs=[...dk.children];let ord=S.map((_,i)=>i),busy=false;
  const lay=()=>{cs.forEach(c=>{const p=ord.indexOf(+c.dataset.i);c.dataset.p=p<3?String(p):'x';c.style.zIndex=String(200-p);c.style.transform='';c.style.opacity=''});const s=S[ord[0]];$('#fn2').textContent=s.n;$('#fd2').textContent=s.d;$('#fc2').textContent=two(ord[0]+1)+' / '+two(S.length)};
  const top=()=>cs[ord[0]];
  const next=dir=>{if(busy)return;busy=true;const c=top();c.style.transition='transform .3s ease-in,opacity .3s';c.style.transform=`translateX(${dir*125}%) rotate(${dir*16}deg)`;c.style.opacity='0';setTimeout(()=>{c.style.transition='none';ord.push(ord.shift());lay();void c.offsetWidth;c.style.transition='';busy=false},310)};
  const prev=()=>{if(busy)return;ord.unshift(ord.pop());const c=top();c.style.transition='none';c.style.transform='translateX(-125%) rotate(-16deg)';c.style.opacity='0';cs.forEach(z=>{if(z!==c){const p=ord.indexOf(+z.dataset.i);z.dataset.p=p<3?String(p):'x';z.style.zIndex=String(200-p)}});c.style.zIndex='200';c.dataset.p='0';void c.offsetWidth;c.style.transition='';lay()};
  $('#fNext').onclick=()=>next(-1);$('#fPrev').onclick=prev;let x0=0,dx=0,on=null;
  dk.onpointerdown=e=>{if(busy)return;const c=e.target.closest('.c');if(!c||c!==top())return;on=c;x0=e.clientX;dx=0;c.style.transition='none';try{dk.setPointerCapture(e.pointerId)}catch(_){}};
  dk.onpointermove=e=>{if(!on)return;dx=e.clientX-x0;on.style.transform=`translateX(${dx}px) rotate(${(dx/18).toFixed(1)}deg)`};
  const end=()=>{if(!on)return;const c=on;on=null;c.style.transition='';if(Math.abs(dx)>64)next(dx<0?-1:1);else{c.style.transform='';if(Math.abs(dx)<6)detail(+c.dataset.i,c)}};
  dk.onpointerup=end;dk.onpointercancel=()=>{if(on){on.style.transition='';on.style.transform='';on=null}};lay()}
function drawM(){$('#mt').textContent=mv==='fav'?'お気に入りのシーン':'すべてのけしき';$$('[data-mv]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mv===mv)));
  $('#mbody').innerHTML=mv==='grid'?V.B():mv==='list'?V.K():'<div class="emp">お気に入りにしたシーンが、ここに並びます。<br>（試作では、お気に入りは入りません）</div>';$$('#mbody [data-i]').forEach(b=>b.onclick=()=>full(+b.dataset.i))}
function hero(i){hi=i;const s=S[i],h=$('#hero');h.style.backgroundImage=`url(th/${s.id}.jpg)`;$('#hn').textContent=s.n;$('#hd').textContent=s.d;$$('[data-f]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.f===i)))}
function show(k){cur=k;try{localStorage.setItem('scui3',k)}catch(e){}closeDet();$$('#pk button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.k===k)));$('#wrap').className='wrap m'+k;$('#vs').innerHTML=V[k]();$('#nt').textContent=P.find(p=>p[0]===k)[2];
  $$('#vs [data-i]').forEach(b=>{if(!b.closest('.car')&&!b.closest('.deck'))b.onclick=()=>full(+b.dataset.i)});$$('#vs [data-d]').forEach(b=>b.onclick=()=>detail(+b.dataset.d,b.querySelector('.w')||b));
  if(k==='M'){$$('[data-mv]').forEach(b=>b.onclick=()=>{mv=b.dataset.mv;drawM()});drawM()}
  if(k==='D'){hero(0);$$('[data-f]').forEach(b=>b.onclick=()=>hero(+b.dataset.f));$('#hgo').onclick=()=>full(hi)}
  if(k==='E')initE();if(k==='F')initF();if(k==='H')initH();window.scrollTo(0,0);const pb=$(`#pk [data-k=${k}]`);pb&&pb.scrollIntoView({inline:'center',block:'nearest'})}
$('#pk').innerHTML=P.map(p=>`<button data-k="${p[0]}" aria-pressed="false">${p[1]}${p[3]===2?'<i>決定</i>':p[3]?'<i>新</i>':''}</button>`).join('');$$('#pk button').forEach(b=>b.onclick=()=>show(b.dataset.k));
let rz=0;addEventListener('resize',()=>{clearTimeout(rz);rz=setTimeout(()=>{if(cur==='E'||cur==='H')show(cur)},200)});
let k0='M';try{k0=localStorage.getItem('scui3')||'M'}catch(e){}show(V[k0]?k0:'M');
</script></body></html>'''
TABS=[['ホーム','<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>'],['サウンド','<path d="M4 10v4M8 6v12M12 3v18M16 7v10M20 10v4"/>'],['レシピ','<path d="M7 3h10a2 2 0 0 1 2 2v16l-4-2-3 2-3-2-4 2V5a2 2 0 0 1 2-2zM9 8h6M9 12h6"/>'],['シーン','<path d="M3 17l5-6 4 4 3-3 6 7H3z"/><circle cx="16.500" cy="7" r="2"/>'],['マイページ','<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>']]
tab=''.join(f'<span class="{"on" if n=="シーン" else ""}"><svg viewBox="0 0 24 24">{p}</svg>{n}</span>' for n,p in TABS)
open('site/index.html','w',encoding='utf8').write(HTML.replace('__S__',json.dumps(S,ensure_ascii=False)).replace('__TAB__',tab));print('ok',len(S),sum(1 for s in S if s['m']))
