"""Build /about/clients/mockup/: the testimonials restructured, logos beside their quotes (review only, noindex)."""
import re, os
SITE = '/home/claude/fambizconsulting-site'
os.chdir(SITE)
src = open('about/clients/index.html').read()

logos = {m.group(2): m.group(0) for m in re.finditer(r'<img src="(/assets/img/clients/[^"]+)" alt="([^"]+)"[^>]*>', src)}
quotes = re.findall(r'<figure class="quote"><blockquote>(.*?)</blockquote><figcaption><strong>(.*?)</strong>(.*?)</figcaption></figure>', src, re.S)
LOGO_FOR = {
    'Austin O&#8217;Connor': 'The Briar Group', 'Craigie Zildjian': 'Zildjian', 'McKeel Hagerty': 'Hagerty',
    'Matt Salmon': 'SALMON Health and Retirement', 'David Levine': 'Whitney Towers', 'Letitia Hussey Beauregard': 'Hussey Seating Company',
    'Mike Procopio': 'The Procopio Companies', 'Thomas White': 'R.H. White Construction', 'Ethan Becker': 'The Speech Improvement Company',
    'Kathy Walsh': 'PK Walsh', 'The Sullivan Family': 'Arrow Fence', 'John Corey': 'CSC Leasing Company', 'Joseph Kolchinsky': 'OneVision Resources',
}
VCU = '<img src="/assets/img/clients/vcu.png?v=1" alt="Virginia Commonwealth University" width="650" height="226">'
LOGO_FOR['Charles J. Gallagher, PhD'] = 'Virginia Commonwealth University'
FEATURED = ['Austin O&#8217;Connor', 'Letitia Hussey Beauregard', 'Craigie Zildjian']

def slug(name):
    return re.sub(r'[^a-z]+', '-', re.sub(r'&#\d+;', '', name).lower()).strip('-')

def logo_img(name, cls):
    alt = LOGO_FOR.get(name)
    tag = VCU if alt == 'Virginia Commonwealth University' else logos.get(alt)
    if not tag:
        return ''
    tag = tag.replace(' loading="lazy"', '')
    return tag.replace('<img ', f'<img class="{cls}" ', 1)

by_name = {q[1]: q for q in quotes}
featured = ''.join(
    f'<figure class="tq-feature" id="q-{slug(n)}">{logo_img(n, "tq-feature__logo")}'
    f'<blockquote>{by_name[n][0]}</blockquote><figcaption><strong>{n}</strong><span>{by_name[n][2]}</span></figcaption></figure>'
    for n in FEATURED)
rows = ''.join(
    f'<figure class="tq-row" id="q-{slug(q[1])}"><div class="tq-row__who">{logo_img(q[1], "tq-row__logo")}'
    f'<p class="tq-row__name"><strong>{q[1]}</strong><span>{q[2]}</span></p></div>'
    f'<blockquote class="tq-row__quote">{q[0]}</blockquote></figure>'
    for q in quotes if q[1] not in FEATURED)
# slim logo strip: each logo jumps to its client's quote
quote_for_logo = {v: k for k, v in LOGO_FOR.items()}
strip = ''
for alt, tag in logos.items():
    n = quote_for_logo.get(alt)
    img = tag.replace(' loading="lazy"', '')
    strip += f'<li><a href="#q-{slug(n)}" aria-label="{alt}: read their testimonial">{img}</a></li>' if n else f'<li>{img}</li>'

main_new = f'''<section class="section section--tight">
<div class="wrap">
<p class="kicker" style="margin-bottom:20px">Clients include</p>
<div class="tq-marquee" data-marquee><ul class="tq-strip">{strip}</ul></div>
</div>
</section>
<section class="section bg-mist">
<div class="wrap tq-features">{featured}</div>
</section>
<section class="section">
<div class="wrap">
<h2 class="h2" style="margin-bottom:8px">More from our clients</h2>
<div class="tq-rows">{rows}</div>
</div>
</section>
'''
s = src
a = s.rfind('<section', 0, s.find('Clients include'))
b = s.index('<section class="closing')
s = s[:a] + main_new + s[b:]
s = s.replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1)
s = s.replace('<main id="main">', '<main id="main"><p class="tq-mock-note">Mockup for review: new testimonials layout. The live page is unchanged.</p>', 1)
css = '''<style>
.tq-mock-note { margin: 0; padding: 10px 24px; background: #FFF4C2; color: #5A4A00; font-size: 14px; text-align: center; }
.tq-strip { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 18px 36px; }
.tq-marquee.is-running { overflow: hidden; -webkit-mask-image: linear-gradient(90deg, transparent, #000 7%, #000 93%, transparent); mask-image: linear-gradient(90deg, transparent, #000 7%, #000 93%, transparent); }
.tq-marquee.is-running .tq-strip { flex-wrap: nowrap; gap: 0; }
.tq-marquee.is-running .tq-strip li { padding: 6px 30px; }
.tq-track { display: flex; width: max-content; animation: press-scroll 60s linear infinite; }
.tq-marquee:hover .tq-track, .tq-marquee:focus-within .tq-track { animation-play-state: paused; }
.tq-strip img { height: 40px; max-width: 140px; }
.tq-strip img { display: block; height: 34px; width: auto; max-width: 120px; object-fit: contain; }
.tq-strip a { display: block; border-radius: 4px; transition: opacity .2s ease, transform .2s ease; }
.tq-strip a:hover, .tq-strip a:focus-visible { opacity: .7; transform: translateY(-2px); }
.tq-features { max-width: 880px; display: grid; gap: 72px; }
.tq-feature { margin: 0; text-align: center; }
.tq-feature__logo { display: block; margin: 0 auto 28px; height: 64px; width: auto; max-width: 220px; object-fit: contain; }
.tq-feature blockquote { margin: 0; font-family: var(--serif); font-size: clamp(22px, 2.4vw, 28px); line-height: 1.45; color: var(--navy); }
.tq-feature figcaption { margin-top: 22px; font-size: 15px; color: var(--muted); }
.tq-feature figcaption strong { display: block; color: var(--ink); font-size: 16px; margin-bottom: 2px; }
.tq-rows { margin-top: 24px; }
.tq-row { margin: 0; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 2.1fr); gap: 48px; align-items: start; padding: 40px 0; border-top: 1px solid var(--rule); scroll-margin-top: 110px; }
.tq-row:last-child { border-bottom: 1px solid var(--rule); }
.tq-row__logo { display: block; height: 52px; width: auto; max-width: 190px; object-fit: contain; object-position: left center; margin-bottom: 16px; }
.tq-row__name { margin: 0; font-size: 15px; line-height: 1.5; color: var(--muted); }
.tq-row__name strong { display: block; color: var(--ink); font-size: 16px; }
.tq-row__quote { margin: 0; max-width: 680px; font-family: var(--serif); font-size: 20px; line-height: 1.6; color: var(--ink); }
.tq-feature { scroll-margin-top: 110px; }
@media (max-width: 760px) {
  .tq-row { grid-template-columns: 1fr; gap: 18px; padding: 32px 0; }
  .tq-row__logo { height: 44px; }
  .tq-features { gap: 56px; }
  .tq-strip img { height: 28px; }
}
</style>
</head>'''
js = '''<script>
(function () {
  var box = document.querySelector('.tq-marquee');
  if (!box || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var list = box.querySelector('.tq-strip'), copy = list.cloneNode(true);
  copy.setAttribute('aria-hidden', 'true');
  [].forEach.call(copy.querySelectorAll('a'), function (a) { a.setAttribute('tabindex', '-1'); });
  var track = document.createElement('div'); track.className = 'tq-track';
  list.parentNode.insertBefore(track, list); track.appendChild(list); track.appendChild(copy);
  box.classList.add('is-running');
  function speed() { track.style.animationDuration = (list.getBoundingClientRect().width / 32).toFixed(1) + 's'; }
  speed(); window.addEventListener('resize', speed);
})();
</script>
</body>'''
s = s.replace('</body>', js, 1)
s = s.replace('</head>', css, 1)
os.makedirs('about/clients/mockup', exist_ok=True)
open('about/clients/mockup/index.html', 'w').write(s)
print(len(quotes), 'quotes;', len(logos), 'logos')
