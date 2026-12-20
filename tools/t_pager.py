import asyncio,subprocess,time
from playwright.async_api import async_playwright
async def main():
    s=subprocess.Popen(['python3','-m','http.server','8811'],cwd='/home/claude/neochi-app/www',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch();cx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True);pg=await cx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*r2.dev/**',lambda r:r.abort())
        await pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
        await pg.goto('http://localhost:8811/index.html');await pg.wait_for_timeout(2500)
        await pg.click('[data-tab="sound"]');await pg.wait_for_timeout(2000)
        st="({mode,cur:document.querySelector('#soundList').closest('.hsPage').dataset.m,sl:document.querySelector('#hsPager').scrollLeft,h:document.querySelector('#hsPager').style.height,n:[...document.querySelectorAll('.hsList')].map(l=>l.children.length).join(','),pressed:[...document.querySelectorAll('.modes button[data-mode]')].filter(b=>b.getAttribute('aria-pressed')=='true').map(b=>b.dataset.mode).join()})"
        print('init',await pg.evaluate(st))
        await pg.evaluate("scrollTo(0,600)");await pg.wait_for_timeout(300)
        await pg.evaluate("const P=document.querySelector('#hsPager');P.scrollLeft=P.clientWidth*0.6");await pg.wait_for_timeout(60);await pg.screenshot(path='/tmp/pg1.png')
        print('mid',await pg.evaluate(st))
        await pg.evaluate("const P=document.querySelector('#hsPager');P.scrollLeft=P.clientWidth");await pg.wait_for_timeout(600)
        print('music',await pg.evaluate(st),await pg.evaluate('scrollY'));await pg.screenshot(path='/tmp/pg2.png')
        await pg.click('.modes button[data-mode="mix"]');await pg.wait_for_timeout(1200)
        print('mix',await pg.evaluate(st))
        await pg.click('[data-tab="home"]');await pg.wait_for_timeout(500);await pg.evaluate("go('sound');setMode('sound')");await pg.wait_for_timeout(800)
        print('back',await pg.evaluate(st))
        print('errs',errs);await b.close()
    s.kill()
asyncio.run(main())
