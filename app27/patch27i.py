# 12/23夜（つづき）：瞑想・朗読の全画面に色をつける／設定を出したままでも再生ボタンが隠れないようにする
p='/home/claude/neochi-app/www/index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
rep("w.style.setProperty('--vc',v.c);w.style.setProperty('--vc2',v.c2);","w.style.setProperty('--vc',v.c||(v.g==='story'?'#8a6fb8':'#5f7fc0'));w.style.setProperty('--vc2',v.c2||(v.g==='story'?'#2a2046':'#1c2748'));")
rep("#vcf .vcfline{width:132px;height:auto;opacity:.92}","""#vcf .vcfline{width:132px;height:auto;opacity:.92}
#vcf .vcfset{max-height:46vh;overflow-y:auto;box-sizing:border-box}
#vcf.set .vcfin{transform:translateY(-23vh) scale(.9)}
#vcf.set .vcfsheep{width:min(30vw,128px);margin:2vh 0 2vh}
#vcf.bare .vcfin{transform:none}#vcf.bare .vcfsheep{width:min(46vw,200px);margin:4vh 0 3vh}#vcf.bare .vcfflock{opacity:1}
.vcfsheep{transition:width .45s ease,margin .45s ease}""")
open(p,'w').write(s);print('ok')
