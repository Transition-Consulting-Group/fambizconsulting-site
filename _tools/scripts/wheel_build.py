import re, math, os
os.chdir('/home/claude/fambizconsulting-site')
S = 'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
 'communication': f'<svg viewBox="0 0 32 32" {S} aria-hidden="true"><path class="wi-b1" d="M4 7h15a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-8l-5 4v-4H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2z"/><path class="wi-b2" d="M24 12h4a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-1v4l-5-4h-6a2 2 0 0 1-2-2v-1"/></svg>',
 'conflict': f'<svg viewBox="0 0 32 32" {S} aria-hidden="true"><path d="M3 10h9l4 6"/><path d="M3 22h9l4-6"/><path class="wi-shaft" d="M16 16h13"/><path class="wi-head" d="M25 12l4 4-4 4"/></svg>',
 'succession': f'<svg viewBox="0 0 32 32" {S} aria-hidden="true"><path class="wi-steps" d="M3 27h7v-6h7v-6h7V9"/><path class="wi-tread" d="M24 9h5"/><path class="wi-head" d="M25 5l4 4-4 4"/></svg>',
 'leadership': f'<svg viewBox="0 0 32 32" {S} aria-hidden="true"><path d="M7 29V4"/><path class="wi-flag" d="M7 5h17l-4 5 4 5H7"/></svg>',
 'governance': f'<svg viewBox="0 0 32 32" {S} aria-hidden="true"><path class="wi-roof" d="M3 11l13-7 13 7z"/><path d="M6 14v10M12 14v10M20 14v10M26 14v10"/><path d="M3 28h26"/></svg>',
 'strategy': f'<svg viewBox="0 0 32 32" {S} aria-hidden="true"><circle cx="16" cy="16" r="12"/><path class="wi-needle" d="M20.5 11.5l-2.8 6.2-6.2 2.8 2.8-6.2z"/></svg>',
}
NODES = [('communication', 'Communication Enhancement', -90), ('conflict', 'Conflict Resolution', -30),
         ('succession', 'Ownership Succession', 30), ('leadership', 'Leadership Transition', 90),
         ('governance', 'Governance Development', 150), ('strategy', 'Strategic Visioning', 210)]
W, H, cx, cy, R = 520, 460, 260, 230, 175
lines, items = '', ''
for k, name, ang in NODES:
    a = math.radians(ang)
    x, y = cx + R * math.cos(a), cy + R * math.sin(a)
    lines += f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}"/>'
    items += (f'<li style="left:{x / W * 100:.2f}%;top:{y / H * 100:.2f}%"><a href="/services/{k}/">'
              f'<span class="wheel__icon">{ICONS[k]}</span><span class="wheel__name">{name}</span></a></li>')
wheel = (f'<div class="wheel-wrap">\n<p class="wheel__label" id="wheel-label">Six ways we help families</p>\n'
         f'<div class="wheel">\n'
         f'<svg class="wheel__lines" viewBox="0 0 {W} {H}" aria-hidden="true"><circle cx="{cx}" cy="{cy}" r="{R}" class="wheel__ring"/>{lines}</svg>\n'
         f'<div class="wheel__hub" aria-hidden="true"><span>Your Family</span><span>Business</span></div>\n'
         f'<ul class="wheel__nodes" aria-labelledby="wheel-label">{items}</ul>\n</div>\n</div>')

p = 'index.html'
s = open(p).read()
tl = re.search(r'<div class="timeline" aria-label="Three generations">.*?</div>\n</div>', s, re.S).group(0)
assert tl.count('timeline__row') == 3
s = s.replace(tl, wheel)
open(p, 'w').write(s)

# About page: home-style timeline into the hero, using the About page's own wording; drop the lower timeline section
p = 'about/index.html'
s = open(p).read()
low = re.search(r'<section class="section bg-mist">\n<div class="wrap">\n<div class="timeline"[^>]*>.*?</section>\n', s, re.S).group(0)
rows = re.findall(r'<span class="timeline__year"[^>]*>(\d+)</span><span><span class="timeline__title"[^>]*>(.*?)</span><span class="timeline__text"[^>]*>(.*?)</span>', low)
assert len(rows) == 3, rows
tl_html = '<div class="timeline" aria-label="Three generations">\n' + ''.join(
    f'<div class="timeline__row"><span class="timeline__year">{y}</span><span><span class="timeline__title">{t}</span><span class="timeline__text">{x}</span></span></div>\n'
    for y, t, x in rows) + '</div>'
s = s.replace(low, '')
hero_old = re.search(r'<section class="page-hero bg-navy">\n<div class="wrap">\n(.*?)</div>\n</section>', s, re.S)
copy = hero_old.group(1)
s = s.replace(hero_old.group(0), f'<section class="page-hero bg-navy">\n<div class="wrap page-hero--split">\n<div class="page-hero__copy">\n{copy}</div>\n{tl_html}\n</div>\n</section>')
# keep shaded/plain alternation: the section after the removed one becomes shaded
secs = [m.start() for m in re.finditer(r'<section class="section">', s)]
second = secs[1]
s = s[:second] + '<section class="section bg-mist">' + s[second + len('<section class="section">'):]
open(p, 'w').write(s)

css = '''
/* Home hero: service wheel (replaces the timeline, Dec 2026) */
.wheel-wrap { width: 100%; max-width: 520px; justify-self: center; container-type: inline-size; }
.wheel__label { text-align: center; font-size: 13px; letter-spacing: .16em; text-transform: uppercase; color: var(--sky-3); margin-bottom: 8px; }
.wheel { position: relative; width: 100%; aspect-ratio: 520 / 460; }
.wheel__lines { position: absolute; inset: 0; width: 100%; height: 100%; stroke: #2C4C6C; stroke-width: 1; }
.wheel__ring { fill: none; stroke-dasharray: 2 6; }
.wheel__hub { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); width: 28.8cqw; height: 28.8cqw; border-radius: 50%; background: var(--paper); color: var(--navy); display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: var(--serif); font-size: clamp(15px, 4.4cqw, 23px); line-height: 1.2; text-align: center; box-shadow: 0 0 0 1.9cqw rgba(157, 183, 211, .12); }
.wheel__nodes { list-style: none; margin: 0; padding: 0; }
.wheel__nodes li { position: absolute; transform: translate(-50%, 0); margin-top: -6.15cqw; }
.wheel__nodes a { display: flex; flex-direction: column; align-items: center; gap: 1.5cqw; color: #fff; text-decoration: none; }
.wheel__icon { width: 12.3cqw; height: 12.3cqw; border-radius: 50%; background: #0A2C4C; border: 1px solid #3A6088; color: var(--sky-2); display: grid; place-items: center; transition: background-color .2s ease, border-color .2s ease, color .2s ease, transform .2s ease; }
.wheel__icon svg { width: 46%; height: 46%; }
.wheel__name { font-size: clamp(12px, 2.9cqw, 15px); font-weight: 600; line-height: 1.3; text-align: center; max-width: 27cqw; background: var(--navy); padding: 0 4px; }
.wheel__nodes a:hover .wheel__icon, .wheel__nodes a:focus-visible .wheel__icon { background: var(--sky-2); border-color: var(--sky-2); color: var(--navy); transform: scale(1.06); }
.wheel__nodes a:hover .wheel__name { text-decoration: underline; text-underline-offset: 3px; }
.wheel__nodes a:focus-visible { outline: none; }
.wheel__nodes a:focus-visible .wheel__icon { outline: 2px solid #fff; outline-offset: 3px; }
@media (prefers-reduced-motion: reduce) { .wheel__icon { transition: none; } .wheel__nodes a:hover .wheel__icon { transform: none; } }

/* About hero: copy with the three-generation timeline beside it */
.page-hero .page-hero--split { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); gap: 48px 64px; align-items: center; padding-top: 80px; padding-bottom: 80px; }
.page-hero .page-hero--split > * + * { margin-top: 0; }
.page-hero__copy > * + * { margin-top: 24px; }
'''
c = open('assets/css/site.css').read()
if 'Home hero: service wheel' not in c:
    c += css
open('assets/css/site.css', 'w').write(c)
print('done')
