# 第27弾の追加2：羊の声を6つに（Ellis・Luna・Chloe・Kai・Hugo・Hope、どれも部品式）／朗読・瞑想の10分・30分・40分（Ellis、同梱）
# 使い方：python3 patch27d.py sheep  → 羊の6声（out/sheep_{kai,luna,hugo,hope,chloe}.json がそろってから）
#         python3 patch27d.py long   → 朗読・瞑想（long27/out/dur.json ができてから）
import json,sys,os
P='/home/claude/neochi-app/www/index.html';s=open(P).read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(s.count(old),old[:70]);s=s.replace(old,new)
if 'sheep' in sys.argv:
    V={'K':'kai','L':'luna','G':'hugo','P':'hope','C':'chloe'};X={k:json.load(open(f'out/sheep_{v}.json'))['idx'] for k,v in V.items()}
    assert all(len(x)==500 for x in X.values())
    rep("const sheGap=()=>","const SHEV=Object.assign({E:SHE},"+json.dumps({k:{'idx':x} for k,x in X.items()},separators=(',',':'))+");\nconst sheGap=()=>")
    a=s.index("async function vcPlayU(k){");b=s.index("async function vcPlay(k){",a);f=s[a:b]
    assert f.count("const v=VC_LIST.find(x=>x.k===k),N=SHE.idx.length")==1
    f=f.replace("const v=VC_LIST.find(x=>x.k===k),N=SHE.idx.length","const v=VC_LIST.find(x=>x.k===k),SH=SHEV[v.sh||'E']||SHE,N=SH.idx.length")
    n=f.count("SHE.idx[");f=f.replace("SHE.idx[","SH.idx[");assert n>=4,n
    assert f.count("sheBuf('snd/sheepE/c'+")==1;f=f.replace("sheBuf('snd/sheepE/c'+","sheBuf('snd/sheep'+(v.sh||'E')+'/c'+")
    s=s[:a]+f+s[b:]
    rep("'500匹・約'+Math.round((SHE.idx.reduce((a,x)=>a+x[1],0)+sheGap()*499)/60)+'分'","'500匹・約'+Math.round(((SHEV[v.sh||'E']||SHE).idx.reduce((a,x)=>a+x[1],0)+sheGap()*499)/60)+'分'")
    old=s[s.index(" {k:'vc_sheepE',"):s.index("\n",s.index(" {k:'vc_sheepE',"))+1]
    new=""" {k:'vc_sheepE',g:'sheep',t:'まどろみの声',d:'落ちついた女性の声で、500匹までゆっくり',img:'one2',min:0,c:'#8fd0c8',c2:'#2f5f66',units:1,sh:'E',nw:1},
 {k:'vc_sheepL',g:'sheep',t:'月あかりの声',d:'低めで、少しミステリアスな女性の声',img:'one7',min:0,c:'#b49af0',c2:'#4a3a82',units:1,sh:'L',nw:1},
 {k:'vc_sheepC',g:'sheep',t:'わたあめの声',d:'かわいらしく、ねむたげな女の子の声',img:'one8',min:0,c:'#f0a8c4',c2:'#7a3a5c',units:1,sh:'C',nw:1},
 {k:'vc_sheepK',g:'sheep',t:'深い森の声',d:'とても低く、落ちついた男性の声',img:'one8',min:0,c:'#8fa6ee',c2:'#2c3a72',units:1,sh:'K',nw:1},
 {k:'vc_sheepG',g:'sheep',t:'毛布の声',d:'低めで、やさしい男性の声',img:'one2',min:0,c:'#e8b98a',c2:'#6e4a2c',units:1,sh:'G',nw:1},
 {k:'vc_sheepP',g:'sheep',t:'たき火の声',d:'あたたかく、おだやかな男性の声',img:'one7',min:0,c:'#f0b07a',c2:'#7a3f24',units:1,sh:'P',nw:1},
"""
    s=s.replace(old,new)
if 'long' in sys.argv:
    D=json.load(open('/home/claude/work/long27/out/dur.json'));assert all(D.values())
    m=lambda k:round(D[k])
    old=" {k:'vc_story1',g:'story',";assert s.count(old)==1
    s=s.replace(old,f""" {{k:'vc_story10',g:'story',t:'月の郵便屋さん',d:'眠りの手紙を届ける、夜の郵便屋さんのおはなし',min:{m('story10')},c:'#f5d98a',f:'snd/vc/story10.m4a',nw:1}},
 {{k:'vc_story30',g:'story',t:'森の小さな図書館',d:'フクロウの司書さんが、一冊ずつ読んでくれます',min:{m('story30')},c:'#a8d8a0',f:'snd/vc/story30.m4a',nw:1}},
 {{k:'vc_story40',g:'story',t:'夜行列車 ねむり号',d:'ゆっくり走る夜行列車で、駅をひとつずつ',min:{m('story40')},c:'#9fb8f0',f:'snd/vc/story40.m4a',nw:1}},
"""+old)
    old=" {k:'vc_medi1',g:'medi',";assert s.count(old)==1
    s=s.replace(old,f""" {{k:'vc_medi10',g:'medi',t:'呼吸をととのえる',d:'吸って、吐いて。呼吸だけを感じる時間',min:{m('medi10')},c:'#9fdcc4',f:'snd/vc/medi10.m4a',nw:1}},
 {{k:'vc_medi30',g:'medi',t:'からだをゆるめる',d:'足の先から頭まで、順番に力をぬいていきます',min:{m('medi30')},c:'#c4b0f0',f:'snd/vc/medi30.m4a',nw:1}},
 {{k:'vc_medi40',g:'medi',t:'深い眠りへ',d:'呼吸、からだ、そして階段をおりて眠りの底へ',min:{m('medi40')},c:'#8fb0e8',f:'snd/vc/medi40.m4a',nw:1}},
"""+old)
    rep("try{const b=await vcBlob(k,p=>{o.dl=p;vcSync()});if(VP!==o)return;o.el.src=URL.createObjectURL(b);o.loading=false;","try{if(v.f){o.el.src=v.f}else{const b=await vcBlob(k,p=>{o.dl=p;vcSync()});if(VP!==o)return;o.el.src=URL.createObjectURL(b)}o.loading=false;")
    rep("<small>お試し版・これから増やします</small>","<small>やさしい声で、ゆっくり</small>")
    rep("'睡眠プログラム - 声, BGM・お試し版'","'睡眠プログラム - 声, BGM'",2)
    rep("初めて流すときだけダウンロードします。はじめはBGMだけが流れ、しばらくして声が入ります。","はじめはBGMだけが流れ、しばらくして声が入ります。とちゅうで眠ってしまっても、そのまま最後まで流れて止まります。")
    rep('<span class="vclt"><b>${v.t}</b>','<span class="vclt"><b>${v.t}${v.nw?\'<i class="nwnew vcnew">NEW</i>\':\'\'}</b>')
open(P,'w').write(s);print('ok',sys.argv[1:])
