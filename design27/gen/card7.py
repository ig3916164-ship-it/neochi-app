# カード7：ユーザーが送った見本（上に絵、下に濃い色の帯、右に大きな番号、うしろに色の面）のイメージ
from cards6 import *
def C7():
    W,Hc=214,268
    outer=lambda i,r:'border-radius: 16px; overflow: hidden; background: #2b2748; box-shadow: 0 18px 34px rgba(0,0,0,.5)'
    def inner(i,r):
        return (IMG(i,'position: absolute; left: 0; top: 0; width: 100%; height: 172px; object-fit: cover')+
          f'<span style="position: absolute; left: 0; right: 0; top: 0; height: 172px; background: linear-gradient(180deg, rgba(64,48,110,.18) 0%, rgba(43,39,72,.1) 55%, #2b2748 100%)"></span>'
          f'<span style="position: absolute; right: 12px; top: 146px; font: 700 38px/1 {ZM}; letter-spacing: .02em; color: #fff">{r["no"][1:]}</span>'
          f'<b style="position: absolute; left: 16px; right: 58px; top: 177px; font: 700 14.5px/1.35 {ZM}; color: #fff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{r["name"]}</b>'
          f'<i style="position: absolute; left: 16px; right: 16px; top: 204px; height: 1.5px; background: linear-gradient(90deg, {GOLD} 0 34px, rgba(255,255,255,.22) 34px)"></i>'
          f'<span style="position: absolute; left: 16px; right: 16px; top: 214px; font-size: 10.5px; line-height: 1.6; color: rgba(255,255,255,.72); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; text-align: left">{r["desc"]}</span>')
    T={0:[0,0,0,1,1,6,1],-1:[-224,14,0,.9,1,4,.55],1:[224,14,0,.9,1,4,.55]}
    cards=''.join(f'''<button class="dk" onClick="{H('p.o%d.go'%i)}" aria-label="{r['name']}" style="position: absolute; left: 50%; top: 14px; width: {W}px; height: {Hc}px; margin-left: -{W//2}px; {outer(i,r)}; transform: translateX({H('p.o%d.x'%i)}) translateY({H('p.o%d.y'%i)}) rotate({H('p.o%d.rot'%i)}) scale({H('p.o%d.s'%i)}); opacity: {H('p.o%d.o'%i)}; z-index: {H('p.o%d.z'%i)}; pointer-events: {H('p.o%d.pe'%i)}; filter: brightness({H('p.o%d.br'%i)})">
{inner(i,r)}
</button>
''' for i,r in enumerate(R3))
    # うしろの色の面：いまのレシピの色に変わる
    blob=f'<i style="position: absolute; left: 50%; top: 56px; width: 286px; height: 250px; margin-left: -143px; border-radius: 70px; background: {H("dk.col")}; opacity: .9; transition: background .5s"></i>'
    SH=Hc+40;PH=442;T_=20+64+SH+PH+24
    stage=f'<div style="position: relative; height: {SH}px; margin: 0 -16px; overflow: hidden">\n{blob}\n{cards}</div>'
    body=root(T_,HEAD+'\n'+stage+f'\n<sc-if value="{H("isB")}" hint-placeholder-val="{H("true")}">\n{nav()}\n</sc-if>\n<sc-if value="{H("ip.any")}" hint-placeholder-val="{H("false")}">\n<div style="height: 14px"></div>\n</sc-if>\n'+panel(PH-56,PH-14))
    js=script(pos_js(T,[-440,14,0,.9,0,1,.5],[440,14,0,.9,0,1,.5])).replace("return { p, is, ip, st, isB: !play,","ip.any = play;\n    return { p, is, ip, st, isB: !play,")
    write('Card7.dc.html',page('カード7 見本のイメージ',390,T_,body,js,CSS6));return T_
if __name__=='__main__':
    h=C7();P=os.path.join(OUT,'canvas.json');c=json.load(open(P))
    c['boards']['Card7.dc.html']={"x":1410,"y":0,"w":390,"h":h,"title":"カード7 見本のイメージ","page":"p5","is_interactive":True}
    if 'Card7.dc.html' not in c['order']:c['order'].append('Card7.dc.html')
    c['notes']['t5k']['maxW']=1800;c['launch']={"view":"canvas","page":"p5"}
    json.dump(c,open(P,'w'),ensure_ascii=False,indent=0);print(h)
