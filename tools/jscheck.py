import re,subprocess,sys
s=open('/home/claude/neochi-app/www/index.html').read()
bad=0
for i,b in enumerate(re.findall(r'<script>(.*?)</script>',s,re.S)):
    open('/tmp/b.js','w').write(b);r=subprocess.run(['node','--check','/tmp/b.js'],capture_output=True,text=True)
    if r.returncode: print(i,r.stderr[:600]);bad=1
print('js ok' if not bad else 'JS NG')
