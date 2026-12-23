# 6回目：睡眠プログラムのカード（背景＋手前の絵）を4案。絵は自作の線画・切り絵（アプリの今の絵とは別もの）
from common import *
S=[('sheep','羊を数える','やさしい声が、羊を1匹ずつかぞえます。','#26357a','#93a9ee'),('ono','オノマトペと音','ささやく言葉に、ぴったりの音を重ねました。','#56305f','#e6a8d2'),
   ('noise','ノイズコレクション','ホワイト、ピンク、ブラウン。色のちがうノイズを集めました。','#1d4a55','#8ed4cf'),('medi','瞑想','声にしたがって、からだの力をぬいていきます。','#2a4a44','#a9ddb3'),('story','朗読','静かな声で読む、短いおはなし。','#5a3232','#ebb690')]
LINE={'sheep':'<path d="M30 74c-12-2-14-18-3-22c-2-13 14-18 21-9c6-11 24-9 26 3c12-2 20 12 11 21c4 9-6 17-14 12c-7 8-20 7-24-1c-7 5-16 2-17-4z"></path><path d="M27 60c-8 0-12 8-8 15c3 5 10 5 13 0"></path><path d="M46 88v10M72 88v10"></path>',
 'ono':'<path d="M26 30h62a14 14 0 0 1 14 14v20a14 14 0 0 1-14 14H54l-16 14V78H26a14 14 0 0 1-14-14V44a14 14 0 0 1 14-14z"></path><path d="M28 55c6-8 12 8 18 0s12 8 18 0s12 8 18 0"></path>',
 'noise':'<path d="M8 40c14-14 24 14 38 0s24 14 38 0s22 10 28 2"></path><path d="M8 62c14-14 24 14 38 0s24 14 38 0s22 10 28 2"></path><path d="M8 84c14-14 24 14 38 0s24 14 38 0s22 10 28 2"></path>',
 'medi':'<path d="M60 18c14 16 19 27 19 35a19 19 0 0 1-38 0c0-8 5-19 19-35z"></path><ellipse cx="60" cy="90" rx="46" ry="10"></ellipse><ellipse cx="60" cy="90" rx="26" ry="5"></ellipse>',
 'story':'<path d="M60 44c-12-8-28-10-44-6v52c16-4 32-2 44 6c12-8 28-10 44-6V38c-16-4-32-2-44 6z"></path><path d="M60 44v52"></path><path d="M88 12l2.500 7l7 2.500l-7 2.500l-2.500 7l-2.500-7l-7-2.500l7-2.500z"></path>'}
FILL={'sheep':lambda c,d:f'<g fill="{c}"><ellipse cx="60" cy="62" rx="34" ry="24"></ellipse><circle cx="36" cy="52" r="14"></circle><circle cx="54" cy="42" r="15"></circle><circle cx="76" cy="44" r="14"></circle><circle cx="90" cy="58" r="13"></circle><rect x="44" y="80" width="6" height="18" rx="3"></rect><rect x="72" y="80" width="6" height="18" rx="3"></rect></g><ellipse cx="25" cy="64" rx="11" ry="13" fill="{d}"></ellipse>',
 'ono':lambda c,d:f'<path d="M26 30h62a14 14 0 0 1 14 14v20a14 14 0 0 1-14 14H54l-16 14V78H26a14 14 0 0 1-14-14V44a14 14 0 0 1 14-14z" fill="{c}"></path><path d="M28 55c6-8 12 8 18 0s12 8 18 0s12 8 18 0" fill="none" stroke="{d}" stroke-width="4" stroke-linecap="round"></path>',
 'noise':lambda c,d:''.join(f'<rect x="{10+i*11}" y="{60-h}" width="7" height="{h*2}" rx="3.500" fill="{c if i%3 else d}"></rect>' for i,h in enumerate([10,22,34,18,40,26,12,30,20,8])),
 'medi':lambda c,d:f'<path d="M60 18c14 16 19 27 19 35a19 19 0 0 1-38 0c0-8 5-19 19-35z" fill="{c}"></path><ellipse cx="60" cy="90" rx="46" ry="10" fill="none" stroke="{c}" stroke-width="3"></ellipse><ellipse cx="60" cy="90" rx="26" ry="5" fill="{d}"></ellipse>',
 'story':lambda c,d:f'<path d="M60 44c-12-8-28-10-44-6v52c16-4 32-2 44 6z" fill="{c}"></path><path d="M60 44c12-8 28-10 44-6v52c-16-4-32-2-44 6z" fill="{d}"></path><path d="M88 12l2.500 7l7 2.500l-7 2.500l-2.500 7l-2.500-7l-7-2.500l7-2.500z" fill="{c}"></path>'}
def line(k,size,col,sw):return f'<svg width="{size}" height="{size}" viewBox="0 0 120 120" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{LINE[k]}</svg>'
def fill(k,size,c,d):return f'<svg width="{size}" height="{size}" viewBox="0 0 120 120" aria-hidden="true">{FILL[k](c,d)}</svg>'
AH=118
def art1(k,a,b):  # 夜空と切り絵
    stars=''.join(f'<i style="position: absolute; left: {x}px; top: {y}px; width: {r}px; height: {r}px; border-radius: 50%; background: #fff; opacity: {o}"></i>' for x,y,r,o in [(30,22,2,.8),(72,40,1.5,.6),(118,18,2,.7),(160,34,1.5,.5),(204,16,2,.8),(250,44,1.5,.6),(300,24,2,.7)])
    return (f'<div style="position: relative; height: {AH}px; overflow: hidden; background: linear-gradient(180deg, {mix(a,"#0c1024",.7)} 0%, {a} 62%, {mix(a,b,.72)} 100%)">{stars}'
      f'<i style="position: absolute; left: 34px; top: 20px; width: 30px; height: 30px; border-radius: 50%; background: #f3e7b0; box-shadow: 0 0 22px rgba(243,231,176,.5)"></i>'
      f'<i style="position: absolute; left: -40px; bottom: -64px; width: 300px; height: 110px; border-radius: 50%; background: {mix(a,"#0c1024",.55)}"></i><i style="position: absolute; right: -60px; bottom: -74px; width: 320px; height: 120px; border-radius: 50%; background: {mix(a,"#0c1024",.35)}"></i>'
      f'<span style="position: absolute; right: 34px; bottom: 4px; display: grid; filter: drop-shadow(0 3px 0 rgba(0,0,0,.18))">{fill(k,96,"#f1e5c3",mix(b,"#f1e5c3",.5))}</span></div>')
def art2(k,a,b):  # 一色の地に、金の線画を大きく
    return (f'<div style="position: relative; height: {AH}px; overflow: hidden; background: radial-gradient(120% 140% at 80% 40%, {mix(a,"#ffffff",.9)} 0%, {mix(a,"#0c1024",.8)} 70%)">'
      f'<i style="position: absolute; inset: 9px; border: 1px solid rgba(230,218,146,.35); border-radius: 14px"></i>'
      f'<span style="position: absolute; right: -14px; top: -22px; display: grid; opacity: .95">{line(k,170,GOLD,2.4)}</span></div>')
def art3(k,a,b):  # にじむ光と、白い細い線
    return (f'<div style="position: relative; height: {AH}px; overflow: hidden; background: radial-gradient(60% 90% at 18% 20%, {mix(b,a,.55)} 0%, rgba(0,0,0,0) 70%), radial-gradient(50% 80% at 78% 78%, {mix(b,"#ffffff",.7)} 0%, rgba(0,0,0,0) 72%), radial-gradient(40% 70% at 60% 10%, {mix(a,"#7a5ad6",.5)} 0%, rgba(0,0,0,0) 70%), {mix(a,"#0c1024",.6)}">'
      f'<span style="position: absolute; right: 28px; top: 50%; margin-top: -42px; width: 84px; height: 84px; border-radius: 50%; background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.35); display: grid; place-items: center">{line(k,58,"#ffffff",3.2)}</span></div>')
def art4(k,a,b):  # 紙のコラージュ
    return (f'<div style="position: relative; height: {AH}px; overflow: hidden; background: #ece2cb">'
      f'<i style="position: absolute; right: 18px; top: 12px; width: 150px; height: 104px; border-radius: 18px 26px 14px 30px; background: {mix(b,"#ece2cb",.75)}; transform: rotate(-4deg)"></i><i style="position: absolute; right: 120px; top: 60px; width: 70px; height: 70px; border-radius: 50%; background: {mix(a,"#ece2cb",.35)}; opacity: .5"></i>'
      f'<span style="position: absolute; right: 40px; bottom: 6px; display: grid; transform: rotate(3deg)">{fill(k,100,a,mix(a,"#ece2cb",.45))}</span>'
      f'<i style="position: absolute; left: 18px; top: 18px; width: 54px; height: 4px; border-radius: 2px; background: {a}; opacity: .7"></i><i style="position: absolute; left: 18px; top: 28px; width: 30px; height: 4px; border-radius: 2px; background: {a}; opacity: .4"></i></div>')
def card(k,t,d,a,b,art):
    return (f'<div style="border-radius: 22px; overflow: hidden; border: 1px solid rgba(226,210,138,.25); background: {CARD}">{art(k,a,b)}'
      f'<div style="padding: 13px 18px 15px"><b style="display: block; font: 700 18px/1.35 {ZM}">{t}</b><p style="margin: 4px 0 0; font-size: 12px; line-height: 1.6; color: {MU}">{d}</p></div></div>')
def board(n,title,note,art):
    H=74+5*(AH+78+14)+10
    body=(f'<div class="rt" style="width: 390px; height: {H}px; box-sizing: border-box; padding: 20px 16px; background: {BG}; color: {TX}; font-family: {NS}; display: flex; flex-direction: column; gap: 14px; overflow: hidden">'
      f'<div><b style="display: block; font: 700 17px/1.4 {ZM}">{title}</b><p style="margin: 2px 0 0; font-size: 11.5px; line-height: 1.5; color: {MU}">{note}</p></div>'+''.join(card(*s,art) for s in S)+'</div>')
    write(f'Prog{n}.dc.html',page(title,390,H,body,'class Component extends DCLogic {\n  renderVals() { return {}; }\n}'));return H
if __name__=='__main__':
    B=[(1,'案1 夜空と切り絵','夜空に月と丘。主役は紙の切り絵のシルエット。',art1),(2,'案2 一色の地に金の線画','濃い一色に、金の線画を大きくはみ出させる。',art2),(3,'案3 にじむ光と白い線','ぼんやりした光の上に、白い細い線の印。',art3),(4,'案4 紙のコラージュ','明るい紙の上に、色紙と切り絵を重ねる。',art4)]
    hs=[board(n,t,nt,a) for n,t,nt,a in B];json.dump({'h':hs,'titles':[b[1] for b in B]},open(os.path.join(HERE,'prog1.json'),'w'),ensure_ascii=False);print(hs)
