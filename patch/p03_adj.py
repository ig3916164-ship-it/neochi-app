# 調整の一覧（12/20夜）を CATALOG に反映。DRY=1 で差分だけ表示
import json,re,os,sys
P='/home/claude/neochi-app/www/index.html';s=open(P).read()
i=s.find('const CATALOG=')+len('const CATALOG=');C,end=json.JSONDecoder().raw_decode(s[i:]);end+=i
L=open('/mnt/user-data/uploads/3cc0856c-attachment.txt').read().splitlines()[1:]
def find(n):
    for c in C:
        if c['n']==n: return c
    for c in C:
        if n in (c.get('n0'),c.get('al')): return c
    return None
KEY={'サーッ':'saa','ゴーッ':'goo','ブーン':'boon','キーン':'kiin'}
LV=set()
for ln in open('/home/claude/work/patch/lostvis.txt'):
    p_=ln.strip().split(' ',2)
    if len(p_)==3: LV|=set(p_[2].split('、'))
LV|={'こっくり、こっくり（ふわ息）','毛布をかぶる'}
miss=[];chg=[];hid=[];unh=[];ren=[]
for ln in L:
    if '：' not in ln: continue
    name,rest=ln.split('：',1);parts=rest.split('／')
    c=find(name.strip())
    if not c: miss.append(name);continue
    old=json.dumps([c.get('d'),dict(sorted((c.get('aj') or {}).items())),c.get('hid')],ensure_ascii=False)
    aj=dict(c.get('aj') or {})
    for k in ['saa','goo','boon','kiin']: aj.pop(k,None)
    g=None
    for p in parts:
        p=p.strip()
        if p=='距離標準': c['d']='std'
        elif p=='距離耳元': c.pop('d',None)
        elif p.startswith('音量'):
            g=int(p[2:].replace('+',''))
        elif p=='不合格': pass
        elif p=='合格':
            pass
        elif p.startswith('タイトル案：'): pass
        else:
            for m in re.finditer(r'(サーッ|ゴーッ|ブーン|キーン)(\d+)',p): aj[KEY[m.group(1)]]=int(m.group(2))
    if c['n']=='鈴虫': g=22
    if g is None: aj.pop('g',None)
    else: aj['g']=g
    if aj: c['aj']=aj
    else: c.pop('aj',None)
    # 表示・非表示は、消える前の版で確かめた一覧（lostvis.txt）に合わせる。名前の案は反映しない
    want_hid=c['n'] not in LV
    if want_hid and not c.get('hid'): hid.append(c['n']);c['hid']=1
    if not want_hid and c.get('hid'): unh.append(c['n']);c.pop('hid')
    new=json.dumps([c.get('d'),dict(sorted((c.get('aj') or {}).items())),c.get('hid')],ensure_ascii=False)
    if old!=new: chg.append((name,old,new))
print('missing',len(miss),miss[:30]);print('changed',len(chg));print('newly hidden',len(hid),hid);print('unhidden',unh)
for x in chg[:80]: print(' ',x)
if not os.environ.get('DRY'):
    s=s[:i]+json.dumps(C,ensure_ascii=False,separators=(',',':'))+s[end:]
    open(P,'w').write(s);print('written')
