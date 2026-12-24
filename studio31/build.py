import json
d=open('data.json',encoding='utf8').read().replace('<','\\u003c');json.loads(d);h=open('page.html',encoding='utf8').read().replace('__DATA__',d);open('site/index.html','w',encoding='utf8').write(h);print(len(h))
