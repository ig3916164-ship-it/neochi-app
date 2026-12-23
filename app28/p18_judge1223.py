# 調整の一覧（12/23）を CATALOG に反映：不合格を消す（ほかで使われている音は一覧から外すだけ）、合格の音の距離・音量などの初期値、名前の変更。DRY=1 で差分だけ表示
import json,re,os
P='/home/claude/neochi-app/www/index.html';s=open(P).read()
i=s.find('const CATALOG=')+len('const CATALOG=');C,end=json.JSONDecoder().raw_decode(s[i:]);end+=i
rest=s[:i]+s[end:];byid={c['id']:c for c in C}
ROWS=json.load(open('/home/claude/work/judge_rows.json'))
KEY={'サーッ':'saa','ゴーッ':'goo','ブーン':'boon','キーン':'kiin'};K2={'近さ':'nq','ふくらみ':'nb','深さ':'bq','こもり':'bm'}
st=lambda c:'missing' if c.get('missing') else ('hid' if c.get('hid') else 'shown')
def refs(c):
    return any(rest.count(q+k+q) for k in {c['id'],c['n'],c.get('n0'),c.get('al')}-{None} for q in '"\'')
# 12/22 に口頭で決めた名前（まだ反映していなかった分）
REN22={'番傘に当たる雨':'傘に当たる雨','濡れた道路の小雨':'濡れた道路の雨','葉に落ちる小雨':'雨','南国の森の小雨':'南国の雨','やわらかい雨と雨どい':'雨どい','洞窟の中':'洞窟'}
delled=[];hidden=[];ren=[];chg=[]
for name,parts,cid in ROWS:
    if not cid: continue
    c=byid[cid]
    if c.get('missing'): continue
    if '不合格' in parts:
        if refs(c):
            if not c.get('hid'): c['hid']=1;hidden.append(c['n'])
        else:
            c.pop('hid',None);c['missing']=1;delled.append(c['n'])
        continue
    old=json.dumps([c.get('d'),dict(sorted((c.get('aj') or {}).items()))],ensure_ascii=False)
    aj=dict(c.get('aj') or {})
    for k in KEY.values(): aj.pop(k,None)
    g=None;title=None
    for p in parts:
        p=p.strip()
        if p=='距離標準': c['d']='std'
        elif p=='距離耳元': c.pop('d',None)
        elif p.startswith('音量'): g=int(p[2:].replace('+',''))
        elif p.startswith('タイトル案：'): title=p[6:].strip()
        elif p.startswith(('備考：','ノイズ：','耳元','脳内')) or p in('合格',): pass
        elif p[:2] in K2 or p[:4] in K2 or p[:3] in K2:
            m=re.match(r'(近さ|ふくらみ|深さ|こもり)(\d+)',p);aj[K2[m.group(1)]]=int(m.group(2))
        else:
            for m in re.finditer(r'(サーッ|ゴーッ|ブーン|キーン)(\d+)',p): aj[KEY[m.group(1)]]=int(m.group(2))
    if c['n']=='鈴虫': g=22
    if g is None: aj.pop('g',None)
    else: aj['g']=g
    if aj: c['aj']=aj
    else: c.pop('aj',None)
    new=json.dumps([c.get('d'),dict(sorted((c.get('aj') or {}).items()))],ensure_ascii=False)
    if old!=new: chg.append((c['n'],old,new))
    to=title if title and title!=c['n'] else REN22.get(c['n'])
    if to: ren.append((c,to))
# 名前の変更：同じ名前の古い音（一覧から外した音）があれば「（旧）」をつけてゆずる。元の名前は n0 に残して、絵や検索が変わらないようにする
for c,to in ren:
    for o in C:
        if o is not c and o['n']==to and not o.get('missing') and o.get('hid'):
            o.setdefault('n0',o['n']);o['n']=to+'（旧）'
    if not c.get('spec_from') and not c.get('n0'): c['n0']=c['n']
    c.setdefault('al',c['n']);c['n']=to
shown=[c for c in C if st(c)=='shown']
from collections import Counter
dup=[n for n,k in Counter(c['n'] for c in shown).items() if k>1]
print('完全に消す',len(delled),delled);print('一覧から外す（ほかで使用中）',len(hidden));print('初期値の変更',len(chg));print('名前の変更',len(ren),[(c.get('al'),c['n']) for c,_ in ren])
print('同じ名前が2つ',[(n,[c['id'] for c in shown if c['n']==n]) for n in dup]);print('いま見える音',len(shown))
for x in chg[:12]:print('  ',x)
json.dump({'del':delled,'hid':hidden,'ren':[(c.get('al'),c['n'],c['id']) for c,_ in ren],'dup':dup},open('/home/claude/work/app28/result.json','w'),ensure_ascii=False)
if not os.environ.get('DRY'):
    s=s[:i]+json.dumps(C,ensure_ascii=False,separators=(',',':'))+s[end:];open(P,'w').write(s);print('written')
