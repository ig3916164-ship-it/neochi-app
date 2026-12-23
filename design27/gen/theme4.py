# 4回目：レコードをはなれて、「ねおちレシピ」に合うテーマで公式レシピを作りなおす（3案）
#  1 レシピカード（料理のレシピ：材料＝音、分量＝分）　2 夜行列車のきっぷ（駅＝音、終点＝朝）　3 音のブレンドびん（層＝音）
# 骨組みはレシピCのまま：左右に無限にめくる → 「このコースを流す」で再生中へ（上のタブが見出しに変わり、カードはその場に残る）
from rec3 import *
REC=[dict(n=[s['n'] for s in r['steps']],m=[s['min'] for s in r['steps']],c=[s['col'] for s in r['steps']],no=r['no'],name=r['name'],desc=r['desc'],base=r['base'],lock=r['lock'],mins=r['mins']) for r in R3]
CSS4=CSS+'\n.eqd i{background:#3a3128}.mk{transition:left .5s cubic-bezier(.3,.8,.3,1),opacity .3s}'
PAPER='#f6efe2';PINK='#3a3128';PSUB='#7a6e60'
def script4(pos,extra=''):
    return '''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { i: 0, play: false, step: 0, pause: false }; }
  renderVals() {
    const REC = '''+json.dumps(REC,ensure_ascii=False)+''';
    const N = REC.length, s = this.state, cur = s.i, R = REC[cur], cnt = R.m.length, play = s.play, step = Math.min(s.step, cnt - 1);
    const turning = play && !s.pause;
    const pos = '''+pos+''';
    const p = {}, st = {}, sg = {};
    for (let n = 0; n < N; n++) {
      const d = ((n - cur) % N + N + 5) % N - 5, a = Math.abs(d);
      p['o' + n] = Object.assign({ pe: a === 0 ? 'auto' : 'none', lab: a === 0 ? 1 : 0 }, pos(d, a, play));
    }
    for (let k = 0; k < 6; k++) {
      const has = k < cnt, on = play && k === step, done = play && k < step;
      st['s' + k] = { cbg: on ? 'rgba(58,49,40,.13)' : 'transparent', tbg: on ? 'rgba(230,218,146,.16)' : 'transparent', op: done ? 0.45 : 1, lop: done ? 0.22 : 1,
        eq: on && turning ? 'flex' : 'none', ring: on ? '0 0 0 3px #e6da92' : 'none', go: () => this.setState({ step: k, pause: false }) };
      sg['s' + k] = { d: has ? 'flex' : 'none', f: has ? R.m[k] : 0, c: has ? R.c[k] : 'transparent', w: !has ? '0%' : k < step ? '100%' : k === step ? '40%' : '0%' };
    }
    const rest = R.m.slice(step + 1).reduce((x, y) => x + y, 0) + R.m[step] * 0.6;
    const two = (v) => (v < 10 ? '0' : '') + v;
    return { p, st, sg, isB: !play, isP: play,
      R: { name: R.name, desc: R.desc, base: R.base, no: R.no, meta: '約' + R.mins + '分・' + cnt + 'つの音・朝まで' },
      hd: { t: play ? 0 : 1, p: play ? 1 : 0, pp: play ? 'auto' : 'none', label: (s.pause ? 'とめています　' : '再生中　') + R.no },
      now: { name: R.n[step], pos: (step + 1) + ' / ' + cnt, left: 'この音は あと約' + Math.max(1, Math.round(R.m[step] * 0.6)) + '分', total: 'コースの残り 約' + Math.round(rest) + '分' },
      cnt: two(cur + 1) + ' / ' + two(N),
      cta: { t: R.lock ? '開放して流す' : 'このコースを流す', a: R.lock ? 'none' : 'grid', b: R.lock ? 'grid' : 'none' },
      mk: { x: ((step + 0.5) / (cnt + 1) * 100) + '%', o: play ? 1 : 0 },
      tg: { a: s.pause ? 'none' : 'grid', b: s.pause ? 'grid' : 'none' },
      play: () => this.setState({ play: true, step: 0, pause: false }), close: () => this.setState({ play: false, pause: false }),
      toggle: () => this.setState({ pause: !s.pause }),
      prevS: () => this.setState({ step: Math.max(0, step - 1), pause: false }), nextS: () => this.setState({ step: Math.min(cnt - 1, step + 1), pause: false }),
      prevR: () => this.setState({ i: (cur + N - 1) % N }), nextR: () => this.setState({ i: (cur + 1) % N })'''+extra+''' };
  }
}'''
POS="(d, a, play) => ({ x: (d * %d) + 'px', s: a === 0 ? 1 : %s, o: play ? (a === 0 ? 1 : 0) : (a === 0 ? 1 : a === 1 ? 0.55 : 0), z: a === 0 ? 3 : 1 })"
TF=lambda i:f"transform: translateX({H('p.o%d.x'%i)}) scale({H('p.o%d.s'%i)}); opacity: {H('p.o%d.o'%i)}; z-index: {H('p.o%d.z'%i)}; pointer-events: {H('p.o%d.pe'%i)}"
EDGE=f'''<sc-if value="{H('isB')}" hint-placeholder-val="{H('true')}">
<button onClick="{H('prevR')}" aria-label="まえのレシピ" style="position: absolute; left: 0; top: 0; bottom: 0; width: 38px; z-index: 9"></button>
<button onClick="{H('nextR')}" aria-label="つぎのレシピ" style="position: absolute; right: 0; top: 0; bottom: 0; width: 38px; z-index: 9"></button>
</sc-if>'''
LOCKP=lambda i,dark=False:(f'<span style="flex: none; display: flex; align-items: center; gap: 4px; font-size: 10.5px; line-height: 1; color: {PINK if dark else GOLD}; border: 1px solid {"rgba(58,49,40,.4)" if dark else "rgba(230,218,146,.5)"}; border-radius: 999px; padding: 3px 8px">{LOCK(11)}プレミアム</span>' if R3[i]['lock'] else '')
CTA=f'''<button onClick="{H('play')}" style="margin-top: auto; height: 56px; border-radius: 28px; background: {GOLD}; color: {INK}; display: flex; align-items: center; justify-content: center; gap: 7px; font: 700 16px/1 {ZM}"><span style="display: {H('cta.a')}">{PLAY(22,INK)}</span><span style="display: {H('cta.b')}">{LOCK(18)}</span>{H('cta.t')}</button>
<button style="height: 44px; text-align: center; font-size: 12.5px; color: #c9ccd6">自分用にコピーして編集</button>'''
def browse4(h,mid=''):
    return f'''<sc-if value="{H('isB')}" hint-placeholder-val="{H('true')}">
<div style="display: flex; flex-direction: column; height: {h}px">
{nav()}
{mid}
{CTA}
</div>
</sc-if>'''
def play4(h,title=False):
    segs=''.join(f'<span style="flex: {H("sg.s%d.f"%k)} 1 0; display: {H("sg.s%d.d"%k)}; height: 8px; border-radius: 4px; background: rgba(255,255,255,.14); overflow: hidden"><i style="width: {H("sg.s%d.w"%k)}; background: {H("sg.s%d.c"%k)}; border-radius: 4px; transition: width .35s"></i></span>' for k in range(6))
    tb=lambda fn,lab,d:f'<button onClick="{H(fn)}" aria-label="{lab}" style="width: 52px; height: 52px; border-radius: 50%; border: 1px solid rgba(255,255,255,.2); box-sizing: border-box; display: grid; place-items: center">{ICO(d,22,2)}</button>'
    t=f'<h1 style="margin: 0 0 2px; font: 700 20px/1.35 {ZM}; text-align: center">{H("R.name")}</h1>\n' if title else ''
    return f'''<sc-if value="{H('isP')}" hint-placeholder-val="{H('false')}">
<div class="in" style="display: flex; flex-direction: column; height: {h}px; padding-top: 12px; box-sizing: border-box">
{t}<div style="display: flex; align-items: baseline; justify-content: space-between; margin: 0 0 8px"><span style="font-size: 12px; color: {MU}">いま <b style="font: 700 15px/1.3 {ZM}; color: {TX}; margin-left: 4px">{H('now.name')}</b></span><span style="font: 700 12px/1 {ZM}; letter-spacing: .08em; color: {GOLD}">{H('now.pos')}</span></div>
<div style="display: flex; gap: 3px">{segs}</div>
<div style="display: flex; justify-content: space-between; margin-top: 7px; font-size: 11.5px; line-height: 1.3; color: {MU}"><span>{H('now.left')}</span><span>{H('now.total')}</span></div>
<div style="display: flex; align-items: center; justify-content: center; gap: 22px; margin: 12px 0 12px">
{tb('prevS','まえの音にもどる','M7 6v12M18.5 6.5v11L10 12z')}
<button onClick="{H('toggle')}" aria-label="とめる・流す" style="width: 64px; height: 64px; border-radius: 50%; background: {GOLD}; color: {INK}; display: grid; place-items: center"><span style="display: {H('tg.a')}">{ICO('M8.5 6v12M15.5 6v12',26,3)}</span><span style="display: {H('tg.b')}">{PLAY(28,INK)}</span></button>
{tb('nextS','つぎの音へとばす','M17 6v12M5.5 6.5v11L14 12z')}
</div>
<div style="margin-top: auto; border-radius: 18px; padding: 10px 14px; background: {CARD}; border: 1px solid rgba(255,255,255,.08); display: flex; align-items: center; gap: 10px">
<span style="flex: none; color: {GOLD}; display: grid">{MOON(18)}</span>
<span style="flex: none; max-width: 132px; display: flex; flex-direction: column; gap: 3px"><span style="font-size: 10.5px; line-height: 1.2; color: {MU}">朝まで残る音</span><b style="font: 700 13.5px/1.3 {ZM}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{H('R.base')}</b></span>
<span style="flex: none; margin-left: 4px; color: #c9ccd6; display: grid">{ICO('M4 10v4h3.5l4.5 4V6L7.500 10zM15.500 9.500a3.500 3.500 0 0 1 0 5M18 7a7 7 0 0 1 0 10',20,1.7)}</span>
<span style="flex: 1; position: relative; height: 4px; border-radius: 2px; background: rgba(255,255,255,.16)"><i style="position: absolute; left: 0; top: 0; bottom: 0; width: 58%; border-radius: 2px; background: {GOLD}"></i><i style="position: absolute; left: 58%; top: 50%; width: 20px; height: 20px; margin: -10px 0 0 -10px; border-radius: 50%; background: #fff; box-shadow: 0 2px 6px rgba(0,0,0,.4)"></i></span>
</div>
</div>
</sc-if>'''
EQ=lambda j,dark=False:f'<span class="eq{" eqd" if dark else ""}" style="flex: none; display: {H("st.s%d.eq"%j)}; gap: 2px; align-items: flex-end; height: 13px"><i></i><i></i><i></i></span>'
# =============== 1：レシピカード ===============
def T1():
    def card(i,r):
        rows=''.join(f'''<button onClick="{H('st.s%d.go'%j)}" aria-label="{s['n']}" style="display: flex; align-items: center; gap: 6px; height: 44px; min-width: 0; padding: 0 6px; border-radius: 10px; background: {H('st.s%d.cbg'%j)}; opacity: {H('st.s%d.op'%j)}">
<span style="flex: none; width: 19px; height: 19px; border-radius: 50%; background: {s['col']}; color: {INK}; font: 700 10.5px/19px {ZM}; text-align: center">{j+1}</span>
<span style="flex: 1; min-width: 0; font: 700 12.5px/1.3 {ZM}; color: {PINK}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{s['n']}</span>
{EQ(j,True)}
<span style="flex: none; font-size: 11px; color: {PSUB}">{s['min']}分</span>
</button>
''' for j,s in enumerate(r['steps']))
        return f'''<div class="dk" style="position: absolute; left: 50%; top: 8px; width: 312px; height: 396px; margin-left: -156px; border-radius: 22px; overflow: hidden; background: {PAPER}; color: {PINK}; box-shadow: 0 14px 30px rgba(0,0,0,.45); display: flex; flex-direction: column; {TF(i)}">
<img alt="" src="{B('oc%d'%i)}" style="flex: none; width: 100%; height: 112px; object-fit: cover">
<div style="flex: 1; display: flex; flex-direction: column; padding: 12px 12px 10px">
<div style="display: flex; align-items: baseline; gap: 8px; padding: 0 4px"><span style="flex: none; font: 700 11.5px/1 {ZM}; letter-spacing: .08em; color: {PSUB}">{r['no']}</span><b style="flex: 1; min-width: 0; font: 700 19px/1.35 {ZM}">{r['name']}</b></div>
<div style="display: flex; align-items: center; gap: 8px; margin: 5px 4px 0; font-size: 11.5px; line-height: 1.3; color: {PSUB}"><span>できあがりまで 約{r['mins']}分</span>{LOCKP(i,True)}</div>
<div style="display: flex; align-items: center; gap: 8px; margin: 10px 4px 4px"><span style="font: 700 11px/1 {ZM}; letter-spacing: .12em; color: {PSUB}">材料と順番</span><i style="flex: 1; height: 1px; background: rgba(58,49,40,.2)"></i><span style="font-size: 10.5px; line-height: 1; color: {PSUB}">{len(r['steps'])}つの音</span></div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 4px; align-content: start; min-height: 132px">
{rows}</div>
<div style="margin: auto 4px 0; padding-top: 9px; border-top: 1px dashed rgba(58,49,40,.28); display: flex; align-items: center; gap: 7px; font-size: 12px; line-height: 1.4; color: {PINK}">{MOON(15)}<span>しあげに、<b style="font: 700 12.5px/1.4 {ZM}">{r['base']}</b>を朝まで</span></div>
</div>
</div>
'''
    stage=f'<div style="position: relative; height: 412px; margin: 0 -16px; overflow: hidden">\n'+''.join(card(i,r) for i,r in enumerate(R3))+EDGE+'\n</div>'
    BH=56+56+44+4;PH=232;T=20+64+412+max(BH,PH)+24
    body=root(T,HEAD+'\n'+stage+'\n'+browse4(max(BH,PH))+'\n'+play4(max(BH,PH)))
    write('Theme1.dc.html',page('テーマ1 レシピカード',390,T,body,script4(POS%(326,'0.93')),CSS4));return T
# =============== 2：夜行列車のきっぷ ===============
def T2():
    train=f'<span class="mk" style="position: absolute; top: 0; left: {H("mk.x")}; width: 28px; margin-left: -14px; opacity: {H("mk.o")}; display: flex; flex-direction: column; align-items: center; pointer-events: none; z-index: 2"><span style="width: 28px; height: 14px; border-radius: 5px 7px 3px 3px; background: {GOLD}; display: flex; align-items: center; justify-content: center; gap: 3px"><i style="width: 6px; height: 5px; border-radius: 1.5px; background: {INK}"></i><i style="width: 6px; height: 5px; border-radius: 1.5px; background: {INK}"></i><i style="width: 4px; height: 5px; border-radius: 1.5px; background: {INK}"></i></span><span style="display: flex; gap: 9px; margin-top: 1px"><i style="width: 4px; height: 4px; border-radius: 50%; background: {GOLD}"></i><i style="width: 4px; height: 4px; border-radius: 50%; background: {GOLD}"></i></span></span>'
    def ticket(i,r):
        cnt=len(r['steps'])
        cols=''.join(f'''<button onClick="{H('st.s%d.go'%j)}" aria-label="{s['n']}" style="flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 7px; padding: 26px 0 7px; border-radius: 12px; background: {H('st.s%d.tbg'%j)}; opacity: {H('st.s%d.op'%j)}">
<i style="position: relative; z-index: 1; width: 14px; height: 14px; border-radius: 50%; background: {s['col']}; border: 2px solid #1f2742; box-sizing: border-box; box-shadow: {H('st.s%d.ring'%j)}"></i>
<span style="writing-mode: vertical-rl; height: 98px; font: 700 12.5px/1 {ZM}; letter-spacing: .06em; color: {TX}">{s['n']}</span>
<span style="font-size: 10.5px; line-height: 1; color: {MU}">{s['min']}分</span>
</button>
''' for j,s in enumerate(r['steps']))
        end=f'''<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 7px; padding: 26px 0 7px; color: {GOLD}">
<span style="position: relative; z-index: 1; display: grid; width: 14px; height: 14px; place-items: center; background: #1f2742; border-radius: 50%">{MOON(14)}</span>
<span style="writing-mode: vertical-rl; height: 98px; font: 700 12.5px/1 {ZM}; letter-spacing: .06em">朝まで</span>
<span style="font-size: 10.5px; line-height: 1">終点</span>
</span>'''
        half=f'calc(100% / {2*(cnt+1)})'
        return f'''<div class="dk" style="position: absolute; left: 50%; top: 8px; width: 312px; height: 336px; margin-left: -156px; border-radius: 20px; overflow: hidden; background: linear-gradient(165deg, #2a3356, #1b2240); border: 1px solid rgba(230,218,146,.5); box-sizing: border-box; box-shadow: 0 14px 30px rgba(0,0,0,.45); display: flex; flex-direction: column; {TF(i)}">
<div style="display: flex; align-items: center; justify-content: space-between; padding: 13px 16px 0"><span style="font: 700 11px/1 {ZM}; letter-spacing: .2em; color: {GOLD}">夜行　ねおち号</span><span style="font: 700 12px/1 {ZM}; letter-spacing: .08em; color: {GOLD}">{r['no']}</span></div>
<div style="display: flex; align-items: center; gap: 12px; padding: 9px 16px 13px">
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px"><b style="font: 700 19px/1.35 {ZM}">{r['name']}</b><span style="display: flex; align-items: center; gap: 7px; font-size: 11.5px; line-height: 1.3; color: #c9ccd6">{cnt}駅・約{r['mins']}分{LOCKP(i)}</span></div>
<img alt="" src="{B('oc%d'%i)}" style="flex: none; width: 68px; height: 68px; border-radius: 16px; object-fit: cover">
</div>
<div style="position: relative; height: 0; margin: 0 16px; border-top: 1.5px dashed rgba(230,218,146,.45)"><i style="position: absolute; left: -26px; top: -10px; width: 20px; height: 20px; border-radius: 50%; background: {BG}; box-shadow: inset 0 0 0 1px rgba(230,218,146,.5)"></i><i style="position: absolute; right: -26px; top: -10px; width: 20px; height: 20px; border-radius: 50%; background: {BG}; box-shadow: inset 0 0 0 1px rgba(230,218,146,.5)"></i></div>
<div style="position: relative; display: flex; margin: 6px 12px 0">
<i style="position: absolute; left: {half}; right: {half}; top: 32px; height: 2px; border-radius: 1px; background: rgba(255,255,255,.28)"></i>
{train}
{cols}{end}
</div>
<div style="margin: auto 16px 12px; display: flex; align-items: center; gap: 7px; font-size: 11.5px; line-height: 1.4; color: #c9ccd6">{ICO('M4 10v4h3.5l4.5 4V6L7.500 10zM15.500 9.500a3.500 3.500 0 0 1 0 5',15,1.7)}<span>車内では朝まで、<b style="font: 700 12px/1.4 {ZM}; color: {TX}">{r['base']}</b>が流れます</span></div>
</div>
'''
    stage=f'<div style="position: relative; height: 352px; margin: 0 -16px; overflow: hidden">\n'+''.join(ticket(i,r) for i,r in enumerate(R3))+EDGE+'\n</div>'
    mid=f'<p class="bal" style="margin: 0 12px; min-height: 41px; font-size: 12.5px; line-height: 1.65; color: #c9ccd6; text-align: center">{H("R.desc")}</p>'
    PN=56+41+12+56+44;T=20+64+352+PN+24
    body=root(T,HEAD+'\n'+stage+'\n'+browse4(PN,mid)+'\n'+play4(PN))
    write('Theme2.dc.html',page('テーマ2 夜行列車のきっぷ',390,T,body,script4(POS%(326,'0.93')),CSS4));return T
# =============== 3：音のブレンドびん ===============
def T3():
    def unit(i,r):
        layers=''.join(f'<i style="flex: {s["min"]} 1 36px; background: {s["col"]}; opacity: {H("st.s%d.lop"%j)}; border-radius: 3px; transition: opacity .4s"></i>' for j,s in enumerate(r['steps']))
        labels=''.join(f'''<button onClick="{H('st.s%d.go'%j)}" aria-label="{s['n']}" style="flex: {s['min']} 1 36px; min-height: 0; display: flex; align-items: center; gap: 7px; padding: 0 8px 0 0; border-radius: 10px; background: {H('st.s%d.tbg'%j)}; opacity: {H('st.s%d.op'%j)}">
<i style="flex: none; width: 12px; height: 1.5px; background: rgba(255,255,255,.4)"></i>
<span style="flex: none; width: 18px; height: 18px; border-radius: 50%; background: {s['col']}; color: {INK}; font: 700 10.5px/18px {ZM}; text-align: center">{j+1}</span>
<span style="flex: 1; min-width: 0; font: 700 13px/1.3 {ZM}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{s['n']}</span>
{EQ(j)}
<span style="flex: none; font-size: 11px; color: {MU}">{s['min']}分</span>
</button>
''' for j,s in enumerate(r['steps']))
        return f'''<div class="dk" style="position: absolute; left: 50%; top: 6px; width: 304px; height: 326px; margin-left: -152px; {TF(i)}">
<i style="position: absolute; left: 50px; top: 0; width: 40px; height: 17px; border-radius: 5px; background: linear-gradient(#c79a6c, #a87b4f)"></i>
<i style="position: absolute; left: 46px; top: 14px; width: 48px; height: 26px; border: 2px solid rgba(255,255,255,.42); border-bottom: 0; border-radius: 8px 8px 0 0; box-sizing: border-box; background: rgba(255,255,255,.04)"></i>
<div style="position: absolute; left: 6px; top: 38px; width: 128px; height: 288px; border: 2px solid rgba(255,255,255,.42); border-radius: 30px; box-sizing: border-box; padding: 5px; background: rgba(255,255,255,.04); overflow: hidden"><div style="display: flex; flex-direction: column; gap: 2px; height: 100%; border-radius: 22px; overflow: hidden">{layers}</div></div>
<i style="position: absolute; left: 20px; top: 62px; width: 7px; height: 150px; border-radius: 4px; background: rgba(255,255,255,.3)"></i>
<span style="position: absolute; left: 70px; top: 163px; transform: translate(-50%, -50%) rotate(-6deg); padding: 6px 10px 5px; border-radius: 6px; background: {PAPER}; color: {PINK}; font: 700 12px/1 {ZM}; letter-spacing: .06em; box-shadow: 0 3px 8px rgba(0,0,0,.3)">{r['no']}</span>
<div class="fd" style="position: absolute; left: 140px; top: 45px; width: 164px; height: 274px; display: flex; flex-direction: column; gap: 2px; opacity: {H('p.o%d.lab'%i)}">
{labels}</div>
</div>
'''
    stage=f'<div style="position: relative; height: 338px; margin: 0 -16px; overflow: hidden">\n'+''.join(unit(i,r) for i,r in enumerate(R3))+EDGE+'\n</div>'
    mid=f'''<h1 style="margin: 0; font: 700 21px/1.35 {ZM}; text-align: center">{H('R.name')}</h1>
<p class="bal" style="margin: 5px 12px 0; min-height: 41px; font-size: 12.5px; line-height: 1.65; color: #c9ccd6; text-align: center">{H('R.desc')}</p>
<div style="display: flex; align-items: center; justify-content: center; gap: 7px; margin-top: 8px; font-size: 12px; line-height: 1.5; color: {GOLD}">{MOON(15)}<span>{H('R.meta')}（{H('R.base')}）</span></div>'''
    PN=56+29+46+30+14+56+44;T=20+64+338+PN+24
    body=root(T,HEAD+'\n'+stage+'\n'+browse4(PN,mid)+'\n'+play4(PN,title=True))
    write('Theme3.dc.html',page('テーマ3 音のブレンドびん',390,T,body,script4(POS%(318,'0.9')),CSS4));return T
if __name__=='__main__':
    hs=[T1(),T2(),T3()];print(hs)
    P=os.path.join(OUT,'canvas.json');c=json.load(open(P))
    if not any(x['id']=='p4' for x in c['pages']):c['pages'].append({"id":"p4","name":"4回目 テーマのある公式レシピ"})
    c['launch']={"view":"canvas","page":"p4"}
    for k,(f,t,h) in enumerate(zip(['Theme1.dc.html','Theme2.dc.html','Theme3.dc.html'],['テーマ1 レシピカード','テーマ2 夜行列車のきっぷ','テーマ3 音のブレンドびん'],hs)):
        c['boards'][f]={"x":k*470,"y":0,"w":390,"h":h,"title":t,"page":"p4","is_interactive":True}
        if f not in c['order']:c['order'].append(f)
    c['notes']['t4k']={"x":0,"y":-240,"text":"レコード以外のテーマで、公式レシピ（3案）","kind":"title1","maxW":1330,"page":"p4"}
    json.dump(c,open(P,'w'),ensure_ascii=False,indent=0)
