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
        print(await pg.evaluate("[...document.querySelectorAll('#homeCats [data-cat] b')].map(b=>b.textContent).join('|')"))
        await pg.click('#homeCats [data-cat="seri"]');await pg.wait_for_timeout(900);await pg.screenshot(path='/tmp/s1.png')
        await pg.click('[data-srg="kei"]');await pg.wait_for_timeout(700);await pg.click('#srRail [data-sr]:nth-child(3)');await pg.wait_for_timeout(700);await pg.screenshot(path='/tmp/s2.png')
        await pg.evaluate("closeZen()");await pg.wait_for_timeout(500)
        await pg.click('#homeCats [data-cat="scene"]');await pg.wait_for_timeout(900)
        print(await pg.evaluate("({tab:curTab,seg:ofSeg,lab:[...document.querySelectorAll('[data-of]')].map(b=>b.textContent).join('|')})"))
        print('errs',errs);await b.close()
    s.kill()
asyncio.run(main())
