# 公式レシピの見せ方の試作（指で動かせる）：①扇のカード ②絵本（ひらく・めくる）
import json
from PIL import Image
R=[{'key': 'spa', 'name': 'ヘッドスパで寝落ち', 'desc': 'ブラッシングから始まり、シャンプー、ドライヤーまで。最後は小雨だけが残ります。', 'mins': 30, 'base': '小雨', 'tier': 'free', 'bg': '#b9a37e', 'steps': [['ヘアブラシでブラッシング', 5], ['シャンプーの泡立て', 5], ['シャワーで洗い流す', 5], ['トリートメントをなじませる', 5], ['タオルドライ', 5], ['ドライヤー（弱風）', 5]], 'ready': True}, {'key': 'rain', 'name': 'いろんな雨', 'desc': '傘の下から路地へ、車の中、テント、窓ぎわ。雨やどりの場所をうつりながら、屋根の雨で眠ります。', 'mins': 30, 'base': '小雨', 'tier': 'free', 'bg': '#8fa3bd', 'steps': [['傘に当たる雨', 5], ['雨の路地', 5], ['車の中で聞く雨', 5], ['テントに当たる雨', 5], ['窓に当たる雨', 5], ['屋根に落ちる雨', 5]], 'ready': True}, {'key': 'mimi', 'name': '耳かきフルコース', 'desc': '耳をふいて、竹の耳かきで手前から奥へ。綿棒でととのえて、最後にふーっと。', 'mins': 30, 'base': 'ブラウンノイズ', 'tier': 'free', 'bg': '#c2a67c', 'steps': [['耳拭き', 5], ['竹耳かき（ゆっくり）', 5], ['竹耳かき（耳奥）', 5], ['耳奥カリカリ', 5], ['綿棒', 5], ['耳ふー（ふわ息）', 5]], 'ready': True}, {'key': 'nenne', 'name': 'ねんねのことば', 'desc': 'とろ〜ん、うとうと、こっくり。眠りに落ちていく順に、ささやきが変わっていきます。', 'mins': 30, 'base': '小雨', 'tier': 'free', 'bg': '#a9a0c4', 'steps': [['とろ〜ん', 5], ['うと…うと…', 5], ['こっくり、こっくり', 5], ['むにゃ…むにゃ…', 5], ['すや…すや…', 5], ['すーすー', 5]], 'ready': True}, {'key': 'oku', 'name': '耳の奥のマッサージ', 'desc': 'オイルで耳をほぐしてから、奥のほうへ。最後は頭の中でぽこぽこ鳴る音。', 'mins': 25, 'base': 'ブラウンノイズ', 'tier': 'ad', 'bg': '#b79a8a', 'steps': [['耳のオイルマッサージ', 5], ['耳奥オイル', 5], ['竹耳かき（奥ゴリゴリ）', 5], ['耳をブラシ塞ぐ', 5], ['脳内ぽこぽこ', 5]], 'ready': True}, {'key': 'salon', 'name': 'サロンでほぐれる', 'desc': 'ローションとオイルで手をほぐして、肩をとんとん。最後は耳のオイルマッサージ。', 'mins': 25, 'base': '小雨', 'tier': 'ad', 'bg': '#bfa890', 'steps': [['ローションを塗りこむ', 5], ['ハンドオイル', 5], ['手をさする音', 5], ['肩をとんとん', 5], ['耳のオイルマッサージ', 5]], 'ready': True}, {'key': 'skin', 'name': '夜のスキンケア', 'desc': '泡を立てて、化粧水をひとふき。ローション、ハンドオイル、爪の手入れまで。', 'mins': 25, 'base': '小雨', 'tier': 'ad', 'bg': '#c8a9a6', 'steps': [['泡立て', 5], ['スプレー', 5], ['ローションを塗りこむ', 5], ['ハンドオイル', 5], ['爪やすり', 5]], 'ready': True}, {'key': 'barber', 'name': '眠れる理容室', 'desc': 'カットして、櫛でととのえ、あたたかい泡でそる。シャンプーとドライヤーで仕上げます。', 'mins': 30, 'base': '小雨', 'tier': 'ad', 'bg': '#9aa7b4', 'steps': [['ハサミのカット音', 5], ['髪を櫛でとかす', 5], ['シェービングクリーム', 5], ['カミソリ', 5], ['シャンプー（耳元）', 5], ['ドライヤー（弱風）', 5]], 'ready': True}, {'key': 'walk', 'name': '夜のおさんぽ', 'desc': '公園から森へ、落ち葉の道、砂利道、砂浜。最後は雪の上を歩きます。', 'mins': 30, 'base': '鈴虫', 'tier': 'ad', 'bg': '#9db0a6', 'steps': [['公園の散歩', 5], ['森の散歩', 5], ['落ち葉を踏む', 5], ['砂利道を散歩', 5], ['砂浜を散歩', 5], ['雪の上を散歩', 5]], 'ready': True}, {'key': 'keys', 'name': 'キーボードめぐり', 'desc': 'ノートパソコンから、ゆっくり、やわらかい音へ。最後はタイプライター。', 'mins': 30, 'base': '喫茶店', 'tier': 'ad', 'bg': '#a8a8b8', 'steps': [['ノートパソコン', 5], ['ゆっくりキーボード', 5], ['クッションキーボード', 5], ['キーボード（こもった音）', 5], ['ガラスキーボード', 5], ['タイプライター', 5]], 'ready': True}, {'key': 'tap', 'name': 'タッピングめぐり', 'desc': '指の腹、爪、ガラス、箱、碁石。たたく音だけを順番に。', 'mins': 30, 'base': 'ブラウンノイズ', 'tier': 'paid', 'bg': '#b5a58c', 'steps': [['指の腹で叩く', 5], ['爪で叩く', 5], ['ガラスを叩く', 5], ['箱を叩く', 5], ['碁石・将棋の駒を打つ', 5], ['肩をとんとん', 5]], 'ready': True}, {'key': 'noise', 'name': 'ノイズの色めぐり', 'desc': '明るいホワイトから、ピンク、グリーン、ブラウンへ。だんだん深い音に沈んでいきます。', 'mins': 30, 'base': '深いブラウンノイズ', 'tier': 'paid', 'bg': '#b3a39a', 'steps': [['ホワイトノイズ', 5], ['ピンクノイズ', 5], ['グリーンノイズ', 5], ['ブラウンノイズ', 5], ['深いブラウンノイズ', 5], ['脳内ブラウンノイズ', 5]], 'ready': True}, {'key': 'taste', 'name': '音フェチの試食会', 'desc': '炭酸、ジェル、スライム、スポンジ。気持ちいい音をひと口ずつ。', 'mins': 30, 'base': '小雨', 'tier': 'paid', 'bg': '#c4a3a8', 'steps': [['炭酸飲料（シュワシュワ）', 5], ['ジェル', 5], ['スライム', 5], ['スポンジを握る', 5], ['紙を丸める', 5], ['消しゴム', 5]], 'ready': True}, {'key': 'komaku', 'name': '鼓膜にふれる音', 'desc': '息、口の音、指のこすれ。マイクのすぐそばの音だけを集めました。', 'mins': 30, 'base': 'ブラウンノイズ', 'tier': 'paid', 'bg': '#a5a3bf', 'steps': [['耳ふー（ふわ息）', 5], ['口の音', 5], ['くちびるのポップ音', 5], ['指擦り', 5], ['耳をブラシ塞ぐ', 5], ['水中の反響', 5]], 'ready': True}, {'key': 'write', 'name': '書く音', 'desc': '鉛筆、万年筆、羽ペン、チョーク。紙の上を走る音を順番に。', 'mins': 20, 'base': '暖炉（小さな火）', 'tier': 'paid', 'bg': '#b8a988', 'steps': [['鉛筆', 5], ['万年筆', 5], ['羽ペンで書く', 5], ['チョーク', 5]], 'ready': True}, {'key': 'ride', 'name': '夜の乗りつぎ', 'desc': '電車から夜行バス、寝台列車、新幹線へ。最後は飛行機の機内で眠ります。', 'mins': 25, 'base': '機内ふうブラウンノイズ', 'tier': 'paid', 'bg': '#93a3bd', 'steps': [['電車', 5], ['夜行バス', 5], ['寝台列車', 5], ['新幹線（グリーン車）', 5], ['飛行機の機内', 5]], 'ready': True}]
HTML=r'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>公式レシピの飛び出す絵本</title>
<meta name="claude:search" content="ねおちレシピの公式レシピ画面の試作。扇のように並ぶカードと、絵が立ち上がる飛び出す絵本の2パターンを指で動かして確かめるページ。">
<style>
@font-face{font-family:ZM;src:url(fonts/zenmaru-700.woff) format("woff");font-weight:700;font-display:swap}
@font-face{font-family:ZM;src:url(fonts/zenmaru-500.woff) format("woff");font-weight:500;font-display:swap}
@font-face{font-family:NS;src:url(fonts/noto-500.woff) format("woff");font-weight:500;font-display:swap}
:root{--bg:#14182a;--tx:#f2f1f4;--mu:#a8a9b1;--gold:#e6da92;--ink:#1c2230;--paper:#f6efe2;--pink:#3a3128}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;background:var(--bg);color:var(--tx);font-family:NS,"Noto Sans JP",system-ui,sans-serif;font-weight:500;overscroll-behavior:none}
button{font:inherit;color:inherit;border:0;background:none;padding:0;cursor:pointer}
.app{max-width:430px;margin:0 auto;min-height:100dvh;padding:calc(env(safe-area-inset-top) + 14px) 0 28px;overflow:hidden;background:radial-gradient(120% 50% at 55% -8%,rgba(230,224,160,.2),rgba(120,150,130,.07) 45%,transparent 72%) top/100% 100vh no-repeat}
.top{display:flex;align-items:baseline;gap:10px;padding:0 20px}
.top h1{margin:0;font:700 20px/1.4 ZM,sans-serif}
.top small{font-size:11px;padding:3px 9px;border-radius:999px;border:1px solid rgba(255,255,255,.22);color:var(--mu)}
.seg{display:flex;gap:6px;margin:12px 20px 0;padding:4px;border-radius:16px;background:rgba(255,255,255,.06)}
.seg button{flex:1;height:44px;border-radius:12px;font:700 13.5px/1 ZM,sans-serif;color:var(--mu);transition:background .25s,color .25s}
.seg button[aria-pressed=true]{background:var(--gold);color:var(--ink)}
.lead{margin:12px 20px 0;font-size:12.5px;line-height:1.7;color:var(--mu)}
.view{display:none}.view.on{display:block}
/* ---------- ① 扇のカード ---------- */
.fan{position:relative;height:486px;margin-top:10px;touch-action:pan-y;user-select:none;-webkit-user-select:none}
.fc{position:absolute;left:50%;top:14px;width:236px;height:372px;margin-left:-118px;border-radius:14px;overflow:hidden;box-shadow:0 18px 34px rgba(0,0,0,.42);will-change:transform;display:block;text-align:left}
.fc img{position:absolute;left:0;right:0;bottom:0;width:100%;height:236px;object-fit:cover;pointer-events:none}
.fct{position:absolute;left:16px;right:14px;top:14px;display:flex;flex-direction:column;gap:6px;color:#2b2438}
.fct small{font:700 11px/1 ZM,sans-serif;letter-spacing:.08em;opacity:.7}
.fct b{font:700 21px/1.32 ZM,sans-serif;word-break:keep-all;overflow-wrap:anywhere;text-wrap:balance}
.fct span{font-size:11.5px;line-height:1.4;opacity:.78}
.fc .tag{align-self:flex-start;margin-top:2px;padding:5px 10px;border-radius:999px;background:rgba(20,24,42,.78);color:#fff;font:700 10.5px/1.2 ZM,sans-serif;font-style:normal}
.cta{position:absolute;left:50%;top:352px;transform:translateX(-50%);width:252px;height:70px;border-radius:35px;background:var(--gold);color:var(--ink);box-shadow:0 12px 26px rgba(0,0,0,.45),0 0 0 4px var(--bg);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;z-index:300}
.cta b{font:700 19px/1 ZM,sans-serif;display:flex;align-items:center;gap:8px}
.cta span{font-size:11px;line-height:1;opacity:.75}
.cta svg{width:18px;height:18px;fill:currentColor}
.arr{position:absolute;top:365px;width:44px;height:44px;display:grid;place-items:center;z-index:300;color:var(--gold)}
.arr svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.arr.l{left:calc(50% - 178px)}.arr.r{left:calc(50% + 134px)}
.dots{position:absolute;left:0;right:0;top:446px;display:flex;justify-content:center;gap:6px}
.dots i{width:6px;height:6px;border-radius:3px;background:rgba(255,255,255,.26);transition:width .3s,background .3s}
.dots i.on{width:18px;background:var(--gold)}
/* ---------- ② 飛び出す絵本（写真の本） ---------- */
.scene{position:relative;height:calc(288px*var(--k,1));margin-top:2px;touch-action:pan-y;user-select:none;-webkit-user-select:none;overflow:hidden}
.stage{position:absolute;left:50%;top:0;width:390px;height:292.5px;margin-left:-195px;transform:scale(var(--k,1));transform-origin:50% 0}
.mv{position:absolute;left:0;top:0;width:473.6px;height:292.5px;will-change:transform}
.mv>img{position:absolute;left:0;top:0;width:473.6px;height:292.5px;opacity:0;visibility:hidden;pointer-events:none;-webkit-user-drag:none}
.fade{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(20,24,42,0) 84%,#14182a 100%),linear-gradient(90deg,#14182a 0,rgba(20,24,42,0) 5%,rgba(20,24,42,0) 95%,#14182a 100%)}
.mv>canvas{position:absolute;left:0;top:0;width:100%;height:100%;z-index:3;pointer-events:none}
.cmp{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 14px;margin:14px 20px 0;font-size:12px;color:var(--mu)}.cmp span{display:flex;align-items:center;gap:6px}.cmp button{height:34px;padding:0 11px;border-radius:9px;border:1px solid rgba(255,255,255,.16);font-size:12px;color:var(--mu)}.cmp button[aria-pressed=true]{background:rgba(255,255,255,.14);color:var(--tx);border-color:rgba(236,213,146,.6)}
.seg{display:none}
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
.pops{position:absolute;left:0;top:0;width:390px;height:292.5px;z-index:5;pointer-events:none}
.pc{position:absolute;transform-origin:50% 100%;opacity:0;will-change:transform,opacity}
.pc>*{display:block;width:100%;-webkit-user-drag:none}
.pc img{filter:drop-shadow(0 2.5px 2.5px rgba(24,14,4,.5))}
.pgl{position:absolute;left:50%;top:58%;width:230%;aspect-ratio:1;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(closest-side,rgba(255,196,110,.5),rgba(255,196,110,0));animation:pgl 3.6s ease-in-out infinite;pointer-events:none}
.bub{aspect-ratio:1;border-radius:50%;background:radial-gradient(circle at 32% 28%,rgba(255,255,255,.95) 0 6%,rgba(255,255,255,0) 17%),radial-gradient(circle at 66% 72%,rgba(255,238,205,.32) 0 10%,rgba(255,255,255,0) 30%),radial-gradient(closest-side,rgba(215,228,255,.04) 62%,rgba(226,236,255,.36) 90%,rgba(255,255,255,.7) 100%);box-shadow:inset 0 0 0 .6px rgba(255,255,255,.5);animation:bob var(--d,5s) ease-in-out var(--o,0s) infinite}
.star{aspect-ratio:1;animation:twk var(--d,3s) ease-in-out var(--o,0s) infinite}
.sway{animation:sway 7s ease-in-out infinite;transform-origin:60% 90%}
.pshd{position:absolute;left:96px;top:186px;width:198px;height:30px;border-radius:50%;background:radial-gradient(closest-side,rgba(30,16,2,.6),rgba(30,16,2,0));filter:blur(4px);opacity:0}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3.5px)}}@keyframes twk{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.45;transform:scale(.8)}}@keyframes sway{0%,100%{transform:rotate(-1.4deg)}50%{transform:rotate(1.4deg)}}@keyframes pgl{0%,100%{opacity:.75}50%{opacity:1}}
@media (prefers-reduced-motion:reduce){.bub,.star,.sway,.pgl{animation:none}}
.sarr{position:absolute;top:calc(120px*var(--k,1));width:44px;height:44px;display:grid;place-items:center;color:var(--gold);z-index:5}
.sarr svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.sarr.l{left:4px}.sarr.r{right:4px}.sarr[hidden]{display:none}
.binfo{margin:4px 20px 0;min-height:118px;text-align:center;transition:opacity .25s}
.binfo.sw{opacity:0}
.binfo .cnt{font:700 12px/1 ZM,sans-serif;letter-spacing:.14em;color:var(--gold)}
.binfo h3{margin:8px 0 0;font:700 22px/1.35 ZM,sans-serif}
.binfo p{margin:6px 0 0;font-size:12.5px;line-height:1.65;color:var(--mu);word-break:keep-all;overflow-wrap:anywhere}
.bst{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;margin:12px 0 0;padding:0 20px}
.bst::-webkit-scrollbar{display:none}
.bst span{flex:none;height:32px;padding:0 11px 0 6px;border-radius:16px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);display:flex;align-items:center;gap:6px;font:700 12px/1 ZM,sans-serif}
.bst span i{width:18px;height:18px;border-radius:50%;background:var(--sc);color:#1c2230;font:700 10.5px/18px ZM,sans-serif;font-style:normal;text-align:center}
.under{display:flex;flex-direction:column;align-items:center;gap:2px;margin-top:16px;padding:0 20px}
.play{width:100%;max-width:330px;height:60px;border-radius:30px;background:var(--gold);color:var(--ink);font:700 17px/1 ZM,sans-serif;display:flex;align-items:center;justify-content:center;gap:8px;box-shadow:0 10px 22px rgba(0,0,0,.4)}
.play svg{width:18px;height:18px;fill:currentColor}
.play:disabled{background:rgba(255,255,255,.1);color:var(--mu);box-shadow:none}
.link{height:44px;padding:0 14px;font-size:12.5px;color:var(--mu);text-decoration:underline;text-underline-offset:3px}
.rcnav{display:flex;align-items:center;justify-content:center;gap:18px;margin:0 0 8px}
.rnb{flex:none;width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.18);box-sizing:border-box;display:grid;place-items:center;color:var(--tx)}
.rnb svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.rnb[hidden]{display:grid;visibility:hidden}
#bPos{min-width:72px;text-align:center;font:700 14px/1 ZM,sans-serif;letter-spacing:.1em;color:var(--gold)}
.binfo{margin:0 20px;min-height:262px;text-align:center;transition:opacity .25s}
.binfo h3{margin:0;font:700 22px/1.35 ZM,sans-serif}
.binfo p{margin:6px 12px 0;min-height:41px;font-size:12.5px;line-height:1.65;color:#c9ccd6;word-break:keep-all;overflow-wrap:anywhere;text-wrap:balance}
.rchips{display:flex;justify-content:center;gap:6px;margin:10px 0 14px;min-height:19px}
.rchips span{flex:none;font-size:10.5px;line-height:1;color:#c9ccd6;background:rgba(255,255,255,.09);border-radius:999px;padding:4px 8px}
.rbar{display:flex;gap:2px;height:4px}.rbar i{border-radius:2px}
.rgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:14px;margin:8px 0 6px;text-align:left}
.rgrid div{display:flex;align-items:center;gap:7px;height:32px;min-width:0}
.rbar{height:6px!important;gap:3px!important}.rbar i{border-radius:3px!important}
.rgrid i{flex:none;width:18px;height:18px;border-radius:50%;color:#1c2230;font:700 10.5px/18px ZM,sans-serif;font-style:normal;text-align:center}
.rgrid b{flex:1;min-width:0;font:500 12.5px/1.2 NS,"Noto Sans JP",sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rgrid small{flex:none;font-size:11.5px;color:var(--mu)}
.rafter{display:flex;align-items:center;gap:7px;font-size:12px;line-height:1.5;color:var(--gold);text-align:left}
.rafter svg{flex:none;width:14px;height:14px;fill:currentColor}
.under{margin-top:12px}.links{display:flex;justify-content:center;gap:2px}.link[hidden]{display:none}
.toast{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom) + 22px);transform:translate(-50%,20px);padding:11px 18px;border-radius:999px;background:rgba(31,36,51,.96);border:1px solid rgba(255,255,255,.14);font-size:12.5px;opacity:0;transition:opacity .3s,transform .3s;pointer-events:none;white-space:nowrap;z-index:900}
.toast.on{opacity:1;transform:translate(-50%,0)}
</style>
</head>
<body>
<div class="app">
 <div class="top"><h1>公式レシピ</h1><small>飛び出す絵本（16レシピ）</small></div>
 <div class="seg" role="group" aria-label="見せ方をえらぶ"><button id="tab1" aria-pressed="true">① 扇のカード</button><button id="tab2" aria-pressed="false">② 飛び出す絵本</button></div>
 <section class="view on" id="v1">
  <p class="lead">左右にスワイプすると、カードが扇のように入れかわります。はしのカードをタップしても動きます。</p>
  <div class="fan" id="fan">
   <button class="arr l" id="fPrev" aria-label="まえのレシピ"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
   <button class="cta" id="fPlay"><b><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg>このコースを流す</b><span id="fSub"></span></button>
   <button class="arr r" id="fNext" aria-label="つぎのレシピ"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
   <div class="dots" id="fDots"></div>
  </div>
 </section>
 <section class="view" id="v2">
  <p class="lead" id="bLead">本をタップするとひらいて、絵が立ち上がります。</p>
  <div class="scene" id="scene">
   <div class="stage">
    <div class="mv" id="mv">
     <img id="ph_open" src="ph/open.jpg" alt="" draggable="false">
     <img id="ph_t1" src="ph/t1.jpg" alt="" draggable="false">
     <img id="ph_t2" src="ph/t2.jpg" alt="" draggable="false">
     <img id="ph_t3" src="ph/t3.jpg" alt="" draggable="false">
     <canvas id="pgc" width="10" height="10"></canvas>
     <div class="pops" id="pops">
      <div class="pshd" id="pshd"></div>
     </div>
    </div>
    <div class="fade"></div>
   </div>
  </div>
  <div class="rcnav"><button class="rnb" id="bPrev" aria-label="まえのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><span id="bPos">表紙</span><button class="rnb" id="bNext" aria-label="つぎのレシピ" hidden><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div>
  <div class="binfo" id="bInfo"><h3 id="bName">公式レシピ帳</h3><p id="bDesc">10のコースが入っています。</p>
   <div class="rchips" id="bChips"></div><span class="rbar" id="bBar"></span><div class="rgrid" id="bSt"></div><div class="rafter" id="bAfter"></div></div>
  <div class="cmp" role="group" aria-label="前の版とくらべる"><span>めくり<button data-cm="t1" aria-pressed="true">なめらか</button><button data-cm="t0" aria-pressed="false">前の</button></span><span>項目の色<button data-cm="c1" aria-pressed="true">新しい</button><button data-cm="c0" aria-pressed="false">前の</button></span></div>
  <div class="under"><button class="play" id="bPlay" disabled><svg viewBox="0 0 24 24"><path d="M8.5 5.6v12.8L19 12z"/></svg><span id="bPlayT">本をひらいてください</span></button><div class="links"><button class="link" id="bCopy" hidden>自分用にコピーして編集</button><button class="link" id="bClose" hidden>本をとじる</button></div></div>
 </section>
</div>
<div class="toast" id="toast" role="status"></div>
<script>
const R=__DATA__;const N=R.length,$=s=>document.querySelector(s),two=v=>(v<10?'0':'')+v;
const TIER={ad:'広告で開く',paid:'プレミアム'};
let tT=0;function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('on');clearTimeout(tT);tT=setTimeout(()=>e.classList.remove('on'),1900)}
const sub=r=>'約'+r.mins+'分・'+r.steps.length+'つの音・朝まで'+r.base;
/* 横に引いたかどうかを見分ける共通の道具 */
function dragX(el,{start,move,end,tap}){let on=false,lock=0,x0=0,y0=0,t0=0,lx=0,lt=0,v=0,id=null;
  el.addEventListener('pointerdown',e=>{if(e.button)return;on=true;lock=0;x0=lx=e.clientX;y0=e.clientY;t0=lt=performance.now();v=0;id=e.pointerId});
  el.addEventListener('pointermove',e=>{if(!on||e.pointerId!==id)return;const dx=e.clientX-x0,dy=e.clientY-y0;
    if(!lock){if(Math.abs(dx)>8&&Math.abs(dx)>Math.abs(dy)){lock=1;try{el.setPointerCapture(id)}catch(_){}start&&start()}else if(Math.abs(dy)>10){on=false;return}else return}
    const now=performance.now();if(now>lt){v=.7*v+.3*(e.clientX-lx)/(now-lt);lx=e.clientX;lt=now}move(dx);e.preventDefault()});
  const up=e=>{if(!on||e.pointerId!==id)return;on=false;if(lock)end(e.clientX-x0,v);else if(e.type==='pointerup'&&performance.now()-t0<400)tap&&tap(e)};
  el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up)}
/* ---------- ① 扇のカード ---------- */
(function(){const fan=$('#fan'),STEP=250;let pos=0,raf=0;
  const cards=R.map((r,i)=>{const b=document.createElement('div');b.className='fc';b.style.background=r.bg;b.dataset.i=i;
    b.innerHTML=`<div class="fct"><small>№${two(i+1)}</small><b>${r.name}</b><span>約${r.mins}分・${r.steps.length}つの音</span>${TIER[r.tier]?`<em class="tag">${TIER[r.tier]}</em>`:''}</div><img alt="" src="img/oc${i%10}.jpg" draggable="false">`;fan.prepend(b);return b});
  $('#fDots').innerHTML=R.map(()=>'<i></i>').join('');const dots=[...$('#fDots').children];
  const wrap=d=>((d%N)+N+N/2)%N-N/2;const cur=()=>((Math.round(pos)%N)+N)%N;
  function draw(){cards.forEach((c,i)=>{const d=wrap(i-pos),a=Math.abs(d),s=Math.sign(d);
      const x=d*STEP,y=Math.min(a,2)*22,rot=Math.max(-2,Math.min(2,d))*3.4,sc=1-Math.min(a,1)*.07;
      c.style.transform=`translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(3)})`;c.style.zIndex=200-Math.round(a*20);c.style.visibility=a>2.4?'hidden':''});
    const k=cur();dots.forEach((d,i)=>d.classList.toggle('on',i===k));$('#fSub').textContent=sub(R[k])}
  function go(to,ms=420){cancelAnimationFrame(raf);const from=pos,t0=performance.now();const f=now=>{const t=Math.min(1,(now-t0)/ms),e=1-Math.pow(1-t,3);pos=from+(to-from)*e;draw();if(t<1)raf=requestAnimationFrame(f);else{pos=to;draw()}};raf=requestAnimationFrame(f)}
  let p0=0;dragX(fan,{start(){cancelAnimationFrame(raf);p0=pos},move(dx){pos=p0-dx/STEP;draw()},end(dx,v){let to=Math.round(pos-v*.55);to=Math.max(Math.round(p0)-2,Math.min(Math.round(p0)+2,to));go(to)},
    tap(e){const c=e.target.closest('.fc');if(!c)return;const d=wrap(+c.dataset.i-Math.round(pos));if(d)go(Math.round(pos)+d)}});
  $('#fPrev').onclick=()=>go(Math.round(pos)-1);$('#fNext').onclick=()=>go(Math.round(pos)+1);
  $('#fPlay').onclick=()=>{const r=R[cur()];toast(TIER[r.tier]?'「'+r.name+'」は'+TIER[r.tier]+'（試作なので音は出ません）':'「'+r.name+'」を流します（試作なので音は出ません）')};
  draw()})();
/* ---------- ② 飛び出す絵本（写真の本） ----------
   本・机・めくる紙は、同じ場所から写した写真のコマ。コマとコマのあいだをなめらかにつないで動かす。立つ絵だけ、紙の切り絵を重ねる */
(function(){const sc=$('#scene'),mv=$('#mv'),PADX=83.6;
  const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),io=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,out=t=>1-Math.pow(1-t,3),back=t=>{const c=1.7;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
  function tween(ms,fn,done){const t0=performance.now();const f=now=>{const t=Math.min(1,(now-t0)/ms);fn(t);if(t<1)requestAnimationFrame(f);else done&&done()};requestAnimationFrame(f)}
  const fit=()=>sc.style.setProperty('--k',(Math.min(520,sc.clientWidth||390)/390).toFixed(4));fit();addEventListener('resize',fit);
  const IM={};["open", "t1", "t2", "t3"].forEach(n=>IM[n]=$('#ph_'+n));
  /* 見せるコマを決める：m＝{名前:[こさ,重ねる順]} */
  function set(m){for(const n in IM){const v=m[n],e=IM[n];if(v&&v[0]>0){e.style.opacity=v[0];e.style.zIndex=v[1];e.style.visibility='visible'}else{e.style.opacity=0;e.style.visibility='hidden'}}}
  /* めくる紙：e＝0（右にねている）〜1（左にねている）。コマを順につなぐ */
  const SEQ=["open", "t1", "t2", "t3", "open"];
  function sheet(e){if(e==null||e<=0||e>=1){set({open:[1,1]});return}
    const x=e*(SEQ.length-1),i=Math.min(SEQ.length-2,Math.floor(x)),f=x-i,m={};m[SEQ[i]]=[1,1];const g=io(cl((f-.22)/.56));if(g>.001)m[SEQ[i+1]]=[g,2];set(m)}
  /* ---- めくる紙（新）：写真のコマをつなぐのではなく、1枚の紙を毎フレーム計算して描く ----
     紙は背（のど）を軸に、右から左へ。はしが先に持ち上がり、しなりながら倒れて、最後に根もとが追いつく */
  const TG={"FR":[[583.0,552.0],[597.7,539.8],[612.4,533.7],[627.1,529.9],[641.8,527.8],[656.5,526.3],[671.2,526.0],[686.0,526.3],[700.7,527.1],[715.4,528.5],[730.1,530.0],[744.8,531.7],[759.5,533.9],[774.2,536.1],[788.9,537.9],[803.6,539.4],[818.3,540.8],[833.0,541.7],[847.8,542.4],[862.5,543.1],[877.2,543.9],[891.9,544.6],[906.6,545.0],[921.3,545.1],[936.0,546.0]],"NR":[[583.0,744.0],[602.3,721.1],[621.6,713.8],[640.9,712.0],[660.2,711.5],[679.5,711.0],[698.8,711.0],[718.0,711.0],[737.3,711.9],[756.6,713.7],[775.9,715.6],[795.2,717.5],[814.5,720.2],[833.8,722.4],[853.1,724.3],[872.4,726.2],[891.7,728.2],[911.0,730.1],[930.2,731.8],[949.5,733.2],[968.8,734.7],[988.1,736.1],[1007.4,737.3],[1026.7,738.2],[1046.0,739.0]],"FL":[[583.0,552.0],[567.9,548.9],[552.8,540.4],[537.8,533.4],[522.7,529.7],[507.6,527.8],[492.5,526.6],[477.4,526.1],[462.3,526.9],[447.2,527.6],[432.2,528.8],[417.1,530.4],[402.0,532.7],[386.9,534.3],[371.8,536.2],[356.8,538.3],[341.7,539.8],[326.6,541.3],[311.5,542.4],[296.4,543.2],[281.3,543.9],[266.2,544.7],[251.2,545.4],[236.1,546.4],[221.0,548.0]],"NL":[[583.0,744.0],[563.2,737.3],[543.4,727.7],[523.6,721.1],[503.8,716.0],[484.0,712.6],[464.2,711.2],[444.5,711.0],[424.7,711.8],[404.9,712.8],[385.1,714.5],[365.3,716.5],[345.5,718.5],[325.7,721.1],[305.9,724.1],[286.1,726.4],[266.3,728.4],[246.5,730.3],[226.8,732.0],[207.0,733.5],[187.2,734.9],[167.4,736.2],[147.6,737.5],[127.8,738.8],[108.0,740.0]]},cv=$('#pgc'),cx=cv.getContext('2d'),sh=document.createElement('canvas'),sx=sh.getContext('2d'),KU=TG.FR.length-1,MV=5,UPK=.78,IW=1399,IH=864;
  const TXR=new Image(),TXL=new Image();TXR.src='ph/pg_r.jpg';TXL.src='ph/pg_l.jpg';
  const lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t],pg=(F,N,i,v)=>lerp(F[i],N[i],v);
  /* 行ごとの材料：右に寝たときの点・左に寝たときの点・その行の横幅 */
  const ROW=[];for(let j=0;j<=MV;j++){const v=j/MV,Rp=[],Lp=[];for(let i=0;i<=KU;i++){Rp.push(pg(TG.FR,TG.NR,i,v));Lp.push(pg(TG.FL,TG.NL,i,v))}ROW.push({v,Rp,Lp,w:Rp[KU][0]-Rp[0][0]})}
  function fitCv(){const d=Math.min(3,window.devicePixelRatio||1)*(+getComputedStyle(sc).getPropertyValue('--k')||1),w=Math.round(473.6*d),h=Math.round(292.5*d);if(cv.width!==w||cv.height!==h){cv.width=sh.width=w;cv.height=sh.height=h}}
  const sm=t=>t*t*(3-2*t);
  /* q＝0（もとの側に寝ている）〜1（反対側に寝ている）。dir＝1：右→左、-1：左→右（鏡うつし） */
  function sheetNew(q,dir){fitCv();cx.setTransform(1,0,0,1,0,0);cx.clearRect(0,0,cv.width,cv.height);
    if(q==null||q<=0||q>=1||!TXR.complete||!TXL.complete){set({open:[1,1]});return false}
    set({open:[1,1]});const k=cv.width/IW;cx.setTransform(k,0,0,k,0,0);
    const P=[],PH=[];let zmax=0;
    for(let j=0;j<=MV;j++){const R=ROW[j],tv=cl(q+.045*(2*R.v-1)*Math.sin(Math.PI*q)),tip=sm(cl(tv/.86)),hin=sm(cl((tv-.11)/.89));
      let p=R.Rp[0].slice(),z=0;const row=[p.slice()],ph=[];
      if(dir<0)p=R.Lp[0].slice(),row[0]=p.slice();
      for(let i=0;i<KU;i++){const u=(i+.5)/KU;let f=Math.PI*(hin+(tip-hin)*Math.pow(u,1.35));if(dir<0)f=Math.PI-f;
        const c=Math.cos(f),sn=Math.sin(f),a=R.Rp,b=R.Lp,dz=sn*R.w/KU;
        if(c>=0)p=[p[0]+c*(a[i+1][0]-a[i][0]),p[1]+c*(a[i+1][1]-a[i][1])-dz*UPK];
        else p=[p[0]-c*(b[i+1][0]-b[i][0]),p[1]-c*(b[i+1][1]-b[i][1])-dz*UPK];
        z+=dz;row.push(p.slice());ph.push(f)}
      zmax=Math.max(zmax,z/R.w);P.push(row);PH.push(ph)}
    /* 下のページに落ちる影：紙の真下あたりを、ぼかして暗く */
    const lift=cl(zmax/.22);if(lift>.01){cx.save();cx.beginPath();const far=P[0],near=P[MV],x0=Math.min(...far.map(p=>p[0]),...near.map(p=>p[0])),x1=Math.max(...far.map(p=>p[0]),...near.map(p=>p[0]));
      const fl=(x,F,N,v)=>{const a=x>=583?[TG.FR,TG.NR]:[TG.FL,TG.NL],E=v?a[1]:a[0];let t=Math.abs(x-E[0][0])/Math.abs(E[KU][0]-E[0][0]);t=cl(t)*KU;const i=Math.min(KU-1,Math.floor(t));return lerp(E[i],E[i+1],t-i)};
      const n=14,pts=[];for(let i=0;i<=n;i++)pts.push(fl(x0+(x1-x0)*i/n,0,0,0));for(let i=n;i>=0;i--)pts.push(fl(x0+(x1-x0)*i/n,0,0,1));
      const OFF=4000;cx.shadowColor=`rgba(38,20,4,${(.5*lift*(1-.45*cl(zmax))).toFixed(3)})`;cx.shadowBlur=(9+16*cl(zmax))*k;cx.shadowOffsetY=OFF*k;cx.fillStyle='#000';
      pts.forEach((p,i)=>i?cx.lineTo(p[0],p[1]-OFF):cx.moveTo(p[0],p[1]-OFF));cx.closePath();cx.fill();cx.restore()}
    /* 紙：小さな四角に分けて、表（右ページの絵）か裏（左ページの絵）をはる。向きで明るさを変える */
    const TW=TXR.naturalWidth,TH=TXR.naturalHeight;sx.setTransform(1,0,0,1,0,0);sx.clearRect(0,0,sh.width,sh.height);sx.setTransform(k,0,0,k,0,0);
    for(let i=0;i<KU;i++)for(let j=0;j<MV;j++){const A=P[j][i],B=P[j][i+1],C=P[j+1][i],D=P[j+1][i+1];
      const ux=B[0]-A[0],uy=B[1]-A[1],vx=C[0]-A[0],vy=C[1]-A[1],cr=ux*vy-uy*vx;if(Math.abs(cr)<.02)continue;const front=cr>0,f=PH[j][i];
      const mx=(A[0]+B[0]+C[0]+D[0])/4,my=(A[1]+B[1]+C[1]+D[1])/4,ex=p=>[p[0]+(p[0]-mx)*.06+(p[0]>mx?.35:-.35),p[1]+(p[1]-my)*.06+(p[1]>my?.35:-.35)],a=ex(A),b=ex(B),c=ex(C),d=ex(D);
      cx.save();cx.beginPath();cx.moveTo(a[0],a[1]);cx.lineTo(b[0],b[1]);cx.lineTo(d[0],d[1]);cx.lineTo(c[0],c[1]);cx.closePath();cx.clip();
      const su=TW/KU,sv=TH/MV;cx.transform(ux/su,uy/su,vx/sv,vy/sv,A[0],A[1]);cx.drawImage(front?TXR:TXL,i*su-.5,j*sv-.5,su+1,sv+1,-.5,-.5,su+1,sv+1);
      /* 光は左上から。上を向いた面は明るく、光に背を向けた面は暗く */
      let nx=-Math.sin(f),nz=Math.cos(f);if(!front){nx=-nx;nz=-nz}const lam=cl((nx*-.34+nz*.94)/.94),dk=(1-lam)*.4;
      cx.restore();
      /* 明るさは別の紙に不透明でぬって、あとで重ねる（ます目のつなぎ目が出ないように） */
      sx.fillStyle=`rgb(${Math.round(255*(1-dk*.8))},${Math.round(255*(1-dk*.9))},${Math.round(255*(1-dk))})`;sx.beginPath();sx.moveTo(a[0],a[1]);sx.lineTo(b[0],b[1]);sx.lineTo(d[0],d[1]);sx.lineTo(c[0],c[1]);sx.closePath();sx.fill()}
    cx.save();cx.setTransform(1,0,0,1,0,0);cx.globalCompositeOperation='multiply';cx.drawImage(sh,0,0);cx.restore();
    /* 紙のふち：下のページと見分けがつくよう、うすい線 */
    cx.beginPath();const E=[...P[0],...P.map(r=>r[KU]).slice(1),...P[MV].slice(0,KU).reverse()];E.forEach((p,i)=>i?cx.lineTo(p[0],p[1]):cx.moveTo(p[0],p[1]));cx.strokeStyle=`rgba(92,60,28,${(.5*lift).toFixed(3)})`;cx.lineWidth=1.1;cx.lineJoin='round';cx.stroke();
    return true}
  let NEWTURN=true;
  function turnDraw(q,dir){if(NEWTURN){if(!sheetNew(q,dir)&&q>0&&q<1)sheet(dir>0?q:1-q)}else{sheetNew(null);sheet(q==null?null:dir>0?q:1-q)}}
  /* 本のひらきぐあい：t＝0（とじている）〜1（ひらいている）。とじた本はまんなかに見えるよう、少し横へ送る */
  function cover(t){const m={};if(t<=0)m.closed=[1,1];else if(t<.5){m.closed=[1,1];m.half=[io(t/.5),2]}else if(t<1){m.half=[1,1];m.open=[io((t-.5)/.5),2]}else m.open=[1,1];
    set(m);mv.style.transform=`translateX(${(-PADX*(1-io(cl(t)))).toFixed(1)}px)`}
  /* 立ち上がる絵：奥から、台紙・左右の丘・絵・手前のふち。奥のものから順に立つ */
  /* 立つ絵の部品：[名前, 左, 上, 幅(px・390幅の舞台で), 出る順(0〜1), かたむき, 種類]。奥のものから順に、ひとつずつポンと出る */
  const SP='<svg viewBox="0 0 24 24"><path d="M12 0c1 7.500 3.500 10 12 12c-8.500 2-11 4.500-12 12c-1-7.500-3.500-10-12-12c8.500-2 11-4.500 12-12z" fill="#ecd592"/></svg>';
  /* レシピごとの立つ絵。[名前,左,上,幅,出る順,傾き,動き,追加] */
  const PTS=[[["pt_cloudA",88,136,214,0,0,""],["pt_wave",98,92,196,0.07,-5,""],["pt_moon",134,50,72,0.15,-14,"sway"],["pt_bottle",136,107,35,0.25,-9,""],["pt_towel",193,141,74,0.33,7,""],["pt_lantern",258,133,31,0.41,9,"glow"],["pt_brush",104,158,70,0.49,-12,"flip"],["pt_cloudB",76,188,78,0.57,-4,""],["pt_cloudA",214,184,104,0.61,4,"flip"],["s",207,52,12,0.66,0,""],["s",171,69,11,0.685,0,""],["s",113,91,9,0.7100000000000001,0,""],["s",188,87,7,0.7350000000000001,0,""],["s",266,78,9,0.76,0,""],["b",229,66,13,0.7,0,""],["b",213,90,21,0.72,0,""],["b",111,117,11,0.74,0,""],["b",91,134,24,0.76,0,""],["b",182,145,12,0.7799999999999999,0,""],["b",166,166,20,0.7999999999999999,0,""],["b",275,123,22,0.82,0,""],["b",251,124,10,0.84,0,""],["b",238,183,20,0.86,0,""],["b",293,188,12,0.8799999999999999,0,""]],[["pt_cloudA",88,136,214,0,0,""],["rain_cloud",80.0,50.1,232,0.06,-3,"bobi"],["rain_house",213.0,113.0,66,0.14,4,""],["rain_window",124.0,121.5,44,0.22,-5,""],["rain_lamp",279.0,141.9,26,0.3,6,"glow"],["rain_tent",75.0,138.4,62,0.38,-6,""],["rain_umb",164.0,105.6,64,0.46,-8,"sway"],["rain_car",168.0,174.8,72,0.54,5,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["r",94.3,105.8,1.3,0.66,0,"",78],["r",99.4,140.7,1.3,0.672,0,"",61],["r",108.7,101.0,1.3,0.684,0,"",74],["r",114.7,102.5,1.3,0.6960000000000001,0,"",71],["r",120.8,102.7,1.3,0.7080000000000001,0,"",71],["r",127.8,127.4,1.3,0.72,0,"",65],["r",138.9,128.3,1.3,0.732,0,"",59],["r",145.5,118.6,1.3,0.744,0,"",65],["r",148.9,142.6,1.3,0.756,0,"",67],["r",158.6,126.1,1.3,0.768,0,"",76],["r",164.8,140.4,1.3,0.78,0,"",63],["r",170.5,127.7,1.3,0.792,0,"",64],["r",179.4,126.5,1.3,0.804,0,"",60],["r",187.9,130.2,1.3,0.8160000000000001,0,"",73],["r",195.7,120.2,1.3,0.8280000000000001,0,"",68],["r",201.3,146.0,1.3,0.8400000000000001,0,"",69],["r",207.2,139.3,1.3,0.8520000000000001,0,"",80],["r",217.6,102.3,1.3,0.8640000000000001,0,"",67],["r",222.9,143.5,1.3,0.876,0,"",81],["r",229.4,129.7,1.3,0.888,0,"",60],["r",234.2,119.7,1.3,0.9,0,"",82],["r",242.8,146.5,1.3,0.912,0,"",71],["r",247.7,132.7,1.3,0.924,0,"",82],["r",258.5,139.0,1.3,0.936,0,"",68],["r",264.0,116.2,1.3,0.9480000000000001,0,"",73],["r",272.8,121.7,1.3,0.96,0,"",60],["r",282.4,122.7,1.3,0.972,0,"",79],["r",283.3,136.0,1.3,0.984,0,"",67],["r",294.4,149.6,1.3,0.996,0,"",72],["r",298.9,118.1,1.3,1.008,0,"",79]],[["pt_cloudA",88,136,214,0,0,""],["mimi_zabuton",103.0,105.0,186,0.06,-3,""],["pt_moon",222,34,56,0.13,12,"sway flip"],["mimi_andon",246.0,133.5,40,0.2,5,"glow"],["mimi_swabs",110.0,135.8,36,0.27,-5,""],["mimi_pick",162.0,89.5,60,0.34,-14,"sway"],["mimi_towel",76.0,172.5,56,0.41,-6,""],["mimi_pillow",170.0,161.8,60,0.48,3,""],["mimi_tray",230.0,170.9,56,0.54,4,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["s",150,52,11,0.68,0,""],["s",120,84,8,0.7050000000000001,0,""],["s",280,96,9,0.7300000000000001,0,""],["f",150,96,7,0.68,0,"fluff",46],["f",228,108,5,0.7000000000000001,0,"fluff",46],["f",176,128,6,0.7200000000000001,0,"fluff",46],["f",256,132,7,0.74,0,"fluff",46],["f",118,138,5,0.76,0,"fluff",46],["f",214,150,6,0.78,0,"fluff",46]],[["pt_cloudA",88,136,214,0,0,""],["nenne_bed",98.0,103.4,196,0.06,-3,""],["pt_moon",246,22,48,0.12,12,"sway flip"],["nenne_bubble",115.0,57.3,66,0.18,-6,""],["nenne_table",261.0,122.3,46,0.26,5,"glow"],["nenne_pillow",86.0,160.3,56,0.34,-5,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["nenne_mug",176.0,169.7,40,0.66,3,""],["nenne_book",240.0,186.5,56,0.7,4,""],["nenne_mask",103.0,196.3,50,0.74,-4,""],["s",110,40,10,0.68,0,""],["s",196,34,8,0.7050000000000001,0,""],["s",302,84,9,0.7300000000000001,0,""],["w",127,82,8.5,0.66,0,"still",["とろ〜ん","#4a5578"]],["w",214,60,8,0.7000000000000001,0,"",["うと…うと…","#e9dcba"]],["w",232,100,7.5,0.74,0,"",["すや…すや…","#e9dcba"]]],[["pt_cloudA",88,136,214,0,0,""],["oku_steam",94.0,65.0,204,0.06,-4,"bobi"],["pt_moon",118,44,56,0.13,-14,"sway"],["oku_shell",204.0,106.7,68,0.2,5,""],["oku_bottle",137.5,106.9,29,0.27,-6,""],["oku_stones",79.0,152.0,54,0.34,-5,""],["oku_candle",271.0,152.6,34,0.41,6,"glow"],["oku_bowl",172.0,162.2,56,0.48,3,""],["oku_brush",127.0,172.8,42,0.54,-10,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["s",196,50,11,0.68,0,""],["s",262,70,9,0.7050000000000001,0,""],["s",160,84,8,0.7300000000000001,0,""],["b",222,96,14,0.7,0,""],["b",250,118,9,0.72,0,""],["b",176,112,18,0.74,0,""],["b",132,128,10,0.76,0,""],["b",270,150,16,0.7799999999999999,0,""],["b",98,160,12,0.7999999999999999,0,""],["b",206,150,9,0.82,0,""],["b",300,176,11,0.84,0,""]],[["pt_cloudA",88,136,214,0,0,""],["salon_bed",107.0,88.5,178,0.06,-3,""],["pt_moon",116,34,54,0.13,-14,"sway"],["salon_pampas",235.0,113.1,58,0.2,5,"sway"],["salon_lotion",119.0,122.9,30,0.27,-5,""],["salon_basket",69.0,158.9,58,0.34,-5,""],["salon_diffuser",279.0,150.7,34,0.41,6,""],["salon_candles",177.0,161.4,58,0.48,3,"glow"],["salon_oil",132.0,168.7,40,0.54,-6,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["s",190,44,11,0.68,0,""],["s",238,72,9,0.7050000000000001,0,""],["s",160,76,8,0.7300000000000001,0,""],["st",290,118,12,0.66,0,""],["st",302,104,9,0.7000000000000001,0,""]],[["pt_cloudA",88,136,214,0,0,""],["skin_dresser",112.0,108.0,168,0.06,-3,""],["skin_mirror",171.0,42.2,50,0.14,4,"sway"],["pt_moon",100,40,46,0.2,-14,"sway"],["skin_cotton",111.0,151.6,42,0.27,-5,""],["skin_mist",252.0,118.0,32,0.34,5,""],["skin_soap",73.0,175.4,54,0.41,-5,""],["skin_jar",180.0,174.6,52,0.48,3,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["skin_file",235.0,170.8,46,0.66,5,""],["s",250,52,11,0.68,0,""],["s",284,84,8,0.7050000000000001,0,""],["s",150,70,9,0.7300000000000001,0,""],["s",228,100,7,0.7550000000000001,0,""],["b",92,150,12,0.7,0,""],["b",120,172,8,0.72,0,""],["b",76,178,10,0.74,0,""],["b",300,150,9,0.76,0,""],["b",244,140,11,0.7799999999999999,0,""]],[["pt_cloudA",88,136,214,0,0,""],["barber_counter",108.0,79.4,168,0.06,-3,""],["pt_moon",246,26,48,0.13,12,"sway flip"],["barber_pole",89.0,120.4,30,0.2,-5,""],["barber_chair",226.0,117.2,72,0.27,5,""],["barber_scissors",168.0,78.0,44,0.34,-10,"sway"],["barber_mug",137.0,158.6,42,0.41,-4,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["barber_dryer",105.0,171.6,46,0.66,-6,""],["barber_towel",187.0,178.5,50,0.7,4,""],["s",140,46,11,0.68,0,""],["s",196,66,8,0.7050000000000001,0,""],["s",292,92,9,0.7300000000000001,0,""],["b",150,150,9,0.7,0,""],["b",172,136,12,0.72,0,""],["b",138,170,7,0.74,0,""]],[["pt_cloudA",88,136,214,0,0,""],["walk_hills",86.0,92.8,220,0.06,-3,""],["pt_moon",236,26,48,0.13,12,"sway flip"],["walk_pines",85.0,130.2,62,0.2,-5,"sway"],["walk_bench",204.0,109.2,72,0.27,5,""],["walk_sign",156.0,151.1,40,0.34,-4,""],["walk_snowtree",262.0,156.6,56,0.41,6,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["walk_leaves",107.0,181.1,50,0.66,-5,""],["walk_boots",190.0,180.7,48,0.7,4,""],["s",150,40,11,0.68,0,""],["s",190,62,8,0.7050000000000001,0,""],["s",110,70,9,0.7300000000000001,0,""],["f",96,120,6,0.68,0,"leaf",70],["f",128,104,5,0.7000000000000001,0,"leaf",70],["f",150,134,6,0.7200000000000001,0,"leaf",70],["f",112,150,5,0.68,0,"leaf2",60],["f",170,120,5,0.7000000000000001,0,"leaf2",60],["f",280,110,4,0.68,0,"",70],["f",300,136,3,0.7000000000000001,0,"",70],["f",268,150,4,0.7200000000000001,0,"",70],["f",312,120,3,0.74,0,"",70]],[["pt_cloudA",88,136,214,0,0,""],["keys_desk",110.0,108.3,172,0.06,-3,""],["keys_laptop",138.0,68.9,60,0.14,-4,""],["keys_lamp",226.0,63.7,40,0.2,5,"glow"],["pt_moon",98,30,46,0.26,-14,"sway"],["keys_typewriter",87.0,143.0,66,0.33,-5,""],["keys_board",225.0,169.5,74,0.4,5,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["keys_mug",179.0,170.1,38,0.66,3,""],["keys_caps",239.0,200.7,50,0.7,4,""],["s",160,44,11,0.68,0,""],["s",214,60,8,0.7050000000000001,0,""],["s",292,70,9,0.7300000000000001,0,""],["s",128,84,7,0.7550000000000001,0,""],["st",192,160,11,0.66,0,""]],[["pt_cloudA",88,136,214,0,0,""],["tap_arcs",94.0,52.7,204,0.06,-3,""],["tap_mic",176.0,100.9,40,0.14,0,""],["tap_box",234.0,132.1,60,0.22,5,""],["tap_jar",101.0,145.4,46,0.3,-5,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["tap_go",89.0,174.8,54,0.66,-4,""],["tap_cup",176.0,182.6,52,0.7,3,""],["tap_drum",254.0,174.6,56,0.74,5,""],["s",110,60,10,0.68,0,""],["s",286,52,11,0.7050000000000001,0,""],["s",196,30,9,0.7300000000000001,0,""],["rp",176.0,92.0,40,0.66,0,""],["rp",164.0,80.0,64,0.6900000000000001,0,""],["rp",111.0,163.0,26,0.72,0,""],["rp",253.0,153.0,30,0.75,0,""]],[["pt_cloudA",88,136,214,0,0,""],["noise_bands",88.0,72.0,216,0.06,-3,"bobi"],["pt_moon",252,16,42,0.12,12,"sway flip"],["noise_tv",97.0,139.6,66,0.2,-4,""],["noise_radio",219.0,130.3,70,0.27,5,""],["noise_hourglass",179.0,145.9,30,0.34,0,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["noise_phones",92.0,158.1,52,0.66,-5,""],["noise_tape",182.0,189.0,48,0.7,3,""],["noise_fan",268.0,158.6,40,0.74,5,""],["s",120,40,10,0.68,0,""],["s",300,60,8,0.7050000000000001,0,""],["s",90,84,8,0.7300000000000001,0,""],["eq",160.0,55,3.5,0.66,0,"",9],["eq",166.5,49,3.5,0.675,0,"",15],["eq",173.0,42,3.5,0.6900000000000001,0,"",22],["eq",179.5,51,3.5,0.7050000000000001,0,"",13],["eq",186.0,38,3.5,0.72,0,"",26],["eq",192.5,46,3.5,0.735,0,"",18],["eq",199.0,53,3.5,0.75,0,"",11],["eq",205.5,44,3.5,0.765,0,"",20],["eq",212.0,56,3.5,0.78,0,"",8],["eq",218.5,48,3.5,0.795,0,"",16],["eq",225.0,40,3.5,0.81,0,"",24],["eq",231.5,52,3.5,0.825,0,"",12]],[["pt_cloudA",88,136,214,0,0,""],["taste_table",110.0,113.5,172,0.06,-3,""],["taste_cloche",129.0,91.7,62,0.14,-4,""],["taste_soda",225.0,81.4,34,0.21,5,""],["pt_moon",98,26,46,0.27,-14,"sway"],["taste_slime",92.0,160.2,48,0.34,-5,""],["taste_sponge",244.0,165.2,56,0.41,5,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["taste_paper",171.0,181.5,50,0.66,3,""],["taste_pencil",246.0,196.1,52,0.7,5,""],["s",180,36,11,0.68,0,""],["s",284,50,8,0.7050000000000001,0,""],["s",140,70,8,0.7300000000000001,0,""],["b",236,58,9,0.7,0,""],["b",250,44,6,0.72,0,""],["b",244,28,11,0.74,0,""],["b",262,66,5,0.76,0,""],["b",228,40,5,0.7799999999999999,0,""]],[["pt_cloudA",88,136,214,0,0,""],["komaku_wave",88.0,42.3,216,0.06,-3,"bobi"],["pt_moon",252,14,40,0.12,12,"sway flip"],["komaku_mic",165.0,109.3,62,0.2,0,""],["komaku_feather",240.0,114.4,52,0.28,8,"sway"],["komaku_brush",104.0,127.8,36,0.35,-5,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["komaku_glass",98.0,162.6,40,0.66,-4,""],["komaku_rec",265.0,158.7,34,0.7,5,""],["komaku_breath",176.0,188.5,56,0.74,3,"bobi"],["s",120,34,10,0.68,0,""],["s",300,74,8,0.7050000000000001,0,""],["s",92,74,8,0.7300000000000001,0,""],["rp",211.0,111.0,30,0.66,0,""],["rp",200.0,100.0,52,0.6900000000000001,0,""],["b",112,168,7,0.7,0,""],["b",126,154,5,0.72,0,""],["b",104,150,6,0.74,0,""]],[["pt_cloudA",88,136,214,0,0,""],["write_board",108.0,70.8,176,0.06,-3,""],["pt_moon",250,14,40,0.12,12,"sway flip"],["write_quill",97.0,115.5,46,0.2,-6,"sway"],["write_candle",257.0,138.2,46,0.28,5,"glow"],["write_pencils",176.0,129.2,32,0.35,0,""],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["write_note",99.0,178.3,62,0.66,-4,""],["write_pen",189.0,168.4,46,0.7,6,""],["write_scroll",255.0,177.8,50,0.74,5,""],["s",120,34,10,0.68,0,""],["s",300,60,8,0.7050000000000001,0,""],["s",196,26,8,0.7300000000000001,0,""],["f",150,76,3,0.68,0,"",50],["f",186,92,2.5,0.7000000000000001,0,"",50],["f",226,80,3,0.7200000000000001,0,"",50],["f",248,104,2.5,0.74,0,"",50],["f",170,116,2.5,0.76,0,"",50]],[["pt_cloudA",88,136,214,0,0,""],["ride_viaduct",90.0,114.0,212,0.06,-3,""],["ride_train",125.0,94.3,78,0.14,-3,""],["pt_moon",104,22,46,0.2,-14,"sway"],["ride_plane",210.0,45.6,72,0.26,6,"bobi"],["ride_signal",285.0,122.6,22,0.33,5,"glow"],["pt_cloudB",76,188,78,0.6,-4,""],["pt_cloudA",214,184,104,0.64,4,"flip"],["ride_bus",81.0,187.7,74,0.66,-4,""],["ride_bullet",224.0,189.2,80,0.7,4,""],["ride_case",173.0,194.0,38,0.74,0,""],["s",176,36,11,0.68,0,""],["s",300,40,8,0.7050000000000001,0,""],["s",150,66,8,0.7300000000000001,0,""],["s",214,112,7,0.7550000000000001,0,""]]];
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
  /* 下の説明 */
  const info=$('#bInfo');let cur=0,open=true,busy=false;
  const MOON='<svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.500z"/></svg>';
  /* 項目の色（新）：レシピの色を軸に、明るい→深い・色みも少しずつずらして、となりと見分けがつくように。濃すぎる色は使わない */
  const lin=c=>{c/=255;return c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4)},gam=c=>{c=c<=.0031308?12.92*c:1.055*Math.pow(c,1/2.4)-.055;return Math.round(cl(c)*255)};
  function lch(h){const r=lin(parseInt(h.slice(1,3),16)),g=lin(parseInt(h.slice(3,5),16)),b=lin(parseInt(h.slice(5,7),16)),l=Math.cbrt(.4122214708*r+.5363325363*g+.0514459929*b),m=Math.cbrt(.2119034982*r+.6806995451*g+.1073969566*b),s2=Math.cbrt(.0883024619*r+.2817188376*g+.6299787005*b),L=.2104542553*l+.793617785*m-.0040720468*s2,A=1.9779984951*l-2.428592205*m+.4505937099*s2,B=.0259040371*l+.7827717662*m-.808675766*s2;return[L,Math.hypot(A,B),Math.atan2(B,A)]}
  function hex(L,C,H){const A=C*Math.cos(H),B=C*Math.sin(H),l=Math.pow(L+.3963377774*A+.2158037573*B,3),m=Math.pow(L-.1055613458*A-.0638541728*B,3),s2=Math.pow(L-.0894841775*A-1.291485548*B,3);return'#'+[4.0767416621*l-3.3077115913*m+.2309699292*s2,-1.2684380046*l+2.6097574011*m-.3413193965*s2,-.0041960863*l-.7034186147*m+1.707614701*s2].map(v=>gam(v).toString(16).padStart(2,'0')).join('')}
  let NEWCOL=true;
  function ramp(bg,n){const[,C,H]=lch(bg),c0=Math.max(.045,Math.min(.1,C));return Array.from({length:n},(_,k)=>{const t=n>1?k/(n-1):0;return hex(.915-.275*t,c0*(.5+.95*t),H+(.42-.84*t))})}
  function show(){const r=R[cur],RP=ramp(r.bg,r.steps.length),tone=k=>NEWCOL?RP[k]:`color-mix(in srgb,${r.bg} ${[90,72,56][k%3]}%,#fff)`;
    $('#bPos').textContent=open?two(cur+1)+' / '+two(N):'表紙';$('#bName').textContent=open?r.name:'公式レシピ帳';$('#bDesc').textContent=open?r.desc:N+'のコースが入っています。';
    $('#bChips').innerHTML=open?[r.steps.length+'つの音','約'+r.mins+'分','朝まで'].concat(TIER[r.tier]?[TIER[r.tier]]:[]).map(t=>`<span>${t}</span>`).join(''):'';
    $('#bBar').innerHTML=open?r.steps.map((z,k)=>`<i style="flex:${z[1]} 1 0;background:${tone(k)}"></i>`).join(''):'';
    $('#bSt').innerHTML=open?r.steps.map((z,k)=>`<div><i style="background:${tone(k)}">${k+1}</i><b>${z[0]}</b><small>${z[1]}分</small></div>`).join(''):'';
    $('#bAfter').innerHTML=open?MOON+`<span>おわったあとは、${r.base}が朝まで</span>`:'';
    $('#bPlay').disabled=!open;$('#bPlayT').textContent=open?'このコースを流す':'本をひらいてください';$('#bClose').hidden=true;$('#bCopy').hidden=!open;$('#bPrev').hidden=$('#bNext').hidden=!open;
    $('#bLead').textContent=open?'左右にスワイプすると、絵がたたまれ、紙がめくれて、次の絵がひとつずつ飛び出します。':'本をタップするとひらいて、絵が立ち上がります。'}
  function swapInfo(){info.classList.add('sw');setTimeout(()=>{show();info.classList.remove('sw')},200)}
  function prog(dir,p){pop(1-cl(p/.16),false);const e=cl((p-.1)/.9);turnDraw(e,dir)}
  function finish(n){cur=n;turnDraw(null,1);popSet(cur);swapInfo();tween(1500,t=>pop(t,true),()=>{pop(1,true);busy=false})}
  function turn(dir){if(!open||busy)return;busy=true;const n=(cur+dir+N)%N;tween(NEWTURN?1500:1150,p=>prog(dir,NEWTURN?p:io(p)),()=>finish(n))}
  function openBook(){if(open||busy)return;busy=true;popSet(cur);tween(1700,t=>{cover(cl(t/.66));pop(cl((t-.6)/.4),true)},()=>{cover(1);pop(1,true);open=true;swapInfo();busy=false})}
  function closeBook(){if(!open||busy)return;busy=true;open=false;swapInfo();tween(1300,t=>{pop(1-cl(t/.22),false);cover(1-cl((t-.18)/.82))},()=>{cover(0);pop(0,false);busy=false})}
  let dd=0,dn=0,dp=0;
  dragX(sc,{start(){dd=0},
    move(dx){if(!open)return;if(!dd){if(busy)return;dd=dx<0?1:-1;busy=true;dn=(cur+dd+N)%N}dp=cl((dd>0?-dx:dx)/230);prog(dd,dp)},
    end(dx,v){if(!dd){if(!open&&Math.abs(dx)>30)openBook();return}const d=dd,n=dn,p0=dp;dd=0;const go=p0>.3||(d>0?v<-.35:v>.35);
      if(go)tween(Math.max(280,(1-p0)*900),t=>prog(d,p0+(1-p0)*t),()=>finish(n));
      else tween(Math.max(180,p0*560),t=>prog(d,p0*(1-t)),()=>{turnDraw(null,1);pop(1,true);busy=false})},
    tap(e){if(!open)openBook()}});
  document.querySelectorAll('[data-cm]').forEach(b=>b.onclick=()=>{if(busy)return;const k=b.dataset.cm;if(k[0]==='t')NEWTURN=k==='t1';else NEWCOL=k==='c1';document.querySelectorAll(`[data-cm^=${k[0]}]`).forEach(z=>z.setAttribute('aria-pressed',String(z===b)));show()});
  addEventListener('resize',()=>sheetNew(null));
  $('#bNext').onclick=()=>turn(1);$('#bPrev').onclick=()=>turn(-1);$('#bClose').onclick=closeBook;
  $('#bCopy').onclick=()=>toast('マイレシピにコピーします（試作なので動きません）');$('#bPlay').onclick=()=>{const r=R[cur];toast(TIER[r.tier]?'「'+r.name+'」は'+TIER[r.tier]+'（試作なので音は出ません）':'「'+r.name+'」を流します（試作なので音は出ません）')};
  /* ページを開いたときは、もう本がひらいている。絵がひとつずつ飛び出す */
  window.__tq=(q,d)=>{if(q==null){turnDraw(null,1);pop(1,true)}else{pop(0,false);turnDraw(q,d)}};
  window.__popIn=()=>{if(busy)return;busy=true;pop(0,true);tween(1700,t=>pop(t,true),()=>{pop(1,true);busy=false})};
  popSet(0);cover(1);pop(0,true);show()})();
/* 見せ方の切りかえ */
[['#tab1','#v1'],['#tab2','#v2']].forEach(([b,v],k,all)=>{$(b).onclick=()=>all.forEach(([b2,v2])=>{$(b2).setAttribute('aria-pressed',String(b2===b));$(v2).classList.toggle('on',v2===v)})});
$('#tab2').addEventListener('click',()=>setTimeout(()=>window.__popIn&&window.__popIn(),120));$('#tab2').click();
</script>
</body>
</html>
'''
open('site8/index.html','w').write(HTML.replace('__DATA__',json.dumps(R,ensure_ascii=False)));print('ok',len(HTML))
