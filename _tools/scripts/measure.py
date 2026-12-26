import sys
from playwright.sync_api import sync_playwright
F="https://fonts.gstatic.com/local"
css=f"""
@font-face{{font-family:Fraunces;font-weight:500;src:url({F}/fontsource-fraunces-5.3.0/package/files/fraunces-latin-500-normal.woff2)}}
@font-face{{font-family:Fraunces;font-style:italic;font-weight:400;src:url({F}/fontsource-fraunces-5.3.0/package/files/fraunces-latin-400-italic.woff2)}}
@font-face{{font-family:Inter;font-weight:400;src:url({F}/fontsource-inter-5.3.0/package/files/inter-latin-400-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:500;src:url({F}/fontsource-inter-5.3.0/package/files/inter-latin-500-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:600;src:url({F}/fontsource-inter-5.3.0/package/files/inter-latin-600-normal.woff2)}}
"""
widths=[int(x) for x in sys.argv[1].split(',')]
shots=sys.argv[2].split(',') if len(sys.argv)>2 else []
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w in widths:
        pg=b.new_page(viewport={"width":w,"height":400})
        pg.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="text/css", body=css))
        pg.route("https://fonts.gstatic.com/local/**", lambda r: r.fulfill(status=200, content_type="font/woff2", headers={"Access-Control-Allow-Origin":"*"}, body=open("/home/claude/fonts/"+r.request.url.split("/local/",1)[1],"rb").read()))
        pg.goto("http://localhost:8765/"); pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(200)
        r=pg.evaluate("""()=>{const q=s=>document.querySelector(s);const L=q('.site-header .lockup').getBoundingClientRect(),N=q('#site-nav'),T=q('.nav-toggle');
          const nr=N.getBoundingClientRect();return {lockW:Math.round(L.width),navW:Math.round(nr.width),navVisible:getComputedStyle(N).display!=='none',toggle:getComputedStyle(T).display!=='none',hdrH:q('.site-header').offsetHeight,scrollW:document.documentElement.scrollWidth,fraunces:document.fonts.check('500 20px Fraunces')}}""")
        print(w,r)
        if str(w) in shots: pg.screenshot(path=f"/home/claude/m_{w}.png",clip={"x":0,"y":0,"width":w,"height":r['hdrH']+4})
    b.close()
