from playwright.sync_api import sync_playwright
exec(open('/home/claude/fambizconsulting-site/_tools/scripts/measure.py').read().split("widths=")[0].split("from playwright")[1].split("\n",1)[1])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w in [1440,1275,1190,1091]:
        pg=b.new_page(viewport={"width":w,"height":900})
        pg.route("https://fonts.gstatic.com/local/**", lambda r: r.fulfill(status=200, content_type="font/woff2", headers={"Access-Control-Allow-Origin":"*"}, body=open("/home/claude/fonts/"+r.request.url.split("/local/",1)[1],"rb").read()))
        pg.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=css))
        pg.goto("http://localhost:8765/"); pg.evaluate("document.fonts.ready")
        print(w,'header h',pg.evaluate("document.querySelector('.site-header').offsetHeight"),'scrollW',pg.evaluate("document.documentElement.scrollWidth"))
        if w==1440:
            pg.hover(".has-sub >> nth=2 >> a >> nth=0"); pg.wait_for_timeout(300)
            print(' about dropdown x', pg.evaluate("(()=>{const e=document.querySelectorAll('.nav-sub')[2].getBoundingClientRect();return [Math.round(e.left),Math.round(e.right)]})()"))
            pg.screenshot(path="/home/claude/menu_hero.png")
    b.close()
