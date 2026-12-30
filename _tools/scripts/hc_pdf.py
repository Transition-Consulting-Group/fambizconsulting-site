import asyncio, os, glob
from playwright.async_api import async_playwright
FONTS='/home/claude/fonts'
async def fonts(route):
    name=os.path.basename(route.request.url.split('?')[0])
    p=glob.glob(f'{FONTS}/**/{name}', recursive=True)
    if p: await route.fulfill(path=p[0])
    else: await route.continue_()
CSS='''
@page { size: letter; margin: 0.5in 0.55in; }
.hc-keep { break-inside: avoid; page-break-inside: avoid; display: block; }
.hc-form, .hc-part { display: block !important; }
.hc-part > * + *, .hc-keep > * + *, .hc-part > .hc-keep + * { margin-top: 20px; }
.hc-part__title, .hc-part__intro { margin-top: 4px !important; }
.hc-form > * + * { margin-top: 0; }
html, body, .section, .bg-mist, .site-header { background: #fff !important; }
.site-header { border-bottom: 0 !important; }
.closing, .rate__value { display: none !important; }
.section { padding-top: 40px !important; padding-bottom: 40px !important; }
.hc-part { break-before: auto; }
html, body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.nav, .nav-toggle, .skip-link, .site-footer, .form-captcha { display: none !important; }
.hc-form fieldset, .rate, .choice { break-inside: avoid; page-break-inside: avoid; }
.hc-part__title { break-after: avoid; }
'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':1100,'height':900})
        await pg.route('**/*.woff2', fonts)
        await pg.goto('http://localhost:8765/health-check/'); await pg.wait_for_timeout(1500)
        await pg.emulate_media(media='screen')
        await pg.evaluate('''document.querySelectorAll('.hc-part').forEach(function(p){
          var k=p.querySelector('.kicker'), f=p.querySelector('fieldset'); if(!k||!f) return;
          var w=document.createElement('div'); w.className='hc-keep'; p.insertBefore(w,k);
          var n=k; while(n){ var nx=n.nextSibling; w.appendChild(n); if(n===f) break; n=nx; }
        });''')
        await pg.add_style_tag(content=CSS)
        await pg.pdf(path='/home/claude/out/Family-Business-Health-Check.pdf', format='Letter', print_background=True, prefer_css_page_size=True, scale=0.72)
        await b.close()
asyncio.run(main())
