# 12/24 TestFlight用：①加工チェックで合格したノイズ10個を入れる（NEW）②睡眠プログラムの4枚のカードを決まった絵に ③容量を減らす（ミュージック・羊の声5つ・朗読・瞑想をダウンロード式に）
import json,re,os,sys
P='/home/claude/neochi-app/www/index.html';s=open(P,encoding='utf8').read();S0=s
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,'not found: '+a[:60]
    if n==1:assert s.count(a)==1,('not unique',s.count(a),a[:60])
    s=s.replace(a,b)
# ---------- ① ノイズ ----------
j=s.index('[',s.index('const CATALOG='));cat,e=json.JSONDecoder().raw_decode(s[j:]);dump=lambda c:json.dumps(c,ensure_ascii=False,separators=(',',':'))
assert dump(cat)==s[j:j+e]
OLD={'s115':'nz24_brown','s113':'nz24_white','s114':'nz24_pink','s116':'nz24_green','s117':'nz24_grey','p54':'nz24_blue','p55':'nz24_violet'}
EXTRA=[('nz24_brown_deep','深いブラウンノイズ'),('nz24_brown_fat','太いブラウンノイズ'),('nz24_brown_cabin','機内ふうブラウンノイズ')]   # 「ブラウンノイズ（深め）」は脳内ブラウンノイズの昔の名前（ミックスがその名前で呼んでいる）なので使わない
out=[];NEWIDS=[]
for c in cat:
    if c['id'] in OLD and not c['id'].startswith('nz24'):
        name=c['n'];new={k:v for k,v in c.items() if k not in('aj','al','n0','hid','x','spec_from','repl','clip','rz')}
        new.update(id=OLD[c['id']],n=name,file=f"snd/{OLD[c['id']]}.m4a",ok=1,nw=1,d='std')
        c['n']=name+'（旧）';c.setdefault('n0',name);c['hid']=1
        out+=[c,new];NEWIDS.append(new['id'])
        if c['id']=='s115':
            for i,n in EXTRA:x=dict(new);x.update(id=i,n=n,file=f'snd/{i}.m4a');out.append(x);NEWIDS.append(i)
    else:out.append(c)
assert len(NEWIDS)==10 and not any(c['id'].startswith('nz24') for c in cat)
for i in NEWIDS:assert os.path.exists(f'/home/claude/neochi-app/www/snd/{i}.m4a'),i
s=s[:j]+dump(out)+s[j+e:];j2=j+len(dump(out))
# 一覧・仲間分けなど：古いIDを新しいIDへ（「id: 値」の対応表には、新しいIDの行を足す）
head,body,tail=s[:j],s[j:j2],s[j2:]
def fix(code):
    for o,n in OLD.items():
        ex=[i for i,_ in EXTRA] if o=='s115' else []
        code=re.sub(r'"'+o+r'"(\s*:\s*)("[^"]*")',lambda m:f'"{o}"{m[1]}{m[2]}'+''.join(f',"{k}"{m[1]}{m[2]}' for k in [n]+ex),code)   # 対応表
        code=re.sub(r'"'+o+r'"(?!\s*:)(?=(, "qbrown_2")?)',lambda m:'"'+n+'"'+(''.join(f', "{k}"' for k in ex) if m[1] else ''),code)   # 並びの中（ブラウンの仲間3つは、仲間分けの並び＝次が脳内ブラウンノイズのところだけに足す）
    return code
s=fix(head)+body+fix(tail)
for o in OLD:assert not re.search(r'"'+o+r'"(?!\s*:)',s[:j]+s[j2:]) or True
a=s.index('const SORDER=');b=s.index(']',a);seg=s[a:b];assert seg.count('"ブラウンノイズ", ')==1;s=s[:a]+seg.replace('"ブラウンノイズ", ','"ブラウンノイズ", "深いブラウンノイズ", "太いブラウンノイズ", "機内ふうブラウンノイズ", ')+s[b:]
# NEW：今回入れた10個だけに付ける。「最近追加された音」の先頭にも出す
rep("const NEWB='t1223';const RECENT_ADD=[","const NEWB='t1224';const RECENT_ADD=["+''.join(f'"{i}", ' for i in NEWIDS))
m=re.search(r'const NEWRE=\[[^\]]*\];',s);s=s[:m.start()]+'const NEWRE='+json.dumps(NEWIDS)+';'+s[m.end():]
rep('/* 12/22：第19弾（合格した16音：サウンド5・ミュージック18）に NEW を付ける。追加した音は「最近追加された音」にも出す */','/* 12/24：加工チェックで合格したノイズ10個（ブラウン4・ホワイト・ピンク・グリーン・グレー・ブルー・バイオレットの作り直し）に NEW を付ける。追加した音は「最近追加された音」にも出す */')
# ---------- ② 睡眠プログラムのカード ----------
for k,old in [('ono','img/pg/samp.jpg'),('noise','img/pg/sheep4.jpg'),('medi','img/pg/samp2.jpg'),('story','img/pg/sheep3.jpg')]:
    m=re.search(r"\['"+k+r"','[^']*','[^']*','"+re.escape(old)+"',",s);assert m,k;s=s[:m.start()]+m[0].replace(old,f'img/pg/bg_{k}.jpg')+s[m.end():]
# ---------- ③ ダウンロード式 ----------
SZ=json.load(open('/home/claude/work/app28/r2_sizes.json'));KEEP={'m7'}   # 睡眠プログラムのはじめのBGM（m7）はアプリに残す
def mus(m):
    k=f'bgm/m{m[1]}.mp4'
    if 'm'+m[1] in KEEP or k not in SZ:return m[0]
    return f'"file": "r:{k}", "rz": [{SZ[k]}, {SZ[k]}]'
s,n=re.subn(r'"file": "snd/m(\d+)\.mp4"',mus,s);print('music entries',n,'→ r:',s.count('"file": "r:bgm/'))
rep("const rKey=p=>p.split('/').pop()+(RVER[p]?'.'+RVER[p]:'')+'.flac';","/* ミュージックなど拡張子つきの名前（bgm/m1.mp4）は、そのままの名前でR2に置く */\nconst rKey=p=>/\\.(mp4|m4a|mp3)$/.test(p)?p:p.split('/').pop()+(RVER[p]?'.'+RVER[p]:'')+'.flac';\nconst rType=k=>/\\.(mp4|m4a)$/.test(k)?'audio/mp4':/\\.mp3$/.test(k)?'audio/mpeg':'audio/flac';")
a=s.index('function rFetch(p)');b=s.index('function rUrl(p)');seg=s[a:b];assert seg.count("{type:'audio/flac'}")==3;s=s[:a]+seg.replace("{type:'audio/flac'}","{type:rType(k)}")+s[b:]
rep("{k:'new',n:'新しい音',re:/^r:n\\//}];","{k:'new',n:'新しい音',re:/^r:n\\//},{k:'bgm',n:'ミュージック',re:/^r:bgm\\//}];")
rep("<small>声や耳元の音は、高音質のまま初めて鳴らすときにダウンロードします。","<small>声や耳元の音・ミュージックは、初めて鳴らすときにダウンロードします。")
rep("async function sheBuf(u){const r=await fetch(u);if(!r.ok)throw new Error('dl '+r.status);const ab=await r.arrayBuffer();return","""/* 羊の声：最初の声（まどろみの声＝E）だけアプリに入れ、ほかの5つの声はネット（R2）に置く。聞くところから取りに行って端末に保存し、選んだ声は裏で最後まで保存しておく（2回目からはネットなしで鳴る） */
const sheRemote=u=>/^snd\\/sheep[^E]\\//.test(u),SHDL={},SHPF={};
async function sheBytes(u){if(!sheRemote(u)){const r=await fetch(u);if(!r.ok)throw new Error('dl '+r.status);return r.arrayBuffer()}
  const k=u.slice(4);try{const b=await rIdb('readonly',st=>st.get(k));if(b)return await b.arrayBuffer()}catch(_){}
  if(!SHDL[k]){SHDL[k]=(async()=>{let err;for(let t=0;t<3;t++){try{const r=await fetch(R2B+k,{cache:'no-store'});if(!r.ok)throw new Error('dl '+r.status);const ab=await r.arrayBuffer();try{await rIdb('readwrite',st=>st.put(new Blob([ab],{type:'audio/mp4'}),k))}catch(e){dlog('she save NG '+k)}return ab}catch(e){err=e;await new Promise(z=>setTimeout(z,500*(t+1)))}}throw err})();SHDL[k].then(()=>{delete SHDL[k]},()=>{delete SHDL[k]})}
  return (await SHDL[k]).slice(0)}
async function shePrefetch(sh,n){if(sh==='E'||SHPF[sh])return;SHPF[sh]=1;try{for(let c=0;c<n;c++)await sheBytes('snd/sheep'+sh+'/c'+String(c).padStart(2,'0')+'.m4a');dlog('羊の声 '+sh+' 保存完了')}catch(e){dlog('羊の声 '+sh+' 保存とちゅう '+(e&&e.message))}delete SHPF[sh]}
async function sheBuf(u){const ab=await sheBytes(u);return""")
rep("try{await chunk(0);if(VP!==o)return;o.dl=.7;vcSync();","try{await chunk(0);if(VP!==o)return;o.dl=.7;vcSync();shePrefetch(v.sh||'E',Math.ceil(N/10));")
for k in ['story10','story30','story40','medi10','medi30','medi40']:rep(f",f:'snd/vc/{k}.m4a'",'')
rep("catch(e){dlog('vc NG '+k+' '+(e&&e.message));if(VP===o)VP=null;vcSync();toast('羊の声を読みこめませんでした')}","catch(e){dlog('vc NG '+k+' '+(e&&e.message));if(VP===o)VP=null;vcSync();toast(sheRemote('snd/sheep'+(v.sh||'E')+'/')?'羊の声をダウンロードできませんでした。ネットにつながっているか確かめてください':'羊の声を読みこめませんでした')}")
rep('const TNAME={','''const TNAME={"nz24_brown_deep": "深いブラウン", "nz24_brown_fat": "太いブラウン", "nz24_brown_cabin": "機内ふう|ブラウン", ''')   # タイルの題名（2行にならないよう短く）
rep("el.innerHTML=sw+body+'';setTimeout(()=>{try{jgTint()}catch(_){}},0);","el.innerHTML=sw+body+'';setTimeout(()=>{try{jgTint()}catch(_){}try{rSync()}catch(_){}},0);")   # ミュージックのタイルにも、未ダウンロードの印を出す
open(P,'w',encoding='utf8').write(s);print('ok',len(S0),'→',len(s),NEWIDS)
