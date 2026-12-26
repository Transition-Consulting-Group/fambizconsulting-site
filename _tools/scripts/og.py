from playwright.sync_api import sync_playwright
svg=open("/home/claude/fambizconsulting-site/assets/img/tcg-mark-reverse.svg").read().replace("<svg ",'<svg width="200" height="200" ',1)
html=f'''<html><head><style>
@font-face{{font-family:Fraunces;font-weight:500;src:url(file:///home/claude/fonts/fontsource-fraunces-5.3.0/package/files/fraunces-latin-500-normal.woff2)}}
@font-face{{font-family:Fraunces;font-style:italic;font-weight:400;src:url(file:///home/claude/fonts/fontsource-fraunces-5.3.0/package/files/fraunces-latin-400-italic.woff2)}}
@font-face{{font-family:Inter;font-weight:500;src:url(file:///home/claude/fonts/fontsource-inter-5.3.0/package/files/inter-latin-500-normal.woff2)}}
body{{margin:0;width:1200px;height:630px;background:#02203A;display:flex;align-items:center;justify-content:center;font-family:Fraunces}}
.l{{display:flex;align-items:center;gap:48px}}
.n{{font-size:52px;font-weight:500;letter-spacing:.06em;text-transform:uppercase;color:#fff;line-height:1}}
.t{{font-style:italic;font-size:31px;color:#B8CCE0;margin-top:22px}}
.u{{position:absolute;bottom:44px;left:0;right:0;text-align:center;font:500 20px Inter;letter-spacing:.12em;color:#9DB7D3;text-transform:uppercase}}
.r{{position:absolute;bottom:92px;left:50%;width:64px;margin-left:-32px;border-top:2px solid #1C3A57}}
</style></head><body><div class="l">{svg}<div><div class="n">Transition<br>Consulting Group</div><div class="t">A family business working with family businesses</div></div></div><div class="r"></div><div class="u">fambizconsulting.com</div></body></html>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg=b.new_page(viewport={"width":1200,"height":630})
    open("/home/claude/og.html","w").write(html); pg.goto("file:///home/claude/og.html"); pg.wait_for_timeout(800); print(pg.evaluate("document.fonts.check('500 52px Fraunces')"))
    pg.screenshot(path="/home/claude/fambizconsulting-site/assets/img/share.png")
    b.close()
