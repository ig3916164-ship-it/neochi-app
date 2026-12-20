import asyncio,subprocess,time
from playwright.async_api import async_playwright
async def main():
    s=subprocess.Popen(['python3','-m','http.server','8811'],cwd='/home/claude/neochi-app/www',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch();cx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True);pg=await cx.new_page()
        await pg.route('**/*r2.dev/**',lambda r:r.abort())
        await pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
        await pg.goto('http://localhost:8811/index.html');await pg.wait_for_timeout(2500)
        print(await pg.evaluate("""(()=>{const n=document.querySelector('nav.tabs').getBoundingClientRect();const b=document.querySelector('nav.tabs button[data-tab=home]');const ic=b.querySelector('.ic').getBoundingClientRect(),sv=b.querySelector('svg').getBoundingClientRect();const r=document.createRange();r.selectNodeContents(b.lastChild);const t=r.getBoundingClientRect();return {nav:[n.top,n.bottom],ic:[ic.top,ic.bottom],svg:[sv.top,sv.bottom],txt:[t.top,t.bottom],top:sv.top-n.top,bot:n.bottom-t.bottom}})()"""))
        await b.close()
    s.kill()
asyncio.run(main())
