# 12/23夜：全画面の再生画面（レシピ）。①項目の色を、音の種類ごとの同系色にそろえる（デザイン案の配色）②下の部分を1行の細い帯に（朝まで残る音の音量＋タイマー・設定）
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
assert 'npfFam' not in s
rep("function npfBuild(){const ui=$('#npfUi');if(!ui)return;",
    "/* 項目の色：音の種類（ヘッドスパ・雨・火…）ごとに色みを決め、同じ種類は同系色でそろえる */\n"
    "const NPF_FAM={'ヘッドスパ':28,'美容室':34,'理容室':34,'マッサージ':16,'フェイシャル':40,'音だけ':47,'耳かき':346,'添い寝':3,'ささやき':332,'雨':212,'水辺':190,'森・風':140,'虫・カエル':96,'鳥':200,'生きもの':120,'火':22,'世界観':266,'家の中':242,'乗りもの':232,'暮らし・街':232,'街':232,'ノイズ':226};\n"
    "function npfFam(x,j){try{const sec=(x&&x.sec)||'',nm=(x&&x.n)||'';let h=0;for(let i=0;i<nm.length;i++)h=(h*31+nm.charCodeAt(i))>>>0;const hue=((NPF_FAM[sec]!=null?NPF_FAM[sec]:222)+((h%5)-2)*3+360)%360;return `hsl(${hue},${sec==='火'?74:56}%,${62+(j%3)*5}%)`}catch(_){return '#e6da92'}}\n"
    "function npfBuild(){const ui=$('#npfUi');if(!ui)return;")
rep("<i style=\"background:${iconCol(byId[z.sid])};width:0%\"></i>","<i style=\"background:${npfFam(byId[z.sid],k)};width:0%\"></i>")
rep("<i style=\"background:${iconCol(byId[z.sid])}\">${k+1}</i>","<i style=\"background:${npfFam(byId[z.sid],k)}\">${k+1}</i>")
old="<div class=\"npfpanel\">${rp.base&&byId[rp.base]&&active.has(rp.base)?`<div class=\"npfbase\"><svg viewBox=\"0 0 24 24\"><path d=\"M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.5z\"/></svg><span><small>うしろで流れて、朝まで残る音</small><b>${npfE(dispName(byId[rp.base]))}</b></span></div><input type=\"range\" min=\"0\" max=\"100\" value=\"${Math.round(active.get(rp.base).vol*100)}\" data-v=\"${rp.base}\" aria-label=\"朝まで残る音の音量\">`:''}${MORE}</div>`;"
new="<div class=\"npfpanel npfbar\">${rp.base&&byId[rp.base]&&active.has(rp.base)?`<svg viewBox=\"0 0 24 24\"><path d=\"M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.5z\"/></svg><b>${npfE(dispName(byId[rp.base]))}</b><input type=\"range\" min=\"0\" max=\"100\" value=\"${Math.round(active.get(rp.base).vol*100)}\" data-v=\"${rp.base}\" aria-label=\"うしろで流れて朝まで残る音（${npfE(dispName(byId[rp.base]))}）の音量\">`:'<span class=\"npfsp\"></span>'}<button class=\"npfmore\" id=\"npfMore\" aria-label=\"タイマーなどの設定をひらく\"><svg viewBox=\"0 0 24 24\"><circle cx=\"12\" cy=\"13\" r=\"7.5\"/><path d=\"M12 9v4l2.5 2M9.5 3h5\"/></svg>タイマー・設定</button></div>`;"
rep(old,new)
ADD='''
<style>
/* ===== 12/23夜：全画面の再生画面（レシピ）の下の部分。音量はわき役なので、1行の細い帯にまとめる ===== */
.npfpanel.npfbar{display:flex;align-items:center;gap:10px;padding:2px 4px 2px 14px;min-height:48px;max-height:none;overflow:visible;border-radius:16px;margin-top:12px}
.npfbar>svg{flex:none;width:17px;height:17px;fill:none;stroke:var(--mint);stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.npfbar>b{flex:0 1 auto;min-width:0;max-width:34%;font:700 13px/1.3 var(--font-display);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.npfbar>input{flex:1 1 0;min-width:70px;width:auto;height:44px;margin:0}
.npfbar .npfsp{flex:1}
.npfbar .npfmore{flex:none;width:auto;height:44px;padding:0 10px 0 12px;display:flex;align-items:center;gap:5px;font:600 12px/1 var(--font-body);color:rgba(255,255,255,.85);border-left:1px solid rgba(255,255,255,.12);white-space:nowrap}
.npfbar .npfmore svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
</style>
'''
i=s.rindex('</body>');s=s[:i]+ADD+s[i:];open(p,'w').write(s);print('ok')
