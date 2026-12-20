import asyncio,subprocess,time
from playwright.async_api import async_playwright
JS="""async(dx)=>{const el=document.querySelector('#rmOfficial')||document.body;const mk=(t,x)=>new TouchEvent(t,{bubbles:true,cancelable:true,touches:t==='touchend'?[]:[new Touch({identifier:1,target:el,clientX:x,clientY:400})],changedTouches:[new Touch({identifier:1,target:el,clientX:x,clientY:400})]});
el.dispatchEvent(mk('touchstart',300));const out=[];for(let i=1;i<=10;i++){await new Promise(r=>setTimeout(r,16));el.dispatchEvent(mk('touchmove',300+dx*i/10));out.push(document.querySelector('[data-rmode=mine]').getAttribute('aria-pressed'))}
el.dispatchEvent(mk('touchend',300+dx));out.push('end:'+document.querySelector('[data-rmode=mine]').getAttribute('aria-pressed'));await new Promise(r=>setTimeout(r,500));out.push('after:'+rmode+':'+document.querySelector('#rmMine').hidden);return out.join(',')}"""
async def main():
    s=subprocess.Popen(['python3','-m','http.server','8811'],cwd='/home/claude/neochi-app/www',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch();cx=await b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);pg=await cx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/*r2.dev/**',lambda r:r.abort())
        await pg.add_init_script("['dl','recipe','sound','home','mix'].forEach(k=>localStorage.setItem('neochi.gd_'+k,'true'));localStorage.setItem('neochi.onb','true')")
        await pg.goto('http://localhost:8811/index.html');await pg.wait_for_timeout(2500)
        await pg.click('[data-tab="recipe"]');await pg.wait_for_timeout(600)
        print(await pg.evaluate(JS,-260))
        print('errs',errs);await b.close()
    s.kill()
asyncio.run(main())
