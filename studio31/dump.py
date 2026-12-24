import subprocess,time,json
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8755','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':390,'height':844});pg.route('**/*r2.dev/**',lambda r:r.abort());pg.goto('http://127.0.0.1:8755/index.html');pg.wait_for_timeout(3000)
    D=pg.evaluate("""()=>{const nm=x=>{try{return dispName(x)}catch(e){return x.n}};
      const S=Object.values(byId).map(x=>({id:x.id,n:nm(x),raw:x.n,sec:x.sec,c:x.c,miss:!!x.missing,hid:!!x.hid,bgm:!!x.bgm,file:x.file||'',p:x.p||0,nw:x.vb||'',al:x.al||''}));
      const mx=L=>L.map(([n,v])=>{const b=byName[n];return {n,v,id:b&&!b.missing?b.id:null,dn:b?nm(b):n,hid:b?!!b.hid:false}});
      return {S,off:OFF_SEED.map(o=>({k:o.k,g:o.g,name:o.name,desc:o.desc,base:o.base,bgm:o.bgm,steps:o.steps,ids:o.steps.map(x=>{const b=byName[x[0]];return b?{id:b.id,miss:!!b.missing,dn:nm(b),hid:!!b.hid}:null}),baseId:o.base&&byName[o.base]?{id:byName[o.base].id,miss:!!byName[o.base].missing}:null})),
       live:OFFICIAL.map(r=>({name:r.name,desc:r.desc,keys:Object.keys(r),steps:(r.steps||[]).map(x=>[x.sid,x.min])})),tier:TIER_O.slice(0,10),
       omix:OMIX.map(o=>({k:o.k,n:o.n,d:o.d,m:mx(o.m)})),cond:COND.map(c=>({k:c.k,n:c.n,m:c.m.map(([t,L])=>({t,m:mx(L)}))})),
       lands:LANDS.map(l=>({k:l[0],n:l[1],d:l[2],m:l[3].map(n=>{const b=byName[n];return {n,id:b&&!b.missing?b.id:null,dn:b?nm(b):n}}),x:l.slice(4).map(String)})),
       hide:typeof HIDE_LAND!=='undefined'?HIDE_LAND:[],music:Object.entries(MUSIC_JA)}}""")
    json.dump(D,open('/tmp/t31/dump.json','w'),ensure_ascii=False);br.close()
finally:a.terminate()
from collections import defaultdict
g=defaultdict(list)
for x in D['S']:
    if not x['miss'] and not x['hid'] and not x['bgm']:g[x['sec']].append(x['n'])
print(sum(map(len,g.values())));[print('['+k+']','／'.join(v)) for k,v in g.items()]
print('\n# off');[print(o['k'],o['g'],o['name'],'| base',o['base'],o['baseId'] and o['baseId']['miss'],'|',[(s[0],s[1],'×' if (i is None or i['miss']) else ('' if i['dn']==s[0] else '→'+i['dn'])) for s,i in zip(o['steps'],o['ids'])]) for o in D['off']]
print('\n# omix');[print(o['k'],o['n'],[(m['dn'],m['v'],'' if m['id'] else '×') for m in o['m']]) for o in D['omix']]
print('\n# lands',D['hide']);[print(l['k'],l['n'],l['d'],[(m['dn'],'' if m['id'] else '×') for m in l['m']],l['x']) for l in D['lands']]
