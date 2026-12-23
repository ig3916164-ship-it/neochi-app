# 12/23夜（つづき2）：横スワイプの段差をなくす（上の帯の下18pxは透けた「ぼかし」なので、ページの位置合わせから外す。測るあいだは動きを止める）
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
rep("const sb=st?st.getBoundingClientRect().bottom:0,pt=P.getBoundingClientRect().top;off=Math.max(0,sb-pt);shifted=true;\n      pages.forEach((x,k)=>{const y=","const mb=st?Math.max(0,-(parseFloat(getComputedStyle(st).marginBottom)||0)):0,sb=st?st.getBoundingClientRect().bottom-mb:0,pt=P.getBoundingClientRect().top;off=Math.max(0,sb-pt);shifted=true;\n      pages.forEach((x,k)=>{const y=")
rep("#v-sound .sticky.hxm,#v-sound .sticky.hxm #qForm,#v-sound .sticky.hxm #chips,#v-sound .sticky.hxm #mchips{transition:none!important}","#v-sound .sticky.hxm,#v-sound .sticky.hxm *{transition:none!important}")
open(p,'w').write(s);print('ok')
