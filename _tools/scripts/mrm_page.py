"""Build /multi-roles-model/ from the privacy page's shell, add it to the Resources menu everywhere."""
import re, os, glob, json

SITE = '/home/claude/fambizconsulting-site'
os.chdir(SITE)
G = json.load(open('/home/claude/fambizconsulting-site/_tools/mrm/geom.json'))

# Label positions (from the film): the four systems, then the overlaps.
L = {"F": [628, 616], "O": [776, 284], "G": [1144, 284], "M": [1292, 616],
     "FO": [692, 402], "FG": [764, 711], "FM": [960, 830], "OG": [960, 347], "OM": [1156, 711], "GM": [1228, 402],
     "FOG": [849, 446], "FOM": [1088, 752], "FGM": [831, 752], "OGM": [1069, 443], "FOGM": [960, 635]}
NAMES = {"F": "Family", "O": "Ownership", "G": "Governance", "M": "Management"}
CODES = ["FO", "OG", "GM", "OM", "FM", "FG", "FOG", "OGM", "FOM", "FGM", "FOGM"]
VB = "470 190 980 730"

def d(flat):
    s = 'M%.1f %.1f' % (flat[0], flat[1])
    for i in range(2, len(flat), 2):
        s += 'L%.1f %.1f' % (flat[i], flat[i + 1])
    return s + 'Z'

def labels(cls):
    out = []
    for k in "FOGM":
        x, y = L[k]
        out.append(f'<text class="{cls}-name" data-n="1" data-k="{k}" x="{x}" y="{y}">{NAMES[k]}</text>')
    for k in CODES:
        x, y = L[k]
        out.append(f'<text class="{cls}-code" data-n="{len(k)}" data-k="{k}" x="{x}" y="{y}">{k}</text>')
    return ''.join(out)

# Hero: four paths that start as the swirls of the TCG mark (drawn by script).
hero_svg = (f'<svg class="mrm-anim" viewBox="{VB}" role="img" aria-labelledby="mrm-anim-t">'
            '<title id="mrm-anim-t">The four swirls of the TCG logo unfold into four overlapping ovals labeled Family, '
            'Ownership, Governance, and Management, with a code in each overlap, from FO to FOGM at the center.</title>'
            + ''.join(f'<path class="mrm-anim__s mrm-anim__s{i}" d="{d(G["B"][i])}"/>' for i in range(4))
            + f'<g class="mrm-anim__labs">{labels("mrm-anim")}</g></svg>')

# Explorer diagram: the settled ovals on the light background.
_vb = VB.split()
ex_svg = (f'<svg class="mrm-map" viewBox="{VB}" aria-hidden="true"><defs>'
          + ''.join(f'<clipPath id="mrm-c{"FOGM"[i]}"><path d="{d(G["B"][i])}"/></clipPath>' for i in range(4))
          + f'<mask id="mrm-mask" maskUnits="userSpaceOnUse" x="{_vb[0]}" y="{_vb[1]}" width="{_vb[2]}" height="{_vb[3]}"><rect x="{_vb[0]}" y="{_vb[1]}" width="{_vb[2]}" height="{_vb[3]}" fill="#fff"/>'
          + ''.join(f'<path class="mrm-mask__o" data-k="{"FOGM"[i]}" d="{d(G["B"][i])}" fill="#000"/>' for i in range(4))
          + '</mask></defs>'
          + ''.join(f'<path class="mrm-map__o mrm-map__o{i}" data-k="{"FOGM"[i]}" d="{d(G["B"][i])}"/>' for i in range(4))
          + f'<g class="mrm-map__hl" mask="url(#mrm-mask)"></g>'
          + f'<g>{labels("mrm-map")}</g></svg>')

ROLES = {
    "F": ("Family member only", "A family member who doesn&#8217;t own shares, sit on the board, or work in the business: often a spouse, a young adult, or a sibling who chose another path. They care how the business affects the family, but have no formal say in it."),
    "O": ("Outside owner", "Someone who owns shares but isn&#8217;t family, isn&#8217;t on the board, and doesn&#8217;t work in the business, such as an outside investor. Their focus is usually the return on their investment."),
    "G": ("Independent director", "An independent director or advisor with no family tie, no ownership, and no management role. Independents bring an outside view and a different perspective than family members in the business."),
    "M": ("Non-family employee", "A non-family employee or executive. They want a fair, professional place to work with clear expectations on roles and decision-making."),
    "FO": ("Family owner", "Family members who own shares but don&#8217;t work in the business or sit on the board. They are often focused on return on their equity, flow of information, and when their voice matters."),
    "FG": ("Family governance member", "Family members who serve on the board or family council without owning shares or working in the business, often representing the wider family."),
    "FM": ("Family employee", "Family members who work in the business but don&#8217;t own shares. They may wonder how pay, promotion, and future ownership will be decided."),
    "OG": ("Owner on the board", "Non-family owners who sit on the board, such as an investor with a board seat."),
    "OM": ("Owner in management", "Non-family managers who own shares, often key executives with equity."),
    "GM": ("Executive on the board", "Non-family executives who also sit on the board, such as a non-family CEO."),
    "FOG": ("Family owner on the board", "Family owners who sit on the board but don&#8217;t work in the business. They are often the conduit between the family, owners, and the board."),
    "FOM": ("Family owner in the business", "Family owners who work in the business but aren&#8217;t on the board. They are focused on the day-to-day operations of the business, generating a return for the owners, and control as an ownership group."),
    "FGM": ("Family employee on the board", "Family members who work in the business and serve on the board without owning shares yet, often members of the rising generation being prepared to lead and govern."),
    "OGM": ("Owner, director, and executive", "Non-family owners who serve on the board and in management."),
    "FOGM": ("All four roles", "Someone who is family, owner, director, and manager at the same time, often the founder or a member of the leading generation. They hold the most influence and the most challenging position: knowing which role they are speaking from at any moment."),
}

main = f'''<main id="main">
<section class="page-hero bg-navy">
<div class="wrap page-hero--split mrm-hero">
<div class="page-hero__copy">
<p class="kicker breadcrumb"><a href="/resources/">Resources</a> / The Multi-Roles Model</p>
<h1 class="h1">The Multi-Roles Model</h1>
<p class="lede">Every family business is four systems in one: Family, Ownership, Governance, and Management. Developed by Paul and David Karofsky, the Multi-Roles Model shows where those systems overlap, and why the same person can see the same decision very differently depending on the role they&#8217;re in.</p>
<div class="btn-row"><a class="btn btn--light" href="#explore">Find your place in the model</a></div>
</div>
<figure class="mrm-hero__art">
{hero_svg}
</figure>
</div>
</section>

<section class="section">
<div class="wrap">
<div class="split" style="margin-bottom:56px">
<div class="stack"><p class="kicker">What the model shows</p><h2 class="h2">Four systems, one family business.</h2></div>
<div class="prose"><p>A family business isn&#8217;t one system. It&#8217;s a family, a group of owners, a set of forums where decisions are made, and a company with people to manage, all tied together. Each system has its own purpose, its own members, and its own idea of what&#8217;s fair.</p><p>Most people belong to more than one system. The model draws each system as an oval and lets them overlap, so every combination of roles has a place of its own. Fifteen in all, from a family member with no formal role to the person at the center who holds all four roles.</p></div>
</div>
<ul class="mrm-systems">
<li class="mrm-sys mrm-sys--f"><span class="mrm-sys__dot" aria-hidden="true"></span><h3 class="h3">Family</h3><p>The relationships, values, and history that hold the family together. It cares about belonging, fairness, and the wellbeing of every member.</p></li>
<li class="mrm-sys mrm-sys--o"><span class="mrm-sys__dot" aria-hidden="true"></span><h3 class="h3">Ownership</h3><p>The people who own shares and the rights that come with them. It cares about the value of the asset, a fair return, and a voice in the biggest decisions.</p></li>
<li class="mrm-sys mrm-sys--g"><span class="mrm-sys__dot" aria-hidden="true"></span><h3 class="h3">Governance</h3><p>The forums where decisions are made and overseen: family meetings, the family council, shareholder meetings, and the board. It cares about accountability and clear decision rights.</p></li>
<li class="mrm-sys mrm-sys--m"><span class="mrm-sys__dot" aria-hidden="true"></span><h3 class="h3">Management</h3><p>The people who run the business day to day. It cares about competence, performance, and advancement on merit.</p></li>
</ul>
</div>
</section>

<section class="section bg-mist" id="explore">
<div class="wrap">
<div class="stack" style="margin-bottom:40px;max-width:720px"><p class="kicker">Find your place</p><h2 class="h2">Which roles do you hold?</h2><p class="muted" style="font-size:17px;line-height:1.7">Choose every role that applies to you, or to someone in your family, to see where it sits in the model and what that position tends to bring.</p></div>
<div class="mrm-explore">
<div class="mrm-explore__map">{ex_svg}</div>
<div class="mrm-explore__panel">
<div class="mrm-pick" role="group" aria-label="Roles">
<button type="button" class="mrm-pick__b mrm-pick__b--f" data-k="F" aria-pressed="false">Family member</button>
<button type="button" class="mrm-pick__b mrm-pick__b--o" data-k="O" aria-pressed="false">Owner</button>
<button type="button" class="mrm-pick__b mrm-pick__b--g" data-k="G" aria-pressed="false">Board or council member</button>
<button type="button" class="mrm-pick__b mrm-pick__b--m" data-k="M" aria-pressed="false">Works in the business</button>
</div>
<div class="mrm-result" aria-live="polite">
<p class="mrm-result__code">&#8212;</p>
<h3 class="h3 mrm-result__title">Choose one or more roles</h3>
<p class="mrm-result__text">Most people in a family business hold more than one. The more roles a person holds, the more often they have to ask which hat they are wearing when having a conversation or making a decision.</p>
</div>
</div>
</div>
</div>
</section>

<section class="section">
<div class="wrap split">
<div class="stack"><p class="kicker">Why it matters</p><h2 class="h2">Good people, different roles.</h2></div>
<div class="prose"><p>Tension in a family business is rarely about good or bad intentions; rather, it typically arises when well-meaning individuals speak from different roles. A sister who owns shares but works elsewhere and a brother who runs the plant can look at the same dividend decision and both be right: one is thinking as an owner, the other as an owner and manager.</p><p>When those roles go unnamed, disagreements feel personal. Once a family can see the model, the question changes from &#8220;Why are you being unfair?&#8221; to &#8220;Are you speaking as an owner or as a manager?&#8221; That shift can open the perspective of others and create the opportunity for productive conversations.</p><p>Roles also change over time. Children grow up and join the business, shares pass to the next generation, and leaders step back. Much of what makes a transition hard is people moving from one part of the model to another.</p></div>
</div>
</section>

<section class="section bg-mist">
<div class="wrap split">
<div class="stack"><p class="kicker">How we use it</p><h2 class="h2">A shared map for the whole family.</h2><p class="muted" style="font-size:17px;line-height:1.7">We use the Multi-Roles Model throughout our work with families, often in the very first meeting.</p></div>
<dl class="features" style="margin:0">
<div><dt>Mapping your family</dt><dd>We place each family member, owner, director, and key manager in the model, so everyone can see the whole picture, including people whose roles are easy to overlook.</dd></div>
<div><dt>Matching decisions to the right forum</dt><dd>Some decisions belong to the family, some to the owners, some to the board, and some to management. The model helps sort out which is which. <a href="/services/governance/">Building Effective Governance</a></dd></div>
<div><dt>Planning transitions</dt><dd>Succession moves people between the ovals. Seeing those moves ahead of time helps the family better prepare for transitions down the road. <a href="/services/succession/">Preparing for Ownership Succession</a></dd></div>
<div><dt>Lowering the temperature</dt><dd>Naming the role behind a point of view makes challenging conversations easier to have. <a href="/services/conflict/">Navigating Family Conflict</a></dd></div>
</dl>
</div>
</section>

<section class="closing bg-deep">
<div class="wrap">
<h2>See where your family stands.</h2>
<p>Our free Health Check gives you a quick read on your family, business, ownership, and governance. Or start with a confidential conversation with David and Adam.</p>
<div class="btn-row"><a class="btn btn--light" href="/health-check/">Take the Family Business Health Check</a><a class="btn btn--ghost" href="/contact/">Schedule a conversation</a></div>
</div>
</section>
</main>'''

script = '''<script>
(function () {
  var G = ''' + json.dumps(G, separators=(',', ':')) + ''';
  var ROLES = ''' + json.dumps({k: [t, x] for k, (t, x) in ROLES.items()}, separators=(',', ':')) + ''';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function d(p) { var s = 'M' + p[0].toFixed(1) + ' ' + p[1].toFixed(1); for (var i = 2; i < p.length; i += 2) s += 'L' + p[i].toFixed(1) + ' ' + p[i + 1].toFixed(1); return s + 'Z'; }
  function seg(t, a, b) { return Math.min(1, Math.max(0, (t - a) / (b - a))); }
  function eio(x) { return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  function eo(x) { return 1 - Math.pow(1 - x, 3); }
  function lerp(a, b, k) { return a + (b - a) * k; }

  /* Hero: the TCG swirls turn, loosen, and settle into the four ovals; then the labels arrive. */
  var svg = document.querySelector('.mrm-anim');
  if (svg) {
    var paths = [].slice.call(svg.querySelectorAll('.mrm-anim__s'));
    var labs = [].slice.call(svg.querySelectorAll('.mrm-anim__labs text'));
    var starts = { 1: 3.45, 2: 3.95, 3: 4.4, 4: 4.8 }, count = { 1: 0, 2: 0, 3: 0, 4: 0 };
    labs.forEach(function (el) { var n = el.getAttribute('data-n'); el._t0 = starts[n] + 0.08 * count[n]++; });
    var replay = document.querySelector('.mrm-replay');
    var END = 5.7, t0 = null, raf = null;
    function shape(i, e, ang) {
      var A = G.A[i], B = G.B[i], out = new Array(A.length), r = ang * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
      for (var j = 0; j < A.length; j += 2) {
        var x = A[j] - 960, y = A[j + 1] - 552, ax = 960 + x * c - y * s, ay = 552 + x * s + y * c;
        out[j] = ax + (B[j] - ax) * e; out[j + 1] = ay + (B[j + 1] - ay) * e;
      }
      return out;
    }
    function render(t) {
      var e = eio(seg(t, 0.6, 3.3)), ang = -42 * eio(seg(t, 0.1, 3.3)), glass = eio(seg(t, 0.8, 2.6));
      var pulse = 1 + 0.014 * Math.sin(t * 2.1) * (1 - e);
      paths.forEach(function (p, i) {
        p.setAttribute('d', d(shape(i, e, ang)));
        p.style.fillOpacity = lerp(1, 0.16, glass).toFixed(3);
        p.style.strokeWidth = lerp(0, 3, glass).toFixed(2);
      });
      paths.forEach(function (p) { p.style.transform = 'scale(' + pulse.toFixed(4) + ')'; });
      labs.forEach(function (el) {
        var k = eo(seg(t, el._t0, el._t0 + 0.45));
        el.style.opacity = k.toFixed(3);
        el.style.transform = 'translateY(' + lerp(14, 0, k).toFixed(1) + 'px)';
      });
    }
    function frame(now) {
      if (t0 === null) t0 = now;
      var t = (now - t0) / 1000;
      render(t);
      if (t < END) raf = requestAnimationFrame(frame); else if (replay) replay.hidden = false;
    }
    function play() { if (raf) cancelAnimationFrame(raf); t0 = null; if (replay) replay.hidden = true; raf = requestAnimationFrame(frame); }
    if (reduce) { render(END); if (replay) replay.hidden = true; }
    else {
      svg.classList.add('is-live'); render(0);
      if (replay) replay.addEventListener('click', play);
      if ('IntersectionObserver' in window) {
        var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); play(); } }, { threshold: 0.35 });
        io.observe(svg);
      } else play();
    }
  }

  /* Explorer: choose roles, see the matching place in the model. */
  var picks = [].slice.call(document.querySelectorAll('.mrm-pick__b'));
  var map = document.querySelector('.mrm-map');
  var code = document.querySelector('.mrm-result__code'), title = document.querySelector('.mrm-result__title'), text = document.querySelector('.mrm-result__text');
  var blank = [code.textContent, title.textContent, text.textContent];
  function update() {
    var k = picks.filter(function (b) { return b.getAttribute('aria-pressed') === 'true'; }).map(function (b) { return b.getAttribute('data-k'); }).join('');
    map.classList.toggle('is-picking', !!k);
    [].forEach.call(map.querySelectorAll('.mrm-map__o'), function (o) { o.classList.toggle('is-on', k.indexOf(o.getAttribute('data-k')) > -1); });
    [].forEach.call(map.querySelectorAll('.mrm-mask__o'), function (o) { o.style.display = k.indexOf(o.getAttribute('data-k')) > -1 ? 'none' : ''; });
    var hl = map.querySelector('.mrm-map__hl'), NS = 'http://www.w3.org/2000/svg';
    while (hl.firstChild) hl.removeChild(hl.firstChild);
    if (k) {
      var vb = map.viewBox.baseVal, node = document.createElementNS(NS, 'rect');
      node.setAttribute('x', vb.x); node.setAttribute('y', vb.y); node.setAttribute('width', vb.width); node.setAttribute('height', vb.height);
      k.split('').forEach(function (c) { var w = document.createElementNS(NS, 'g'); w.setAttribute('clip-path', 'url(#mrm-c' + c + ')'); w.appendChild(node); node = w; });
      hl.appendChild(node);
    }
    [].forEach.call(map.querySelectorAll('text'), function (el) {
      var hit = el.getAttribute('data-k') === k;
      el.classList.toggle('is-hit', hit);
    });
    if (!k) { code.textContent = blank[0]; title.textContent = blank[1]; text.textContent = blank[2]; return; }
    var r = ROLES[k], tmp = document.createElement('p');
    code.textContent = k; title.textContent = r[0]; tmp.innerHTML = r[1]; text.textContent = tmp.textContent;
  }
  picks.forEach(function (b) {
    b.addEventListener('click', function () { b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); update(); });
  });
})();
</script>
</body>'''

src = open('privacy/index.html').read()
t = 'The Multi-Roles Model | Transition Consulting Group'
desc = 'The Multi-Roles Model, developed by Paul and David Karofsky, shows how Family, Ownership, Governance, and Management overlap in a family business.'
s = re.sub(r'<title>.*?</title>', f'<title>{t}</title>', src)
for attr in ['name="description"', 'property="og:description"']:
    s = re.sub(r'(<meta ' + attr + r' content=")[^"]*', lambda m: m.group(1) + desc, s)
s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + t, s)
s = s.replace('https://fambizconsulting.com/privacy/', 'https://fambizconsulting.com/multi-roles-model/')
s = re.sub(r'<main id="main">.*?</main>', lambda m: main, s, flags=re.S)
s = s.replace(' aria-current="page"', '')
s = s.replace('<script src="/assets/js/ask-syd.js', script.replace('</body>', '') + '<script src="/assets/js/ask-syd.js')
os.makedirs('multi-roles-model', exist_ok=True)
open('multi-roles-model/index.html', 'w').write(s)

# Menu: after the Health Check in every Resources drop-down.
n = 0
for f in glob.glob('**/*.html', recursive=True):
    x = open(f).read()
    if 'href="/multi-roles-model/"' in x.split('<main', 1)[0]:
        continue
    m = re.search(r'(<a href="/health-check/"[^>]*>Family Business Health Check</a>)(<a href="/book/")', x)
    if not m:
        continue
    cur = ' aria-current="page"' if f == 'multi-roles-model/index.html' else ''
    x = x[:m.end(1)] + f'<a href="/multi-roles-model/"{cur}>The Multi-Roles Model</a>' + x[m.end(1):]
    if f == 'multi-roles-model/index.html':
        x = x.replace('<a href="/resources/">Resources</a>', '<a href="/resources/" aria-current="page">Resources</a>', 1)
    open(f, 'w').write(x); n += 1
print('menus', n)
