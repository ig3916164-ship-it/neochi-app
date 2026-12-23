# 台本を、音読さんの1回ぶん（朗読は150文字まで、瞑想は125文字まで、文は6つまで）に分ける
import json,re
from texts27 import ALL
TST='眠る前の読み聞かせです。静かに、とてもゆっくり、やさしく読んでください。文と文のあいだに、たっぷり間をあけて。ささやき声にはせず、息の音や口の音は立てないでください。文章は一字一句そのまま、全部読んでください'
TMD='眠る前の瞑想のガイドです。とてもゆっくり、落ち着いた静かな声で。一文ごとに長い間をあけて、相手の呼吸を待つように読んでください。ささやき声にはせず、息の音や口の音は立てないでください。文章は一字一句そのまま、全部読んでください'
jobs=[];meta={}
for name,L in ALL.items():
    med=name.startswith('medi');lim=125 if med else 150;units=[]
    for t,g in L:
        ss=[x for x in re.findall(r'[^。]*。',t)];assert ''.join(ss)==t,t
        for i,x in enumerate(ss):units.append((x,g if i==len(ss)-1 else (2.5 if med else 1.3)))
    cur=[];n=0;chunks=[]
    for u in units:
        if cur and (n+len(u[0])>lim or len(cur)>=6):chunks.append(cur);cur=[];n=0
        cur.append(u);n+=len(u[0])
    if cur:chunks.append(cur)
    for i,c in enumerate(chunks):
        key=f'{name}_{i:03d}';jobs.append(dict(key=key,voice='Ellis',text=''.join(x for x,_ in c),tone=TMD if med else TST,speed=3,pitch=0,seed='1118064403'));meta[key]=[g for _,g in c]
    print(name,'回数',len(chunks),'文',len(units))
json.dump(jobs,open('jobs27.json','w'),ensure_ascii=False);json.dump(meta,open('meta27.json','w'))
print('jobs',len(jobs),'chars',sum(len(j['text']) for j in jobs),'max',max(len(j['text']) for j in jobs))
