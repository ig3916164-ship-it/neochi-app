# アプリのサウンド一覧に、新しいイラストのアイコンを「その場で」さしかえて撮る（アプリのファイルは変えない）
#   python3 shot_proto.py → shots/now.png（今のまま） shots/A.png …（さしかえ後）。見せ方のちがいは VAR に書く
import subprocess,time,sys,json,base64,os
from playwright.sync_api import sync_playwright
MAP=json.load(open('map.json'))                                    # 音のid → 部品の名前
def durl(n):return 'data:image/webp;base64,'+base64.b64encode(open(f'parts/{n}.webp','rb').read()).decode()
IMG={k:durl(v) for k,v in MAP.items() if os.path.exists(f'parts/{v}.webp')}
VAR=json.load(open('var.json'))                                    # [キー, 足すCSS]
JS="""([IMG,css,key])=>{document.querySelectorAll('.tile[data-sid]').forEach(t=>{const u=IMG[t.dataset.sid],d=t.querySelector('.dot');if(!u||!d)return;if(!t.dataset.o)t.dataset.o=d.innerHTML;d.innerHTML=key?'<img class="pico" src="'+u+'" alt="">':t.dataset.o;t.classList.toggle('pic',!!key)});
 let s=document.getElementById('picoCss');if(!s){s=document.createElement('style');s.id='picoCss';document.head.appendChild(s)}s.textContent=css}"""
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8774','/home/claude/neochi-app/www']);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=br.new_page(viewport={'width':390,'height':844},device_scale_factor=2);er=[];pg.on('pageerror',lambda e:er.append('E:'+str(e)[:200]))
    pg.goto('http://127.0.0.1:8774/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelector('nav [data-tab=\"sound\"]').click()");pg.wait_for_timeout(1200)
    pg.evaluate("[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='わかりました').forEach(b=>b.click())");pg.wait_for_timeout(600)
    pg.wait_for_timeout(5200)   # 「ダウンロードできませんでした」の知らせ（ここではネットにつながらないため）が消えるのを待つ
    os.makedirs('shots',exist_ok=True);pg.screenshot(path='shots/now.png')
    print(pg.evaluate("(()=>{const t=document.querySelector('.tile .tag'),c=getComputedStyle(t),r=t.getBoundingClientRect();return [r.width,r.height,c.backgroundColor,c.borderRadius,c.border,getComputedStyle(document.documentElement).getPropertyValue('--icon-bg')]})()"))
    for key,css in VAR:
        pg.evaluate(JS,[IMG,css,key]);pg.wait_for_timeout(500);pg.screenshot(path=f'shots/{key}.png')
        if '--tap' in sys.argv:                                     # 選んだとき（鳴っているとき）の見え方も撮る
            pg.evaluate("document.querySelector('.tile[data-sid=\"s2\"]').setAttribute('aria-pressed','true');document.querySelector('.tile[data-sid=\"p46\"]').setAttribute('aria-pressed','true')");pg.wait_for_timeout(300);pg.screenshot(path=f'shots/{key}_on.png')
            pg.evaluate("document.querySelectorAll('.tile[aria-pressed=\"true\"]').forEach(t=>t.setAttribute('aria-pressed','false'))")
    print(er[:5]);br.close()
finally:s.terminate()
