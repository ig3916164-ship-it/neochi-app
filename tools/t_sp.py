import asyncio,subprocess,time,os
from playwright.async_api import async_playwright
async def main():
    s=subprocess.Popen(['python3','-m','http.server','8811'],cwd='/home/claude/neochi-app/www',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);cx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True);pg=await cx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*r2.dev/**',lambda r:r.abort())
        await pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true');localStorage.setItem('neochi.premium','true')")
        await pg.goto('http://localhost:8811/index.html');await pg.wait_for_timeout(2500)
        await pg.evaluate("sampSheet()");await pg.wait_for_timeout(900);await pg.screenshot(path='/tmp/sp0.png')
        await pg.click('#spGo');await pg.wait_for_timeout(1500);await pg.screenshot(path='/tmp/sp1.png')
        await pg.click('#spPause');await pg.wait_for_timeout(300)
        print('paused',await pg.evaluate("({run:SP.run,paused,ctx:ctx.state})"))
        i0=await pg.evaluate("SP.i");await pg.wait_for_timeout(7000);print('same',i0,await pg.evaluate("SP.i"))
        await pg.click('#spPause');await pg.wait_for_timeout(300);print('resumed',await pg.evaluate("({run:SP.run,paused,ctx:ctx.state})"))
        await pg.click('#spX');await pg.wait_for_timeout(400)
        await pg.evaluate("spSet.th='rain';sampStart()");await pg.wait_for_timeout(500)
        print('rain',await pg.evaluate("({cur:byId[SP.cur].n,sec:byId[SP.cur].sec,act:[...active.keys()].map(k=>byId[k].n)})"))
        print('errs',errs);await b.close()
    s.kill()
asyncio.run(main())
