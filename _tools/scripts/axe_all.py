import glob,os
from playwright.sync_api import sync_playwright
os.chdir('/home/claude/fambizconsulting-site')
pages=['/'+p.replace('index.html','') for p in sorted(glob.glob('**/index.html',recursive=True))]+['/404.html']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg=b.new_page(viewport={"width":1440,"height":900})
    bad={}
    for u in pages:
        pg.goto("http://localhost:8765"+u); pg.wait_for_timeout(2500)
        pg.add_script_tag(path="/home/claude/tools/node_modules/axe-core/axe.min.js")
        v=pg.evaluate("axe.run().then(r=>r.violations.map(v=>v.id+':'+v.nodes.length))")
        if v: bad[u]=v
    print('pages',len(pages),'violations',bad)
    pg.set_viewport_size({"width":1440,"height":900}); pg.goto("http://localhost:8765/privacy/"); pg.screenshot(path="/home/claude/privacy.png",full_page=True)
    print('home link name:', pg.evaluate("(()=>{const a=document.querySelector('.lockup');return a.innerText.replace(/\\s+/g,' ')+' | '+a.textContent.replace(/\\s+/g,' ')})()"))
    b.close()
