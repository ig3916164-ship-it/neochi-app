import subprocess,time,sys
from playwright.sync_api import sync_playwright
from PIL import Image
Q=[float(x) for x in sys.argv[1].split(',')];a=subprocess.Popen(['python3','-m','http.server','8772','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':800},device_scale_factor=3);pg.goto('http://127.0.0.1:8772/index.html');pg.wait_for_timeout(3000);I=[]
    for q in Q:
        pg.evaluate(f"window.__tq({abs(q)},{1 if q>0 else -1})");pg.wait_for_timeout(80);pg.screenshot(path='/tmp/t31/z.png',clip=dict(x=0,y=215,width=390,height=185));I.append(Image.open('/tmp/t31/z.png').convert('RGB').copy())
    b.close()
finally:a.terminate()
w,h=I[0].size;c=2 if len(I)>1 else 1;s=Image.new('RGB',((w+8)*c,(h+8)*((len(I)+c-1)//c)),(90,0,90))
for k,i in enumerate(I):s.paste(i,(k%c*(w+8),k//c*(h+8)))
s.resize((s.width*2//3,s.height*2//3)).save('/tmp/t31/zoom.png')
