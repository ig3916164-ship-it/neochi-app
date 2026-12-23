# 5回目：レシピCのめくり方を、iPhoneのアプリ切りかえ画面のように（カードが重なって、左の奥へならぶ）。ユーザーが送った写真のイメージ
from rec3 import *
CSS5=CSS.replace('button.dk,.dk{transition:transform .5s cubic-bezier(.2,.9,.25,1.12),opacity .35s}','button.dk,.dk{transition:transform .55s cubic-bezier(.2,.85,.25,1.06),opacity .35s,filter .45s}')
POS5="""(d, a, play) => { const T = { '0': [34, 1, 1, 6, 1], '-1': [-80, 0.88, 1, 5, 0.7], '-2': [-162, 0.77, 1, 4, 0.48], '-3': [-222, 0.68, 1, 3, 0.32], '1': [296, 1, 1, 7, 1] };
      const v = T[d] || [d < 0 ? -260 : 430, 0.66, 0, 1, 0.3];
      return play ? { x: '0px', s: 1, o: a === 0 ? 1 : 0, z: a === 0 ? 6 : 1, br: 1 } : { x: v[0] + 'px', s: v[1], o: v[2], z: v[3], br: v[4] }; }"""
def S1():
    cards=''.join(f'''<button class="dk" onClick="{H('p.o%d.go'%i)}" aria-label="{r['name']}" style="position: absolute; left: 50%; top: 12px; width: 228px; height: 228px; margin-left: -114px; border-radius: 30px; overflow: hidden; background: #0f1220; box-shadow: -16px 12px 30px rgba(0,0,0,.5); transform: translateX({H('p.o%d.x'%i)}) scale({H('p.o%d.s'%i)}); opacity: {H('p.o%d.o'%i)}; z-index: {H('p.o%d.z'%i)}; pointer-events: {H('p.o%d.pe'%i)}; filter: brightness({H('p.o%d.br'%i)})">
<img alt="" src="{B('oc%d'%i)}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover">
<span style="position: absolute; left: 14px; top: 13px; font: 700 13px/1 {ZM}; letter-spacing: .08em; color: #4a3a2e">{r['no']}</span>
</button>
''' for i,r in enumerate(R3))
    stage=f'<div style="position: relative; height: 254px; margin: 0 -16px; overflow: hidden">\n{cards}</div>'
    PH=442;T=20+64+254+PH+24
    body=root(T,HEAD+'\n'+stage+f'\n<sc-if value="{H("isB")}" hint-placeholder-val="{H("true")}">\n{nav()}\n</sc-if>\n<sc-if value="{H("ip.any")}" hint-placeholder-val="{H("false")}">\n<div style="height: 14px"></div>\n</sc-if>\n'+panel(PH-56,PH-14))
    js=script(POS5).replace("return { p, is, ip, st, isB: !play,","ip.any = play;\n    return { p, is, ip, st, isB: !play,")
    write('Stack1.dc.html',page('レシピC 重なるカード',390,T,body,js,CSS5));return T
if __name__=='__main__':
    h=S1();P=os.path.join(OUT,'canvas.json');c=json.load(open(P))
    if not any(x['id']=='p5' for x in c['pages']):c['pages'].append({"id":"p5","name":"5回目 重なるカード"})
    c['launch']={"view":"canvas","page":"p5"}
    c['boards']['Stack1.dc.html']={"x":0,"y":0,"w":390,"h":h,"title":"レシピC 重なるカード","page":"p5","is_interactive":True}
    if 'Stack1.dc.html' not in c['order']:c['order'].append('Stack1.dc.html')
    c['notes']['t5k']={"x":0,"y":-240,"text":"レシピC：写真のように、カードが重なって奥へならぶ","kind":"title1","maxW":900,"page":"p5"}
    json.dump(c,open(P,'w'),ensure_ascii=False,indent=0);print(h)
