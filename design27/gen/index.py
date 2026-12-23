# キャンバスの目次（project/canvas.json）に、2回目のページと新しいアートボードを足す
import json,os,sys
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','project','canvas.json');c=json.load(open(P))
c['pages']=[{"id":"p1","name":"1回目の案"},{"id":"p2","name":"2回目 気分とレシピ"}];c['launch']={"view":"canvas","page":"p2"}
ROWS=[('m','いまの気分は？（仕組みは今のまま、見た目の案）',0,[('Kibun1.dc.html','気分1 下線のタブと絵のカード',372),('Kibun2.dc.html','気分2 色のチップと一覧',550),('Kibun3.dc.html','気分3 アイコンつきチップと表紙の棚',392)]),
      ('r','レシピ画面（3つの方向）',None,[('RecipeA.dc.html','レシピA 流れが見えるカード',0),('RecipeB.dc.html','レシピB お品書き',0),('RecipeC.dc.html','レシピC 1枚ずつめくる',0)]),
      ('x','レシピに足せるもの（提案）',None,[('Plus1.dc.html','提案1 おまかせ',0),('Plus2.dc.html','提案2 こんだて',0),('Plus3.dc.html','提案3 ひな形からつくる',0),('Plus4.dc.html','提案4 月が満ちるレシピ帳',0)])]
import re
H={}
for f in os.listdir(os.path.dirname(P)):
    if f.endswith('.dc.html'):
        m=re.search(r'"\$preview":\{"width":(\d+),"height":(\d+)\}',open(os.path.join(os.path.dirname(P),f)).read())
        if m:H[f]=int(m.group(2))
y=0
for key,title,_,items in ROWS:
    items=[(f,t,H.get(f,h)) for f,t,h in items if os.path.exists(os.path.join(os.path.dirname(P),f))]
    if not items:continue
    for i,(f,t,h) in enumerate(items):
        c['boards'][f]={"x":i*470,"y":y,"w":390,"h":h,"title":t,"page":"p2","is_interactive":True}
        if f not in c['order']:c['order'].append(f)
    c['notes']['t2'+key]={"x":0,"y":y-240,"text":title,"kind":"title1","maxW":max(860,len(items)*470-80),"page":"p2"}
    y+=max(h for _,_,h in items)+410
json.dump(c,open(P,'w'),ensure_ascii=False,indent=0);print(json.dumps({k:v for k,v in c['boards'].items() if v.get('page')=='p2'},ensure_ascii=False))
