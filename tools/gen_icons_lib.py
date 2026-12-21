import re
from svgpathtools import parse_path
D='/home/claude/work/tabler/node_modules/@tabler/icons/icons/outline/'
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
