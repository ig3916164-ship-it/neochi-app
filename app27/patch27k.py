# 12/23夜：下のメニューを少し下げる（ホームバーぶんの余白を詰める）。真ん中の「レシピ」も下げて、文字の高さをとなりとそろえる
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
ADD='''
<style>
/* ===== 12/23夜：下のメニューの高さ。ホームバーのある機種では、余白を最大20pxつめて下へ。上にのる再生バーなども同じだけ下がる ===== */
:root{--navd:clamp(0px,calc(var(--safe-b) - 14px),20px);--nav:calc(74px - var(--navd))}
nav.tabs{bottom:calc(8px + var(--safe-b) - var(--navd))!important}
/* 真ん中の「レシピ」：丸を少し下げて、文字をサウンド・おすすめと同じ高さに */
nav.tabs button.center .ic{margin-top:-30px!important}
</style>
'''
assert '--navd' not in s
i=s.rindex('</body>');s=s[:i]+ADD+s[i:];open(p,'w').write(s);print('ok')
