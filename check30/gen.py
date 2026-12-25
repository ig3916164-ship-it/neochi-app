import json,sys,re
sys.path.insert(0,'/home/claude/work/proto28/b8');from recipes import RC
from data import R,SNACK
s=open('/home/claude/neochi-app/www/index.html',encoding='utf8').read();i=s.index('const CATALOG=')+14;d=0;j=i
while True:
    c=s[j]
    if c=='[':d+=1
    elif c==']':
        d-=1
        if d==0:break
    j+=1
C=json.loads(s[i:j+1]);vis={x['n'] for x in C if not x.get('hid') and not x.get('missing') and x.get('file')};hid={x['n'] for x in C}-vis
rc={r[0]:r for r in RC};assert [r[0] for r in R]==[r[0] for r in RC],'順番'
tot=0;warn=[];out=[]
for n,(k,items,memo) in enumerate(R,1):
    _,name,_,base,_,_,st=rc[k];L=[f'### {n}. {name}','',f'いまの音：{" → ".join(st)}','']
    if memo:L+=[memo,'']
    if k=='snack':
        for g,its in SNACK:
            L+=[f'**{g}**','']+[f'- [ ] {x}' for x in its]+['']
            tot+=len(its)
            for x in its:
                nm=x.split('（')[0]
                if nm in vis:warn.append((k,nm))
    else:
        L+=[f'- [ ] {x}' for x in items]+['']
        tot+=len(items)
        for x in items:
            nm=x.split('（')[0]
            if nm in vis:warn.append((k,nm,'今の一覧にある'))
            if '前にあった' in x:
                m=re.search('前にあった「([^」]+)」',x);q=m.group(1) if m else nm
                if not any(q==h or q in h for h in hid):warn.append((k,q,'かくしの一覧に見つからない'))
    out.append('\n'.join(L).rstrip())
print('案の数',tot,'注意',warn)
G=[(0,5),(5,10),(10,15),(15,20),(20,25),(25,30)]
for gi,(a,b) in enumerate(G,1):
    open(f'g{gi}.md','w',encoding='utf8').write('\n\n'.join(out[a:b])+'\n');print(f'g{gi}.md',len('\n\n'.join(out[a:b])))
json.dump({'tot':tot},open('tot.json','w'))
