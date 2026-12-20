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
        await pg.click('[data-tab="sound"]');await pg.wait_for_timeout(1500)
        await pg.evaluate("scrollTo(0,2600)");await pg.wait_for_timeout(800);await pg.screenshot(path='/tmp/sd1.png')
        await pg.evaluate("scrollTo(0,5200)");await pg.wait_for_timeout(800);await pg.screenshot(path='/tmp/sd2.png')
        print('errs',errs);await b.close()
    s.kill()
asyncio.run(main())
