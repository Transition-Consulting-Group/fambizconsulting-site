import os, re
os.chdir('/home/claude/fambizconsulting-site')

# ---- Health Check form: hidden score fields + compute on submit ----
p = 'health-check/index.html'
s = open(p).read()
hidden = ''.join(f'<input type="hidden" name="{n}" value="">' for n in
                 ['score_overall', 'score_family', 'score_business', 'score_ownership', 'score_governance'])
if 'name="score_overall"' not in s:
    s = s.replace('<input type="hidden" name="form-name" value="health-check">',
                  '<input type="hidden" name="form-name" value="health-check">\n' + hidden, 1)
js = '''<script>
(function () {
  var form = document.querySelector('form[name="health-check"]');
  if (!form) return;
  var V = { 'Strongly Disagree': 0, 'Disagree': 25, 'Neither Disagree nor Agree': 50, 'Agree': 75, 'Strongly Agree': 100 };
  var AREAS = ['family', 'business', 'ownership', 'governance'];
  function band(n) { return n >= 75 ? 'Strong' : n >= 50 ? 'Developing' : 'Needs attention'; }
  form.addEventListener('submit', function () {
    var out = { areas: {}, overall: null }, sum = 0, cnt = 0;
    AREAS.forEach(function (a) {
      var vals = [];
      for (var i = 1; i <= 5; i++) {
        var f = form.elements[a + '_' + i];
        if (f && V.hasOwnProperty(f.value)) vals.push(V[f.value]);
      }
      var score = vals.length ? Math.round(vals.reduce(function (x, y) { return x + y; }, 0) / vals.length) : null;
      out.areas[a] = { score: score, answered: vals.length };
      form.elements['score_' + a].value = score === null ? 'Not scored (no answers)' : score + ' / 100 (' + band(score) + ', ' + vals.length + ' of 5 answered)';
      if (score !== null) { sum += score; cnt++; }
    });
    out.overall = cnt ? Math.round(sum / cnt) : null;
    form.elements.score_overall.value = out.overall === null ? 'Not scored' : out.overall + ' / 100 (' + band(out.overall) + ')';
    try { sessionStorage.setItem('hc-results', JSON.stringify(out)); } catch (e) {}
  });
})();
</script>
</body>'''
if 'hc-results' not in s:
    assert s.count('</body>') == 1
    s = s.replace('</body>', js)
open(p, 'w').write(s)

# ---- Thank-you page: show the results ----
p = 'health-check/thanks/index.html'
s = open(p).read()
results = '''<section class="section hc-results" id="hc-results" hidden>
<div class="wrap">
<div class="hc-results__head">
<p class="kicker">Your results</p>
<h2 class="h2">Your Family Business Health Check score</h2>
<div class="hc-overall"><span class="hc-overall__num" data-overall>&#8212;</span><span class="hc-overall__of">out of 100</span><span class="hc-chip" data-overall-band></span></div>
<p class="muted hc-results__intro">Each area is scored from 0 to 100 based on how strongly you agreed with its five statements. Statements you marked Not Applicable or skipped aren&#8217;t counted.</p>
</div>
<div class="hc-areas" data-areas></div>
<p class="hc-focus" data-focus hidden></p>
<p class="muted hc-note">This score is a quick snapshot based on your own answers, not a diagnosis. Every family business is different, and a conversation is the best way to understand what&#8217;s behind the numbers.</p>
<div class="btn-row"><a class="btn btn--solid" href="/contact/">Schedule a conversation</a><a class="btn btn--outline" href="/services/">Explore how we help</a></div>
</div>
</section>
'''
if 'id="hc-results"' not in s:
    s = s.replace('</section>\n</main>', '</section>\n' + results + '</main>', 1)
tjs = '''<script>
(function () {
  var data;
  try { data = JSON.parse(sessionStorage.getItem('hc-results') || 'null'); } catch (e) {}
  var box = document.getElementById('hc-results');
  if (!data || !box || data.overall === null) return;
  var INFO = {
    family: { name: 'Family', what: 'How the family communicates, handles disagreement, and agrees on values, policies, and purpose.', link: '/services/communication/', service: 'Strengthening Family Communication' },
    business: { name: 'Business', what: 'Strategy, the future of leadership, and how ready both generations are for the handoff.', link: '/services/leadership/', service: 'Developing Confident Leadership' },
    ownership: { name: 'Ownership', what: 'Owner alignment, roles and expectations, transparency, and the plan for future ownership.', link: '/services/succession/', service: 'Preparing for Succession' },
    governance: { name: 'Governance', what: 'Boards, how decisions are made, and clear roles and criteria for those who govern.', link: '/services/governance/', service: 'Building Effective Governance' }
  };
  var NOTE = {
    'Strong': 'A real strength. Keep tending it as the family and the business change.',
    'Developing': 'A solid base, with some gaps worth addressing before they grow.',
    'Needs attention': 'An area where focused work now is likely to make the biggest difference.'
  };
  function band(n) { return n >= 75 ? 'Strong' : n >= 50 ? 'Developing' : 'Needs attention'; }
  function cls(b) { return b === 'Strong' ? 'is-strong' : b === 'Developing' ? 'is-developing' : 'is-attention'; }
  box.querySelector('[data-overall]').textContent = data.overall;
  var ob = box.querySelector('[data-overall-band]'); ob.textContent = band(data.overall); ob.className = 'hc-chip ' + cls(band(data.overall));
  var wrap = box.querySelector('[data-areas]'), low = null;
  ['family', 'business', 'ownership', 'governance'].forEach(function (k) {
    var a = data.areas[k] || {}, i = INFO[k], el = document.createElement('div');
    el.className = 'hc-area';
    if (a.score === null || a.score === undefined) {
      el.innerHTML = '<div class="hc-area__top"><h3 class="hc-area__name">' + i.name + '</h3><span class="hc-area__score">Not scored</span></div>' +
        '<p class="hc-area__what">' + i.what + '</p><p class="hc-area__note">You didn\\u2019t answer any statements in this area.</p>';
    } else {
      var b = band(a.score);
      if (low === null || a.score < data.areas[low].score) low = k;
      el.innerHTML = '<div class="hc-area__top"><h3 class="hc-area__name">' + i.name + '</h3><span class="hc-area__score">' + a.score + '<span class="hc-area__of"> / 100</span></span></div>' +
        '<div class="hc-bar" role="img" aria-label="' + i.name + ': ' + a.score + ' out of 100, ' + b + '"><span class="' + cls(b) + '" style="width:' + Math.max(a.score, 2) + '%"></span></div>' +
        '<p class="hc-area__band"><span class="hc-chip ' + cls(b) + '">' + b + '</span> ' + NOTE[b] + '</p>' +
        '<p class="hc-area__what">' + i.what + (a.answered < 5 ? ' (Based on ' + a.answered + ' of 5 statements.)' : '') + '</p>' +
        '<p class="hc-area__link"><a class="text-link" href="' + i.link + '">' + i.service + ' &#8594;</a></p>';
    }
    wrap.appendChild(el);
  });
  if (low && data.areas[low].score < 75) {
    var f = box.querySelector('[data-focus]');
    f.innerHTML = '<strong>Where to start:</strong> your lowest-scoring area is <strong>' + INFO[low].name.toLowerCase() + '</strong>. It\\u2019s often the best place to begin the conversation.';
    f.hidden = false;
  }
  box.hidden = false;
})();
</script>
</body>'''
if "getItem('hc-results'" not in s:
    assert s.count('</body>') == 1
    s = s.replace('</body>', tjs)
open(p, 'w').write(s)

css = '''
/* Health Check results (thank-you page) */
.hc-results__head { max-width: 760px; }
.hc-results__head > * + * { margin-top: 16px; }
.hc-overall { display: flex; align-items: baseline; flex-wrap: wrap; gap: 8px 14px; margin-top: 24px; }
.hc-overall__num { font-family: var(--serif); font-size: 72px; line-height: 1; color: var(--navy); }
.hc-overall__of { font-size: 16px; color: var(--muted); }
.hc-chip { display: inline-block; font-size: 13px; font-weight: 600; padding: 3px 10px; border-radius: 999px; background: var(--mist); color: var(--navy); white-space: nowrap; }
.hc-chip.is-strong { background: #DCEAF4; color: #0B4878; }
.hc-chip.is-developing { background: #EFE6D6; color: #6B4E16; }
.hc-chip.is-attention { background: #F3DED8; color: #8A2F1B; }
.hc-areas { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr)); gap: 20px; margin-top: 40px; }
.hc-area { background: var(--paper-raised); border: 1px solid var(--rule); border-radius: var(--radius); padding: 24px 26px; }
.hc-area > * + * { margin-top: 12px; }
.hc-area__top { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; }
.hc-area__name { font-family: var(--serif); font-size: 24px; font-weight: 400; color: var(--navy); margin: 0; }
.hc-area__score { font-size: 22px; font-weight: 600; color: var(--navy); }
.hc-area__of { font-size: 14px; font-weight: 400; color: var(--muted); }
.hc-bar { height: 10px; border-radius: 5px; background: var(--rule-soft); overflow: hidden; }
.hc-bar span { display: block; height: 100%; border-radius: 5px; background: var(--blue); }
.hc-bar span.is-developing { background: #B08A3E; }
.hc-bar span.is-attention { background: #B5553B; }
.hc-area__band { font-size: 15px; line-height: 1.5; }
.hc-area__what { font-size: 14px; line-height: 1.55; color: var(--muted); }
.hc-area__link { font-size: 15px; }
.hc-focus { margin-top: 28px; max-width: 760px; padding: 16px 20px; border-left: 3px solid var(--blue); background: var(--paper-raised); }
.hc-note { margin-top: 20px; max-width: 760px; font-size: 14px; }
.hc-results .btn-row { margin-top: 28px; }
'''
c = open('assets/css/site.css').read()
if 'Health Check results (thank-you page)' not in c:
    c += css
    open('assets/css/site.css', 'w').write(c)
print('ok')
