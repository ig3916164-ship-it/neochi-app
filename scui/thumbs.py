# けしきシーンの見せ方の試作用：比べるページから、採用した見た目で1枚ずつ撮る → scui/th/名前.jpg
import subprocess,time,sys,re,json
from playwright.sync_api import sync_playwright
from PIL import Image
PICK={'fire':'R1','moon':'A','plane':'X1','drive':'K','aurora':'N','tide':'C','deep':'W','train':'B','hearth':'D','riverfire':'C','sunrise':'A'}
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8779','/home/claude/work/scn33/page']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':780},device_scale_factor=1)
    pg.goto('http://127.0.0.1:8779/index.html');pg.wait_for_timeout(800);H=open('/home/claude/work/scn33/page/index.html',encoding='utf8').read();ids=[(m.group(1),m.group(2),['new']) for m in re.finditer(r"\n\['(\w+)','([^']+)','",H[H.index('const D=['):H.index('window.__go')])];out=[]
    for id_,name,vs in ids:
        v=PICK.get(id_) or ('new' if 'new' in vs else vs[-1]);pg.evaluate('([a,b])=>__go(a,b)',[id_,v]);pg.wait_for_timeout(5200)
        import base64,io;d=pg.evaluate("document.getElementById('cv').toDataURL('image/jpeg',.92)");im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB');im.resize((390,int(im.height*390/im.width)),Image.LANCZOS).save(f'/home/claude/work/scui/th/{id_}.jpg',quality=84);out.append([id_,name,v]);print(id_,name,v,flush=True)
    json.dump(out,open('/home/claude/work/scui/list.json','w'),ensure_ascii=False);br.close()
finally:s.terminate()
