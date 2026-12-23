# 5回目：レシピCのまま、カードのデザインだけを6通り（めくり方・下の説明・再生中の画面は共通）
#  1 重なるカード　2 写真（白ふち）　3 お皿（まる）　4 手札（縦長のカードを扇に）　5 アーチの窓　6 切手
from rec3 import *
PAPER='#f6efe2';PINK='#3a3128';PSUB='#7a6e60'
CSS6=CSS.replace('button.dk,.dk{transition:transform .5s cubic-bezier(.2,.9,.25,1.12),opacity .35s}','button.dk,.dk{transition:transform .55s cubic-bezier(.2,.85,.25,1.06),opacity .35s,filter .45s}')
def pos_js(T,hl,hr):
    return "(d, a, play) => { const T = %s; const v = T[d] || (d < 0 ? %s : %s); const f = play ? (a === 0 ? [0, 0, 0, 1, 1, 6, 1] : [v[0], v[1], v[2], v[3], 0, 1, v[6]]) : v; return { x: f[0] + 'px', y: f[1] + 'px', rot: f[2] + 'deg', s: f[3], o: f[4], z: f[5], br: f[6] }; }"%(json.dumps({str(k):v for k,v in T.items()}),json.dumps(hl),json.dumps(hr))
def board(fn,title,W,Hc,outer,inner,T,hl,hr,origin='50% 50%'):
    cards=''.join(f'''<button class="dk" onClick="{H('p.o%d.go'%i)}" aria-label="{r['name']}" style="position: absolute; left: 50%; top: 12px; width: {W}px; height: {Hc}px; margin-left: -{W//2}px; {outer(i,r)}; transform-origin: {origin}; transform: translateX({H('p.o%d.x'%i)}) translateY({H('p.o%d.y'%i)}) rotate({H('p.o%d.rot'%i)}) scale({H('p.o%d.s'%i)}); opacity: {H('p.o%d.o'%i)}; z-index: {H('p.o%d.z'%i)}; pointer-events: {H('p.o%d.pe'%i)}; filter: brightness({H('p.o%d.br'%i)})">
{inner(i,r)}
</button>
''' for i,r in enumerate(R3))
    SH=Hc+30;PH=442;T_=20+64+SH+PH+24
    stage=f'<div style="position: relative; height: {SH}px; margin: 0 -16px; overflow: hidden">\n{cards}</div>'
    body=root(T_,HEAD+'\n'+stage+f'\n<sc-if value="{H("isB")}" hint-placeholder-val="{H("true")}">\n{nav()}\n</sc-if>\n<sc-if value="{H("ip.any")}" hint-placeholder-val="{H("false")}">\n<div style="height: 14px"></div>\n</sc-if>\n'+panel(PH-56,PH-14))
    js=script(pos_js(T,hl,hr)).replace("return { p, is, ip, st, isB: !play,","ip.any = play;\n    return { p, is, ip, st, isB: !play,")
    write(fn,page(title,390,T_,body,js,CSS6));return T_
IMG=lambda i,st:f'<img alt="" src="{B("oc%d"%i)}" style="{st}">'
NO=lambda r,st:f'<span style="{st}">{r["no"]}</span>'
SPEC=[
 # 1 重なるカード（iPhoneのアプリ切りかえのように、左の奥へ重なる）
 ('Card1.dc.html','カード1 重なるカード',228,228,
  lambda i,r:'border-radius: 30px; overflow: hidden; background: #0f1220; box-shadow: -16px 12px 30px rgba(0,0,0,.5)',
  lambda i,r:IMG(i,'position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover')+NO(r,f'position: absolute; left: 14px; top: 13px; font: 700 13px/1 {ZM}; letter-spacing: .08em; color: #4a3a2e'),
  {0:[34,0,0,1,1,6,1],-1:[-80,0,0,.88,1,5,.7],-2:[-162,0,0,.77,1,4,.48],-3:[-222,0,0,.68,1,3,.32],1:[296,0,0,1,1,7,1]},[-260,0,0,.66,0,1,.3],[430,0,0,1,0,1,1],'50% 50%'),
 # 2 写真（白いふちの写真。少しかたむけて置く）
 ('Card2.dc.html','カード2 写真（白ふち）',212,256,
  lambda i,r:f'border-radius: 5px; background: {PAPER}; box-shadow: 0 14px 30px rgba(0,0,0,.5); display: flex; flex-direction: column; padding: 10px 10px 0; box-sizing: border-box',
  lambda i,r:IMG(i,'flex: none; width: 192px; height: 192px; object-fit: cover; border-radius: 2px')+f'<span style="flex: 1; display: flex; align-items: center; justify-content: center; gap: 7px; min-width: 0"><span style="flex: none; font: 700 10.5px/1 {ZM}; letter-spacing: .06em; color: {PSUB}">{r["no"]}</span><b style="min-width: 0; font: 700 13px/1.3 {ZM}; color: {PINK}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{r["name"]}</b></span>',
  {0:[0,0,-2,1,1,6,1],-1:[-190,16,-9,.86,1,4,.78],1:[190,16,8,.86,1,4,.78]},[-380,24,-14,.8,0,1,.7],[380,24,14,.8,0,1,.7],'50% 50%'),
 # 3 お皿（まるい皿にのせる。左右は小さく弧をえがく）
 ('Card3.dc.html','カード3 お皿',232,232,
  lambda i,r:f'border-radius: 50%; background: radial-gradient(circle, #fffaf0 0 62%, #efe5d2 63% 100%); box-shadow: inset 0 0 0 1px rgba(58,49,40,.12), inset 0 -6px 14px rgba(58,49,40,.12), 0 16px 34px rgba(0,0,0,.5)',
  lambda i,r:IMG(i,'position: absolute; left: 24px; top: 24px; width: 184px; height: 184px; object-fit: cover; border-radius: 50%; box-shadow: 0 0 0 1px rgba(58,49,40,.1)')+NO(r,f'position: absolute; left: 6px; top: 14px; padding: 6px 9px 5px; border-radius: 999px; background: {INK}; color: {GOLD}; font: 700 11px/1 {ZM}; letter-spacing: .06em; box-shadow: 0 3px 8px rgba(0,0,0,.3)'),
  {0:[0,0,0,1,1,6,1],-1:[-176,30,0,.5,1,4,.8],1:[176,30,0,.5,1,4,.8],-2:[-256,78,0,.3,.7,3,.6],2:[256,78,0,.3,.7,3,.6]},[-330,120,0,.22,0,1,.5],[330,120,0,.22,0,1,.5],'50% 50%'),
 # 4 手札（縦長のカード。左右は扇のように開く）
 ('Card4.dc.html','カード4 手札',176,248,
  lambda i,r:f'border-radius: 18px; background: linear-gradient(165deg, #2a3356, #1a2038); border: 1px solid rgba(230,218,146,.6); box-sizing: border-box; box-shadow: 0 14px 30px rgba(0,0,0,.5)',
  lambda i,r:f'<span style="position: absolute; inset: 7px; border-radius: 12px; border: 1px solid rgba(230,218,146,.35)"></span>'+NO(r,f'position: absolute; left: 0; right: 0; top: 19px; text-align: center; font: 700 12px/1 {ZM}; letter-spacing: .14em; color: {GOLD}')+IMG(i,'position: absolute; left: 50%; top: 46px; width: 124px; height: 124px; margin-left: -62px; object-fit: cover; border-radius: 50%; box-shadow: 0 0 0 3px rgba(230,218,146,.5)')+f'<b style="position: absolute; left: 14px; right: 14px; top: 182px; height: 44px; display: grid; place-items: center; text-align: center; font: 700 13.5px/1.35 {ZM}; color: {TX}">{r["name"]}</b>',
  {0:[0,0,0,1,1,6,1],-1:[-112,6,-13,.92,1,5,.78],1:[112,6,13,.92,1,5,.78],-2:[-204,30,-26,.86,1,4,.56],2:[204,30,26,.86,1,4,.56]},[-290,70,-38,.8,0,1,.4],[290,70,38,.8,0,1,.4],'50% 130%'),
 # 5 アーチの窓（窓の向こうに絵が見える）
 ('Card5.dc.html','カード5 アーチの窓',204,252,
  lambda i,r:'border-radius: 102px 102px 14px 14px; overflow: hidden; background: #0f1220; box-shadow: 0 0 0 4px #d8c98a, 0 0 0 5px rgba(0,0,0,.25), 0 16px 34px rgba(0,0,0,.5)',
  lambda i,r:IMG(i,'position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover')+f'<i style="position: absolute; left: 50%; top: 0; bottom: 0; width: 3px; margin-left: -1.5px; background: rgba(216,201,138,.9)"></i><i style="position: absolute; left: 0; right: 0; top: 118px; height: 3px; background: rgba(216,201,138,.9)"></i><span style="position: absolute; left: 0; right: 0; bottom: 0; height: 34px; background: #d8c98a; display: grid; place-items: center; font: 700 12px/1 {ZM}; letter-spacing: .12em; color: {INK}">{r["no"]}</span>',
  {0:[0,0,0,1,1,6,1],-1:[-212,10,0,.84,1,4,.6],1:[212,10,0,.84,1,4,.6]},[-420,10,0,.84,0,1,.5],[420,10,0,.84,0,1,.5],'50% 50%'),
 # 6 切手（ふちがギザギザ。額面は「分」）
 ('Card6.dc.html','カード6 切手',224,256,
  lambda i,r:f'background: {PAPER}; -webkit-mask: radial-gradient(circle 5px at 50% 50%, transparent 97%, #000) -8px -8px / 16px 16px, linear-gradient(#000 0 0) center / calc(100% - 16px) calc(100% - 16px) no-repeat; mask: radial-gradient(circle 5px at 50% 50%, transparent 97%, #000) -8px -8px / 16px 16px, linear-gradient(#000 0 0) center / calc(100% - 16px) calc(100% - 16px) no-repeat',
  lambda i,r:IMG(i,'position: absolute; left: 18px; top: 18px; width: 188px; height: 180px; object-fit: cover; border-radius: 2px')+f'<span style="position: absolute; right: 24px; top: 24px; font: 700 26px/1 {ZM}; color: #4a3a2e">{r["mins"]}<span style="font-size: 11px; margin-left: 1px">分</span></span><span style="position: absolute; left: 20px; right: 20px; bottom: 18px; height: 34px; display: flex; align-items: center; justify-content: space-between; color: {PINK}"><span style="font: 700 11px/1 {ZM}; letter-spacing: .22em">ねおちレシピ</span><span style="font: 700 12px/1 {ZM}; letter-spacing: .08em">{r["no"]}</span></span>',
  {0:[0,0,0,1,1,6,1],-1:[-204,12,-6,.8,1,4,.75],1:[204,12,6,.8,1,4,.75]},[-400,16,-10,.76,0,1,.6],[400,16,10,.76,0,1,.6],'50% 50%'),
]
if __name__=='__main__':
    P=os.path.join(OUT,'canvas.json');c=json.load(open(P))
    for k in ['Stack1.dc.html']:
        c['boards'].pop(k,None)
        if k in c['order']:c['order'].remove(k)
    if os.path.exists(os.path.join(OUT,'Stack1.dc.html')):os.remove(os.path.join(OUT,'Stack1.dc.html'))
    c['pages']=[x for x in c['pages'] if x['id']!='p5']+[{"id":"p5","name":"5回目 カードのデザイン6案"}];c['launch']={"view":"canvas","page":"p5"}
    for k,(fn,title,W,Hc,outer,inner,T,hl,hr,org) in enumerate(SPEC):
        h=board(fn,title,W,Hc,outer,inner,T,hl,hr,org)
        c['boards'][fn]={"x":(k%3)*470,"y":(k//3)*1260,"w":390,"h":h,"title":title,"page":"p5","is_interactive":True}
        if fn not in c['order']:c['order'].append(fn)
    c['notes']['t5k']={"x":0,"y":-240,"text":"レシピC：カードのデザインだけ6通り","kind":"title1","maxW":1330,"page":"p5"}
    json.dump(c,open(P,'w'),ensure_ascii=False,indent=0);print([ (k,v['h']) for k,v in c['boards'].items() if v.get('page')=='p5'])
