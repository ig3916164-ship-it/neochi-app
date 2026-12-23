# レシピ画面の3つの方向（A：流れが見えるカード／B：お品書き／C：1枚ずつめくる）。公式・マイの切りかえはどれも動く
from common import *
def H(p):return '{{'+p+'}}'
O=D['of'];RC=D['rc'];KAN='一二三四五六七八九十'
SV='fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
MOON=lambda s=18:f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" {SV}><path d="M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.5z"></path></svg>'
LOCK=lambda s=16:f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" {SV}><path d="M7.5 11V8a4.5 4.5 0 0 1 9 0v3M6 11h12v9H6z"></path></svg>'
PLUS=lambda s=22:f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" {SV}><path d="M12 5v14M5 12h14"></path></svg>'
ARW=lambda d,s=20:f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" {SV}><path d="{"M15 5l-7 7 7 7" if d<0 else "M9 5l7 7-7 7"}"></path></svg>'
def st(src,idx,mins=None):
    s=dict(src['steps'][idx])
    if mins:s['min']=mins
    return s
MY=[dict(name='雨の夜、いつものやつ',use='寝落ち',cv=B('rain2'),steps=O[1]['steps'],base=O[1]['base'],desc='屋根の雨に、遠い雷と暖炉。いちばんよく眠れる、いつもの組み合わせ。'),
    dict(name='焚き火でぼんやり',use='リラックス',cv=B('forest2'),steps=O[2]['steps'],base=O[2]['base'],desc='森の焚き火のそばで、虫とカエルの声をききながら。'),
    dict(name='15分だけ昼寝',use='仮眠',cv=B('home2'),steps=[st(O[7],0,2),st(O[7],1,5),st(O[7],3,8)],base=None,desc='布団に入って、寝息をきいて、15分で終わる昼寝用。'),
    dict(name='水の音で読書',use='読書',cv=B('relax2'),steps=D['prep'][0]['steps'],base='川のせせらぎ',desc='注ぐ、したたる、湖。本を読む夜の、水の音だけのコース。')]
for r in MY:r['mins']=sum(s['min'] for s in r['steps'])
no=lambda i:'№%02d'%(i+1)
def strip(steps,tail=True,h=8):
    segs=''.join(f'<i style="flex: {s["min"]} 1 0; height: {h}px; border-radius: 4px; background: {mix(s["col"],CARD,.8)}"></i>' for s in steps)
    t=f'<i style="flex: 0 0 24px; height: {h}px; border-radius: 4px; background: linear-gradient(90deg, rgba(230,218,146,.6), rgba(230,218,146,0))"></i>' if tail else ''
    return f'<span style="display: flex; gap: 2px; align-items: center">{segs}{t}</span>'
def bar(steps,tail=True,h=44):
    segs=''.join(f'<span style="flex: {s["min"]} 1 0; min-width: 0; height: {h}px; border-radius: 13px; background: {mix(s["col"],CARD,.26)}; border: 1px solid {mix(s["col"],CARD,.55)}; box-sizing: border-box; color: {mix(s["col"],"#ffffff",.7)}; display: grid; place-items: center">{ic(s["ico"],20)}</span>' for s in steps)
    t=f'<span style="flex: 0 0 44px; height: {h}px; border-radius: 13px; background: linear-gradient(90deg, rgba(230,218,146,.3), rgba(230,218,146,.03)); color: {GOLD}; display: grid; place-items: center">{MOON()}</span>' if tail else ''
    return f'<div style="display: flex; gap: 3px">{segs}{t}</div>'
def seg(tabs):
    out='<div style="display: flex; gap: 6px; margin-bottom: 22px">\n'
    for k,lab in tabs:
        out+=f'<button onClick="{H("tab."+k+".go")}" style="position: relative; flex: 1; height: 46px; border-radius: 23px; text-align: center; font: 700 14px/1 {ZM}; background: {H("tab."+k+".bg")}; color: {H("tab."+k+".fg")}">{lab}<i style="position: absolute; left: 50%; bottom: -5px; width: 12px; height: 12px; margin-left: -6px; border-radius: 2px; background: {GOLD}; transform: rotate(45deg); opacity: {H("tab."+k+".on")}"></i></button>\n'
    return out+'</div>'
def root(h,inner):
    return f'<div class="rt" style="width: 390px; height: {h}px; box-sizing: border-box; padding: 20px 16px 24px; background: {BG}; color: {TX}; font-family: {NS}; display: flex; flex-direction: column; overflow: hidden">\n{inner}\n</div>'
def tabs_if(o_html,m_html):
    return f'<sc-if value="{H("isO")}" hint-placeholder-val="{H("true")}">\n{o_html}\n</sc-if>\n<sc-if value="{H("isM")}" hint-placeholder-val="{H("false")}">\n{m_html}\n</sc-if>'
TABJS='''const t = this.state.tab, tab = {};
    ['o', 'm'].forEach((k) => {
      const on = t === k;
      tab[k] = { bg: on ? '#e6da92' : 'transparent', fg: on ? '#1c2230' : '#a8a9b1', on: on ? 1 : 0, go: () => this.setState({ tab: k }) };
    });'''
SCRIPT_TAB='''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { tab: 'o' }; }
  renderVals() {
    '''+TABJS+'''
    return { tab, isO: t === 'o', isM: t === 'm' };
  }
}'''
PLAYC=lambda col=GOLD:f'<span style="flex: none; width: 42px; height: 42px; border-radius: 50%; border: 1.5px solid {col}; box-sizing: border-box; display: grid; place-items: center">{PLAY(18,col)}</span>'
LOCKC=f'<span style="flex: none; width: 42px; height: 42px; border-radius: 50%; border: 1.5px solid rgba(255,255,255,.2); box-sizing: border-box; color: #c9ccd6; display: grid; place-items: center">{LOCK()}</span>'
PILL=lambda t:f'<span style="flex: none; font: 700 10.5px/1 {ZM}; color: {GOLD}; border: 1px solid rgba(230,218,146,.5); border-radius: 999px; padding: 4px 8px">{t}</span>'
SUBPILL=lambda t:f'<span style="flex: none; font-size: 10.5px; line-height: 1; color: #c9ccd6; background: rgba(255,255,255,.09); border-radius: 999px; padding: 4px 8px">{t}</span>'
# =============== A：流れが見えるカード ===============
def rowA(thumb,label,title,steps,tail,meta,right):
    return f'''<button style="display: flex; align-items: center; gap: 12px; width: 100%; padding: 12px; border-radius: 20px; background: {CARD}; border: 1px solid rgba(255,255,255,.07); box-sizing: border-box">
<img alt="" src="{thumb}" style="flex: none; width: 70px; height: 70px; border-radius: 16px; object-fit: cover">
<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px">
<span style="display: flex; align-items: center; gap: 6px">{label}</span>
<b style="font: 700 15.5px/1.35 {ZM}">{title}</b>
{strip(steps,tail)}
<span style="font-size: 11.5px; line-height: 1.3; color: {MU}">{meta}</span>
</span>
{right}
</button>
'''
def A():
    h=O[0]
    hero=f'''<div style="border-radius: 26px; padding: 16px; background: {CARD}; border: 1px solid rgba(255,255,255,.08); display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; gap: 14px; align-items: center">
<img alt="" src="{B('oc0')}" style="flex: none; width: 96px; height: 96px; border-radius: 22px; object-fit: cover">
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px">
<span style="font: 700 11.5px/1.3 {ZM}; letter-spacing: .08em; color: {GOLD}">今夜のおすすめ</span>
<b style="font: 700 20px/1.35 {ZM}">{h['name']}</b>
<span style="font-size: 12px; color: {MU}">{len(h['steps'])}つの音・約{h['mins']}分・朝まで</span>
</div>
</div>
<p style="margin: 0; font-size: 12.5px; line-height: 1.75; color: #c9ccd6">{h['desc']}</p>
<div style="display: flex; flex-direction: column; gap: 7px">
{bar(h['steps'])}
<div style="display: flex; justify-content: space-between; font-size: 11px; line-height: 1.4; color: {MU}"><span>はじめ</span><span>{h['mins']}分 → あとは{h['base']}が朝まで</span></div>
</div>
<div style="display: flex; gap: 10px">
<button style="flex: 1.6; height: 50px; border-radius: 25px; background: {GOLD}; color: {INK}; display: flex; align-items: center; justify-content: center; gap: 6px; font: 700 15px/1 {ZM}">{PLAY(20,INK)}今夜流す</button>
<button style="flex: 1; height: 50px; border-radius: 25px; border: 1px solid rgba(255,255,255,.24); box-sizing: border-box; text-align: center; font: 700 14px/1 {ZM}">中身を見る</button>
</div>
</div>'''
    rows=''.join(rowA(B('oc%d'%i),f'<span style="font: 700 10.5px/1 {ZM}; letter-spacing: .1em; color: {GOLD}">{no(i)}</span>'+('' if O[i]['tier']=='free' else SUBPILL('プレミアム')),O[i]['name'],O[i]['steps'],True,f'{len(O[i]["steps"])}つの音・約{O[i]["mins"]}分・朝まで',PLAYC() if O[i]['tier']=='free' else LOCKC) for i in range(1,6))
    o=f'''{hero}
<div style="display: flex; align-items: baseline; justify-content: space-between; margin: 26px 0 12px"><h1 style="margin: 0; font: 700 17px/1.4 {ZM}">公式コース</h1><span style="font-size: 12px; color: {MU}">ぜんぶで10コース</span></div>
<div style="display: flex; flex-direction: column; gap: 10px">
{rows}</div>
<button style="margin-top: 14px; height: 46px; border-radius: 23px; border: 1px solid rgba(255,255,255,.22); box-sizing: border-box; text-align: center; font: 700 14px/1 {ZM}">のこり4コースを見る</button>'''
    myrows=''.join(rowA(r['cv'],PILL(r['use']),r['name'],r['steps'],bool(r['base']),f'{len(r["steps"])}つの音・約{r["mins"]}分'+('・朝まで' if r['base'] else ''),PLAYC()) for r in MY)
    chips=''.join(f'<span style="flex: none; height: 36px; padding: 0 14px; border-radius: 18px; display: flex; align-items: center; gap: 6px; font: 700 13px/1 {ZM}; {"background: "+GOLD+"; color: "+INK if i==0 else "border: 1px solid rgba(255,255,255,.16); box-sizing: border-box; color: #dcdee6"}">{t}<span style="font: 500 11px/1 {NS}; opacity: .75">{n}</span></span>' for i,(t,n) in enumerate([('すべて',4),('寝落ち',1),('リラックス',1),('仮眠',1),('読書',1)]))
    copy=''.join(f'<button style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px"><img alt="" src="{B("oc%d"%i)}" style="width: 100%; height: 66px; border-radius: 14px; object-fit: cover"><b style="font: 700 12px/1.4 {ZM}">{O[i]["name"]}</b><span style="font-size: 11px; color: {GOLD}">コピーして編集</span></button>' for i in (1,2,3))
    m=f'''<div style="border-radius: 24px; padding: 16px; background: {CARD}; border: 1px solid rgba(255,255,255,.08); display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; align-items: center; gap: 12px">
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px"><h1 style="margin: 0; font: 700 18px/1.35 {ZM}">わたしのレシピ帳</h1><span style="font-size: 12px; color: {MU}">音をならべて、長さを決めるだけ</span></div>
<button aria-label="新しいレシピをつくる" style="flex: none; width: 52px; height: 52px; border-radius: 50%; background: {GOLD}; color: {INK}; display: grid; place-items: center">{PLUS(24)}</button>
</div>
<div style="display: flex; align-items: center; gap: 10px"><span style="flex: 1; display: flex; gap: 4px">{''.join(f'<i style="flex: 1; height: 5px; border-radius: 3px; background: {GOLD}"></i>' for _ in range(4))}</span><span style="font-size: 11.5px; color: {MU}">無料版 4 / 4</span></div>
</div>
<div class="hs" style="display: flex; gap: 8px; margin: 16px -16px 14px; padding: 0 16px">{chips}</div>
<div style="display: flex; flex-direction: column; gap: 10px">
{myrows}</div>
<h2 style="margin: 26px 0 12px; font: 700 15px/1.4 {ZM}">公式をもとに、つくる</h2>
<div style="display: flex; gap: 10px">{copy}</div>'''
    body=root(1120,seg([('o','公式レシピ'),('m','マイレシピ')])+tabs_if(o,m))
    write('RecipeA.dc.html',page('レシピA 流れが見えるカード',390,1120,body,SCRIPT_TAB))
# =============== B：お品書き ===============
def rowB(num,title,mins,sub,right,tag=''):
    return f'''<button style="display: flex; align-items: center; gap: 10px; width: 100%; min-height: 66px; padding: 9px 0; border-bottom: 1px solid rgba(255,255,255,.09); box-sizing: border-box">
<span style="flex: none; width: 24px; font: 700 14px/1 {ZM}; color: {GOLD}">{num}</span>
<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px">
<span style="display: flex; align-items: baseline; gap: 7px"><b style="flex: none; font: 700 15.5px/1.35 {ZM}">{title}</b>{tag}<i style="flex: 1; min-width: 10px; border-bottom: 1.5px dotted rgba(255,255,255,.32); transform: translateY(-4px)"></i><span style="flex: none; font: 500 13px/1 {ZM}; color: #dfe1e8">{mins}分</span></span>
<span style="font-size: 11.5px; line-height: 1.5; color: {MU}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{sub}</span>
</span>
{right}
</button>
'''
def rule(t):
    ln=f'<i style="flex: 1; height: 1px; background: rgba(230,218,146,.38)"></i>'
    return f'<div style="display: flex; align-items: center; gap: 12px">{ln}{t}{ln}</div>'
BH=1124
def Bp():
    h=O[0];pc=lambda:f'<span style="flex: none; width: 38px; height: 38px; border-radius: 50%; border: 1px solid rgba(230,218,146,.6); box-sizing: border-box; display: grid; place-items: center">{PLAY(16,GOLD)}</span>'
    lc=f'<span style="flex: none; width: 38px; height: 38px; border-radius: 50%; border: 1px solid rgba(255,255,255,.18); box-sizing: border-box; color: #c9ccd6; display: grid; place-items: center">{LOCK(15)}</span>'
    line=lambda a,b,c:f'<div style="display: flex; align-items: baseline; gap: 8px; height: 30px"><span style="flex: none; width: 18px; font: 700 13px/1 {ZM}; color: {GOLD}">{a}</span><span style="flex: none; font: 500 14px/1 {ZM}">{b}</span><i style="flex: 1; border-bottom: 1.5px dotted rgba(255,255,255,.3); transform: translateY(-4px)"></i><span style="flex: none; font-size: 12.5px; color: #dfe1e8">{c}</span></div>'
    course=''.join(line(KAN[i],s['n'],f'{s["min"]}分') for i,s in enumerate(h['steps']))+line('〆',h['base'],'朝まで')
    feat=f'''<div style="border: 1px solid rgba(230,218,146,.55); border-radius: 20px; padding: 5px">
<div style="border: 1px solid rgba(230,218,146,.22); border-radius: 15px; padding: 16px; display: flex; flex-direction: column; gap: 12px">
<div style="display: flex; align-items: center; gap: 14px">
<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 5px">
<span style="font: 700 11.5px/1.3 {ZM}; letter-spacing: .12em; color: {GOLD}">本日のおすすめ</span>
<b style="font: 700 20px/1.35 {ZM}">{h['name']}</b>
<span style="font-size: 12px; color: {MU}">約{h['mins']}分・朝まで</span>
</div>
<img alt="" src="{B('oc0')}" style="flex: none; width: 84px; height: 84px; border-radius: 50%; object-fit: cover">
</div>
<div>{course}</div>
<button style="height: 50px; border-radius: 25px; background: {GOLD}; color: {INK}; display: flex; align-items: center; justify-content: center; gap: 6px; font: 700 15px/1 {ZM}">{PLAY(20,INK)}このコースを流す</button>
</div>
</div>'''
    rows=''.join(rowB('%02d'%(i+1),O[i]['name'],O[i]['mins'],'・'.join(uniq([s['n'] for s in O[i]['steps']])),pc() if O[i]['tier']=='free' else lc) for i in range(1,7))
    o=f'''<div style="display: flex; flex-direction: column; align-items: stretch; gap: 8px; margin-bottom: 18px; text-align: center">
{rule(f'<span style="color: {GOLD}; display: grid">{MOON(16)}</span>')}
<h1 style="margin: 0; font: 700 22px/1.4 {ZM}; letter-spacing: .14em">今夜のお品書き</h1>
<span style="font-size: 12px; color: {MU}">設計者がととのえた、眠りへのコース</span>
</div>
{feat}
<div style="margin: 24px 0 4px">{rule(f'<span style="font: 700 13px/1 {ZM}; letter-spacing: .2em; color: {GOLD}">お品書き</span>')}</div>
<div>
{rows}</div>
<button style="margin-top: 14px; height: 46px; text-align: center; font: 700 13.5px/1 {ZM}; color: {GOLD}">のこり3コースも見る</button>'''
    myrows=''.join(rowB(KAN[i],r['name'],r['mins'],'・'.join(uniq([s['n'] for s in r['steps']])),pc(),f'<span style="flex: none; font-size: 10.5px; line-height: 1; color: {GOLD}; border: 1px solid rgba(230,218,146,.5); border-radius: 6px; padding: 3px 6px; transform: translateY(-2px)">{r["use"]}</span>') for i,r in enumerate(MY))
    m=f'''<div style="display: flex; flex-direction: column; gap: 8px; margin-bottom: 14px; text-align: center">
{rule(f'<span style="color: {GOLD}; display: grid">{MOON(16)}</span>')}
<h1 style="margin: 0; font: 700 22px/1.4 {ZM}; letter-spacing: .14em">わたしのレシピ帳</h1>
<span style="font-size: 12px; color: {MU}">自分だけの、眠りへの道すじ（無料版 4 / 4）</span>
</div>
<div>
{myrows}</div>
<button style="margin-top: 16px; height: 58px; border-radius: 16px; border: 1.5px dashed rgba(230,218,146,.55); box-sizing: border-box; color: {GOLD}; display: flex; align-items: center; justify-content: center; gap: 8px; font: 700 14.5px/1 {ZM}">{PLUS(20)}新しい一品を書きたす</button>
<p style="margin: 12px 0 0; font-size: 12px; line-height: 1.7; color: {MU}; text-align: center">公式のお品書きから「自分用にコピー」して、<br>味つけを変えることもできます。</p>'''
    body=root(BH,seg([('o','公式レシピ'),('m','マイレシピ')])+tabs_if(o,m))
    write('RecipeB.dc.html',page('レシピB お品書き',390,BH,body,SCRIPT_TAB))
# =============== C：1枚ずつめくる ===============
CH=812;DH=CH-412  # C の高さ。下の説明の部分は「全体−上の部分（412）」
def Cp():
    def detail(key,title,desc,steps,base,mins,btn,sub):
        legend=''.join(f'<div style="display: flex; align-items: center; gap: 7px; height: 34px; min-width: 0"><span style="flex: none; width: 18px; height: 18px; border-radius: 50%; background: {mix(s["col"],CARD,.8)}; color: {INK}; font: 700 10.5px/18px {ZM}; text-align: center">{i+1}</span><span style="flex: none; color: {mix(s["col"],"#ffffff",.7)}; display: grid">{ic(s["ico"],18)}</span><span style="flex: 1; min-width: 0; font-size: 12.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{s["n"]}</span><span style="flex: none; font-size: 11.5px; color: {MU}">{s["min"]}分</span></div>' for i,s in enumerate(steps))
        tail=f'<div style="display: flex; align-items: center; gap: 7px; font-size: 12px; line-height: 1.5; color: {GOLD}">{MOON(15)}<span>おわったあとは、{base}が朝まで</span></div>' if base else f'<div style="font-size: 12px; line-height: 1.5; color: {MU}">さいごの音がおわると、静かに止まります</div>'
        return f'''<sc-if value="{H('is.'+key)}" hint-placeholder-val="{H('true' if key=='o0' else 'false')}">
<div style="display: flex; flex-direction: column; height: {DH}px">
<h1 style="margin: 0; font: 700 22px/1.35 {ZM}; text-align: center">{title}</h1>
<p class="bal" style="margin: 6px 12px 0; min-height: 41px; font-size: 12.5px; line-height: 1.65; color: #c9ccd6; text-align: center">{desc}</p>
<div style="display: flex; justify-content: center; gap: 6px; margin: 10px 0 14px">{SUBPILL(f'{len(steps)}つの音')}{SUBPILL(f'約{mins}分')}{SUBPILL('朝まで') if base else ''}</div>
{strip(steps,bool(base),10)}
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 14px; margin: 8px 0 6px">{legend}</div>
{tail}
<button style="margin-top: auto; height: 56px; border-radius: 28px; background: {GOLD}; color: {INK}; display: flex; align-items: center; justify-content: center; gap: 7px; font: 700 16px/1 {ZM}">{btn}</button>
<button style="height: 44px; text-align: center; font-size: 12.5px; color: #c9ccd6">{sub}</button>
</div>
</sc-if>
'''
    def card(key,img,tl,tr,dark=False):
        return f'''<button onClick="{H('p.'+key+'.go')}" aria-label="このレシピを見る" style="position: absolute; left: 50%; top: 0; width: 232px; height: 232px; margin-left: -116px; border-radius: 30px; overflow: hidden; background: #0f1220; transform: translateX({H('p.'+key+'.x')}) scale({H('p.'+key+'.s')}); opacity: {H('p.'+key+'.o')}; z-index: {H('p.'+key+'.z')}">
<img alt="" src="{img}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">
{'<span style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(10,12,24,.35), rgba(10,12,24,.05) 45%)"></span>' if dark else ''}
<span style="position: absolute; left: 14px; top: 14px; font: 700 13px/1 {ZM}; letter-spacing: .08em; color: {'#fff' if dark else '#4a3a2e'}">{tl}</span>
<span style="position: absolute; right: 12px; top: 11px; display: flex; align-items: center; gap: 4px; font: 700 10.5px/1 {ZM}; padding: 5px 9px; border-radius: 999px; background: rgba(28,34,48,.82); color: #fff">{tr}</span>
</button>
'''
    tier={'free':'無料','ad':f'{LOCK(11)}プレミアム','paid':f'{LOCK(11)}プレミアム'}
    ocards=''.join(card('o%d'%i,B('oc%d'%i),no(i),tier[r['tier']]) for i,r in enumerate(O))
    mcards=''.join(card('m%d'%i,r['cv'],'マイ '+no(i),r['use'],True) for i,r in enumerate(MY))
    odet=''.join(detail('o%d'%i,r['name'],r['desc'],r['steps'],r['base'],r['mins'],(PLAY(22,INK)+'このコースを流す') if r['tier']=='free' else (LOCK(18)+'開放して流す'),'自分用にコピーして編集') for i,r in enumerate(O))
    mdet=''.join(detail('m%d'%i,r['name'],r['desc'],r['steps'],r['base'],r['mins'],PLAY(22,INK)+'このレシピを流す','編集する') for i,r in enumerate(MY))
    def stage(cards,det,cnt):
        ab=lambda d,fn:f'<button onClick="{H(fn)}" aria-label="{"まえのレシピ" if d<0 else "つぎのレシピ"}" style="flex: none; width: 44px; height: 44px; border-radius: 50%; border: 1px solid rgba(255,255,255,.18); box-sizing: border-box; display: grid; place-items: center">{ARW(d)}</button>'
        return f'''<div style="position: relative; height: 240px; margin: 0 -16px; overflow: hidden">
{cards}</div>
<div style="display: flex; align-items: center; justify-content: center; gap: 18px; margin: 4px 0 12px">{ab(-1,'prev')}<span style="min-width: 72px; text-align: center; font: 700 14px/1 {ZM}; letter-spacing: .1em; color: {GOLD}">{H(cnt)}</span>{ab(1,'next')}</div>
{det}'''
    body=root(CH,seg([('o','公式レシピ'),('m','マイレシピ')])+tabs_if(stage(ocards,odet,'cnt'),stage(mcards,mdet,'cnt')))
    js='''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { tab: 'o', i: 0, j: 0 }; }
  renderVals() {
    '''+TABJS+'''
    const N = { o: '''+str(len(O))+''', m: '''+str(len(MY))+''' }, cur = { o: this.state.i, m: this.state.j }, p = {}, is = {};
    const set = (k, v) => this.setState(k === 'o' ? { i: v } : { j: v });
    ['o', 'm'].forEach((k) => {
      for (let n = 0; n < N[k]; n++) {
        const d = n - cur[k], a = Math.abs(d);
        p[k + n] = { x: (d * 214) + 'px', s: a === 0 ? 1 : 0.84, o: a === 0 ? 1 : a === 1 ? 0.5 : 0, z: a === 0 ? 2 : 1, go: () => set(k, n) };
        is[k + n] = a === 0;
      }
    });
    const two = (v) => (v < 10 ? '0' : '') + v;
    return { tab, isO: t === 'o', isM: t === 'm', p, is,
      cnt: two(cur[t] + 1) + ' / ' + two(N[t]),
      prev: () => set(t, (cur[t] + N[t] - 1) % N[t]), next: () => set(t, (cur[t] + 1) % N[t]) };
  }
}'''
    css='button{transition:transform .35s cubic-bezier(.2,.8,.2,1),opacity .35s}\n@media (prefers-reduced-motion: reduce){button{transition:none}}'
    write('RecipeC.dc.html',page('レシピC 1枚ずつめくる',390,CH,body,js,css))
if __name__=='__main__':
    A();Bp();Cp()
    json.dump({'RecipeA.dc.html':1120,'RecipeB.dc.html':BH,'RecipeC.dc.html':CH},open(os.path.join(HERE,'heights_recipe.json'),'w'))
