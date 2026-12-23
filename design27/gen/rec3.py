# 3回目：レシピC × レコード。めくる → プレーヤーにはまる → 「このコースを流す」で再生中の画面へ（プレーヤーはその場に残る）
#  1 盤をめくる（中央のターンテーブルに盤がはまる）　2 ジャケットをめくる（流すと盤が出てきて回る）　3 据え置きのプレーヤー（下のジャケットをえらぶ）
# 音の色はジャンルごとに系統をそろえる（ASMRの仲間＝あたたかい色、雨や水＝青、森＝緑…）。帯は細く、コースの音だけ（朝まで残る音は帯に入れない）
from recipe import *
import colorsys,zlib
SEC=json.load(open('/tmp/t28/sec.json')) if os.path.exists('/tmp/t28/sec.json') else json.load(open(os.path.join(HERE,'sec.json')))
json.dump({'of':SEC['of']},open(os.path.join(HERE,'sec.json'),'w'),ensure_ascii=False)
FAM={'ヘッドスパ':28,'美容室':34,'理容室':34,'マッサージ':16,'フェイシャル':40,'音だけ':47,'耳かき':346,'添い寝':3,'ささやき':332,
     '雨':212,'水辺':190,'森・風':140,'虫・カエル':96,'鳥':200,'火':22,'世界観':266,'家の中':242,'暮らし・街':232,'街':232,'ノイズ':226}
def fam(sec,name,j):
    h=(FAM.get(sec,222)+((zlib.crc32(name.encode())%5)-2)*3)%360
    r,g,b=colorsys.hls_to_rgb(h/360,.62+(j%3)*.05,.74 if sec=='火' else .56)
    return '#%02x%02x%02x'%(round(r*255),round(g*255),round(b*255))
R3=[]
for i,r in enumerate(O):
    st=[dict(s,col=fam(SEC['of'][i]['steps'][j][1],s['n'],j)) for j,s in enumerate(r['steps'])]
    R3.append(dict(r,steps=st,no=no(i),lock=r['tier']!='free'))
N=len(R3)
CSS='''button.dk,.dk{transition:transform .5s cubic-bezier(.2,.9,.25,1.12),opacity .35s}
.fd{transition:opacity .35s}.arm{transition:transform .7s cubic-bezier(.3,.8,.3,1)}
@keyframes spin{to{transform:rotate(360deg)}}.spin{animation:spin 9s linear infinite}
@keyframes up{from{opacity:0;transform:translateY(10px)}}.in{animation:up .4s ease both}
@keyframes eq{0%,100%{height:4px}50%{height:13px}}.eq i{width:3px;height:4px;border-radius:2px;background:#e6da92;animation:eq .9s ease-in-out infinite}.eq i:nth-child(2){animation-delay:.2s}.eq i:nth-child(3){animation-delay:.4s}
@media (prefers-reduced-motion: reduce){button.dk,.dk,.fd,.arm{transition:none}.spin,.in,.eq i{animation:none}}'''
VINYL='repeating-radial-gradient(circle at 50% 50%, #0c0e17 0 1.5px, #1b1e2d 1.5px 3px)'
SHEEN='conic-gradient(from 10deg, rgba(255,255,255,0) 0deg 28deg, rgba(255,255,255,.13) 50deg, rgba(255,255,255,0) 76deg 205deg, rgba(255,255,255,.09) 230deg, rgba(255,255,255,0) 256deg)'
ICO=lambda d,s=22,w=1.8:f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"></path></svg>'
# ---------- 上の帯（公式／マイの切りかえ ⇄ 再生中の見出し）。高さは同じなので、プレーヤーは動かない ----------
HEAD=f'''<div style="position: relative; height: 46px; margin-bottom: 18px">
<div class="fd" style="display: flex; gap: 6px; opacity: {H('hd.t')}">
<span style="position: relative; flex: 1; height: 46px; border-radius: 23px; display: grid; place-items: center; font: 700 14px/1 {ZM}; background: {GOLD}; color: {INK}">公式レシピ<i style="position: absolute; left: 50%; bottom: -5px; width: 12px; height: 12px; margin-left: -6px; border-radius: 2px; background: {GOLD}; transform: rotate(45deg)"></i></span>
<span style="flex: 1; height: 46px; border-radius: 23px; display: grid; place-items: center; font: 700 14px/1 {ZM}; color: {MU}">マイレシピ</span>
</div>
<div class="fd" style="position: absolute; inset: 0; display: flex; align-items: center; opacity: {H('hd.p')}; pointer-events: {H('hd.pp')}">
<button onClick="{H('close')}" aria-label="とじて、レシピをえらぶ画面にもどる" style="flex: none; width: 46px; height: 46px; border-radius: 50%; border: 1px solid rgba(255,255,255,.2); box-sizing: border-box; display: grid; place-items: center">{ICO('M5 9l7 7 7-7')}</button>
<span style="flex: 1; text-align: center; font: 700 13px/1 {ZM}; letter-spacing: .14em; color: {GOLD}">{H('hd.label')}</span>
<span style="flex: none; width: 46px"></span>
</div>
</div>'''
def nav():
    ab=lambda d,fn:f'<button onClick="{H(fn)}" aria-label="{"まえのレシピ" if d<0 else "つぎのレシピ"}" style="flex: none; width: 44px; height: 44px; border-radius: 50%; border: 1px solid rgba(255,255,255,.18); box-sizing: border-box; display: grid; place-items: center">{ARW(d)}</button>'
    return f'<div style="display: flex; align-items: center; justify-content: center; gap: 18px; margin: 2px 0 10px">{ab(-1,"prevR")}<span style="min-width: 72px; text-align: center; font: 700 14px/1 {ZM}; letter-spacing: .1em; color: {GOLD}">{H("cnt")}</span>{ab(1,"nextR")}</div>'
def bar3(steps,h=5):
    return '<span style="display: flex; gap: 2px">'+''.join(f'<i style="flex: {s["min"]} 1 0; height: {h}px; border-radius: {h}px; background: {s["col"]}"></i>' for s in steps)+'</span>'
# ---------- えらんでいるとき（下の説明） ----------
def browse(i,r,h):
    legend=''.join(f'<div style="display: flex; align-items: center; gap: 7px; height: 34px; min-width: 0"><span style="flex: none; width: 18px; height: 18px; border-radius: 50%; background: {s["col"]}; color: {INK}; font: 700 10.5px/18px {ZM}; text-align: center">{j+1}</span><span style="flex: none; color: {mix(s["col"],"#ffffff",.75)}; display: grid">{ic(s["ico"],18)}</span><span style="flex: 1; min-width: 0; font-size: 12.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{s["n"]}</span><span style="flex: none; font-size: 11.5px; color: {MU}">{s["min"]}分</span></div>' for j,s in enumerate(r['steps']))
    pills=SUBPILL(f'{len(r["steps"])}つの音')+SUBPILL(f'約{r["mins"]}分')+SUBPILL('朝まで')+(f'<span style="flex: none; display: flex; align-items: center; gap: 4px; font-size: 10.5px; line-height: 1; color: {GOLD}; border: 1px solid rgba(230,218,146,.5); border-radius: 999px; padding: 3px 8px">{LOCK(11)}プレミアム</span>' if r['lock'] else '')
    btn=(LOCK(18)+'開放して流す') if r['lock'] else (PLAY(22,INK)+'このコースを流す')
    return f'''<sc-if value="{H('is.o%d'%i)}" hint-placeholder-val="{H('true' if i==0 else 'false')}">
<div class="in" style="display: flex; flex-direction: column; height: {h}px">
<h1 style="margin: 0; font: 700 22px/1.35 {ZM}; text-align: center">{r['name']}</h1>
<p class="bal" style="margin: 6px 12px 0; min-height: 41px; font-size: 12.5px; line-height: 1.65; color: #c9ccd6; text-align: center">{r['desc']}</p>
<div style="display: flex; justify-content: center; align-items: center; gap: 6px; margin: 10px 0 14px">{pills}</div>
{bar3(r['steps'])}
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 14px; margin: 8px 0 4px">{legend}</div>
<div style="display: flex; align-items: center; gap: 7px; font-size: 12px; line-height: 1.5; color: {GOLD}">{MOON(15)}<span>おわったあとは、{r['base']}が朝まで</span></div>
<button onClick="{H('play')}" style="margin-top: auto; height: 56px; border-radius: 28px; background: {GOLD}; color: {INK}; display: flex; align-items: center; justify-content: center; gap: 7px; font: 700 16px/1 {ZM}">{btn}</button>
<button style="height: 44px; text-align: center; font-size: 12.5px; color: #c9ccd6">自分用にコピーして編集</button>
</div>
</sc-if>
'''
# ---------- 流しているとき（下の操作） ----------
def playing(i,r,h,rows=False):
    segs=''.join(f'<span style="flex: {s["min"]} 1 0; height: 8px; border-radius: 4px; background: rgba(255,255,255,.14); overflow: hidden; display: flex"><i style="width: {H("st.s%d.w"%j)}; background: {s["col"]}; border-radius: 4px; transition: width .35s"></i></span>' for j,s in enumerate(r['steps']))
    def chip(j,s):
        k='st.s%d'%j
        return f'''<button onClick="{H(k+'.go')}" aria-label="{s['n']}から流す" style="height: 46px; padding: 0 10px 0 9px; border-radius: 14px; box-sizing: border-box; display: flex; align-items: center; gap: 7px; min-width: 0; background: {H(k+'.bg')}; border: 1px solid {H(k+'.bd')}; opacity: {H(k+'.op')}">
<span style="flex: none; width: 20px; height: 20px; border-radius: 50%; background: {s['col']}; color: {INK}; font: 700 11px/20px {ZM}; text-align: center">{j+1}</span>
<span style="flex: 1; min-width: 0; font: 700 12.5px/1.3 {ZM}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{s['n']}</span>
<span class="eq" style="flex: none; display: {H(k+'.eq')}; gap: 2px; align-items: flex-end; height: 13px"><i></i><i></i><i></i></span>
<span style="flex: none; font-size: 11px; color: {MU}">{s['min']}分</span>
</button>
'''
    chips=''.join(chip(j,s) for j,s in enumerate(r['steps']))
    tb=lambda fn,lab,d:f'<button onClick="{H(fn)}" aria-label="{lab}" style="width: 52px; height: 52px; border-radius: 50%; border: 1px solid rgba(255,255,255,.2); box-sizing: border-box; display: grid; place-items: center">{ICO(d,22,2)}</button>'
    return f'''<sc-if value="{H('ip.o%d'%i)}" hint-placeholder-val="{H('false')}">
<div class="in" style="display: flex; flex-direction: column; height: {h}px">
<h1 style="margin: 0; font: 700 20px/1.35 {ZM}; text-align: center">{r['name']}</h1>
<div style="display: flex; align-items: baseline; justify-content: space-between; margin: 12px 0 8px"><span style="font-size: 12px; color: {MU}">いま <b style="font: 700 15px/1.3 {ZM}; color: {TX}; margin-left: 4px">{H('now.name')}</b></span><span style="font: 700 12px/1 {ZM}; letter-spacing: .08em; color: {GOLD}">{H('now.pos')}</span></div>
<div style="display: flex; gap: 3px">{segs}</div>
<div style="display: flex; justify-content: space-between; margin-top: 7px; font-size: 11.5px; line-height: 1.3; color: {MU}"><span>{H('now.left')}</span><span>{H('now.total')}</span></div>
<div style="display: flex; align-items: center; justify-content: center; gap: 22px; margin: 12px 0 14px">
{tb('prevS','まえの音にもどる','M7 6v12M18.5 6.5v11L10 12z')}
<button onClick="{H('toggle')}" aria-label="とめる・流す" style="width: 64px; height: 64px; border-radius: 50%; background: {GOLD}; color: {INK}; display: grid; place-items: center"><span style="display: {H('tg.a')}">{ICO('M8.5 6v12M15.5 6v12',26,3)}</span><span style="display: {H('tg.b')}">{PLAY(28,INK)}</span></button>
{tb('nextS','つぎの音へとばす','M17 6v12M5.5 6.5v11L14 12z')}
</div>
<div style="display: grid; grid-template-columns: {'minmax(0, 1fr)' if rows else 'repeat(2, minmax(0, 1fr))'}; gap: 6px; margin-bottom: 10px">
{chips}</div>
<div style="margin-top: auto; border-radius: 18px; padding: 12px 14px; background: {CARD}; border: 1px solid rgba(255,255,255,.08); display: flex; flex-direction: column; gap: 11px">
<div style="display: flex; align-items: center; gap: 10px"><span style="flex: none; color: {GOLD}; display: grid">{MOON(18)}</span><span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px"><span style="font-size: 11px; line-height: 1.2; color: {MU}">うしろで流れて、朝まで残る音</span><b style="font: 700 14px/1.3 {ZM}">{r['base']}</b></span></div>
<div style="display: flex; align-items: center; gap: 10px; color: #c9ccd6">{ICO('M4 10v4h3.5l4.5 4V6L7.500 10zM15.500 9.500a3.500 3.500 0 0 1 0 5M18 7a7 7 0 0 1 0 10',20,1.7)}<span style="flex: 1; position: relative; height: 4px; border-radius: 2px; background: rgba(255,255,255,.16)"><i style="position: absolute; left: 0; top: 0; bottom: 0; width: 58%; border-radius: 2px; background: {GOLD}"></i><i style="position: absolute; left: 58%; top: 50%; width: 20px; height: 20px; margin: -10px 0 0 -10px; border-radius: 50%; background: #fff; box-shadow: 0 2px 6px rgba(0,0,0,.4)"></i></span><span style="flex: none; font-size: 11px; color: {MU}">音量</span></div>
</div>
</div>
</sc-if>
'''
# ---------- 動き（3案共通） ----------
def script(pos,arm=('-6deg','24deg','16deg'),extra=''):
    rec=json.dumps([dict(n=[s['n'] for s in r['steps']],m=[s['min'] for s in r['steps']],no=r['no']) for r in R3],ensure_ascii=False)
    col=json.dumps([RC[i][0] if isinstance(RC[i],(list,tuple)) else RC[i] for i in range(N)])
    return '''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { i: 0, play: false, step: 0, pause: false }; }
  renderVals() {
    const REC = '''+rec+''';
    const COL = '''+col+''';
    const N = REC.length, s = this.state, cur = s.i, R = REC[cur], cnt = R.m.length, play = s.play, step = Math.min(s.step, cnt - 1);
    const turning = play && !s.pause;
    const pos = '''+pos+''';
    const p = {}, is = {}, ip = {}, st = {};
    for (let n = 0; n < N; n++) {
      const d = ((n - cur) % N + N + 5) % N - 5, a = Math.abs(d);
      p['o' + n] = Object.assign({ go: () => this.setState({ i: n }), spin: a === 0 && turning ? 'running' : 'paused', lab: a === 0 ? 1 : 0, pe: play ? 'none' : 'auto' }, pos(d, a, play));
      is['o' + n] = a === 0 && !play;
      ip['o' + n] = a === 0 && play;
    }
    for (let k = 0; k < 6; k++) {
      const on = k === step, done = k < step;
      st['s' + k] = { w: done ? '100%' : on ? '40%' : '0%', bg: on ? 'rgba(230,218,146,.14)' : 'rgba(255,255,255,.05)', bd: on ? '#e6da92' : 'rgba(255,255,255,.1)',
        op: done ? 0.55 : 1, eq: on && turning ? 'flex' : 'none', go: () => this.setState({ step: k, pause: false }) };
    }
    const rest = R.m.slice(step + 1).reduce((x, y) => x + y, 0) + R.m[step] * 0.6;
    const two = (v) => (v < 10 ? '0' : '') + v;
    return { p, is, ip, st, isB: !play,
      hd: { t: play ? 0 : 1, p: play ? 1 : 0, pp: play ? 'auto' : 'none', label: (s.pause ? 'とめています　' : '再生中　') + R.no },
      now: { name: R.n[step], pos: (step + 1) + ' / ' + cnt, left: 'この音は あと約' + Math.max(1, Math.round(R.m[step] * 0.6)) + '分', total: 'コースの残り 約' + Math.round(rest) + '分' },
      cnt: two(cur + 1) + ' / ' + two(N), no: R.no,
      arm: 'rotate(' + (!play ? \''''+arm[0]+'''\' : s.pause ? \''''+arm[2]+'''\' : \''''+arm[1]+'''\') + ')',
      dk: { spin: turning ? 'running' : 'paused', col: COL[cur], no: R.no, x: play ? '70px' : '46px', lamp: turning ? '#e6da92' : 'rgba(255,255,255,.2)', glow: turning ? '0 0 10px #e6da92' : 'none' },
      tg: { a: s.pause ? 'none' : 'grid', b: s.pause ? 'grid' : 'none' },
      play: () => this.setState({ play: true, step: 0, pause: false }), close: () => this.setState({ play: false, pause: false }),
      toggle: () => this.setState({ pause: !s.pause }),
      prevS: () => this.setState({ step: Math.max(0, step - 1), pause: false }), nextS: () => this.setState({ step: Math.min(cnt - 1, step + 1), pause: false }),
      prevR: () => this.setState({ i: (cur + N - 1) % N }), nextR: () => this.setState({ i: (cur + 1) % N })'''+extra+''' };
  }
}'''
def arm(left,top,length):
    # 軸（left, top は軸の中心）。腕は軸から下へのび、回すと先が盤にのる
    return f'''<i style="position: absolute; left: calc({left} - 15px); top: {top-15}px; width: 30px; height: 30px; border-radius: 50%; background: #2b3148; border: 1px solid rgba(255,255,255,.2); box-sizing: border-box; z-index: 5"></i>
<div class="arm" style="position: absolute; left: calc({left} - 3px); top: {top}px; width: 6px; height: {length}px; border-radius: 3px; background: linear-gradient(90deg, #d9dbe4, #9a9eae); transform-origin: 3px 0; transform: {H('arm')}; z-index: 6; pointer-events: none">
<i style="position: absolute; left: -5px; top: -24px; width: 16px; height: 22px; border-radius: 5px; background: #6b7087"></i>
<i style="position: absolute; left: -4px; bottom: -4px; width: 14px; height: 24px; border-radius: 4px; background: {GOLD}"></i>
</div>
<i style="position: absolute; left: calc({left} - 5px); top: {top-5}px; width: 10px; height: 10px; border-radius: 50%; background: {GOLD}; z-index: 7"></i>'''
def disc_face(img,size,label):
    return f'''<span class="spin" style="position: absolute; inset: 0; border-radius: 50%; background: {VINYL}; border: 2px solid #05060b; box-sizing: border-box; animation-play-state: {H(img[1])}">
<img alt="" src="{img[0]}" style="position: absolute; left: 50%; top: 50%; width: {label}px; height: {label}px; margin: -{label//2}px 0 0 -{label//2}px; border-radius: 50%; object-fit: cover; box-shadow: 0 0 0 4px #0c0e17, 0 0 0 5px rgba(255,255,255,.14)">
<i style="position: absolute; left: 50%; top: 50%; width: 9px; height: 9px; margin: -4.5px 0 0 -4.5px; border-radius: 50%; background: {BG}; box-shadow: 0 0 0 1.5px rgba(0,0,0,.35)"></i>
</span>
<span style="position: absolute; inset: 0; border-radius: 50%; background: {SHEEN}; pointer-events: none"></span>'''
def panel(bh,ph,rows=False):
    return ''.join(browse(i,r,bh) for i,r in enumerate(R3))+''.join(playing(i,r,ph,rows) for i,r in enumerate(R3))
# =============== 1：盤をめくる ===============
def K1():
    discs=''.join(f'''<button class="dk" onClick="{H('p.o%d.go'%i)}" aria-label="{r['name']}" style="position: absolute; left: 50%; top: 14px; width: 222px; height: 222px; margin-left: -111px; border-radius: 50%; box-shadow: 0 12px 30px rgba(0,0,0,.5); transform: translateX({H('p.o%d.x'%i)}) scale({H('p.o%d.s'%i)}); opacity: {H('p.o%d.o'%i)}; z-index: {H('p.o%d.z'%i)}; pointer-events: {H('p.o%d.pe'%i)}">
{disc_face((B('oc%d'%i),'p.o%d.spin'%i),222,104)}
</button>
''' for i,r in enumerate(R3))
    stage=f'''<div style="position: relative; height: 250px; margin: 0 -16px; overflow: hidden">
<i style="position: absolute; left: 50%; top: 6px; width: 238px; height: 238px; margin-left: -119px; border-radius: 50%; background: radial-gradient(circle, #262d44, #171b2c); border: 1px solid rgba(255,255,255,.1); box-sizing: border-box"></i>
{discs}{arm('50% + 132px',24,150)}
</div>'''
    BH,PH=392,442
    body=root(20+64+250+PH+24,HEAD+'\n'+stage+f'\n<sc-if value="{H("isB")}" hint-placeholder-val="{H("true")}">\n{nav()}\n</sc-if>\n<sc-if value="{H("ip.any")}" hint-placeholder-val="{H("false")}">\n<div style="height: 14px"></div>\n</sc-if>\n'+panel(PH-56,PH-14))
    js=script("(d, a, play) => ({ x: (d * 212) + 'px', s: a === 0 ? 1 : 0.6, o: play ? (a === 0 ? 1 : 0) : (a === 0 ? 1 : a === 1 ? 0.5 : 0), z: a === 0 ? 3 : 1 })")
    js=js.replace("return { p, is, ip, st, isB: !play,","ip.any = play;\n    return { p, is, ip, st, isB: !play,")
    write('Record1.dc.html',page('レコード1 盤をめくる',390,20+64+250+PH+24,body,js,CSS))
    return 20+64+250+PH+24
# =============== 2：ジャケットをめくる → 流すと盤が出て回る ===============
def K2():
    sleeves=''.join(f'''<button class="dk" onClick="{H('p.o%d.go'%i)}" aria-label="{r['name']}" style="position: absolute; left: 50%; top: 14px; width: 216px; height: 216px; margin-left: -108px; border-radius: 22px; overflow: hidden; background: #0f1220; box-shadow: 0 12px 28px rgba(0,0,0,.45); transform: translateX({H('p.o%d.x'%i)}) scale({H('p.o%d.s'%i)}); opacity: {H('p.o%d.o'%i)}; z-index: {H('p.o%d.z'%i)}; pointer-events: {H('p.o%d.pe'%i)}">
<img alt="" src="{B('oc%d'%i)}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">
<span style="position: absolute; left: 14px; top: 13px; font: 700 13px/1 {ZM}; letter-spacing: .08em; color: #4a3a2e">{r['no']}</span>
</button>
''' for i,r in enumerate(R3))
    disc=f'''<div class="dk" style="position: absolute; left: 50%; top: 20px; width: 204px; height: 204px; margin-left: -102px; border-radius: 50%; box-shadow: 0 10px 26px rgba(0,0,0,.5); transform: translateX({H('dk.x')}); z-index: 2; pointer-events: none">
<span class="spin" style="position: absolute; inset: 0; border-radius: 50%; background: {VINYL}; border: 2px solid #05060b; box-sizing: border-box; animation-play-state: {H('dk.spin')}">
<span style="position: absolute; left: 50%; top: 50%; width: 82px; height: 82px; margin: -41px 0 0 -41px; border-radius: 50%; background: {H('dk.col')}; display: grid; place-items: center; font: 700 12px/1 {ZM}; letter-spacing: .06em; color: #4a3a2e; box-shadow: 0 0 0 4px #0c0e17, 0 0 0 5px rgba(255,255,255,.14)"><span style="transform: translateY(-17px)">{H('dk.no')}</span></span>
<i style="position: absolute; left: 50%; top: 50%; width: 9px; height: 9px; margin: -4.5px 0 0 -4.5px; border-radius: 50%; background: {BG}"></i>
</span>
<span style="position: absolute; inset: 0; border-radius: 50%; background: {SHEEN}"></span>
</div>'''
    stage=f'<div style="position: relative; height: 250px; margin: 0 -16px; overflow: hidden">\n{disc}\n{sleeves}</div>'
    BH,PH=392,442
    body=root(20+64+250+PH+24,HEAD+'\n'+stage+f'\n<sc-if value="{H("isB")}" hint-placeholder-val="{H("true")}">\n{nav()}\n</sc-if>\n<sc-if value="{H("ip.any")}" hint-placeholder-val="{H("false")}">\n<div style="height: 14px"></div>\n</sc-if>\n'+panel(PH-56,PH-14))
    js=script("(d, a, play) => ({ x: (play && a === 0 ? -74 : d * 214) + 'px', s: a === 0 ? (play ? 0.82 : 1) : 0.84, o: play ? (a === 0 ? 1 : 0) : (a === 0 ? 1 : a === 1 ? 0.5 : 0), z: a === 0 ? 3 : 1 })")
    js=js.replace("return { p, is, ip, st, isB: !play,","ip.any = play;\n    return { p, is, ip, st, isB: !play,")
    write('Record2.dc.html',page('レコード2 ジャケットから盤が出る',390,20+64+250+PH+24,body,js,CSS))
    return 20+64+250+PH+24
# =============== 3：据え置きのプレーヤー（下のジャケットをえらぶと、盤が入れかわる） ===============
def K3():
    labels=''.join(f'<img class="fd" alt="" src="{B("oc%d"%i)}" style="position: absolute; left: 50%; top: 50%; width: 78px; height: 78px; margin: -39px 0 0 -39px; border-radius: 50%; object-fit: cover; opacity: {H("p.o%d.lab"%i)}">' for i in range(N))
    deck=f'''<div style="position: relative; height: 204px; border-radius: 28px; background: linear-gradient(160deg, #2a3048, #1a1f31); border: 1px solid rgba(255,255,255,.1); box-sizing: border-box; overflow: hidden">
<i style="position: absolute; left: 16px; top: 15px; width: 172px; height: 172px; border-radius: 50%; background: radial-gradient(circle, #1d2236, #10131f); border: 1px solid rgba(255,255,255,.08); box-sizing: border-box"></i>
<div style="position: absolute; left: 22px; top: 21px; width: 160px; height: 160px; border-radius: 50%; box-shadow: 0 8px 20px rgba(0,0,0,.5)">
<span class="spin" style="position: absolute; inset: 0; border-radius: 50%; background: {VINYL}; border: 2px solid #05060b; box-sizing: border-box; animation-play-state: {H('dk.spin')}">
<i style="position: absolute; left: 50%; top: 50%; width: 78px; height: 78px; margin: -39px 0 0 -39px; border-radius: 50%; background: #0c0e17; box-shadow: 0 0 0 4px #0c0e17, 0 0 0 5px rgba(255,255,255,.14)"></i>
{labels}
<i style="position: absolute; left: 50%; top: 50%; width: 9px; height: 9px; margin: -4.5px 0 0 -4.5px; border-radius: 50%; background: {BG}"></i>
</span>
<span style="position: absolute; inset: 0; border-radius: 50%; background: {SHEEN}"></span>
</div>
{arm('238px',34,126)}
<div style="position: absolute; right: 18px; top: 22px; bottom: 20px; width: 84px; display: flex; flex-direction: column; align-items: flex-end; text-align: right">
<span style="font: 700 22px/1 {ZM}; letter-spacing: .04em; color: {GOLD}">{H('no')}</span>
<span style="margin-top: 7px; font-size: 11px; line-height: 1; color: {MU}">{H('cnt')}</span>
<span style="margin-top: auto; display: flex; align-items: center; gap: 6px; font-size: 11px; line-height: 1; color: #c9ccd6"><i style="width: 8px; height: 8px; border-radius: 50%; background: {H('dk.lamp')}; box-shadow: {H('dk.glow')}"></i>{H('lampT')}</span>
</div>
</div>'''
    thumbs=''.join(f'''<button class="dk" onClick="{H('p.o%d.go'%i)}" aria-label="{r['name']}" style="position: absolute; left: 50%; top: 12px; width: 72px; height: 72px; margin-left: -36px; border-radius: 18px; overflow: hidden; background: #0f1220; transform: translateX({H('p.o%d.x'%i)}) scale({H('p.o%d.s'%i)}); opacity: {H('p.o%d.o'%i)}; z-index: {H('p.o%d.z'%i)}; box-shadow: 0 0 0 2.5px {H('p.o%d.ring'%i)}">
<img alt="" src="{B('oc%d'%i)}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">
</button>
''' for i,r in enumerate(R3))
    row=f'<div style="position: relative; height: 98px; margin: 4px -16px 0; overflow: hidden">\n{thumbs}</div>'
    BH,PH=392,478
    total=20+64+204+PH+24
    body=root(total,HEAD+'\n'+deck+f'\n<sc-if value="{H("isB")}" hint-placeholder-val="{H("true")}">\n{row}\n</sc-if>\n<sc-if value="{H("ip.any")}" hint-placeholder-val="{H("false")}">\n<div style="height: 16px"></div>\n</sc-if>\n'+panel(PH-98-4,PH-16,rows=False))
    js=script("(d, a, play) => ({ x: (d * 88) + 'px', s: a === 0 ? 1.14 : 1, o: a === 0 ? 1 : a === 1 ? 0.8 : a === 2 ? 0.4 : 0, z: a === 0 ? 3 : 1, ring: a === 0 ? '#e6da92' : 'transparent' })",arm=('-4deg','40deg','30deg'),extra=",\n      lampT: turning ? '再生中' : play ? 'とめています' : 'のせました'")
    js=js.replace("return { p, is, ip, st, isB: !play,","ip.any = play;\n    return { p, is, ip, st, isB: !play,")
    write('Record3.dc.html',page('レコード3 据え置きのプレーヤー',390,total,body,js,CSS))
    return total
if __name__=='__main__':
    hs=[K1(),K2(),K3()];print(hs)
    # キャンバスの目次に3ページ目を足す（ほかのページの並びはさわらない）
    P=os.path.join(OUT,'canvas.json');c=json.load(open(P))
    if not any(x['id']=='p3' for x in c['pages']):c['pages'].append({"id":"p3","name":"3回目 レコードのレシピ画面"})
    c['launch']={"view":"canvas","page":"p3"}
    for k,(f,t,h) in enumerate(zip(['Record1.dc.html','Record2.dc.html','Record3.dc.html'],['レコード1 盤をめくる','レコード2 ジャケットから盤が出る','レコード3 据え置きのプレーヤー'],hs)):
        c['boards'][f]={"x":k*470,"y":0,"w":390,"h":h,"title":t,"page":"p3","is_interactive":True}
        if f not in c['order']:c['order'].append(f)
    c['notes']['t3k']={"x":0,"y":-240,"text":"レシピC × レコード（めくる → はまる → 流す）","kind":"title1","maxW":1330,"page":"p3"}
    json.dump(c,open(P,'w'),ensure_ascii=False,indent=0)
