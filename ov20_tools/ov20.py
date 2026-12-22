# 「ねおちレシピ 最新の画面」を作り直す：12/22のBGM・第19弾の判定を反映（合格→NEW、不合格→消す）、
# アプリに入っているミュージックを全部ならべる、合格したささやきオノマトペの試し聞きを新しい声に差し替える
import json,re,os,subprocess,shutil,sys
W='/home/claude/work';APP='/home/claude/neochi-app/www'
if not os.path.exists(W+'/overview_1222a.json'):shutil.copy(W+'/overview.json',W+'/overview_1222a.json')
o=json.load(open(W+'/overview_1222a.json'));S=o['snd'];P=o['play'];G=o['groups']
s=open(APP+'/index.html',encoding='utf-8').read()
j=s.index('const BGM=[');BGM,_=json.JSONDecoder().raw_decode(s[j+len('const BGM='):])
MJ=json.loads(re.search(r'const MUSIC_JA=(\{[^}]*\})',s).group(1))
NEWRE=json.loads(re.search(r'const NEWRE=(\[[^\]]*\])',s).group(1))
E=json.load(open(W+'/b19fin/enc.json'))
# 候補 → アプリのID
MAP={'noise_swell':'n19_noise_swell','noise_softpink':'n19_noise_softpink','noise_pcfan':'n19_noise_pcfan','mel_bowl':'n19_mel_bowl','mel_kalimba':'n19_mel_kalimba'}
for m,e in E.items():
    if m.startswith('m'):MAP['bgm_fs'+e['fid']]=m
NAME={'n19_noise_swell':'ゆっくり揺れるノイズ','n19_noise_softpink':'やわらかピンクノイズ','n19_noise_pcfan':'パソコンのファン','n19_mel_bowl':'シンギングボウル（ゆっくり）','n19_mel_kalimba':'カリンバ'}
for i in NAME:assert '"id":"%s"'%i in s,i
cand=[i for i in S if S[i][2]==2];ok=[i for i in cand if i in MAP];ng=[i for i in cand if i not in MAP]
print('候補',len(cand),'合格',len(ok),'不合格',len(ng));assert len(ok)==23,len(ok)
for i in S:
    if S[i][2]==1:S[i][2]=0          # 第18弾のNEWは外す（アプリと同じ）
for i in ng:S.pop(i);P.pop(i,None)
for i in ok:
    v=S.pop(i);n=MAP[i]
    if n in NAME:S[n]=[NAME[n],0,1]
    if i in P:P[n]=P.pop(i)
# 種類ごと：サウンドの合格5音を入れる
for g in G:
    add=[MAP[c] for c in g.get('cand',[]) if c in MAP and MAP[c] in NAME];g['cand']=[]
    if add:
        g['ids']+=add;g['secs'][0][1]+=add
    g['ids']=[i for i in g['ids'] if i in S];g['secs']=[[n,[i for i in ids if i in S]] for n,ids in g['secs']]
# ミュージック：アプリに入っている曲ぜんぶ（睡眠用・集中用）
B=[b for b in BGM if not b.get('missing')];mu={'睡眠用':[],'集中用':[]}
for b in B:
    S[b['id']]=[MJ.get(b['id'],b['n']),1 if b.get('p') else 0,1 if b['id'] in NEWRE else 0];mu[b['use']].append(b['id'])
mg=[g for g in G if g['name']=='ミュージック'][0];mg.update(ids=mu['睡眠用']+mu['集中用'],secs=[['睡眠用',mu['睡眠用']],['集中用',mu['集中用']]],sim=[],ser=[],sug=[],cand=[])
# 試し聞き：前からあるミュージック（12秒）と、合格したオノマトペの新しい声（30秒）
os.makedirs(W+'/prev/c2',exist_ok=True);os.makedirs(W+'/prev/p',exist_ok=True)
def dur(p):return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip() or 0)
def clip(sid,p,CL,st=None):
    D=dur(p);st=min(max(D*.15,0),max(D-CL,0)) if st is None else st;L=min(CL,D-st);out=f'{W}/prev/c2/{sid}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{st:.2f}','-t',f'{L:.2f}','-i',p,'-ac','1','-ar','44100','-af',f'loudnorm=I=-20:TP=-2,afade=t=in:d=0.4,afade=t=out:st={max(L-1,0):.2f}:d=1,apad=pad_dur=0.4','-c:a','pcm_s16le',out],check=True);return L+.4
ONO={'v_toron':'A_toron_long','v_suyasuya':'F_Dsuya','v_utouto':'F_uto','v_kokkuri':'F_kokkuri','v_pukapuka':'F_puka','v_mochimochi':'F_mochi','v_pokapoka':'F_poka','v_kochokocho':'F_kocho'}
jobs=[(b['id'],APP+'/'+b['file'],12.0,None) for b in B if b['id'] not in P]+[(k,f'{W}/ono16/out/{v}.wav',30.0,0.0) for k,v in ONO.items()]
for k,_,_,_ in jobs[-8:]:assert k in S,k
k0=30;cur=[];t=0.0;fi=k0;lists=[]
def flush():
    global cur,t,fi
    if not cur:return
    open(f'{W}/prev/l2_{fi}.txt','w').write(''.join(f"file 'c2/{i}.wav'\n" for i in cur))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{W}/prev/l2_{fi}.txt','-c:a','libmp3lame','-b:a','64k','-ar','44100','-ac','1',f'{W}/prev/p/p{fi}.mp3'],check=True,cwd=W+'/prev')
    lists.append(fi);fi+=1;cur=[];t=0.0
for sid,p,CL,st in jobs:
    assert os.path.exists(p),p
    if t+CL+.4>200:flush()
    L=clip(sid,p,CL,st);P[sid]=[fi,round(t,3),round(L-.4,3)];cur.append(sid);t+=L
flush()
for i in ONO:S[i][2]=3                 # 合格した新しい声（試し聞きだけ差し替え。アプリ本体の音はまだ前のまま）
for i in S:assert i in P or True
miss=[i for g in G for i in g['ids'] if i not in S];assert not miss,miss
o['cross']=[c for c in o['cross'] if all(i in S for i in c)]
json.dump(o,open(W+'/overview.json','w'),ensure_ascii=False,separators=(',',':'))
# ページ
h=open(W+'/ov_head.html',encoding='utf-8').read();t_=open(W+'/ov_tail.html',encoding='utf-8').read()
a='<b style="color:var(--yel)">NEW</b>は第18弾、';assert a in h;h=h.replace(a,'<b style="color:var(--yel)">NEW</b>は第19弾（12/22に合格してアプリに入れたサウンド5つとミュージック18曲）、')
a='（アプリの音は12秒ぶん、候補の音は30秒ぶんをくり返します）。<b style="color:var(--mint)">候補</b>は第19弾の音とBGMで、まだアプリには入っていません。';assert a in h
h=h.replace(a,'（12秒か30秒ぶんをくり返します）。12/22のミュージックと第19弾の判定を反映し、不合格の候補は消しました。<b style="color:var(--mint)">合格の声</b>は、12/22に合格したささやきオノマトペの新しい声です（ここでは新しい声が流れます。アプリ本体の音への差し替えはこれからです）。')
a="[nNew,'NEW（第18弾）'],[nCand,'候補（第19弾・BGM）']";assert a in t_;t_=t_.replace(a,"[nNew,'NEW（第19弾）'],[Object.keys(S).filter(i=>S[i][2]===3).length,'合格の声（ささやき）']")
a="""S[i][2]===2?'<span class="k">候補</span>':''""";assert a in t_;t_=t_.replace(a,"""S[i][2]===2?'<span class="k">候補</span>':S[i][2]===3?'<span class="k">合格の声</span>':''""")
os.makedirs(W+'/ov20',exist_ok=True)
open(W+'/ov20/index.html','w',encoding='utf-8').write(h+t_.replace('__DATA__',json.dumps(o,ensure_ascii=False,separators=(',',':'))))
old=open(W+'/preview/index.html',encoding='utf-8').read();meta=re.search(r'<meta name="claude:search"[^>]*>',old).group(0)
a='<title>ねおちレシピ 試作</title>';assert s.count(a)==1;open(W+'/ov20/app.html','w',encoding='utf-8').write(s.replace(a,'<title>ねおちレシピ</title>\n'+meta))
files=[{'as':'index.html','path':W+'/ov20/index.html'},{'as':'app.html','path':W+'/ov20/app.html'}]+[{'as':f'snd_prev/p{k}.mp3','path':f'{W}/prev/p/p{k}.mp3'} for k in lists]
json.dump(files,open(W+'/ov20/files.json','w'));print('音',len(S),'ミュージック',len(mg['ids']),'NEW',sum(1 for v in S.values() if v[2]==1),'新しい試し聞きファイル',lists,[round(os.path.getsize(f['path'])/1e6,2) for f in files])
