# 公式レシピ30の「1枚絵」（ホームの丸い絵・全画面の再生・気分の提案で使う）を、飛び出す絵の部品から撮る → pb/art/<キー>.jpg
import subprocess,time,sys,os,io
from playwright.sync_api import sync_playwright
from PIL import Image
W=sys.argv[1];O=sys.argv[2];os.makedirs(O,exist_ok=True)
s=subprocess.Popen(['python3','/home/claude/work/tools/swipe_perf/srv.py','8796',W],stderr=subprocess.DEVNULL);time.sleep(.8)
try:
  with sync_playwright() as pw:
    br=pw.chromium.launch();cx=br.new_context(viewport={'width':390,'height':844},device_scale_factor=2.2,reduced_motion='reduce');pg=cx.new_page()
    pg.goto('http://127.0.0.1:8796/index.html');pg.wait_for_timeout(2000)
    pg.evaluate("""()=>{document.querySelector('nav [data-tab="recipe"]').click();const st=document.createElement('style');st.textContent='#sheet,#scrim,.scrim,.toast,.gda,nav,.mix{display:none!important}#pbk{position:fixed!important;inset:0!important;z-index:99999!important;margin:0!important;background:var(--artbg)!important}.pb-mv>img,.pb-mv>canvas,.pb-rcnav,.pb-binfo,.pb-under{display:none!important}.pb-scene{height:300px!important}.pb-stage{-webkit-mask-image:none!important;mask-image:none!important}.pb-pshd{opacity:0!important}*{animation-play-state:paused!important}';document.head.appendChild(st)}""");pg.wait_for_timeout(2500)
    L=pg.evaluate("OFFICIAL.map(r=>[r.key,r.col])")
    for i,(k,c) in enumerate(L):
        pg.evaluate("([i,c])=>{BK.go(i);document.body.appendChild(document.getElementById('pbk'));document.getElementById('pbk').style.setProperty('--artbg',`radial-gradient(circle at 50% 130px,color-mix(in srgb,${c} 88%,#fff),${c} 170px)`)}",[i,c]);pg.wait_for_timeout(260)
        pg.wait_for_function("[...document.querySelectorAll('.pb-pc img')].every(m=>m.complete&&m.naturalWidth)")
        b=pg.screenshot(clip=dict(x=82,y=6,width=226,height=226));Image.open(io.BytesIO(b)).convert('RGB').resize((480,480),Image.LANCZOS).save(f'{O}/{k}.jpg',quality=84)
    br.close()
finally:s.terminate()
T=Image.new('RGB',(200*10,600))
for i,(k,c) in enumerate(L):T.paste(Image.open(f'{O}/{k}.jpg').resize((200,200)),(200*(i%10),200*(i//10)))
T.save('v1/art.jpg',quality=85)
