# 第27弾の手直し：瞑想・朗読の一覧の行（既存のクラス名とぶつかっていた）、羊カードの説明の重なり、息遣いのアイコン
P='/home/claude/neochi-app/www/index.html';s=open(P).read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(s.count(old),old[:70]);s=s.replace(old,new)
rep('<button class="vcrow" data-vc="${v.k}" style="--vc:${v.c}"><span class="vcp"></span><span class="vcrt">','<button class="vclr" data-vc="${v.k}" style="--vc:${v.c}"><span class="vcp"></span><span class="vclt">')
rep('<em class="vcrm">約${v.min}分</em></button>','<em class="vclm">約${v.min}分</em></button>')
rep('''.vcrow{display:flex;align-items:center;gap:12px;width:100%;padding:13px 14px;border-radius:18px;background:rgba(255,255,255,.05);border:1.5px solid rgba(255,255,255,.08);color:#fff;font:inherit;text-align:left;cursor:pointer}
.vcrow.on{border-color:color-mix(in srgb,var(--vc) 70%,#fff);background:rgba(255,255,255,.09)}
.vcrow .vcp{flex:none;width:40px;height:40px}.vcrow .vcp svg{width:19px;height:19px;fill:#fff}.vcrow.on .vcp svg{fill:#14161f}
.vcrt{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}.vcrt b{font-size:14.5px}.vcrt small{font-size:11px;opacity:.62}.vcrt .vct{font-size:10.5px;font-style:normal;opacity:.75;min-height:0}.vcrow:not(.on) .vcbar{opacity:0}
.vcrm{flex:none;font-size:11px;font-style:normal;opacity:.6}''','''.vclr{display:flex;flex-direction:row;align-items:center;gap:12px;width:100%;height:auto;min-height:0;margin:0;padding:13px 14px;border-radius:18px;background:rgba(255,255,255,.05);border:1.5px solid rgba(255,255,255,.08);color:#fff;font:inherit;text-align:left;cursor:pointer}
.vclr.on{border-color:color-mix(in srgb,var(--vc) 70%,#fff);background:rgba(255,255,255,.09)}
.vclr .vcp{flex:none;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14)}.vclr .vcp svg{width:19px;height:19px;fill:#fff}.vclr.on .vcp{background:var(--vc);border-color:var(--vc)}.vclr.on .vcp svg{fill:#14161f}
.vclt{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}.vclt b{font-size:14.5px}.vclt small{font-size:11px;opacity:.62}.vclt .vct{font-size:10.5px;font-style:normal;opacity:.75}.vclt .vct:empty{display:none}.vclr:not(.on) .vcbar{display:none}
.vclm{flex:none;font-size:11px;font-style:normal;opacity:.6}''')
rep("${v.units?'500匹・間と息遣いを変えられます':`400匹・約${v.min}分`}","${v.units?'500匹・約'+Math.round((SHE.idx.reduce((a,x)=>a+x[1],0)+sheGap()*499)/60)+'分':`400匹・約${v.min}分`}")
rep('<path d="M4 9h9a3 3 0 1 0-3-3M4 14h13a3 3 0 1 1-3 3M4 11.5h5"/>','<path d="M4 8.5c2.2-1.6 4.4-1.6 6.6 0s4.4 1.6 6.6 0M4 12.5c2.2-1.6 4.4-1.6 6.6 0s4.4 1.6 6.6 0M4 16.5c2.2-1.6 4.4-1.6 6.6 0"/>')
open(P,'w').write(s);print('ok')
