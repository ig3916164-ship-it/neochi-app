# 「いまの気分は？」の見た目3案（仕組みは今のまま：上に横並びの項目 → タップすると下にミックス）
from common import *
MOODS=[
 ('sleep','早く眠る','早く眠りたい夜に','#7fa8f0',[('海の底でねむる','海中・低い水のうねり・こもった水の夢'),('雨と焚き火','小雨・焚き火'),('遠い雷の夜','雷雨・遠雷・グリーンノイズ'),('深い眠りの毛布','ブラウンノイズ・窓に当たる雨'),('雪の山小屋','雪の夜・薪ストーブ・冬の風')]),
 ('relax','リラックス','ほっとしたい夜に','#8fd6b0',[('森のせせらぎ','川のせせらぎ・鳥・葉ずれ'),('星の海をただよう','宇宙・低い水のうねり'),('湖畔のゆうべ','湖・虫・松林の風'),('竹の湯殿','竹から流れる水・竹林・虫')]),
 ('calm','不安をほどく','不安をほどきたい夜に','#c8b6f2',[('そよ風の竹林','竹林・松林の風'),('雪の夜、火のそば','雪の夜・暖炉'),('だれかの鼓動','心音・呼吸'),('おなかの中のぬくもり','胎内音・心音')]),
 ('stress','ストレス解消','モヤモヤを流したい夜に','#f0b27a',[('夏の夜の田んぼ','田んぼのカエル・鈴虫・フクロウ'),('夜行バスと雨','夜行バスの車内・車の中で聞く雨'),('秋の夜長','秋の虫・雨上がりの街'),('波にまかせて','海の波・穏やかな波打ち')]),
 ('think','考えごとが止まらない','考えごとが止まらない夜に','#9fb4d8',[('頭を洗い流す雨','屋根に落ちる雨・ブラウンノイズ'),('ノイズのカーテン','ピンクノイズ・低い水のうねり'),('しずくを数える','水時計・鍾乳洞のしずく・洞窟')]),
 ('lonely','さみしい夜','さみしい夜に','#f2a7b8',[('となりで眠るネコ','ネコのゴロゴロ・暖炉'),('だれかの寝息','寝息・心音'),('子守唄の部屋','子守唄のハミング・小雨')]),
 ('wake','夜中に目がさめた','夜中に目がさめたときに','#a9a3e6',[('もう一度まどろむ','ブラウンノイズ・低音ドローン'),('しんとした雪原','雪の夜・冬の風'),('遠くの田園','田園・田んぼの夜の虫')]),
 ('nap','ちょっとお昼寝','ちょっとお昼寝に','#a8dca0',[('木もれ日の昼寝','雑木林・葉ずれ'),('午後の電車','電車の中・窓に当たる雨'),('ハンモックと波','穏やかな波打ち・カモメ・松林の風')]),
 ('focus','集中','集中したいときに','#f2d27a',[('宇宙ステーション','宇宙・ピンクノイズ'),('雨の喫茶店','喫茶店・窓に当たる雨'),('深夜の机','時計の針・暖炉・ブラウンノイズ'),('夜の図書館','ペンと紙・小雨・時計の針')])]
MI={'sleep':'M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.5z','relax':'M5 19c0-8 5-13 14-14-1 9-6 14-14 14zM5 19c3-5 6-8 10-10','calm':'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z','stress':'M3 9c3-2 6-2 9 0s6 2 9 0M3 15c3-2 6-2 9 0s6 2 9 0','think':'M7 18a4 4 0 0 1-.6-7.960A5.500 5.500 0 0 1 17 9.500a4.250 4.250 0 0 1 .5 8.500z','lonely':'M12 3.500l2.500 5.200 5.600.8-4.100 3.900 1 5.600-5-2.700-5 2.700 1-5.600-4.100-3.900 5.600-.8z','wake':'M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12zM12 9.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5z','nap':'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2.500v2M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M5.300 18.700l1.400-1.400M17.300 6.700l1.400-1.400','focus':'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z'}
def H(p):return '{{'+p+'}}'
def n_snd(s):return str(s.count('・')+1)+'つの音'
def root(h,inner):
    return f'<div class="rt" style="width: 390px; height: {h}px; box-sizing: border-box; padding: 24px 16px; background: {BG}; color: {TX}; font-family: {NS}; display: flex; flex-direction: column; overflow: hidden">\n<h1 style="margin: 0 0 12px; font: 700 18px/1.4 {ZM}">いまの気分は？</h1>\n{inner}\n</div>'
HINT=f'<sc-if value="{H("none")}" hint-placeholder-val="{H("false")}">\n<p style="margin: 18px 0 0; font-size: 13px; line-height: 1.7; color: {MU}">気分をえらぶと、ぴったりのミックスがここに出ます。</p>\n</sc-if>'
def blocks(fn):
    out=[]
    for i,(k,lab,ph,c,mx) in enumerate(MOODS):
        out.append(f'<sc-if value="{H("is."+k)}" hint-placeholder-val="{H("true" if i==0 else "false")}">\n{fn(k,lab,ph,c,mx)}\n</sc-if>')
    return '\n'.join(out)
def script(extra):
    cols=json.dumps({k:c for k,_,_,c,_ in MOODS})
    return '''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { k: 'sleep' }; }
  renderVals() {
    const C = '''+cols+''';
    const k = this.state.k, is = {}, c = {}, pick = {};
    Object.keys(C).forEach((x) => {
      const on = k === x, col = C[x];
      is[x] = on;
      pick[x] = () => this.setState({ k: on ? null : x });
      '''+extra+'''
    });
    return { is, c, pick, none: !k };
  }
}'''
# ---------- 案1：下線のタブ＋絵の大きなカード ----------
def v1():
    chips=''.join(f'<button onClick="{H("pick."+k)}" style="position: relative; flex: none; height: 44px; font: 700 15px/1 {ZM}; color: {H("c."+k+".fg")}">{lab}<i style="position: absolute; left: 0; right: 0; bottom: 0; height: 3px; border-radius: 3px 3px 0 0; background: {c}; box-shadow: 0 0 14px {c}; opacity: {H("c."+k+".on")}"></i></button>\n' for k,lab,ph,c,mx in MOODS)
    def blk(k,lab,ph,c,mx):
        cards=''.join(f'''<button style="position: relative; flex: none; width: 300px; height: 188px; border-radius: 24px; overflow: hidden; scroll-snap-align: start; background: #0f1220">
<img alt="" src="{B(k+str(j))}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">
<span style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(10,12,24,0) 34%, rgba(10,12,24,.92))"></span>
<span style="position: absolute; left: 14px; top: 14px; padding: 5px 11px; border-radius: 999px; background: rgba(20,24,42,.66); border: 1px solid rgba(255,255,255,.24); font-size: 11px; line-height: 1.3; color: #fff">{n_snd(s)}</span>
<span style="position: absolute; left: 16px; right: 78px; bottom: 15px; display: flex; flex-direction: column; gap: 4px">
<b style="font: 700 20px/1.35 {ZM}; color: #fff">{t}</b>
<span class="ka" style="font-size: 12px; line-height: 1.5; color: #dadde8">{wb(s)}</span>
</span>
<span style="position: absolute; right: 14px; bottom: 15px; width: 52px; height: 52px; border-radius: 50%; background: #fff; display: grid; place-items: center">{PLAY(24,BG)}</span>
</button>
''' for j,(t,s) in enumerate(mx))
        dots=''.join(f'<i style="width: {16 if j==0 else 6}px; height: 6px; border-radius: 3px; background: {c if j==0 else "rgba(255,255,255,.26)"}"></i>' for j in range(len(mx)))
        return f'<div class="hs" style="display: flex; gap: 12px; margin: 16px -16px 0; padding: 0 16px 4px; scroll-snap-type: x mandatory; scroll-padding: 0 16px">\n{cards}<i style="flex: none; width: 4px"></i>\n</div>\n<div style="display: flex; gap: 6px; justify-content: center; margin-top: 12px">{dots}</div>'
    body=root(372,f'<div class="hs" style="display: flex; gap: 22px; margin: 0 -16px; padding: 0 16px; border-bottom: 1px solid rgba(255,255,255,.1)">\n{chips}<i style="flex: none; width: 1px"></i>\n</div>\n{blocks(blk)}\n{HINT}')
    write('Kibun1.dc.html',page('気分1 下線のタブと絵のカード',390,372,body,script("c[x] = { fg: on ? '#ffffff' : '#a8a9b1', on: on ? 1 : 0 };")))
# ---------- 案2：色のチップ＋色のついた一覧 ----------
def v2():
    chips=''.join(f'<button onClick="{H("pick."+k)}" style="flex: none; height: 44px; padding: 0 15px 0 12px; border-radius: 22px; display: flex; align-items: center; gap: 8px; font: 700 13.500px/1 {ZM}; background: {H("c."+k+".bg")}; color: {H("c."+k+".fg")}; border: 1px solid {H("c."+k+".bd")}"><i style="width: 8px; height: 8px; border-radius: 50%; background: {H("c."+k+".dot")}"></i>{lab}</button>\n' for k,lab,ph,c,mx in MOODS)
    def blk(k,lab,ph,c,mx):
        rows=''.join(f'''<button style="display: flex; align-items: center; gap: 12px; width: 100%; height: 68px; border-top: 1px solid rgba(255,255,255,.08)">
<img alt="" src="{B(k+str(j))}" style="flex: none; width: 52px; height: 52px; border-radius: 14px; object-fit: cover">
<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px">
<b style="font: 700 15px/1.35 {ZM}">{t}</b>
<span style="font-size: 12px; line-height: 1.4; color: #b6b9c6; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{s}</span>
</span>
<span style="flex: none; width: 40px; height: 40px; border-radius: 50%; border: 1.500px solid {c}; display: grid; place-items: center">{PLAY(18,c)}</span>
</button>
''' for j,(t,s) in enumerate(mx))
        return f'''<div style="margin-top: 14px; border-radius: 22px; padding: 4px 14px 6px; background: {mix(c,'#1b2034',.13)}; border: 1px solid {mix(c,'#1b2034',.42)}">
<div style="display: flex; align-items: center; justify-content: space-between; height: 42px">
<span style="font: 700 13px/1 {ZM}; color: {c}">{ph}</span>
<span style="font-size: 12px; color: #b6b9c6">{len(mx)}つのミックス</span>
</div>
{rows}</div>'''
    body=root(550,f'<div class="hs" style="display: flex; gap: 8px; margin: 0 -16px; padding: 0 16px">\n{chips}<i style="flex: none; width: 1px"></i>\n</div>\n{blocks(blk)}\n{HINT}')
    write('Kibun2.dc.html',page('気分2 色のチップと一覧',390,550,body,script("c[x] = on ? { bg: col, fg: '#14182a', bd: col, dot: '#14182a' } : { bg: 'rgba(255,255,255,.05)', fg: '#f2f1f4', bd: 'rgba(255,255,255,.14)', dot: col };")))
# ---------- 案3：アイコンつきチップ＋正方形の表紙の棚 ----------
def v3():
    tint=json.dumps({k:mix(c,'#1f2433',.24) for k,_,_,c,_ in MOODS})
    chips=''.join(f'<button onClick="{H("pick."+k)}" style="flex: none; height: 44px; padding: 0 14px 0 11px; border-radius: 15px; display: flex; align-items: center; gap: 7px; font: 700 13.500px/1 {ZM}; background: {H("c."+k+".bg")}; color: {H("c."+k+".fg")}; border: 1px solid {H("c."+k+".bd")}"><span style="display: grid; color: {H("c."+k+".ic")}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.700" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{MI[k]}"></path></svg></span>{lab}</button>\n' for k,lab,ph,c,mx in MOODS)
    def blk(k,lab,ph,c,mx):
        cards=''.join(f'''<button style="flex: none; width: 150px; scroll-snap-align: start; display: flex; flex-direction: column; gap: 4px">
<span style="position: relative; display: block; width: 150px; height: 150px; border-radius: 22px; overflow: hidden; background: #0f1220; margin-bottom: 5px">
<img alt="" src="{B(k+str(j))}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">
<span style="position: absolute; right: 10px; bottom: 10px; width: 40px; height: 40px; border-radius: 50%; background: rgba(255,255,255,.94); display: grid; place-items: center">{PLAY(19,BG)}</span>
</span>
<b style="font: 700 14px/1.4 {ZM}">{t}</b>
<span class="ka" style="font-size: 11.500px; line-height: 1.5; color: {MU}">{wb(s)}</span>
</button>
''' for j,(t,s) in enumerate(mx))
        return f'<div class="hs" style="display: flex; gap: 12px; margin: 16px -16px 0; padding: 0 16px; scroll-snap-type: x mandatory; scroll-padding: 0 16px">\n{cards}<i style="flex: none; width: 4px"></i>\n</div>'
    body=root(392,f'<div class="hs" style="display: flex; gap: 8px; margin: 0 -16px; padding: 0 16px">\n{chips}<i style="flex: none; width: 1px"></i>\n</div>\n{blocks(blk)}\n{HINT}')
    write('Kibun3.dc.html',page('気分3 アイコンつきチップと表紙の棚',390,392,body,script("c[x] = on ? { bg: T[x], fg: '#ffffff', bd: col, ic: col } : { bg: 'rgba(255,255,255,.05)', fg: '#dcdee6', bd: 'rgba(255,255,255,.12)', ic: '#a8a9b1' };").replace("const k = this.state.k","const T = "+tint+";\n    const k = this.state.k")))
if __name__=='__main__':
    v1();v2();v3()
