"""Builds the live copy that the "Website Copy Editor" artifact shows, one JSON file per page.
Reads origin/godaddy (what is live), so `git fetch` first. Needs beautifulsoup4 and lxml.
Run from the repo root:  python3 _tools/scripts/copy_editor.py OUT_DIR
Then load each file into the artifact's database as copy/<file name> (see the website handoff).

A page is a list of lines. k = kind of line, t = text, x = locked (notes only), i = the line's id.
Text that repeats across pages has the same id everywhere, so one edit changes every copy.
The id comes from the live text, so it changes when the text does: publish edits, then rebuild."""
import hashlib, html, json, os, re, subprocess, sys
from bs4 import BeautifulSoup, NavigableString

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

def page(path):
    s = BeautifulSoup(live(path), 'lxml'); o = []
    def a(k, t, x=0):
        t = sq(t)
        if t and t not in ('—', '→'): o.append({'k': k, 't': t, **({'x': 1} if x else {})})
    a('title', tx(s.title)); d = s.find('meta', attrs={'name': 'description'})
    if d: a('desc', d['content'])
    def w(n):
        for c in n.children:
            if isinstance(c, NavigableString):
                if type(c) is NavigableString and c.strip(): a('p', c)
                continue
            cl = set(c.get('class') or [])
            if c.name in SKIP_TAGS or cl & SKIP_CLS: continue
            hit = next((k for k in FIELDS if k in cl), None)
            if c.name == 'section':
                bg = 'navy' if cl & {'bg-navy', 'bg-deep', 'bg-blue'} else 'mist' if 'bg-mist' in cl else 'paper'
                o.append({'k': 'sec', 't': bg}); w(c)
            elif hit:
                for q, k, x in FIELDS[hit]:
                    for e in c.select(q): a(k, tx(e), x)
            elif 'kicker' in cl: a('kick', tx(c))
            elif c.name == 'h1': a('h1', tx(c))
            elif c.name == 'h2': a('h2', tx(c))
            elif c.name == 'h3': a('h3', tx(c))
            elif 'btn' in cl or c.name == 'button':
                if not any(z.startswith('qcar') for z in cl): a('btn', tx(c))
            elif 'tq-row' in cl:
                who = [tx(p) for p in c.select('.tq-row__who p')] or [tx(c.select_one('.tq-row__name'))]
                p = parts(c.select_one('.tq-row__name')) + who[1:]
                a('quote', tx(c.select_one('.tq-row__quote')), 1); a('who', ', '.join(p), 1)
            elif c.name == 'figure' and c.find('blockquote'):
                locked = 'story-quote' not in cl
                a('quote', tx(c.find('blockquote')), locked); fc = c.find('figcaption')
                if fc: a('who', ', '.join(parts(fc)), locked)
            elif c.name == 'li':
                if c.select_one('.guide__q'): a('b', tx(c.select_one('.guide__q'))); a('link', tx(c.select_one('.guide__a')))
                elif c.select_one('.wheel__name'): a('li', tx(c.select_one('.wheel__name')))
                elif c.find(['h3', 'p', 'div']): w(c)
                elif 'link-list' in (c.parent.get('class') or []) and len(parts(c)) == 2: a('b', parts(c)[0]); a('p', parts(c)[1])
                else: a('li', tx(c))
            elif c.name in ('summary', 'dt', 'legend'): a('b', tx(c))
            elif c.name == 'label': a('li', tx(c)) if 'opt' in cl else a('field', tx(c))
            elif c.name == 'option': a('li', tx(c))
            elif 'bio__contact' in cl:
                for z in c.find_all('a'): a('p', tx(z), 1)
            elif c.name == 'p':
                l = c.find_all('a'); a('link' if len(l) == 1 and tx(l[0]) == tx(c) else 'p', tx(c))
            elif c.name == 'dd': a('p', tx(c))
            elif c.name == 'a': a('link', tx(c))
            elif c.name in ('span', 'strong', 'blockquote'): a('p', tx(c))
            else: w(c)
    w(s.find('main')); return o

def cut(o, first, stop, note):
    i = next(n for n, l in enumerate(o) if first(l)); j = i + 1
    while j < len(o) and not stop(o[j]): j += 1
    o[i:j] = [{'k': 'note', 't': note}]

def build():
    P = {}
    for g, items in GROUPS:
        for pid, name, path in items: P[pid] = page(path) if path else []
    # repeats that are edited in one place
    i = next(n for n, l in enumerate(P['home']) if l['t'] == 'In our clients’ words')
    j = i + 1
    while P['home'][j]['k'] != 'sec': j += 1
    P['home'][i + 1:j] = [l for l in P['home'][i + 1:j] if l['k'] == 'link'] + [{'k': 'note', 't': 'The rotating client quotes are on Clients & Testimonials.'}]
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
    return P

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); P = build(); order = 0
    for g, items in GROUPS:
        for pid, name, path in items:
            url = None if not path else '/' + path.replace('index.html', '')
            json.dump({'name': name, 'group': g, 'order': order, 'url': '/' if pid == 'home' else url, 'lines': P[pid]}, open(f'{out}/{pid}.json', 'w'), ensure_ascii=False)
            order += 1
    head = subprocess.check_output(['git', 'rev-parse', '--short', 'origin/godaddy'], text=True).strip()
    print(order, 'pages', sum(1 for o in P.values() for l in o if 'i' in l), 'lines, live commit', head)
