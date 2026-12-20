import json,os,re,sys,collections
sys.path.insert(0,'/home/claude/work')
from icons_map import KW,GENERIC
from svgpathtools import parse_path
D='/home/claude/work/tabler/node_modules/@tabler/icons/icons/outline/'
have=set(f[:-4] for f in os.listdir(D))
d=json.load(open('/home/claude/work/icons_now.json'))
g=collections.defaultdict(list)
for x in d: g[x['icon']].append(x)
used=set();unq={};gi=0
def pick(n):
    global gi
    for kw,cs in KW:
        if kw in n:
            for c in cs:
                if c in have and c not in used: return c
    while gi<len(GENERIC):
        c=GENERIC[gi];gi+=1
        if c in have and c not in used: return c
    for c in sorted(have):
        if c not in used and not re.search(r'(off|filled|-x|bitcoin|dollar|code|cog)$',c): return c
for k,v in g.items():
    for x in v[1:]:
        c=pick(x['n']);used.add(c);unq[x['id']]='tb_'+c.replace('-','_')
def close_d(dstr):
    out=[]
    for sp in re.split(r'(?=[Mm])',dstr.strip()):
        if not sp.strip():continue
        t=sp.strip()
        if not re.search(r'[zZ]\s*$',t):
            try:
                pth=parse_path(t)
                if len(pth) and abs(pth.start-pth.end)<0.35: t=t+'Z'
            except Exception: pass
        out.append(t)
    return out
def conv(name):
    svg=open(D+name+'.svg').read()
    els=[]
    for m in re.finditer(r'<(path|circle|rect|ellipse|line|polyline|polygon)\b([^>]*)/?>',svg):
        tag,attrs=m.group(1),m.group(2)
        if 'stroke="none"' in attrs: continue
        A=dict(re.findall(r'([\w-]+)="([^"]*)"',attrs))
        if tag=='path':
            parts=close_d(A['d']);els.append('<path d="%s"/>'%(''.join(parts)))
        elif tag=='line': els.append('<path d="M%s %sL%s %s"/>'%(A['x1'],A['y1'],A['x2'],A['y2']))
        elif tag=='polyline': els.append('<path d="M%s"/>'%A['points'].strip())
        elif tag=='polygon': els.append('<path d="M%sZ"/>'%A['points'].strip())
        else: els.append('<%s %s/>'%(tag,' '.join('%s="%s"'%(k,v) for k,v in A.items() if k in('cx','cy','r','rx','ry','x','y','width','height'))))
    return ''.join(els)
I={}
for sid,k in unq.items():
    nm=k[3:].replace('_','-')
    if k not in I: I[k]=conv(nm)
json.dump({'unq':unq,'I':I},open('/home/claude/work/icons_gen.json','w'),ensure_ascii=False)
print(len(unq),len(I),'closed-any',sum(1 for v in I.values() if 'Z' in v or '<circle' in v or '<rect' in v or '<ellipse' in v))
