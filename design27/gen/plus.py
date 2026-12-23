# レシピに足せるもの（提案）4つ。どれもサーバーなし（このiPhoneの中だけ）で動く前提
#  1 おまかせ：3つ答えると、きまりに沿って音をならべる　2 こんだて：曜日ごとに流すレシピを決めておく
#  3 ひな形：型の空いているところに音を入れるだけ　　　4 月のきろく：流した夜の数だけ、レシピの月が満ちる
from recipe import *
PH={'Plus1.dc.html':984,'Plus2.dc.html':696,'Plus3.dc.html':960,'Plus4.dc.html':1172}
def seg3(third):
    out='<div style="display: flex; gap: 4px; margin-bottom: 22px">\n'
    for i,l in enumerate(['公式レシピ','マイレシピ',third]):
        a=i==2
        out+=f'<span style="position: relative; flex: 1; height: 46px; border-radius: 23px; display: grid; place-items: center; font: 700 13.5px/1 {ZM}; background: {GOLD if a else "transparent"}; color: {INK if a else MU}">{l}'+(f'<i style="position: absolute; left: 50%; bottom: -5px; width: 12px; height: 12px; margin-left: -6px; border-radius: 2px; background: {GOLD}; transform: rotate(45deg)"></i>' if a else '')+'</span>\n'
    return out+'</div>'
def head(t,s):
    return f'<h1 style="margin: 0; font: 700 21px/1.4 {ZM}">{t}</h1>\n<p style="margin: 5px 0 20px; font-size: 12.5px; line-height: 1.7; color: {MU}">{s}</p>'
NOTE=lambda t:f'<p style="margin: 14px 0 0; font-size: 11.5px; line-height: 1.7; color: {MU}">{t}</p>'
STATIC='class Component extends DCLogic {\n  renderVals() { return {}; }\n}'
def toggle(on=True):
    return f'<span style="flex: none; position: relative; width: 46px; height: 28px; border-radius: 14px; background: {GOLD if on else "rgba(255,255,255,.16)"}"><i style="position: absolute; top: 3px; {"right" if on else "left"}: 3px; width: 22px; height: 22px; border-radius: 50%; background: {INK if on else "#dfe1e8"}"></i></span>'
# ================= 提案1：おまかせ =================
def P1():
    def q(no,label,lst,flex,n):
        return f'''<div style="display: flex; flex-direction: column; gap: 9px">
<div style="display: flex; align-items: center; gap: 8px"><span style="width: 22px; height: 22px; border-radius: 50%; background: rgba(230,218,146,.16); color: {GOLD}; font: 700 12px/22px {ZM}; text-align: center">{no}</span><b style="font: 700 14.5px/1.4 {ZM}">{label}</b></div>
<div style="display: flex; flex-wrap: wrap; gap: 8px">
<sc-for list="{H(lst)}" as="c" hint-placeholder-count="{n}">
<button onClick="{H('c.pick')}" style="flex: {flex}; height: 44px; padding: 0 16px; border-radius: 22px; box-sizing: border-box; text-align: center; white-space: nowrap; font: 700 13.5px/1 {ZM}; background: {H('c.bg')}; color: {H('c.fg')}; border: 1px solid {H('c.bd')}">{H('c.n')}</button>
</sc-for>
</div>
</div>'''
    res=f'''<div style="margin-top: 22px; border-radius: 26px; padding: 18px 16px 16px; background: {CARD}; border: 1px solid rgba(230,218,146,.4); display: flex; flex-direction: column">
<span style="font: 700 11.5px/1.3 {ZM}; letter-spacing: .1em; color: {GOLD}">今夜のおまかせ</span>
<b style="margin-top: 6px; font: 700 21px/1.35 {ZM}">{H('name')}</b>
<span style="margin-top: 4px; font-size: 12px; color: {MU}">{H('meta')}</span>
<span style="display: flex; gap: 2px; align-items: center; margin: 14px 0 8px">
<sc-for list="{H('steps')}" as="s" hint-placeholder-count="4">
<i style="flex: {H('s.min')} 1 0; height: 10px; border-radius: 5px; background: {H('s.col')}"></i>
</sc-for>
<i style="flex: 0 0 24px; height: 10px; border-radius: 5px; background: linear-gradient(90deg, rgba(230,218,146,.6), rgba(230,218,146,0))"></i>
</span>
<sc-for list="{H('steps')}" as="s" hint-placeholder-count="4">
<div style="display: flex; align-items: center; gap: 10px; height: 36px">
<span style="flex: none; width: 20px; height: 20px; border-radius: 50%; background: {H('s.col')}; color: {INK}; font: 700 11px/20px {ZM}; text-align: center">{H('s.no')}</span>
<span style="flex: 1; font-size: 14px">{H('s.n')}</span>
<span style="flex: none; font-size: 12.5px; color: {MU}">{H('s.t')}</span>
</div>
</sc-for>
<div style="display: flex; align-items: center; gap: 7px; margin-top: 6px; font-size: 12px; line-height: 1.5; color: {GOLD}">{MOON(15)}<span>おわったあとは、{H('base')}が朝まで</span></div>
<div style="display: flex; gap: 10px; margin-top: 16px">
<button style="flex: 1.3; height: 50px; border-radius: 25px; background: {GOLD}; color: {INK}; display: flex; align-items: center; justify-content: center; gap: 6px; font: 700 15px/1 {ZM}">{PLAY(20,INK)}これを流す</button>
<button style="flex: 1; height: 50px; border-radius: 25px; border: 1px solid rgba(255,255,255,.24); box-sizing: border-box; text-align: center; font: 700 13.5px/1 {ZM}">レシピ帳に保存</button>
</div>
</div>
<button onClick="{H('again')}" style="height: 48px; text-align: center; font: 700 13.5px/1 {ZM}; color: {GOLD}">べつの組み合わせにする</button>'''
    body=root(PH['Plus1.dc.html'],seg3('おまかせ')+'\n'+head('3つ答えるだけで、今夜の1本','えらんだ答えから、アプリが音をならべます。')+f'\n<div style="display: flex; flex-direction: column; gap: 18px">\n{q(1,"いまの気分は？","q1","0 1 auto",4)}\n{q(2,"長さは？","q2","1 1 0",3)}\n{q(3,"好きな音は？","q3","1 1 auto",4)}\n</div>\n{res}')
    js='''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { m: 'sleep', l: 30, s: 'rain', v: 0 }; }
  renderVals() {
    const M = [['sleep', '早く眠りたい', 'すとんと眠る', 'ブラウンノイズ', '#7fa8f0'], ['relax', 'ほっとしたい', 'ほっとする', '葉ずれ', '#8fd6b0'],
      ['think', '考えごとが止まらない', '頭をからっぽにする', 'ピンクノイズ', '#9fb4d8'], ['lonely', 'さみしい', 'ひとりじゃない', '寝息', '#f2a7b8']];
    const S = [['rain', '雨', '雨の夜', '屋根に落ちる雨', ['小雨', '窓に当たる雨', '遠雷', '軒先の水滴'], ['#6fa6cf', '#7a8fd6', '#7a72c9', '#7fb0bf']],
      ['fire', '火', '火のそば', '焚き火のパチパチ', ['暖炉', '薪ストーブ', '森林', '虫'], ['#f0a457', '#e58a5c', '#46b26a', '#9bb33c']],
      ['water', '水', '水べ', '川のせせらぎ', ['水を注ぐ', '水滴', '湖', '穏やかな波打ち'], ['#86c8d8', '#62a9d8', '#5fb7b0', '#7fa8f0']],
      ['whisper', 'ささやき', 'ささやき', '小雨（静か）', ['とろ〜ん', 'すやすや', 'ふかふか', 'むにゃむにゃ'], ['#ff8fb3', '#d9a3c7', '#e5ad85', '#c8b6f2']]];
    const L = [[15, [4, 5, 6]], [30, [6, 8, 8, 8]], [45, [7, 9, 9, 10, 10]]];
    const st = this.state, on = { bg: '#e6da92', fg: '#1c2230', bd: '#e6da92' }, off = { bg: 'rgba(255,255,255,.05)', fg: '#f2f1f4', bd: 'rgba(255,255,255,.16)' };
    const chip = (key, val, n) => Object.assign({ n, pick: () => this.setState({ [key]: val, v: 0 }) }, st[key] === val ? on : off);
    const m = M.find((x) => x[0] === st.m), s = S.find((x) => x[0] === st.s), mins = L.find((x) => x[0] === st.l)[1];
    const steps = mins.map((min, i) => {
      const last = i === mins.length - 1, j = (i + st.v) % 4;
      return { no: i + 1, n: last ? m[3] : s[4][j], col: last ? m[4] : s[5][j], min, t: min + '分' };
    });
    return {
      q1: M.map((x) => chip('m', x[0], x[1])), q2: L.map((x) => chip('l', x[0], x[0] + '分')), q3: S.map((x) => chip('s', x[0], x[1])),
      name: m[2] + s[2], meta: steps.length + 'つの音・約' + st.l + '分・朝まで', steps, base: s[3],
      again: () => this.setState({ v: st.v + 1 })
    };
  }
}'''
    write('Plus1.dc.html',page('提案1 おまかせ',390,PH['Plus1.dc.html'],body,js))
# ================= 提案2：こんだて =================
def P2():
    # 2026年12月21日（月）〜27日（日）。きょうは23日（水）
    days=[('月',21,O[1],B('oc1'),'公式 №02'),('火',22,MY[1],MY[1]['cv'],'マイレシピ'),('水',23,O[0],B('oc0'),'公式 №01'),('木',24,O[3],B('oc3'),'公式 №04'),
          ('金',25,MY[0],MY[0]['cv'],'マイレシピ'),('土',26,None,None,None),('日',27,O[2],B('oc2'),'公式 №03')]
    T=2
    def card(i,w,n,r,img,src):
        lab='今夜のレシピ' if i==T else f'{w}曜日のレシピ'
        top=f'<div style="display: flex; align-items: center; gap: 8px"><span style="flex: 1; font: 700 11.5px/1.3 {ZM}; letter-spacing: .08em; color: {GOLD}">{lab}</span>'+(f'<span style="font-size: 11.5px; color: #8fd6b0">✓ 流しました</span>' if i<T and r else '')+f'<span style="font-size: 11.5px; color: {MU}">12月{n}日</span></div>'
        if not r:
            return f'''<div style="border-radius: 24px; padding: 16px; border: 1.5px dashed rgba(255,255,255,.24); display: flex; flex-direction: column; gap: 12px">
{top}
<div style="display: flex; flex-direction: column; gap: 4px; min-height: 106px; justify-content: center"><b style="font: 700 18px/1.4 {ZM}">まだ決めていません</b><span class="ka" style="font-size: 12px; line-height: 1.6; color: {MU}">決めない日は、いつもどおり自分でえらびます。</span></div>
<button style="height: 50px; border-radius: 25px; border: 1px solid rgba(230,218,146,.6); box-sizing: border-box; color: {GOLD}; display: flex; align-items: center; justify-content: center; gap: 6px; font: 700 14.5px/1 {ZM}">{PLUS(18)}レシピを決める</button>
</div>'''
        mins=r['mins'];tail=bool(r.get('base'))
        if i==T:btn=f'<button style="flex: 1.6; height: 50px; border-radius: 25px; background: {GOLD}; color: {INK}; display: flex; align-items: center; justify-content: center; gap: 6px; font: 700 15px/1 {ZM}">{PLAY(20,INK)}今夜流す</button><button style="flex: 1; height: 50px; border-radius: 25px; border: 1px solid rgba(255,255,255,.24); box-sizing: border-box; text-align: center; font: 700 14px/1 {ZM}">変える</button>'
        elif i<T:btn=f'<button style="flex: 1; height: 50px; border-radius: 25px; border: 1px solid rgba(255,255,255,.24); box-sizing: border-box; text-align: center; font: 700 14px/1 {ZM}">もう一度流す</button>'
        else:btn=f'<button style="flex: 1; height: 50px; border-radius: 25px; border: 1px solid rgba(255,255,255,.24); box-sizing: border-box; text-align: center; font: 700 14px/1 {ZM}">この日のレシピを変える</button>'
        return f'''<div style="border-radius: 24px; padding: 16px; background: {CARD}; border: 1px solid {"rgba(230,218,146,.4)" if i==T else "rgba(255,255,255,.08)"}; display: flex; flex-direction: column; gap: 12px">
{top}
<div style="display: flex; align-items: center; gap: 14px">
<img alt="" src="{img}" style="flex: none; width: 84px; height: 84px; border-radius: 20px; object-fit: cover">
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px">
<span style="display: flex">{SUBPILL(src)}</span>
<b style="font: 700 18px/1.35 {ZM}">{r['name']}</b>
<span style="font-size: 12px; color: {MU}">{len(r['steps'])}つの音・約{mins}分{'・朝まで' if tail else ''}</span>
</div>
</div>
{strip(r['steps'],tail,10)}
<div style="display: flex; gap: 10px">{btn}</div>
</div>'''
    cards='\n'.join(f'<sc-if value="{H("is.d%d"%i)}" hint-placeholder-val="{H("true" if i==T else "false")}">\n{card(i,w,n,r,img,src)}\n</sc-if>' for i,(w,n,r,img,src) in enumerate(days))
    week=f'''<div style="display: flex; gap: 5px; margin-bottom: 14px">
<sc-for list="{H('days')}" as="d" hint-placeholder-count="7">
<button onClick="{H('d.pick')}" style="flex: 1; height: 76px; border-radius: 18px; background: {H('d.bg')}; border: 1px solid {H('d.bd')}; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px">
<span style="font-size: 11px; line-height: 1; color: {H('d.sub')}">{H('d.w')}</span>
<b style="font: 700 17px/1 {ZM}; color: {H('d.fg')}">{H('d.n')}</b>
<i style="width: 7px; height: 7px; border-radius: 50%; background: {H('d.dot')}; box-shadow: inset 0 0 0 1px {H('d.ring')}"></i>
</button>
</sc-for>
</div>'''
    row=lambda icon,t,s,on,last=False:f'<div style="display: flex; align-items: center; gap: 12px; min-height: 64px; padding: 8px 0; box-sizing: border-box{"" if last else "; border-bottom: 1px solid rgba(255,255,255,.08)"}"><span style="flex: none; color: {GOLD}; display: grid"><svg width="20" height="20" viewBox="0 0 24 24" {SV}><path d="{icon}"></path></svg></span><span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px"><b style="font: 700 14px/1.4 {ZM}">{t}</b><span style="font-size: 11.5px; line-height: 1.5; color: {MU}">{s}</span></span>{toggle(on)}</div>'
    sets=f'''<div style="margin-top: 14px; border-radius: 22px; padding: 2px 16px; background: {CARD}; border: 1px solid rgba(255,255,255,.07)">
{row('M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15zM10 20.5a2.2 2.2 0 0 0 4 0','寝る前にお知らせ','毎晩 22:30 に「今夜は ヘッドスパで寝落ち」',True)}
{row('M17 3l3 3-3 3M4 11V9a3 3 0 0 1 3-3h13M7 21l-3-3 3-3M20 13v2a3 3 0 0 1-3 3H4','毎週くりかえす','来週も同じこんだてにする',True,True)}
</div>'''
    body=root(PH['Plus2.dc.html'],seg3('こんだて')+'\n'+head('今週のこんだて','曜日ごとに、流すレシピを決めておけます。')+'\n'+week+'\n'+cards+'\n'+sets+'\n'+NOTE('お知らせも記録も、このiPhoneの中だけで動きます。'))
    W=json.dumps([[w,n,(r['steps'][0]['col'] if r else '')] for w,n,r,_,_ in days],ensure_ascii=False)
    js='''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { d: '''+str(T)+''' }; }
  renderVals() {
    const W = '''+W+''';
    const d = this.state.d, is = {};
    const days = W.map((x, i) => {
      const on = i === d, today = i === '''+str(T)+''';
      is['d' + i] = on;
      return { w: x[0], n: x[1], dot: !x[2] ? 'transparent' : on ? '#1c2230' : x[2], ring: x[2] ? 'transparent' : on ? '#1c2230' : 'rgba(255,255,255,.34)',
        bg: on ? '#e6da92' : '#1f2433', fg: on ? '#1c2230' : '#f2f1f4', sub: on ? '#1c2230' : '#a8a9b1',
        bd: on ? '#e6da92' : today ? 'rgba(230,218,146,.75)' : 'rgba(255,255,255,.08)', pick: () => this.setState({ d: i }) };
    });
    return { days, is };
  }
}'''
    write('Plus2.dc.html',page('提案2 こんだて',390,PH['Plus2.dc.html'],body,js))
# ================= 提案3：ひな形からつくる =================
def P3():
    # (名前, 長さの説明, ひとこと, [(役わり, 分, ヒント)], ベースあり, 入れてある例, 次におすすめ)
    TP=[('3ステップで寝落ち','約30分・朝まで','みちびく → ひたる → しずめる。迷ったら、この形。',[('みちびく音',5,'気持ちを切りかえる、動きのある音'),('ひたる音',15,'いちばん好きな音を、長めに'),('しずめる音',10,'静かで、変化の少ない音')],True,O[0]['steps'][0],['屋根に落ちる雨','暖炉','海の波']),
        ('20分の仮眠','約20分・自動で止まる','寝すぎない長さ。<br>さいごは少し明るい音で、そっと起こします。',[('入る音',3,'横になる合図の音'),('眠る音',15,'一定で、じゃまにならない音'),('目ざめの音',2,'少し明るい音')],False,O[7]['steps'][0],['ブラウンノイズ','小雨','電車の中']),
        ('ASMRフルコース','約35分・朝まで','あいさつから、しあげまで。<br>お店のコースのように流れます。',[('あいさつ',3,'はじまりの合図'),('ふれる音',10,'髪や肌にふれる音'),('耳もとの音',12,'耳のすぐ近くで鳴る音'),('しあげ',10,'やさしく終わる音')],True,O[4]['steps'][0],['頭をなでる','ヘアブラシ','タオルドライ'])]
    BR=['3ステップで<br>寝落ち','20分の<br>仮眠','ASMR<br>フルコース']
    def skel(slots,ex,base,h=8,labels=False):
        segs=''.join(f'<i style="flex: {m} 1 0; height: {h}px; border-radius: {h//2}px; box-sizing: border-box; {"background: "+mix(ex["col"],CARD,.8) if j==0 and ex else "border: 1.5px dashed rgba(255,255,255,.34)"}"></i>' for j,(_,m,_) in enumerate(slots))
        t=f'<i style="flex: 0 0 22px; height: {h}px; border-radius: {h//2}px; background: linear-gradient(90deg, rgba(230,218,146,.6), rgba(230,218,146,0))"></i>' if base else ''
        return f'<span style="display: flex; gap: 3px; align-items: center">{segs}{t}</span>'
    pick=''.join(f'''<button onClick="{H('tp.t%d.go'%i)}" style="flex: 1; min-width: 0; height: 104px; padding: 12px 10px; border-radius: 18px; box-sizing: border-box; background: {H('tp.t%d.bg'%i)}; border: 1.5px solid {H('tp.t%d.bd'%i)}; display: flex; flex-direction: column; gap: 6px">
<b style="font: 700 13.5px/1.4 {ZM}; min-height: 38px">{BR[i]}</b>
<span style="font-size: 11px; line-height: 1.3; color: {MU}">{l.split('・')[0]}</span>
<span style="margin-top: auto">{skel(sl,None,b,6)}</span>
</button>
''' for i,(n,l,d,sl,b,ex,rec) in enumerate(TP))
    def slot(j,role,m,hint,ex=None):
        right=(f'<span style="flex: none; height: 44px; padding: 0 14px 0 11px; border-radius: 22px; box-sizing: border-box; display: flex; align-items: center; gap: 7px; background: {mix(ex["col"],CARD,.22)}; border: 1px solid {mix(ex["col"],CARD,.5)}; font: 700 13px/1 {ZM}"><span style="color: {mix(ex["col"],"#ffffff",.7)}; display: grid">{ic(ex["ico"],18)}</span>{ex["n"]}</span>' if ex else
               f'<button style="flex: none; height: 44px; padding: 0 14px 0 11px; border-radius: 22px; box-sizing: border-box; display: flex; align-items: center; gap: 5px; border: 1.5px dashed rgba(230,218,146,.6); color: {GOLD}; font: 700 13px/1 {ZM}">{PLUS(16)}えらぶ</button>')
        num=(f'<span style="flex: none; width: 24px; height: 24px; border-radius: 50%; background: {mix(ex["col"],CARD,.8)}; color: {INK}; font: 700 12px/24px {ZM}; text-align: center">{j}</span>' if ex else
             f'<span style="flex: none; width: 24px; height: 24px; display: grid; place-items: center; color: {GOLD}">{MOON(18)}</span>' if j=='〆' else
             f'<span style="flex: none; width: 24px; height: 24px; border-radius: 50%; box-sizing: border-box; border: 1.5px dashed rgba(255,255,255,.4); color: #dfe1e8; font: 700 12px/21px {ZM}; text-align: center">{j}</span>')
        return f'''<div style="display: flex; align-items: center; gap: 12px; min-height: 66px; padding: 9px 0; box-sizing: border-box; border-top: 1px solid rgba(255,255,255,.08)">
{num}
<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px">
<span style="display: flex; align-items: center; gap: 7px"><b style="font: 700 14.5px/1.35 {ZM}">{role}</b>{SUBPILL(m)}</span>
<span class="ka" style="font-size: 11.5px; line-height: 1.45; color: {MU}">{hint}</span>
</span>
{right}
</div>
'''
    def detail(i,n,l,d,sl,b,ex,rec):
        rows=''.join(slot(j+1,r,f'{m}分',h,ex if j==0 else None) for j,(r,m,h) in enumerate(sl))
        rows+=(slot('〆','ベースの音','朝まで','コースのあとに残る、静かな音') if b else f'<div style="display: flex; align-items: center; gap: 12px; min-height: 66px; padding: 9px 0; box-sizing: border-box; border-top: 1px solid rgba(255,255,255,.08)"><span style="flex: none; width: 24px; display: grid; place-items: center; color: {GOLD}">{MOON(18)}</span><span style="flex: 1; font-size: 12.5px; line-height: 1.6; color: #c9ccd6">20分たったら、自動で止まります。<br>ベースの音は入れません。</span></div>')
        left=len(sl)+(1 if b else 0)-1
        chips=''.join(f'<button style="flex: none; height: 44px; padding: 0 15px; border-radius: 22px; box-sizing: border-box; border: 1px solid rgba(255,255,255,.18); font: 700 13px/1 {ZM}">{x}</button>' for x in rec)
        return f'''<sc-if value="{H('tp.t%d.on'%i)}" hint-placeholder-val="{H('true' if i==0 else 'false')}">
<div style="margin-top: 14px; border-radius: 24px; padding: 16px 16px 6px; background: {CARD}; border: 1px solid rgba(255,255,255,.08)">
<div style="display: flex; align-items: baseline; gap: 8px"><b style="flex: 1; font: 700 17px/1.4 {ZM}">{n}</b><span style="flex: none; font-size: 11.5px; color: {MU}">{l}</span></div>
<p class="bal" style="margin: 4px 0 12px; font-size: 12px; line-height: 1.65; color: #c9ccd6">{d}</p>
{skel(sl,ex,b,10)}
<div style="margin-top: 12px">
{rows}</div>
</div>
<div style="margin-top: 16px; font: 700 12.5px/1.4 {ZM}; color: {GOLD}">「{sl[1][0]}」におすすめ</div>
<div class="hs" style="display: flex; gap: 8px; margin: 9px -16px 0; padding: 0 16px">{chips}</div>
<button style="margin-top: 20px; width: 100%; height: 54px; border-radius: 27px; background: rgba(230,218,146,.28); color: rgba(255,255,255,.62); text-align: center; font: 700 15px/1 {ZM}">あと{left}つえらぶと、保存できます</button>
</sc-if>
'''
    top=f'''<div style="display: flex; align-items: center; gap: 4px; margin: -4px 0 12px -10px"><button aria-label="マイレシピにもどる" style="width: 44px; height: 44px; display: grid; place-items: center">{ARW(-1,22)}</button><span style="font-size: 13px; color: {MU}">マイレシピ</span></div>
{head('新しいレシピ','ひな形をえらんで、空いているところに音を入れるだけ。')}
<div style="display: flex; gap: 8px">
{pick}</div>'''
    body=root(PH['Plus3.dc.html'],top+'\n'+''.join(detail(i,*t) for i,t in enumerate(TP))+f'<button style="height: 48px; text-align: center; font: 700 13.5px/1 {ZM}; color: {GOLD}">ひな形を使わず、白紙からつくる</button>')
    js='''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { t: 0 }; }
  renderVals() {
    const tp = {};
    [0, 1, 2].forEach((i) => {
      const on = this.state.t === i;
      tp['t' + i] = { on, bg: on ? 'rgba(230,218,146,.12)' : '#1f2433', bd: on ? '#e6da92' : 'rgba(255,255,255,.08)', go: () => this.setState({ t: i }) };
    });
    return { tp };
  }
}'''
    write('Plus3.dc.html',page('提案3 ひな形からつくる',390,PH['Plus3.dc.html'],body,js))
# ================= 提案4：月が満ちるレシピ帳 =================
def moon(size,ph,glow=False):
    # ph: 0 新月 / 1 三日月 / 2 上弦の月 / 3 十三夜 / 4 満月
    base='<circle cx="12" cy="12" r="10" fill="rgba(255,255,255,.07)" stroke="rgba(230,218,146,.5)" stroke-width="1"></circle>'
    if ph==0:lit=''
    elif ph==4:lit=f'<circle cx="12" cy="12" r="10" fill="{GOLD}"></circle>'
    else:
        rx,sw={1:(6.5,0),2:(0.01,0),3:(5.5,1)}[ph]
        lit=f'<path d="M12 2A10 10 0 0 1 12 22A{rx} 10 0 0 {sw} 12 2z" fill="{GOLD}"></path>'
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true" style="flex: none; overflow: visible{"; filter: drop-shadow(0 0 14px rgba(230,218,146,.45))" if glow else ""}">{base}{lit}</svg>'
def P4():
    ST=[(0,'新月'),(1,'三日月'),(3,'上弦の月'),(7,'十三夜'),(15,'満月')]
    def stage(n):
        k=max(i for i,(t,_) in enumerate(ST) if n>=t)
        nxt=ST[k+1] if k<4 else None
        return k,nxt
    RS=[('ヘッドスパで寝落ち','公式 №01',16,'#f3d1ae'),('雨の夜、いつものやつ','マイレシピ',9,'#7fa8f0'),('焚き火でぼんやり','マイレシピ',4,'#8fd6b0'),('夜の図書館','公式 №04',2,'#c0bae5'),('15分だけ昼寝','マイレシピ',0,None)]
    hero=f'''<div style="border-radius: 26px; padding: 18px 16px; background: {CARD}; border: 1px solid rgba(230,218,146,.4); display: flex; align-items: center; gap: 16px">
{moon(92,3,True)}
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px">
<span style="font: 700 11.5px/1.3 {ZM}; letter-spacing: .1em; color: {GOLD}">もうすぐ満月</span>
<b style="font: 700 18px/1.35 {ZM}">雨の夜、いつものやつ</b>
<span style="font-size: 12px; color: #c9ccd6">9夜、いっしょに眠りました</span>
<span style="display: flex; align-items: center; gap: 8px; margin-top: 4px"><span style="flex: 1; height: 6px; border-radius: 3px; background: rgba(255,255,255,.12); overflow: hidden; display: flex"><i style="width: 60%; background: {GOLD}; border-radius: 3px"></i></span><span style="flex: none; font-size: 11.5px; color: {GOLD}">あと6夜</span></span>
</div>
</div>'''
    legend='<div style="display: flex; margin: 16px 0 0">'+''.join(f'<div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 6px">{moon(26,i)}<span style="font: 700 11px/1.2 {ZM}">{n}</span><span style="font-size: 11px; line-height: 1; color: {MU}">{str(t)+"夜" if t else "まだ"}</span></div>' for i,(t,n) in enumerate(ST))+'</div>'
    def rrow(name,src,n,col,last):
        k,nxt=stage(n)
        sub='満月になりました' if not nxt else ('まだ流していません' if n==0 else f'あと{nxt[0]-n}夜で{nxt[1]}')
        return f'''<div style="display: flex; align-items: center; gap: 12px; min-height: 64px; padding: 8px 0; box-sizing: border-box{'' if last else '; border-bottom: 1px solid rgba(255,255,255,.08)'}">
{moon(36,k)}
<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px">
<span style="display: flex; align-items: center; gap: 7px"><b style="font: 700 14.5px/1.35 {ZM}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{name}</b>{SUBPILL(src)}</span>
<span style="font-size: 11.5px; line-height: 1.4; color: {GOLD if not nxt else MU}">{sub if not nxt else ST[k][1]+'・'+sub}</span>
</span>
<span style="flex: none; font: 700 17px/1 {ZM}">{n}<span style="font: 500 11px/1 {NS}; color: {MU}"> 夜</span></span>
</div>
'''
    rows=''.join(rrow(*r,i==len(RS)-1) for i,r in enumerate(RS))
    # 12月のカレンダー（2026年12月1日は火曜日）。きょうは23日
    seq='HHRHFRHLRHFHRLHFR';off={3,8,12,17,20};CO={'H':RS[0][3],'R':RS[1][3],'F':RS[2][3],'L':RS[3][3]}
    it=iter(seq);night={d:(None if d in off else next(it)) for d in range(1,23)}
    cells=''
    for pos in range(35):
        date=pos  # 月曜はじまり。ます0は11月30日（月）なので空き、ます1が12月1日（火）
        if date<1 or date>31:
            cells+='<span style="height: 44px"></span>';continue
        if date<23:
            k=night[date]
            dot=f'<i style="width: 12px; height: 12px; border-radius: 50%; background: {CO[k]}"></i>' if k else '<i style="width: 12px; height: 12px; border-radius: 50%; box-sizing: border-box; border: 1.5px solid rgba(255,255,255,.22)"></i>'
            cells+=f'<span style="height: 44px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 5px"><span style="font-size: 11px; line-height: 1; color: {MU}">{date}</span>{dot}</span>'
        elif date==23:
            cells+=f'<span style="height: 44px; border-radius: 12px; box-sizing: border-box; border: 1.5px solid {GOLD}; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 5px"><span style="font: 700 11px/1 {ZM}; color: {GOLD}">{date}</span><span style="font: 700 11px/1 {ZM}; color: {GOLD}">今夜</span></span>'
        else:
            cells+=f'<span style="height: 44px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 5px"><span style="font-size: 11px; line-height: 1; color: rgba(255,255,255,.34)">{date}</span><i style="width: 12px; height: 12px"></i></span>'
    wk=''.join(f'<span style="text-align: center; font-size: 11px; line-height: 1; color: {MU}">{w}</span>' for w in '月火水木金土日')
    lg=''.join(f'<span style="display: flex; align-items: center; gap: 6px; font-size: 11.5px; line-height: 1.3; color: #c9ccd6"><i style="flex: none; width: 10px; height: 10px; border-radius: 50%; background: {c}"></i>{n} {seq.count(k)}夜</span>' for k,(n,_,_,c) in zip('HRFL',RS))
    cal=f'''<div style="border-radius: 22px; padding: 16px 12px 14px; background: {CARD}; border: 1px solid rgba(255,255,255,.07)">
<div style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); row-gap: 4px">{wk}</div>
<div style="display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); row-gap: 2px; margin-top: 8px">{cells}</div>
<div style="display: flex; flex-wrap: wrap; gap: 8px 16px; margin: 12px 4px 0">{lg}</div>
</div>'''
    sec=lambda t,r:f'<div style="display: flex; align-items: baseline; justify-content: space-between; margin: 26px 0 10px"><h2 style="margin: 0; font: 700 16px/1.4 {ZM}">{t}</h2><span style="font-size: 12px; color: {MU}">{r}</span></div>'
    body=root(PH['Plus4.dc.html'],seg3('きろく')+'\n'+head('月が満ちるレシピ帳','流した夜の数だけ、そのレシピの月が満ちていきます。')+'\n'+hero+'\n'+legend+'\n'+sec('レシピごとの月','よく流す順')+f'\n<div style="border-radius: 22px; padding: 2px 16px; background: {CARD}; border: 1px solid rgba(255,255,255,.07)">\n{rows}</div>\n'+sec('12月のねむり',f'{len(seq)}夜')+'\n'+cal)
    write('Plus4.dc.html',page('提案4 月が満ちるレシピ帳',390,PH['Plus4.dc.html'],body,STATIC,interactive=False))
if __name__=='__main__':
    P1();P2();P3();P4()
    json.dump(PH,open(os.path.join(HERE,'heights_plus.json'),'w'))
