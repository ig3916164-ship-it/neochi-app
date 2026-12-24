# Ellis：作り直す羊をえらぶ（外れている羊＋7・8で終わる羊）と、読みをひらがなにした文を作る
import json,sys,numpy as np
sys.path.insert(0,'../sheep');import nums
nums_h={4:'よんひゃっぴき',5:'ごひゃっぴき'}
hiki=lambda n:nums_h[n//100] if n in(400,500) else nums.hiki(n)
R=[r for r in json.load(open('measure.json'))['E'] if r and r[2] is not None]
a=np.array([r[1:] for r in R],float);med=np.median(a[:,1]);mr=np.median(a[:,2]);L=[]
for r in R:
    n=r[0];why=[]
    if abs(r[2]-med)>2:why.append('高さ')
    if r[3]>mr*1.6 or r[3]<mr*.5:why.append('抑揚')
    if n%10 in(7,8):why.append('読み')
    if why:L.append(dict(n=n,why=why,text='羊が、'+hiki(n)+'。',dev=round(r[2]-med,1),rng=r[3]))
json.dump(L,open('ellis_redo.json','w'),ensure_ascii=False,indent=0)
print(len(L),'匹 / 文字数 1回ぶん',sum(len(x['text']) for x in L));print([x['n'] for x in L if '読み' not in x['why']]);print(L[:3])
