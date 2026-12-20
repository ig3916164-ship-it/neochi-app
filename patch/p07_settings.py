# 設定：雑音の自動抑制と「合う」の印は常にオン（スイッチを外す）／サウンドパック：削除を外し、まとめて保存はテーマの色
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:100]); s=s.replace(a,b)
rep("""    <div class="row"><span>音を大きくしたとき、雑音を自動でおさえる<br><small>音量を上げるほど、録音の小さな雑音を強めにおさえます</small></span><button class="switch" role="switch" aria-checked="true" data-set="nz"></button></div>
    <div class="row"><span>「合う」のしるしを出す<br><small>音を鳴らすと、いっしょに鳴らすと心地いい音の右上に「合う」が出ます</small></span><button class="switch" role="switch" aria-checked="true" data-set="fit"></button></div>
""","")
rep("const nzAutoOn=()=>store.get('nzAuto',true);","const nzAutoOn=()=>true;/* 常にオン */")
rep("const fitOn=()=>store.get('fitMark',true),","const fitOn=()=>true/* 常にオン */,")
rep("""${has.length&&!busy?`<button class="pkbtn" data-pkrm="${pk.k}">削除</button>`:''}""","")
i=s.rfind('</style>');s=s[:i]+".pkbtn.go{background:var(--mint)!important;border-color:var(--mint)!important;color:#1a1d2b!important;font-weight:700}\n"+s[i:]
open(p,'w').write(s);print('ok')
