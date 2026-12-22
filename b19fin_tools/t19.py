import asyncio,subprocess,time
from playwright.async_api import async_playwright
async def main():
    s=subprocess.Popen(['python3','-m','http.server','8812'],cwd='/home/claude/neochi-app/www',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);cx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True);pg=await cx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*r2.dev/**',lambda r:r.abort())
        await pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
        await pg.goto('http://localhost:8812/index.html');await pg.wait_for_timeout(2500)
        print(await pg.evaluate("""(()=>{const ids=NEWIDS;return {n:ids.length,ids:ids.join(','),music:MUSIC.length,
          sleep:MUSIC.filter(m=>m.use==='睡眠用').length,focus:MUSIC.filter(m=>m.use==='集中用').length,
          icons:ids.map(k=>byId[k].icon+':'+(!!I[byId[k].icon])).join(' ')}})()"""))
        await pg.click('[data-tab="sound"]');await pg.wait_for_timeout(1200)
        await pg.evaluate("document.querySelector('[data-mode=music]').click()");await pg.wait_for_timeout(1500)
        await pg.evaluate("document.querySelector('[data-muse=\\'睡眠用\\']').click()");await pg.wait_for_timeout(800)
        h=await pg.evaluate("(()=>{const e=document.querySelector('[data-sid=m43],[data-bgm=m43]');if(!e)return 'none';e.scrollIntoView({block:'center'});return e.outerHTML.slice(0,200)})()");print(h)
        await pg.wait_for_timeout(800);await pg.screenshot(path='/tmp/t19_mus.png')
        await pg.evaluate("document.querySelector('[data-muse=\\'集中用\\']').click()");await pg.wait_for_timeout(800)
        await pg.evaluate("(()=>{const e=document.querySelector('[data-sid=m47],[data-bgm=m47]');e&&e.scrollIntoView({block:'center'})})()");await pg.wait_for_timeout(800);await pg.screenshot(path='/tmp/t19_mus2.png')
        await pg.evaluate("document.querySelector('[data-mode=sound]').click()");await pg.wait_for_timeout(1200)
        await pg.evaluate("(()=>{const e=document.querySelector('[data-sid=n19_noise_swell]');e&&e.scrollIntoView({block:'center'})})()");await pg.wait_for_timeout(800);await pg.screenshot(path='/tmp/t19_snd.png')
        await pg.evaluate("(()=>{const e=document.querySelector('[data-sid=n19_mel_bowl]');e&&e.scrollIntoView({block:'center'})})()");await pg.wait_for_timeout(800);await pg.screenshot(path='/tmp/t19_mel.png')
        # 再生できるか（ファイルが読めてデコードできる）
        r=await pg.evaluate("""(async()=>{const o={};for(const k of NEWIDS){const f=byId[k].file;try{const b=await (await fetch(f)).arrayBuffer();const ac=new OfflineAudioContext(2,48000,48000);const a=await ac.decodeAudioData(b);o[k]=Math.round(a.duration)}catch(e){o[k]='NG '+e}}return o})()""")
        print(r)
        print('errs',errs);await b.close()
    s.kill()
asyncio.run(main())
