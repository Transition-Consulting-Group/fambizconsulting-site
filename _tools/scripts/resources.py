import re, os, glob
os.chdir('/home/claude/fambizconsulting-site')
S = 'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
ICON = {
 'check': f'<svg viewBox="0 0 32 32" {S}><rect x="7" y="5" width="18" height="24" rx="2"/><path d="M12 5V3h8v2"/><path d="M11 14l2.5 2.5L18 12"/><path d="M11 22h10"/></svg>',
 'book': f'<svg viewBox="0 0 32 32" {S}><path d="M4 7c4-2 8-2 12 1 4-3 8-3 12-1v19c-4-2-8-2-12 1-4-3-8-3-12-1z"/><path d="M16 8v19"/></svg>',
 'phones': f'<svg viewBox="0 0 32 32" {S}><path d="M5 20v-4a11 11 0 0 1 22 0v4"/><rect x="4" y="19" width="6" height="9" rx="2"/><rect x="22" y="19" width="6" height="9" rx="2"/></svg>',
 'mic': f'<svg viewBox="0 0 32 32" {S}><rect x="12" y="3" width="8" height="15" rx="4"/><path d="M8 14a8 8 0 0 0 16 0"/><path d="M16 22v6M11 28h10"/></svg>',
}
cards = [
 ('check', 'Free assessment', 'Family Business Health Check', 'A 5-to-10-minute assessment of your family, business, ownership, and governance. See your scores right away, with a note on where to start.', '/health-check/', 'Take the Health Check'),
 ('book', 'Our book', 'So You&#8217;re in the Family Business', 'Paul and David Karofsky&#8217;s guide to sustainability: real cases on why communication decides whether a family business lasts.', '/book/', 'About the book'),
 ('phones', 'Coming in 2027', 'So You&#8217;re in the Family Business: The Podcast', 'Conversations with business families and the people who advise them, about the decisions families find hardest.', '/podcast/', 'About the podcast'),
 ('mic', 'For your event', 'Speaking &amp; Media', 'David and Adam speak to family business audiences on succession, communication, governance, and the next generation. Topics, press, and a media kit.', '/speaking-media/', 'Speaking and media'),
]
items = ''.join(
    f'<a class="res-card" href="{href}"><span class="res-card__icon">{ICON[i]}</span><span class="res-card__tag">{tag}</span>'
    f'<span class="res-card__title">{title}</span><span class="res-card__text">{text}</span><span class="res-card__more">{more} &#8594;</span></a>'
    for i, tag, title, text, href, more in cards)
main = f'''<main id="main">
<section class="page-hero bg-navy">
<div class="wrap">
<p class="kicker">Resources</p>
<h1 class="h1">Tools and ideas for family businesses.</h1>
<p class="lede">Start with a free assessment, read the book Paul and David wrote, watch for our podcast, or bring David and Adam to speak to your group.</p>
</div>
</section>
<section class="section">
<div class="wrap">
<div class="res-cards">{items}</div>
</div>
</section>
<section class="closing bg-deep">
<div class="wrap">
<h2>Start with a conversation.</h2>
<p>A confidential first call with David or Adam. No commitment, just a clearer view of what your family is facing.</p>
<div class="btn-row"><a class="btn btn--light" href="/contact/">Schedule a conversation</a></div>
</div>
</section>
</main>'''

src = open('privacy/index.html').read()
s = re.sub(r'<title>.*?</title>', '<title>Resources | Transition Consulting Group</title>', src)
desc = 'Resources for family businesses from Transition Consulting Group: the free Family Business Health Check, our book, and speaking and media.'
for attr in ['name="description"', 'property="og:description"']:
    s = re.sub(r'(<meta ' + attr + r' content=")[^"]*', lambda m: m.group(1) + desc, s)
s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + 'Resources | Transition Consulting Group', s)
s = s.replace('https://fambizconsulting.com/privacy/', 'https://fambizconsulting.com/resources/')
s = re.sub(r'<main id="main">.*?</main>', lambda m: main, s, flags=re.S)
os.makedirs('resources', exist_ok=True)
open('resources/index.html', 'w').write(s)

# Menu on every page: Resources -> /resources/; drop-down adds the Health Check
for f in glob.glob('**/*.html', recursive=True):
    t = open(f).read()
    m = re.search(r'<a href="/speaking-media/"( aria-current="page")?>Resources</a><div class="nav-sub">(.*?)</div></div>', t)
    if not m: continue
    top_cur = ' aria-current="page"' if f == 'resources/index.html' else ''
    cur = lambda path: ' aria-current="page"' if f == path else ''
    sub = (f'<a href="/health-check/"{cur("health-check/index.html")}>Family Business Health Check</a>'
           f'<a href="/book/"{cur("book/index.html")}>Our Book</a>'
           f'<a href="/speaking-media/"{cur("speaking-media/index.html")}>Speaking &amp; Media</a>')
    t = t.replace(m.group(0), f'<a href="/resources/"{top_cur}>Resources</a><div class="nav-sub">{sub}</div></div>')
    open(f, 'w').write(t)

sm = open('sitemap.xml').read()
if '/resources/' not in sm:
    sm = sm.replace('</urlset>', '  <url><loc>https://fambizconsulting.com/resources/</loc></url>\n</urlset>')
    open('sitemap.xml', 'w').write(sm)

c = open('assets/css/site.css').read()
if '.res-cards' not in c:
    c += '''
/* Resources landing page */
.res-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 24px; }
.res-card { display: flex; flex-direction: column; gap: 12px; padding: 32px; background: var(--paper-raised); border: 1px solid var(--rule); border-top: 4px solid var(--navy); border-radius: var(--radius); color: var(--ink); text-decoration: none; transition: transform .25s ease, box-shadow .25s ease; }
.res-card:hover, .res-card:focus-visible { transform: translateY(-4px); box-shadow: 0 14px 30px rgba(2, 32, 58, .10); }
.res-card:focus-visible { outline: 2px solid var(--blue); outline-offset: 3px; }
.res-card__icon { width: 56px; height: 56px; border-radius: 50%; background: var(--navy); color: var(--sky-2); display: grid; place-items: center; }
.res-card__icon svg { width: 28px; height: 28px; }
.res-card__tag { font-size: 12px; letter-spacing: .14em; text-transform: uppercase; color: var(--blue); font-weight: 600; margin-top: 8px; }
.res-card__title { font-family: var(--serif); font-size: 26px; line-height: 1.2; color: var(--navy); }
.res-card__text { font-size: 16px; line-height: 1.6; color: var(--muted); }
.res-card__more { margin-top: auto; padding-top: 8px; font-size: 13px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; color: var(--blue); }
@media (prefers-reduced-motion: reduce) { .res-card { transition: none; } .res-card:hover { transform: none; } }
'''
    open('assets/css/site.css', 'w').write(c)
for f in glob.glob('**/*.html', recursive=True):
    t = open(f).read(); t2 = t.replace('site.css?v=48', 'site.css?v=49')
    if t2 != t: open(f, 'w').write(t2)
print('ok')
