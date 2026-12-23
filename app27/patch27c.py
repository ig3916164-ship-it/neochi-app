# 第27弾の追加：古い羊の声3つを消す／オノマトペの名前から「（ふわ息）」を外す
import json,re
P='/home/claude/neochi-app/www/index.html';s=open(P).read()
for k in ('vc_sheepA','vc_sheepD','vc_sheepY'):
    m=re.search(r"\n \{k:'%s',[^\n]*\},"%k,s);assert m,k;s=s[:m.start()]+s[m.end():]
i=s.index('const CATALOG=')+len('const CATALOG=');C,end=json.JSONDecoder().raw_decode(s,i);n=0
for x in C:
    if x.get('sec')=='ささやき' and x['n'].endswith('（ふわ息）'):
        old=x['n'];x['n']=old[:-len('（ふわ息）')];x.setdefault('n0',old);n+=1
s=s[:i]+json.dumps(C,ensure_ascii=False,separators=(',',':'))+s[end:]
old='「まどろみの声」は500匹まで数え、歯車から「間」と「息遣い」を変えられます（ダウンロード不要）。ほかの声は、初めて流すときだけダウンロードします（1つの声で約20MB）。カードをタップすると全画面になります。'
assert s.count(old)==1;s=s.replace(old,'どの声も500匹まで数えます。歯車から「間」と「息遣い」を変えられます。カードをタップすると全画面になります。')
old='<small>「まどろみの声」で使えます</small>';assert s.count(old)==1;s=s.replace(old,'<small>羊と羊のあいだ・息の音</small>')
open(P,'w').write(s);print('renamed',n)
