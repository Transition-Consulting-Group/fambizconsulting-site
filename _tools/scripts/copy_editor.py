"""Builds the live copy that the "Website Copy Editor" artifact shows, one JSON file per page.
Reads origin/godaddy (what is live), so `git fetch` first. Needs beautifulsoup4 and lxml.
Run from the repo root:  python3 _tools/scripts/copy_editor.py OUT_DIR
Then load each file into the artifact's database as copy/<file name> (see the website handoff).

A page is a list of lines. k = kind of line, t = text, x = locked (notes only), i = the line's id.
Text that repeats across pages has the same id everywhere, so one edit changes every copy.
The id comes from the live text, so it changes when the text does: publish edits, then rebuild.

html = the page's own markup, with data-l="<id>" on every line that can be edited in place. Scripts, links, and form
actions are taken out. _css.json is site.css, adjusted to run inside the editor; it goes in the database as meta/css.
Pictures are files in the artifact (site/<file name>). If a page uses a new one, this script prints its name; see
PUBLISH_FROM_EDITOR.md."""
import hashlib, html, json, os, re, subprocess, sys
from bs4 import BeautifulSoup, NavigableString, Tag

GROUPS = [
 ('Home', [('home', 'Home', 'index.html')]),
 ('Our Services', [('services', 'Services', 'services/index.html'), ('how-we-work', 'How We Work', 'how-we-work/index.html'),
   ('communication', 'Communication', 'services/communication/index.html'), ('conflict', 'Conflict', 'services/conflict/index.html'),
   ('leadership', 'Leadership', 'services/leadership/index.html'), ('succession', 'Succession', 'services/succession/index.html'),
   ('governance', 'Governance', 'services/governance/index.html'), ('strategy', 'Strategy', 'services/strategy/index.html')]),
 ('Peer Groups', [('peer-groups', 'Peer Groups', 'peergroups/index.html')]),
 ('Resources', [('resources', 'Resources', 'resources/index.html'), ('health-check', 'Health Check', 'health-check/index.html'),
   ('health-check-results', 'Health Check results', 'health-check/thanks/index.html'), ('multi-roles-model', 'Multi-Roles Model', 'multi-roles-model/index.html'),
   ('articles', 'Articles list', 'articles/index.html'), ('book', 'Our Book', 'book/index.html'), ('podcast', 'Our Podcast', 'podcast/index.html'),
   ('speaking', 'Speaking & Media', 'speaking-media/index.html')]),
 ('About Us', [('our-story', 'Our Story', 'about/index.html'), ('our-family', 'Our Family', 'about/team/index.html'),
   ('clients', 'Clients & Testimonials', 'about/clients/index.html'), ('contact', 'Contact Us', 'contact/index.html')]),
 ('Other', [('ask-syd', 'Ask Syd', None), ('menu-footer', 'Menu and footer', None), ('contact-thanks', 'Contact thank-you', 'contact/thanks/index.html'),
   ('privacy', 'Privacy Policy', 'privacy/index.html'), ('not-found', 'Page not found', '404.html')]),
]
live = lambda p: subprocess.check_output(['git', 'show', 'origin/godaddy:' + p], text=True, encoding='utf-8')
sq = lambda s: re.sub(r'\s+', ' ', s).strip()

def tx(n):
    s = ''
    for d in n.descendants if n else ():
        if isinstance(d, NavigableString):
            if not d.find_parent(['svg', 'script', 'style']): s += str(d)
        elif d.name == 'br': s += ' '
    return re.sub(r'\s*→$', '', sq(s))

def parts(n):
    return [sq(x) for x in n.find_all(string=True) if x.strip() and not x.find_parent(['svg', 'script', 'style'])]

ROOT = {}
SKIP_TAGS = {'svg', 'script', 'style', 'img', 'input', 'iframe', 'noscript', 'template'}
SKIP_CLS = {'hidden-field', 'g-recaptcha', 'form-captcha', 'wheel__hub', 'rate__row', 'rate__track', 'rate__ticks', 'rate__value', 'rate__na',
            'hc-overall', 'hc-areas', 'ftree__pic', 'qcar__controls', 'art-card__go', 'art-card__meta'}
FIELDS = {  # composite items: (selector, kind, locked)
 'tile': [('.tile__title', 'b', 0), ('.tile__text', 'p', 0)],
 'res-card': [('.res-card__tag', 'kick', 0), ('.res-card__title', 'b', 0), ('.res-card__text', 'p', 0), ('.res-card__more', 'link', 0)],
 'art-card': [('.art-card__topic', 'kick', 1), ('.art-card__title', 'b', 0), ('.art-card__sum', 'p', 0)],
 'stat': [('.stat__num', 'num', 0), ('.stat__label', 'p', 0)],
 'htl__item': [('.htl__year', 'num', 0), ('.htl__title', 'b', 0), ('.htl__text', 'p', 0)],
 'timeline__row': [('.timeline__year', 'num', 0), ('.timeline__title', 'b', 0), ('.timeline__text', 'p', 0)],
 'era__item': [('.era__year', 'num', 0), ('.era__name', 'b', 0), ('.era__text', 'p', 0)],
 'ftree__person': [('.ftree__name', 'b', 0), ('.ftree__role', 'p', 0)],
 'ftree__cap': [('.ftree__label', 'kick', 0), ('.ftree__note', 'p', 0)],
}

# ---- layout: the real page, made safe to edit in
SWAP = {'button': 'x-button', 'details': 'x-details', 'summary': 'x-summary'}  # tags that react to clicks or the space bar
IMAGES = set()

def put(n, new):
    n.replace_with(new); return new

def spot(el):
    """The element that holds exactly one line of text, without its icon or arrow. Tidies white space on the way."""
    if isinstance(el, NavigableString):
        w = Tag(name='x-t'); el.wrap(w); el = w
    for t in [t for t in el.find_all(string=True) if not t.find_parent(['svg', 'script', 'style'])]:
        v = re.sub(r'\s+', ' ', t)
        if v != t: put(t, NavigableString(v))
    ts = [t for t in el.find_all(string=True) if not t.find_parent(['svg', 'script', 'style'])]
    if ts and ts[-1].rstrip().endswith('→') and ts[-1].strip() != '→':
        v = ts[-1].rstrip()[:-1]; a = NavigableString(' →'); t = put(ts[-1], NavigableString(v.rstrip())); t.insert_after(a)
    icon = lambda c: isinstance(c, Tag) and (c.name in ('svg', 'img', 'input') or (not tx(c) and c.name != 'br')) or isinstance(c, NavigableString) and c.strip() in ('', '→')
    kids = list(el.children)
    full = [c for c in kids if not (isinstance(c, NavigableString) and not c.strip())]
    if len(full) == 1 and isinstance(full[0], Tag) and full[0].name not in ('br', 'svg') and '→' in full[0].get_text(): return spot(full[0])
    if any(isinstance(c, Tag) and c.name != 'br' and icon(c) or isinstance(c, NavigableString) and c.strip() == '→' for c in kids):
        a = next(i for i, c in enumerate(kids) if not icon(c)); b = max(i for i, c in enumerate(kids) if not icon(c))
        if a == b and isinstance(kids[a], Tag): return spot(kids[a])
        w = Tag(name='x-t'); kids[a].insert_before(w)
        for c in kids[a:b + 1]: w.append(c.extract())
        el = w
    ts = [t for t in el.find_all(string=True) if not t.find_parent('svg')]; prev = ' '
    for n, t in enumerate(ts):  # single spaces only, none at the ends or beside a line break
        v = str(t)
        if prev.endswith(' ') or isinstance(t.previous_element, Tag) and t.previous_element.name == 'br': v = v.lstrip()
        if n == len(ts) - 1 or isinstance(t.next_element, Tag) and t.next_element.name == 'br': v = v.rstrip()
        if v != t: t = put(t, NavigableString(v))
        if v: prev = v
    return el

def markup(el):
    for x in el.find_all(['script', 'style', 'noscript', 'iframe', 'template']): x.decompose()
    for x in el.select('.hidden-field, .g-recaptcha, .form-captcha, input[type=hidden]'): x.decompose()
    for x in [el] + el.find_all(True):
        for k in list(x.attrs):
            if k.startswith('on') or k in ('action', 'method', 'for', 'tabindex', 'name', 'target', 'rel', 'srcset') or k == 'href' and not x['href'].startswith('#'): del x[k]
        if x.name == 'a' and 'href' in x.attrs: del x['href']
        if x.name == 'img':
            f = x['src'].split('?')[0].split('/assets/img/')[-1]; IMAGES.add(f); x['src'] = 'site/' + f.replace('/', '-'); x['draggable'] = 'false'
        if x.name in ('input', 'select', 'textarea'): x['disabled'] = ''
        if x.name == 'details': x['open'] = ''
        x.name = SWAP.get(x.name, x.name)
    return re.sub(r'\n\s*', '\n', el.decode_contents())

def styles():
    c = re.sub(r'/\*.*?\*/', '', live('assets/css/site.css'), flags=re.S)
    def sel(m):
        t = m.group(1)
        if t.lstrip().startswith('@'): return m.group(0)
        t = t.replace(':root', ':host'); t = re.sub(r'(?<![\w.#-])(html|body)(?![\w-])', '.page', t)
        t = re.sub(r'(?<![\w.#-])(button|details|summary)(?![\w-])', r'x-\1', t)
        return re.sub(r':(hover|focus-visible|focus-within)', '.x-off', t) + '{'  # the editor has its own hover and focus
    return re.sub(r'([^{};]+)\{', sel, c)

def page(path):
    s = BeautifulSoup(live(path), 'lxml'); o = []
    def a(k, t, x=0, e=None):
        t = sq(t)
        if t and t not in ('—', '→'): o.append({'k': k, 't': t, **({'x': 1} if x else {}), **({'_e': e} if e is not None else {})})
    m = s.find('main'); m['data-page'] = ''
    a('title', tx(s.title)); d = s.find('meta', attrs={'name': 'description'})
    if d: a('desc', d['content'])
    def w(n):
        for c in list(n.children):
            if isinstance(c, NavigableString):
                if type(c) is NavigableString and c.strip(): a('p', c, 0, c)
                continue
            cl = set(c.get('class') or [])
            if c.name in SKIP_TAGS or cl & SKIP_CLS: continue
            hit = next((k for k in FIELDS if k in cl), None)
            if c.name == 'section':
                bg = 'navy' if cl & {'bg-navy', 'bg-deep', 'bg-blue'} else 'mist' if 'bg-mist' in cl else 'paper'
                o.append({'k': 'sec', 't': bg}); w(c)
            elif hit:
                for q, k, x in FIELDS[hit]:
                    for e in c.select(q): a(k, tx(e), x, e)
            elif 'kicker' in cl: a('kick', tx(c), 0, c)
            elif c.name == 'h1': a('h1', tx(c), 0, c)
            elif c.name == 'h2': a('h2', tx(c), 0, c)
            elif c.name == 'h3': a('h3', tx(c), 0, c)
            elif 'btn' in cl or c.name == 'button':
                if not any(z.startswith('qcar') for z in cl): a('btn', tx(c), 0, c)
            elif 'tq-row' in cl:
                who = [tx(p) for p in c.select('.tq-row__who p')] or [tx(c.select_one('.tq-row__name'))]
                p = parts(c.select_one('.tq-row__name')) + who[1:]
                a('quote', tx(c.select_one('.tq-row__quote')), 1, c.select_one('.tq-row__quote')); a('who', ', '.join(p), 1, c.select_one('.tq-row__who') or c.select_one('.tq-row__name'))
            elif c.name == 'figure' and c.find('blockquote'):
                locked = 'story-quote' not in cl
                a('quote', tx(c.find('blockquote')), locked, c.find('blockquote')); fc = c.find('figcaption')
                if fc: a('who', ', '.join(parts(fc)), locked, fc)
            elif c.name == 'li':
                if c.select_one('.guide__q'): a('b', tx(c.select_one('.guide__q')), 0, c.select_one('.guide__q')); a('link', tx(c.select_one('.guide__a')), 0, c.select_one('.guide__a'))
                elif c.select_one('.wheel__name'): a('li', tx(c.select_one('.wheel__name')), 0, c.select_one('.wheel__name'))
                elif c.find(['h3', 'p', 'div']): w(c)
                elif 'link-list' in (c.parent.get('class') or []) and len(parts(c)) == 2: z = [q for q in c.find_all(string=True) if q.strip() and not q.find_parent('svg')]; a('b', z[0], 0, z[0]); a('p', z[1], 0, z[1])
                else: a('li', tx(c), 0, c)
            elif c.name in ('summary', 'dt', 'legend'): a('b', tx(c), 0, c)
            elif c.name == 'label': a('li', tx(c), 0, c) if 'opt' in cl else a('field', tx(c), 0, c)
            elif c.name == 'option': a('li', tx(c))
            elif 'bio__contact' in cl:
                for z in c.find_all('a'): a('p', tx(z), 1, z)
            elif c.name == 'p':
                l = c.find_all('a'); a('link' if len(l) == 1 and tx(l[0]) == tx(c) else 'p', tx(c), 0, c)
            elif c.name == 'dd': a('p', tx(c), 0, c)
            elif c.name == 'a': a('link', tx(c), 0, c)
            elif c.name in ('span', 'strong', 'blockquote'): a('p', tx(c), 0, c)
            else: w(c)
    w(m); ROOT[path] = m
    for x in m.select('section[hidden]'): del x['hidden']  # Health Check results
    return o

def cut(o, first, stop, note):
    i = next(n for n, l in enumerate(o) if first(l)); j = i + 1
    while j < len(o) and not stop(o[j]): j += 1
    box = o[i]['_e'].find_parent('section'); box['data-go'], box['data-why'] = 'home', note
    o[i:j] = [{'k': 'note', 't': note, 'go': 1}]

def build():
    P = {}
    for g, items in GROUPS:
        for pid, name, path in items: P[pid] = page(path) if path else []
    # repeats that are edited in one place
    i = next(n for n, l in enumerate(P['home']) if l['t'] == 'In our clients’ words')
    j = i + 1
    while P['home'][j]['k'] != 'sec': j += 1
    P['home'][i + 1:j] = [l for l in P['home'][i + 1:j] if l['k'] == 'link'] + [{'k': 'note', 't': 'The rotating client quotes are on Clients & Testimonials.', 'go': 1}]
    q = ROOT['index.html'].select_one('.qcar'); q['class'] = q['class'] + ['is-ready']; q['data-go'], q['data-why'] = 'clients', 'The client quotes are on Clients & Testimonials.'
    for pid in ('communication', 'conflict', 'leadership', 'succession', 'governance', 'strategy'):
        cut(P[pid], lambda l: 'Other ways we help' in l['t'], lambda l: l['k'] == 'sec', '“Other ways we help” repeats the service names and descriptions on Home.')
    # wording kept in scripts
    N = {'F': 'Family', 'O': 'Ownership', 'G': 'Governance', 'M': 'Management'}
    o = P['multi-roles-model']; o += [{'k': 'sec', 't': 'paper'}, {'k': 'note', 't': 'Descriptions in “Which roles do you hold?” One appears for each combination a visitor picks.'}]
    for c, t, d in re.findall(r'"([FOGM]{1,4})":\["([^"]*)","([^"]*)"\]', live('multi-roles-model/index.html')):
        o += [{'k': 'kick', 't': ' + '.join(N[z] for z in c), 'x': 1}, {'k': 'b', 't': html.unescape(t)}, {'k': 'p', 't': html.unescape(d)}]
    s = live('health-check/thanks/index.html'); o = P['health-check-results']
    o += [{'k': 'sec', 't': 'paper'}, {'k': 'note', 't': 'What each area covers. Shown with the visitor’s score.'}]
    for n, d in re.findall(r"name: '([^']*)', what: '([^']*)'", s): o += [{'k': 'b', 't': n, 'x': 1}, {'k': 'p', 't': d}]
    o.append({'k': 'note', 't': 'Which of these appears depends on the score.'})
    for n, d in re.findall(r"'(Strong|Developing|Needs attention)': '([^']*)'", s): o += [{'k': 'b', 't': n, 'x': 1}, {'k': 'p', 't': d}]
    o += [{'k': 'note', 't': 'Shown when a score is under 75.'}, {'k': 'p', 't': 'Where to start: your lowest-scoring area is [area]. It’s often the best place to begin the conversation.'}]
    # the end of every article (the articles themselves are not in the editor)
    o = P['articles']; o += [{'k': 'sec', 't': 'paper'}, {'k': 'note', 't': 'At the end of every article. Each one shows one of these service links.'}, {'k': 'p', 't': 'Found this useful? Pass it along.'}]; done = set()
    for f in subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', 'origin/godaddy', 'articles/'], text=True).split():
        if f.count('/') != 2 or not f.endswith('index.html'): continue
        z = BeautifulSoup(live(f), 'lxml').select_one('.art-help')
        for q in z.find_all('p')[1:] if z else []:
            if tx(q) not in done: done.add(tx(q)); o.append({'k': 'b' if 'art-help__title' in (q.get('class') or []) else 'p', 't': tx(q)})
    s = live('assets/js/ask-syd.js'); who = re.search(r"var WHO = \{ q: '([^']*)', a: \{ paras: \[(.*?)\]", s); g = lambda c: re.search(r"class: '%s', text: '([^']*)'" % c, s).group(1).strip()
    P['ask-syd'] = [{'k': 'sec', 't': 'navy'}, {'k': 'h1', 't': 'Ask Syd'}, {'k': 'p', 't': 'The Family Business AI'}, {'k': 'btn', 't': 'Ask Syd AI'},
      {'k': 'sec', 't': 'paper'}, {'k': 'h2', 't': g('syd__hello')}, {'k': 'p', 't': g('syd__intro')}, {'k': 'note', 't': 'Suggested questions'}] + \
      [{'k': 'li', 't': q} for q in re.findall(r"'([^']*)'", re.search(r'var STARTERS = \[(.*?)\]', s).group(1))] + \
      [{'k': 'h3', 't': who.group(1)}] + [{'k': 'p', 't': q} for q in re.findall(r"'([^']*)'", who.group(2))] + \
      [{'k': 'btn', 't': 'Talk to David or Adam'}, {'k': 'p', 't': g('syd__note')}, {'k': 'note', 't': 'Syd writes his own answers from the site’s copy, so they aren’t listed here.'}]
    h = BeautifulSoup(live('index.html'), 'lxml'); o = P['menu-footer']; o += [{'k': 'sec', 't': 'paper'}, {'k': 'note', 't': 'The menu and footer are on every page and their widths are measured, so leave a note here to ask for a change.'}, {'k': 'h2', 't': 'Menu', 'x': 1}]
    for c in h.select_one('nav.nav').find_all(recursive=False):
        l = c.find_all('a') if c.name != 'a' else [c]
        o.append({'k': 'b', 't': tx(l[0]), 'x': 1}); o += [{'k': 'li', 't': tx(z), 'x': 1} for z in l[1:]]
    o += [{'k': 'b', 't': 'Ask Syd AI', 'x': 1}, {'k': 'sec', 't': 'navy'}, {'k': 'h2', 't': 'Footer', 'x': 1}]
    f = h.select_one('footer')
    for q in ('.lockup__name', '.lockup__tag', '.footer-email'): o.append({'k': 'p', 't': tx(f.select_one(q)), 'x': 1})
    o += [{'k': 'p', 't': tx(f.select_one('.footer-base > span')), 'x': 1}] + [{'k': 'li', 't': tx(z), 'x': 1} for z in f.select('nav a')]
    # Ask Syd's window and the menu and footer are drawn from the site's own parts
    I = lambda d: f'<svg viewBox="0 0 20 20" aria-hidden="true" class="syd__icon"><path d="{d}"></path></svg>'
    t = [html.escape(l['t']) for l in P['ask-syd'] if l['k'] not in ('sec', 'note')]; q = len(re.findall(r"'([^']*)'", re.search(r'var STARTERS = \[(.*?)\]', s).group(1)))
    st = t[5:5 + q]; paras = t[6 + q:-2]
    ROOT['ask-syd'] = BeautifulSoup(f'''<main data-page><section class="bg-navy x-syd"><div class="x-syd__col"><x-button class="syd-launch x-launch">{t[2]}</x-button>
<div class="syd x-panel"><div class="syd__head"><img src="/assets/img/tcg-mark-reverse.svg" alt="" width="42" height="42"><div class="syd__title"><h2>{t[0]}</h2><p>{t[1]}</p></div></div>
<div class="syd__body"><p class="syd__hello">{t[3]}</p><p class="syd__intro">{t[4]}</p><div class="syd__starters">{''.join(f'<button><span>{z}</span>{I("M4 10h12M11 5l5 5-5 5")}</button>' for z in st)}</div></div>
<div class="syd__foot"><div class="syd__form"><input type="text" placeholder="Ask Syd a question"><span class="syd__send">{I("M10 16V4M5 9l5-5 5 5")}</span></div><button class="syd__link">{t[-2]}</button><p class="syd__note">{t[-1]}</p></div></div></div>
<div class="syd x-panel"><div class="syd__body"><p class="syd__you">{t[5 + q]}</p><div class="syd__answer"><p class="syd__who">Syd</p>{''.join(f'<p>{z}</p>' for z in paras)}</div></div></div></section></main>''', 'lxml').find('main')
    z = BeautifulSoup('<main data-page></main>', 'lxml').find('main'); hd = h.select_one('header'); ft = h.select_one('footer')
    for x in hd.select('.nav-sub, .nav-toggle'): x.decompose()
    for x in h.select('.sr-only'): x.decompose()
    z.append(hd.extract()); z.append(ft.extract()); ROOT['menu-footer'] = z
    for pid in ('ask-syd', 'menu-footer'):
        els = [e for e in ROOT[pid].find_all(True) if e.name not in ('main', 'section', 'header', 'footer', 'div', 'nav', 'svg')]
        foot = False
        for l in P[pid]:
            if pid == 'menu-footer' and l['t'] == 'Footer': foot = True; l['go'] = 1
            e = next((e for e in els if tx(e) == l['t'] and (pid == 'ask-syd' or bool(e.find_parent('footer')) == foot)), None) if l['k'] not in ('sec', 'note') else None
            if e is not None: l['_e'] = e; els.remove(e)
    # ids
    seen = {}
    TEXT = lambda l: l['k'] not in ('sec', 'note')
    for pid, o in P.items():
        for l in o:
            if TEXT(l) and l['k'] not in ('title', 'desc'): seen.setdefault(l['t'], set()).add(pid)
    for pid, o in P.items():
        n = {}
        for l in o:
            if not TEXT(l): continue
            shared = l['k'] not in ('title', 'desc') and len(seen[l['t']]) > 1 and (len(l['t']) >= 25 or l['k'] == 'btn')
            key = l['t'] if shared else pid + '|' + l['k'] + '|' + l['t']
            if not shared:
                n[key] = n.get(key, 0) + 1
                if len(l['t']) < 25: key += '|%d' % n[key]
            l['i'] = hashlib.sha1(key.encode()).hexdigest()[:12]
    for pid, o in P.items():
        for l in o:
            e = l.pop('_e', None)
            if e is None or 'i' not in l or isinstance(e, Tag) and e.name == 'option': continue
            e = spot(e) if not l.get('x') or isinstance(e, NavigableString) else e; e['data-l'] = l['i']
            if not l.get('x') and re.sub(r'\s+', ' ', tx(e)) != l['t']: sys.exit(f"{pid}: the layout doesn't match: {l['t']!r} / {tx(e)!r}")
    L = {}
    for g, items in GROUPS:
        for pid, name, path in items: L[pid] = markup(ROOT[path or pid])
    return P, L

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); (P, L) = build(); order = 0
    for g, items in GROUPS:
        for pid, name, path in items:
            url = None if not path else '/' + path.replace('index.html', '')
            json.dump({'name': name, 'group': g, 'order': order, 'url': '/' if pid == 'home' else url, 'lines': P[pid], 'html': L[pid]}, open(f'{out}/{pid}.json', 'w'), ensure_ascii=False)
            order += 1
    json.dump({'css': styles()}, open(f'{out}/_css.json', 'w'), ensure_ascii=False)
    have = set(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'copy_editor_images.txt')).read().split())
    if IMAGES - have: print('NEW PICTURES, not in the editor yet:', ' '.join(sorted(IMAGES - have)))
    head = subprocess.check_output(['git', 'rev-parse', '--short', 'origin/godaddy'], text=True).strip()
    print(order, 'pages', sum(1 for o in P.values() for l in o if 'i' in l), 'lines, live commit', head)
