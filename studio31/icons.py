import subprocess,time,json
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8757','/home/claude/neochi-app/www']);time.sleep(1)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();pg=br.new_page(viewport={'width':390,'height':844});pg.route('**/*r2.dev/**',lambda r:r.abort());pg.goto('http://127.0.0.1:8757/index.html');pg.wait_for_timeout(3000)
    D=pg.evaluate("()=>Object.values(byId).filter(x=>!x.missing&&!x.bgm).map(x=>[x.id,x.icon,svg(x.icon),iconCol(x),icoMini(x,'sm')])");br.close()
finally:a.terminate()
json.dump(D,open('/tmp/t31/icons.json','w'),ensure_ascii=False);u={x[1]:x[2] for x in D};print(len(D),len(u),sum(map(len,u.values())));print(D[0]);print(D[60][3:],D[150][3:])
