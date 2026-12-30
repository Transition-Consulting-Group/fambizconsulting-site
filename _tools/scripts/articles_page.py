"""Build /articles/ and /articles/<slug>/ from /home/claude/fambizconsulting-site/_tools/articles/articles.json, using the privacy page's shell."""
import re, os, json, glob, html

SITE = '/home/claude/fambizconsulting-site'
os.chdir(SITE)
ARTS = json.load(open('/home/claude/fambizconsulting-site/_tools/articles/articles.json'))
FEATURED = 'hope-not-a-promise'
TOPICS = ['Succession', 'Communication', 'Governance', 'Next Generation', 'Strategy']
SERVICE = {
    'Succession': ('/services/succession/', 'Preparing for Ownership Succession', 'Ownership transfer, leadership handoffs, and a plan the whole family understands.'),
    'Communication': ('/services/communication/', 'Strengthening Family Communication', 'Create clearer conversations about the future of the business, before challenges arise.'),
    'Governance': ('/services/governance/', 'Building Effective Governance', 'Design the appropriate level of governance and oversight, including boards, family councils, and family meetings.'),
    'Next Generation': ('/services/leadership/', 'Guiding Leadership Transitions', 'Build alignment on the rising generation to take hold and the leading generation to let go.'),
    'Strategy': ('/services/strategy/', 'Developing a Strategic Vision', 'A shared direction for the business that the owners can stand behind.'),
}
SRC = open('privacy/index.html').read()

def shell(title, desc, canon, main, script=''):
    s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', SRC)
    for attr in ['name="description"', 'property="og:description"']:
        s = re.sub(r'(<meta ' + attr + r' content=")[^"]*', lambda m: m.group(1) + desc, s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, s)
    s = s.replace('https://fambizconsulting.com/privacy/', 'https://fambizconsulting.com' + canon)
    s = re.sub(r'<main id="main">.*?</main>', lambda m: main, s, flags=re.S)
    s = s.replace(' aria-current="page"', '')
    s = s.replace('<a href="/resources/">Resources</a>', '<a href="/resources/" aria-current="page">Resources</a>', 1)
    s = s.replace('<a href="/articles/">Articles</a>', '<a href="/articles/" aria-current="page">Articles</a>', 1)
    if script:
        s = s.replace('<script src="/assets/js/ask-syd.js', script + '\n<script src="/assets/js/ask-syd.js')
    return s

def plain(t):
    return html.unescape(re.sub(r'<[^>]+>', '', t))

def ent(t):
    """Typographic characters as entities, keeping any markup."""
    return (t.replace('’', '&#8217;').replace('‘', '&#8216;').replace('“', '&#8220;').replace('”', '&#8221;')
             .replace('–', '&#8211;').replace('—', '&#8212;').replace('…', '&#8230;'))

import sys; sys.path.insert(0, '/home/claude/fambizconsulting-site/_tools/scripts')
from cycles_svg import figure as _fig
FIGURE = _fig()

def body_html(a):
    out, lst = [], None
    def close():
        nonlocal lst
        if lst:
            out.append('</' + lst + '>'); lst = None
    for b in a['blocks']:
        b = ent(b)
        if b == '<FIGURE>':
            close(); out.append(FIGURE); continue
        if b.startswith('<H>'):
            close(); out.append('<h2>' + b[3:] + '</h2>'); continue
        if b.startswith('<Q>'):
            close(); out.append('<blockquote class="art-quote"><p>' + b[3:] + '</p></blockquote>'); continue
        m = re.match(r'^\d+\.\s+(.*)$', b, re.S)
        if m:
            if lst != 'ol':
                close(); out.append('<ol>'); lst = 'ol'
            out.append('<li>' + m.group(1) + '</li>'); continue
        if b.startswith('• '):
            if lst != 'ul':
                close(); out.append('<ul>'); lst = 'ul'
            out.append('<li>' + b[2:] + '</li>'); continue
        close(); out.append('<p>' + b + '</p>')
    close()
    return '\n'.join(out)

def card(a, cls='art-card'):
    dek = ''
    return (f'<a class="{cls}" href="/articles/{a["slug"]}/" data-topic="{a["topic"]}">'
            f'<span class="art-card__topic">{a["topic"]}</span>'
            f'<span class="art-card__title">{a["title"]}</span>'
            f'<span class="art-card__sum">{a["summary"]}</span>'
            f'<span class="art-card__meta">{a["minutes"]} min read<span class="art-card__go" aria-hidden="true">Read &#8594;</span></span></a>')

# ---- index
feat = [a for a in ARTS if a['slug'] == FEATURED][0]
rest = [a for a in ARTS if a['slug'] != FEATURED]
chips = '<button type="button" class="art-chip" data-filter="" aria-pressed="true">All</button>' + ''.join(
    f'<button type="button" class="art-chip" data-filter="{t}" aria-pressed="false">{t}</button>' for t in TOPICS)
index_main = f'''<main id="main">
<section class="page-hero bg-navy">
<div class="wrap page-hero--split svc-hero">
<div class="page-hero__copy">
<p class="kicker breadcrumb"><a href="/resources/">Resources</a> / Articles</p>
<h1 class="h1">Articles</h1>
<p class="lede">Real stories and practical advice from decades of work with family businesses, on succession, communication, governance, the next generation, and strategy.</p>
</div>
<div class="svc-emblem" aria-hidden="true"><span class="svc-emblem__ring"></span><span class="svc-emblem__icon"><svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 4h12l6 6v18H8z"/><path d="M20 4v6h6"/><path d="M12 15h10M12 19h10M12 23h7"/></svg></span></div>
</div>
</section>
<section class="section">
<div class="wrap">
<div class="art-chips" role="group" aria-label="Filter by topic">{chips}</div>
<div class="art-feature">{card(feat, 'art-card art-card--feature')}</div>
<div class="art-grid">{''.join(card(a) for a in rest)}</div>
<p class="art-empty muted" hidden>No articles on this topic yet.</p>
</div>
</section>
<section class="closing bg-deep">
<div class="wrap">
<h2>Facing one of these situations?</h2>
<p>A confidential first call with David and Adam. No commitment, just a clearer view of what your family is facing.</p>
<div class="btn-row"><a class="btn btn--light" href="/contact/">Schedule a conversation</a><a class="btn btn--ghost" href="/health-check/">Take the Family Business Health Check</a></div>
</div>
</section>
</main>'''
index_js = '''<script>
(function () {
  var chips = [].slice.call(document.querySelectorAll('.art-chip'));
  var cards = [].slice.call(document.querySelectorAll('[data-topic]'));
  var empty = document.querySelector('.art-empty');
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      var f = c.getAttribute('data-filter'), shown = 0;
      chips.forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
      cards.forEach(function (k) { var on = !f || k.getAttribute('data-topic') === f; k.hidden = !on; if (on) shown++; });
      empty.hidden = shown > 0;
    });
  });
})();
</script>'''
os.makedirs('articles', exist_ok=True)
open('articles/index.html', 'w').write(shell(
    'Articles | Transition Consulting Group',
    'Articles on succession, communication, governance, the next generation, and strategy in family businesses, from Transition Consulting Group.',
    '/articles/', index_main, index_js))


from urllib.parse import quote
I_SHARE = '<svg class="art-share__ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3v12M7.5 7.5 12 3l4.5 4.5M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
I_PDF = '<svg class="art-share__ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8zM14 3v5h5M12 11v6M9.5 14.5 12 17l2.5-2.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
I_LI = '<svg class="art-share__ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="2" y="2" width="20" height="20" rx="3" fill="#0A66C2"/><circle cx="7.3" cy="7.4" r="1.55" fill="#fff"/><rect x="6" y="9.8" width="2.6" height="8.2" fill="#fff"/><path d="M10.6 9.8h2.5v1.1c.4-.7 1.3-1.3 2.6-1.3 2.4 0 2.9 1.6 2.9 3.6V18H16v-4.1c0-1-.1-2.2-1.4-2.2s-1.5 1-1.5 2.1V18h-2.5z" fill="#fff"/></svg>'
I_FB = '<svg class="art-share__ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="10" fill="#1877F2"/><path d="M13.3 22v-7.1h2.3l.4-2.7h-2.7v-1.7c0-.8.3-1.3 1.4-1.3H16V6.8c-.3 0-1.1-.1-2-.1-2 0-3.4 1.2-3.4 3.5v2H8.3v2.7h2.3V22z" fill="#fff"/></svg>'

def share(a, n, where):
    url = quote('https://fambizconsulting.com/articles/' + a['slug'] + '/', safe='')
    mid = f'share-menu-{n}'
    return (f'<div class="art-share art-share--{where}">'
            f'<button type="button" class="art-share__btn" aria-expanded="false" aria-controls="{mid}">{I_SHARE}<span>Share</span></button>'
            f'<div class="art-share__menu" id="{mid}" hidden>'
            f'<button type="button" class="art-share__item" data-share-pdf>{I_PDF}<span>Save as PDF</span></button>'
            f'<a class="art-share__item" data-share-pop href="https://www.linkedin.com/sharing/share-offsite/?url={url}" target="_blank" rel="noopener">{I_LI}<span>Share on LinkedIn</span><span class="sr-only"> (opens in a new window)</span></a>'
            f'<a class="art-share__item" data-share-pop href="https://www.facebook.com/sharer/sharer.php?u={url}" target="_blank" rel="noopener">{I_FB}<span>Share on Facebook</span><span class="sr-only"> (opens in a new window)</span></a>'
            f'</div></div>')

share_js = """<script>
(function () {
  var boxes = [].slice.call(document.querySelectorAll('.art-share'));
  function close(b, focus) {
    var btn = b.querySelector('.art-share__btn');
    btn.setAttribute('aria-expanded', 'false');
    b.querySelector('.art-share__menu').hidden = true;
    if (focus) btn.focus();
  }
  boxes.forEach(function (b) {
    var btn = b.querySelector('.art-share__btn'), menu = b.querySelector('.art-share__menu');
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      boxes.forEach(function (o) { close(o); });
      if (!open) {
        btn.setAttribute('aria-expanded', 'true'); menu.hidden = false; menu.style.marginLeft = '';
        var r = menu.getBoundingClientRect(), over = r.right - (document.documentElement.clientWidth - 12);
        if (over > 0) menu.style.marginLeft = (-over) + 'px';
        menu.querySelector('.art-share__item').focus();
      }
    });
    b.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) close(b, true); });
    b.addEventListener('focusout', function (e) { if (e.relatedTarget && !b.contains(e.relatedTarget)) close(b); });
    b.querySelector('[data-share-pdf]').addEventListener('click', function () { close(b); window.print(); });
    [].forEach.call(b.querySelectorAll('[data-share-pop]'), function (a) {
      a.addEventListener('click', function (e) {
        var w = 600, h = 640, x = (screen.width - w) / 2, y = (screen.height - h) / 2;
        var win = window.open(a.href, 'share', 'width=' + w + ',height=' + h + ',left=' + x + ',top=' + y);
        if (win) { win.opener = null; e.preventDefault(); }
        close(b);
      });
    });
  });
  document.addEventListener('click', function (e) { boxes.forEach(function (b) { if (!b.contains(e.target)) close(b); }); });
})();
</script>"""

# ---- article pages
for a in ARTS:
    href, svc, svcline = SERVICE[a['topic']]
    extra = ''
    if a['slug'] == 'roles-and-responsibilities':
        extra = '<p class="art-help__also">See also <a href="/multi-roles-model/">the Multi-Roles Model</a>, our map of the overlapping roles in a family business.</p>'
    same = [x for x in ARTS if x['topic'] == a['topic'] and x['slug'] != a['slug']]
    other = [x for x in ARTS if x['topic'] != a['topic'] and x['slug'] != a['slug']]
    related = (same + other)[:2]
    dek = f'<p class="lede">{ent(a["dek"])}</p>' if a['dek'] else ''
    note = '<p class="art-note">Out of respect for our clients, names and personal details have been changed.</p>' if a['names_changed'] else ''
    main = f'''<main id="main">
<section class="page-hero bg-navy">
<div class="wrap art-hero">
<p class="kicker breadcrumb"><a href="/articles/">Articles</a> / {a["topic"]}</p>
<h1 class="h1">{a["title"]}</h1>
{dek}
<div class="art-meta"><p class="art-byline">By {a.get("byline", "Paul and David Karofsky")}<span aria-hidden="true"> &#183; </span>{a["minutes"]} min read</p>{share(a, 1, 'top')}</div>
</div>
</section>
<section class="section">
<div class="wrap">
<article class="art-body prose">
{body_html(a)}
{note}
<div class="art-share-end"><p class="art-share-end__label">Found this useful? Pass it along.</p>{share(a, 2, 'end')}</div>
<p class="art-print-src">This article is from fambizconsulting.com/articles/{a["slug"]}/</p>
</article>
<aside class="art-help">
<p class="kicker">How we help</p>
<p class="art-help__title"><a href="{href}">{svc}</a></p>
<p class="art-help__text">{svcline}</p>
{extra}
</aside>
</div>
</section>
<section class="section bg-mist section--tight art-more">
<div class="wrap">
<div class="art-more-head"><h2 class="h2">More articles</h2><a class="art-all" href="/articles/">All articles &#8594;</a></div>
<div class="art-grid art-grid--2">{''.join(card(x) for x in related)}</div>
</div>
</section>
<section class="closing bg-deep">
<div class="wrap">
<h2>Start with a conversation.</h2>
<p>A confidential first call with TCG. No commitment, just a clearer view of the opportunities facing your family business.</p>
<div class="btn-row"><a class="btn btn--light" href="/contact/">Schedule a conversation</a><a class="btn btn--ghost" href="/health-check/">Take the Family Business Health Check</a></div>
</div>
</section>
</main>'''
    desc = ent(plain(a['summary']))
    os.makedirs('articles/' + a['slug'], exist_ok=True)
    open(f'articles/{a["slug"]}/index.html', 'w').write(shell(
        f'{plain(a["title"])} | Transition Consulting Group', desc, f'/articles/{a["slug"]}/', main, share_js))

# ---- menu: Articles after the Multi-Roles Model in every Resources drop-down
n = 0
for f in glob.glob('**/*.html', recursive=True):
    x = open(f).read()
    head = x.split('<main', 1)[0]
    if '<a href="/articles/"' in head:
        continue
    m = re.search(r'(<a href="/multi-roles-model/"[^>]*>The Multi-Roles Model</a>)(<a href="/book/")', x)
    if not m:
        continue
    cur = ' aria-current="page"' if f.startswith('articles/') else ''
    x = x[:m.end(1)] + f'<a href="/articles/"{cur}>Articles</a>' + x[m.end(1):]
    open(f, 'w').write(x); n += 1
print('menus', n, 'articles', len(ARTS))
