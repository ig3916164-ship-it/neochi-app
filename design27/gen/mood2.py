# 「いまの気分は？」の追加3案（仕組みは同じ：上で気分をえらぶ → 下におすすめ）。案4〜6
from mood import *
ICO=lambda k,size,col:f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true" style="fill: none; stroke: {col}; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round"><path d="{MI[k]}"></path></svg>'
def chips_pill():
    return ''.join(f'<button onClick="{H("pick."+k)}" style="flex: none; height: 44px; padding: 0 16px; border-radius: 22px; font: 700 13.500px/1 {ZM}; background: {H("c."+k+".bg")}; color: {H("c."+k+".fg")}; border: 1px solid {H("c."+k+".bd")}">{lab}</button>\n' for k,lab,ph,c,mx in MOODS)
PILL="c[x] = on ? { bg: '#e6da92', fg: '#1c2230', bd: '#e6da92' } : { bg: 'rgba(255,255,255,.05)', fg: '#dcdee6', bd: 'rgba(255,255,255,.14)' };"
# ---------- 案4：いちばんのおすすめを大きく1枚＋ほかの候補 ----------
def v4():
    Hh=588
    def blk(k,lab,ph,c,mx):
        t,s=mx[0]
        hero=f'''<button style="position: relative; display: block; width: 100%; height: 216px; margin-top: 16px; border-radius: 24px; overflow: hidden; background: #0f1220">
<img alt="" src="{B(k+'0')}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">
<span style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(10,12,24,.1) 30%, rgba(10,12,24,.94))"></span>
<span style="position: absolute; left: 14px; top: 14px; padding: 6px 12px; border-radius: 999px; background: {GOLD}; color: {INK}; font: 700 11.500px/1.2 {ZM}">{ph}のいちばん</span>
<span style="position: absolute; left: 16px; right: 84px; bottom: 16px; display: flex; flex-direction: column; gap: 4px">
<b style="font: 700 21px/1.35 {ZM}; color: #fff">{t}</b>
<span class="ka" style="font-size: 12px; line-height: 1.5; color: #dadde8">{wb(s)}</span>
</span>
<span style="position: absolute; right: 14px; bottom: 16px; width: 56px; height: 56px; border-radius: 50%; background: #fff; display: grid; place-items: center">{PLAY(26,BG)}</span>
</button>'''
        rest=''.join(f'''<button style="display: flex; align-items: center; gap: 12px; width: 100%; height: 64px">
<img alt="" src="{B(k+str(j+1))}" style="flex: none; width: 48px; height: 48px; border-radius: 12px; object-fit: cover">
<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px">
<b style="font: 700 14.500px/1.35 {ZM}">{t2}</b>
<span style="font-size: 12px; line-height: 1.4; color: #b6b9c6; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{s2}</span>
</span>
<span style="flex: none; width: 44px; height: 44px; display: grid; place-items: center">{PLAY(18,'#dcdee6')}</span>
</button>
''' for j,(t2,s2) in enumerate(mx[1:4]))
        return hero+f'\n<p style="margin: 16px 0 2px; font: 700 12px/1.4 {ZM}; color: {MU}">ほかの候補</p>\n{rest}'
    body=root(Hh,f'<div class="hs" style="display: flex; gap: 8px; margin: 0 -16px; padding: 0 16px">\n{chips_pill()}<i style="flex: none; width: 1px"></i>\n</div>\n{blocks(blk)}\n{HINT}')
    write('Kibun4.dc.html',page('気分4 いちばんのおすすめを大きく',390,Hh,body,script(PILL)));return Hh
# ---------- 案5：気分をマスで見せる（3列）＋下に小さな表紙の列 ----------
def v5():
    Hh=536
    tiles=''.join(f'<button onClick="{H("pick."+k)}" style="height: 76px; border-radius: 18px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 7px; background: {H("c."+k+".bg")}; border: 1px solid {H("c."+k+".bd")}">{ICO(k,22,c)}<span class="bal" style="font: 700 11.500px/1.25 {ZM}; color: {H("c."+k+".fg")}; text-align: center; padding: 0 4px">{lab}</span></button>\n' for k,lab,ph,c,mx in MOODS)
    def blk(k,lab,ph,c,mx):
        cards=''.join(f'''<button style="flex: none; width: 132px; display: flex; flex-direction: column; gap: 8px; scroll-snap-align: start">
<span style="position: relative; display: block; width: 132px; height: 132px; border-radius: 18px; overflow: hidden; background: #0f1220"><img alt="" src="{B(k+str(j))}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover"><span style="position: absolute; right: 8px; bottom: 8px; width: 44px; height: 44px; border-radius: 50%; background: rgba(255,255,255,.94); display: grid; place-items: center">{PLAY(18,BG)}</span></span>
<b class="bal" style="font: 700 13px/1.4 {ZM}">{t}</b>
</button>
''' for j,(t,s) in enumerate(mx))
        return f'<p style="margin: 18px 0 10px; font: 700 14px/1.4 {ZM}; color: {c}">{ph}</p>\n<div class="hs" style="display: flex; gap: 12px; margin: 0 -16px; padding: 0 16px; scroll-snap-type: x mandatory; scroll-padding: 0 16px">\n{cards}<i style="flex: none; width: 4px"></i>\n</div>'
    body=root(Hh,f'<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px">\n{tiles}</div>\n{blocks(blk)}\n{HINT}')
    tint=json.dumps({k:mix(c,'#1b2034',.2) for k,_,_,c,_ in MOODS})
    write('Kibun5.dc.html',page('気分5 気分をマスで見せる',390,Hh,body,script("c[x] = on ? { bg: T[x], fg: '#ffffff', bd: col } : { bg: 'rgba(255,255,255,.04)', fg: '#c9ccd8', bd: 'rgba(255,255,255,.1)' };").replace("const k = this.state.k","const T = "+tint+";\n    const k = this.state.k")));return Hh
# ---------- 案6：会話ふう（たずねる → 答える → すすめる） ----------
def v6():
    Hh=566
    def blk(k,lab,ph,c,mx):
        cards=''.join(f'''<button style="position: relative; flex: none; width: 216px; height: 136px; border-radius: 20px; overflow: hidden; scroll-snap-align: start; background: #0f1220">
<img alt="" src="{B(k+str(j))}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">
<span style="position: absolute; inset: 0; background: linear-gradient(180deg, rgba(10,12,24,0) 30%, rgba(10,12,24,.92))"></span>
<b style="position: absolute; left: 12px; right: 60px; bottom: 12px; font: 700 15px/1.35 {ZM}; color: #fff">{t}</b>
<span style="position: absolute; right: 10px; bottom: 10px; width: 44px; height: 44px; border-radius: 50%; background: #fff; display: grid; place-items: center">{PLAY(20,BG)}</span>
</button>
''' for j,(t,s) in enumerate(mx))
        return f'''<div style="display: flex; justify-content: flex-end; margin-top: 14px"><span style="padding: 11px 16px; border-radius: 20px 20px 6px 20px; background: {GOLD}; color: {INK}; font: 700 14px/1.4 {ZM}">{lab}</span></div>
<div style="display: flex; margin-top: 12px"><span style="max-width: 280px; padding: 11px 16px; border-radius: 20px 20px 20px 6px; background: {CARD}; border: 1px solid rgba(255,255,255,.1); font-size: 13.500px; line-height: 1.6">{ph}、こちらはいかがですか。</span></div>
<div class="hs" style="display: flex; gap: 10px; margin: 12px -16px 0; padding: 0 16px; scroll-snap-type: x mandatory; scroll-padding: 0 16px">
{cards}<i style="flex: none; width: 4px"></i>
</div>'''
    q=f'<div style="display: flex"><span style="padding: 11px 16px; border-radius: 20px 20px 20px 6px; background: {CARD}; border: 1px solid rgba(255,255,255,.1); font: 700 15px/1.4 {ZM}">こんばんは。いまの気分は？</span></div>'
    chips=''.join(f'<button onClick="{H("pick."+k)}" style="flex: none; height: 44px; padding: 0 14px; border-radius: 14px; font: 700 13px/1 {ZM}; background: {H("c."+k+".bg")}; color: {H("c."+k+".fg")}; border: 1px solid {H("c."+k+".bd")}">{lab}</button>\n' for k,lab,ph,c,mx in MOODS)
    inner=f'{q}\n<div style="display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px">\n{chips}</div>\n{blocks(blk)}'
    html=f'<div class="rt" style="width: 390px; height: {Hh}px; box-sizing: border-box; padding: 24px 16px; background: {BG}; color: {TX}; font-family: {NS}; display: flex; flex-direction: column; overflow: hidden">\n{inner}\n</div>'
    write('Kibun6.dc.html',page('気分6 会話ふう',390,Hh,html,script("c[x] = on ? { bg: 'rgba(230,218,146,.16)', fg: '#e6da92', bd: '#e6da92' } : { bg: 'rgba(255,255,255,.05)', fg: '#dcdee6', bd: 'rgba(255,255,255,.14)' };")));return Hh
if __name__=='__main__':
    hs=[v4(),v5(),v6()];print(hs)
