import asyncio,subprocess,time,os
from playwright.async_api import async_playwright
FAKE='/home/claude/work/tools/fake/vc.m4a'
async def main():
    s=subprocess.Popen(['python3','-m','http.server','8811'],cwd='/home/claude/neochi-app/www',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);cx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True);pg=await cx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        async def r2(route):
            n=route.request.url.split('/')[-1].split('?')[0]
            if n.startswith('vc_'): await route.fulfill(path=FAKE,content_type='audio/mp4',headers={'content-length':str(os.path.getsize(FAKE))})
            else: await route.abort()
        await pg.route('**/*r2.dev/**',r2)
        await pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
        await pg.goto('http://localhost:8811/index.html');await pg.wait_for_timeout(2500)
        await pg.evaluate("voiceSheet()");await pg.wait_for_timeout(900);await pg.screenshot(path='/tmp/vc0.png')
        await pg.evaluate("document.querySelectorAll('#zenIn [data-vc=\"vc_sheepD\"]')[1].click()");await pg.wait_for_timeout(2500)
        await pg.screenshot(path='/tmp/vc1.png')
        print(await pg.evaluate("({k:VP&&VP.k,t:document.querySelector('#vcfT').textContent,vv:vcSet().vv,bv:vcSet().bv,g:VP&&VP.g&&VP.g.gain.value})"))
        await pg.mouse.click(195,300);await pg.wait_for_timeout(700);await pg.screenshot(path='/tmp/vc2.png')
        await pg.mouse.click(195,200);await pg.wait_for_timeout(600)
        await pg.click('#vcfP');await pg.wait_for_timeout(500);print('pause',await pg.evaluate("({p:vcPaused(),paused})"))
        await pg.click('#vcfP');await pg.wait_for_timeout(500);print('play',await pg.evaluate("({p:vcPaused(),paused})"))
        await pg.click('#vcfX');await pg.wait_for_timeout(600);await pg.evaluate("closeZen()");await pg.wait_for_timeout(600)
        await pg.screenshot(path='/tmp/vc3.png')
        print('mix',await pg.evaluate("({show:document.querySelector('#mix').classList.contains('show'),t:document.querySelector('#mixTitle').textContent,s:document.querySelector('#mixSub').textContent})"))
        await pg.click('#playBtn');await pg.wait_for_timeout(400);print('mixpause',await pg.evaluate("vcPaused()"))
        await pg.click('#playBtn');await pg.wait_for_timeout(400)
        await pg.click('#openMix');await pg.wait_for_timeout(700);print('reopen',await pg.evaluate("!!document.querySelector('#vcf.on')"))
        await pg.click('#vcfX');await pg.wait_for_timeout(600)
        await pg.evaluate("document.getElementById('mixDel').click()");await pg.wait_for_timeout(800)
        print('del',await pg.evaluate("({vp:!!VP,show:document.querySelector('#mix').classList.contains('show')})"))
        print('errs',errs);await b.close()
    s.kill()
asyncio.run(main())
