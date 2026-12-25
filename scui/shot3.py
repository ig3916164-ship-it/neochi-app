# 決まった形 M の確認：カード／一覧／お気に入りの切りかえ、アイコンの横スクロール、タップで見本がひらく
import subprocess,time
from playwright.sync_api import sync_playwright
from PIL import Image
a=subprocess.Popen(['python3','-m','http.server','8777','-d','site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
  with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and er.append(m.text[:200]));pg.on('response',lambda r:r.status>=400 and er.append(str(r.status)+' '+r.url[-30:]))
    pg.goto('http://127.0.0.1:8777/index.html');pg.wait_for_timeout(900);J=lambda s:pg.evaluate(s)
    print('はじめの形',J("document.querySelector('#pk [aria-pressed=true]').dataset.k"),'｜カードの数',J("document.querySelectorAll('#mbody .B .c').length"),'｜見出し',J("document.getElementById('mt').textContent"));pg.screenshot(path='/tmp/m1.png')
    w0=J("[document.getElementById('mstrip').scrollWidth,document.getElementById('mstrip').clientWidth]");J("document.getElementById('mstrip').scrollLeft=300");pg.wait_for_timeout(200);print('アイコンの列 はば',w0,'→ 動かした位置',J("document.getElementById('mstrip').scrollLeft"))
    pg.click('[data-mv=list]');pg.wait_for_timeout(300);print('一覧：帯の数',J("document.querySelectorAll('#mbody .K .c').length"),'押された印',J("document.querySelector('[data-mv=list]').getAttribute('aria-pressed')"));pg.screenshot(path='/tmp/m2.png')
    pg.click('#mbody .K .c:nth-child(3)');pg.wait_for_timeout(300);print('帯をタップ → 見本',J("document.getElementById('full').classList.contains('on')"),J("document.getElementById('fn').textContent"));pg.click('#fx');pg.wait_for_timeout(200)
    pg.click('[data-mv=fav]');pg.wait_for_timeout(200);print('お気に入り：',J("document.getElementById('mt').textContent"),'｜',J("document.querySelector('#mbody .emp')?.textContent.slice(0,20)"));pg.screenshot(path='/tmp/m3.png')
    pg.click('[data-mv=grid]');pg.wait_for_timeout(200);pg.click('#mbody .B .c:nth-child(5)');pg.wait_for_timeout(300);print('タイルをタップ → 見本',J("document.getElementById('full').classList.contains('on')"),J("document.getElementById('fn').textContent"));pg.click('#fx');pg.wait_for_timeout(200)
    J("document.getElementById('mstrip').scrollLeft=0");pg.click('#mstrip .av:nth-child(2)');pg.wait_for_timeout(300);print('アイコンをタップ → 見本',J("document.getElementById('full').classList.contains('on')"),J("document.getElementById('fn').textContent"));pg.click('#fx')
    pg.click('[data-k=E]');pg.wait_for_timeout(500);print('ほかの案 E も出る',J("document.querySelectorAll('#car .c').length"));pg.click('[data-k=K]');pg.wait_for_timeout(300);pg.click('[data-k=B]');pg.wait_for_timeout(300);print('B 単体',J("document.querySelectorAll('#vs .B .c').length"))
    print('横はば',J('document.documentElement.scrollWidth'),'エラー',er[:5]);b.close()
  ims=[Image.open(f'/tmp/m{i}.png') for i in (1,2,3)];s=Image.new('RGB',(1170,844))
  for i,im in enumerate(ims):s.paste(im,(i*390,0))
  s.save('/tmp/m.png')
finally:a.terminate()
