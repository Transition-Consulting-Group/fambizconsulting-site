import asyncio, os, glob
from playwright.async_api import async_playwright
FONTS='/home/claude/fonts'
async def fonts(route):
    name=os.path.basename(route.request.url.split('?')[0])
    p=glob.glob(f'{FONTS}/**/{name}', recursive=True)
    if p: await route.fulfill(path=p[0])
    else: await route.continue_()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':1280,'height':800})
        await pg.route('**/*.woff2', fonts)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/articles/giving-back/'); await pg.wait_for_timeout(800)
        await pg.click('.art-share--top .art-share__btn'); await pg.wait_for_timeout(300)
        print('focused:', await pg.evaluate('document.activeElement.textContent'))
        await pg.screenshot(path='/home/claude/out/share_top.png')
        await pg.keyboard.press('Escape')
        print('closed:', await pg.evaluate("document.querySelector('#share-menu-1').hidden"))
        el=pg.locator('.art-share-end'); await el.scroll_into_view_if_needed()
        await pg.click('.art-share--end .art-share__btn'); await pg.wait_for_timeout(300)
        await pg.evaluate("window.scrollBy(0,150)")
        await pg.screenshot(path='/home/claude/out/share_end.png')
        # popup
        async with pg.expect_popup() as pi:
            await pg.click('#share-menu-2 a[href*=linkedin]')
        pop=await pi.value
        print('popup url:', pop.url[:110])
        await pop.close()
        m=await b.new_page(viewport={'width':390,'height':800}); await m.route('**/*.woff2', fonts)
        await m.goto('http://localhost:8765/articles/giving-back/'); await m.wait_for_timeout(600)
        await m.click('.art-share--top .art-share__btn'); await m.wait_for_timeout(300)
        await m.screenshot(path='/home/claude/out/share_mobile.png')
        await pg.emulate_media(media='print')
        await pg.pdf(path='/home/claude/out/giving-back.pdf', format='Letter', prefer_css_page_size=True)
        print('errors:', errs)
        await b.close()
asyncio.run(main())
