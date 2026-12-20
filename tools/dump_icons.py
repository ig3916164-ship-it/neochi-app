import asyncio,subprocess,time,json
from playwright.async_api import async_playwright
async def main():
    s=subprocess.Popen(['python3','-m','http.server','8811'],cwd='/home/claude/neochi-app/www',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch();cx=await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);pg=await cx.new_page();E=[];pg.on('pageerror',lambda e:E.append(str(e)))
        await pg.route('**/*r2.dev/**',lambda r:r.abort())
        await pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
        await pg.goto('http://localhost:8811/index.html');await pg.wait_for_timeout(2500);print(E[:3])
        d=await pg.evaluate("ALLS.filter(s=>!s.hid&&!s.missing&&s.file).map(s=>({id:s.id,n:s.n,sec:s.sec,icon:s.icon,bgm:!!s.bgm,fill:!!ICON_FILL[s.icon]}))")
        json.dump(d,open('/home/claude/work/icons_now.json','w'),ensure_ascii=False)
        await b.close()
    s.kill()
asyncio.run(main())
