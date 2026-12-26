from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg=b.new_page(viewport={"width":816,"height":1056})
    pg.goto("file:///home/claude/fambizconsulting-site/_tools/nextgen/onepager.html"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
    print('height', pg.evaluate("(()=>{const p=document.querySelector('.page');return [p.scrollHeight,p.clientHeight]})()"))
    pg.pdf(path="/home/claude/out/Next-Gen-Peer-Group.pdf", format="Letter", print_background=True, prefer_css_page_size=True)
    b.close()
