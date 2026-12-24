import subprocess,time
from playwright.sync_api import sync_playwright
a=subprocess.Popen(['python3','-m','http.server','8762','-d','pub'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
M="""window.W=[];const S={};let cb;const em=()=>cb&&cb({docs:Object.values(S).map(v=>({id:v.id,data:()=>Object.freeze(JSON.parse(JSON.stringify(v)))})),metadata:{fromCache:false}});window.claude={use:async n=>n==='db'?{doc:p=>({set:async v=>{await new Promise(r=>setTimeout(r,150));S[v.id]=v;W.push(p);em()}}),collection:()=>({onSnapshot:f=>{cb=f;setTimeout(em,200)}})}:null}"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':390,'height':844});er=[];g.on('pageerror',lambda e:er.append(str(e)));g.add_init_script(M);g.goto('http://127.0.0.1:8762/');g.wait_for_timeout(700);print(g.inner_text('#sync'));g.click('[data-o=r_o1]')
    g.click('[data-fix]');g.fill('#fm','テストのメモ');[g.click('[data-pp="0"]') for _ in range(4)];g.wait_for_timeout(1500);print(g.input_value('#fm'),g.inner_text('#cnt'),g.evaluate('W'));g.click('[data-x]');print(g.inner_text('#sync'));g.click('#new');g.click('[data-x]');print(g.locator('.li').count(),er);b.close()
finally:a.terminate()
