import json,os,math
from PIL import Image
D=json.load(open('data.json'));packs=[];cur=b'';ix={};n=0
def flush():
    global cur,n
    if cur:open(f'pub/s{n}.mp3','wb').write(cur);packs.append(len(cur));n+=1;cur=b''
last=None
for i,_,sec in D['snd']:
    b=open(f'site/a/{i}.mp3','rb').read()
    if len(cur)+len(b)>1_900_000 or (last and sec!=last and len(cur)>1_100_000):flush()
    ix[i]=[n,len(cur),len(b)];cur+=b;last=sec
flush();T=sorted(os.listdir('site/t'));C=10;Z=176;R=math.ceil(len(T)/C);s=Image.new('RGB',(C*Z,R*Z));tx={}
for q,f in enumerate(T):s.paste(Image.open('site/t/'+f).resize((Z,Z),Image.LANCZOS),(q%C*Z,q//C*Z));tx[f]=[q%C,q//C]
s.save('pub/thumb.jpg',quality=80,optimize=True);D['ix']=ix;D['tx']=tx;D['tr']=R
h=open('page.html',encoding='utf8').read()
def r(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a[:50]);h=h.replace(a,b)
r("fetch('a/'+encodeURIComponent(i)+'.mp3').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>new Promise(","file(D.ix[i][0]).then(b=>b.slice(D.ix[i][1],D.ix[i][1]+D.ix[i][2])).then(b=>new Promise(")
r("const load=i=>","const FL={},file=n=>FL[n]||(FL[n]=fetch('s'+n+'.mp3').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).catch(e=>{delete FL[n];throw e}));\nconst load=i=>")
r("const thumb=x=>x.im?`style=\"background-image:url(t/${esc(x.im)})\"`","const thumb=x=>D.tx[x.im]?`style=\"background:url(thumb.jpg) ${D.tx[x.im][0]/9*100}% ${D.tx[x.im][1]/(D.tr-1)*100}%/1000% ${D.tr*100}%\"`")
r("${x.im?'':esc(x.n.slice(0,1))}","${D.tx[x.im]?'':esc(x.n.slice(0,1))}")
# 保存の準備はいちばん最後に始める
a=h.index("(async()=>{let old={}");b=h.index("/* ---------- 音 ---------- */");init=h[a:b];h=h[:a]+h[b:];r("draw();\n}</script>","draw();\n"+init+"}</script>")
r("function close(){stop();cur=null;","function close(){stop();if(X&&!base[X.id]&&!X.del&&!X.n&&!X.s.length){X.del=1;touch(X)}cur=null;")
r("""join(tab==='r'?' → ':'・')}</span><span class="tg">""","""join(tab==='r'?' → ':'・')}</span>${tab==='l'&&x.g==='新しい提案'?`<span class="sn" style="color:#d3d5e2">${esc(x.d)}</span>`:''}<span class="tg">""")
d=json.dumps(D,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c');open('pub/index.html','w',encoding='utf8').write(h.replace('__DATA__',d));print(packs,sum(packs)//1024,os.path.getsize('pub/thumb.jpg')//1024,len(h)+len(d))
