import re, os
os.chdir('/home/claude/fambizconsulting-site')
p = 'health-check/index.html'
s = open(p).read()
LABELS = ['Strongly Disagree', 'Disagree', 'Neither Disagree nor Agree', 'Agree', 'Strongly Agree']
SHORT = ['Strongly disagree', 'Disagree', 'Neutral', 'Agree', 'Strongly agree']

pat = re.compile(r'<fieldset class="choice"><legend>((?:(?!</legend>).)*)</legend><div class="opts opts--scale">((?:(?!</fieldset>).)*?)</div></fieldset>', re.S)

def repl(m):
    legend, inner = m.group(1), m.group(2)
    name = re.search(r'name="([^"]+)"', inner).group(1)
    ticks = ''.join(f'<span>{t}</span>' for t in SHORT)
    return (
        f'<fieldset class="choice rate" data-rate><legend id="{name}-q">{legend}</legend>'
        f'<input type="hidden" name="{name}" value="">'
        f'<div class="rate__row"><div class="rate__track">'
        f'<input type="range" class="rate__range is-untouched" min="1" max="5" step="1" value="3" aria-labelledby="{name}-q" aria-valuetext="Not answered yet">'
        f'<div class="rate__ticks" aria-hidden="true">{ticks}</div></div>'
        f'<label class="opt rate__na"><input type="checkbox"><span>Not Applicable</span></label></div>'
        f'<p class="rate__value" aria-hidden="true">Not answered yet</p></fieldset>'
    )

s, n = pat.subn(repl, s)
print('replaced', n)

js = '''<script>
(function () {
  var L = ['Strongly Disagree', 'Disagree', 'Neither Disagree nor Agree', 'Agree', 'Strongly Agree'];
  [].forEach.call(document.querySelectorAll('[data-rate]'), function (f) {
    var r = f.querySelector('.rate__range'), h = f.querySelector('input[type=hidden]'),
        na = f.querySelector('.rate__na input'), out = f.querySelector('.rate__value'), touched = false;
    function show() {
      var t;
      if (na.checked) t = 'Not Applicable';
      else if (touched) t = L[r.value - 1];
      else t = '';
      h.value = t;
      r.disabled = na.checked;
      r.classList.toggle('is-untouched', !touched || na.checked);
      r.setAttribute('aria-valuetext', na.checked ? 'Not applicable' : (touched ? t : 'Not answered yet'));
      out.textContent = na.checked ? 'Marked not applicable' : (touched ? 'Your answer: ' + t : 'Not answered yet');
      f.classList.toggle('is-answered', !!t);
    }
    function touch() { if (!na.checked) { touched = true; show(); } }
    r.addEventListener('input', touch);
    r.addEventListener('change', touch);
    r.addEventListener('pointerup', touch);
    r.addEventListener('keydown', function (e) {
      if (/^(Arrow|Page|Home|End)/.test(e.key)) setTimeout(touch, 0);
    });
    na.addEventListener('change', show);
    show();
  });
})();
</script>
</body>'''
assert s.count('</body>') == 1
s = s.replace('</body>', js)
s = s.replace('site.css?v=35', 'site.css?v=36')
open(p, 'w').write(s)

css = '''
/* Health Check: slider answers with a Not Applicable toggle */
.rate__row { display: flex; align-items: flex-start; gap: 20px; }
.rate__track { flex: 1; min-width: 0; padding-top: 8px; }
.rate__range { -webkit-appearance: none; appearance: none; display: block; width: 100%; height: 28px; margin: 0; padding: 0; border: 0; background: transparent; cursor: pointer; }
.rate__range:focus { outline: none; }
.rate__range::-webkit-slider-runnable-track { height: 6px; border-radius: 3px; background: var(--rule); }
.rate__range::-moz-range-track { height: 6px; border-radius: 3px; background: var(--rule); }
.rate__range::-webkit-slider-thumb { -webkit-appearance: none; width: 26px; height: 26px; margin-top: -10px; border-radius: 50%; background: var(--navy); border: 3px solid var(--paper-raised); box-shadow: 0 0 0 1px var(--navy), 0 2px 6px rgba(2,32,58,.25); transition: background-color .15s; }
.rate__range::-moz-range-thumb { width: 20px; height: 20px; border-radius: 50%; background: var(--navy); border: 3px solid var(--paper-raised); box-shadow: 0 0 0 1px var(--navy), 0 2px 6px rgba(2,32,58,.25); }
.rate__range.is-untouched::-webkit-slider-thumb { background: var(--paper-raised); box-shadow: 0 0 0 2px var(--sky-4); }
.rate__range.is-untouched::-moz-range-thumb { background: var(--paper-raised); box-shadow: 0 0 0 2px var(--sky-4); }
.rate__range:focus-visible::-webkit-slider-thumb { outline: 3px solid var(--sky-4); outline-offset: 3px; }
.rate__range:focus-visible::-moz-range-thumb { outline: 3px solid var(--sky-4); outline-offset: 3px; }
.rate__range:disabled { cursor: default; opacity: .4; }
.rate__ticks { position: relative; height: 34px; margin-top: 6px; font-size: 13px; line-height: 1.3; color: var(--muted); }
.rate__ticks span { position: absolute; top: 0; width: 20%; text-align: center; transform: translateX(-50%); }
.rate__ticks span:nth-child(1) { left: 13px; transform: none; text-align: left; }
.rate__ticks span:nth-child(2) { left: calc(13px + (100% - 26px) * .25); }
.rate__ticks span:nth-child(3) { left: calc(13px + (100% - 26px) * .5); }
.rate__ticks span:nth-child(4) { left: calc(13px + (100% - 26px) * .75); }
.rate__ticks span:nth-child(5) { right: 0; left: auto; transform: none; text-align: right; }
.rate__ticks span:nth-child(1) { left: 0; }
.form .rate__na { flex: 0 0 auto; min-height: 44px; }
.form .rate__na:has(input:checked) { background: var(--navy); border-color: var(--navy); color: #fff; }
.rate__value { margin-top: 2px; font-size: 14px; color: var(--muted); }
.rate.is-answered .rate__value { color: var(--navy); font-weight: 600; }
@media (max-width: 600px) {
  .rate__row { flex-direction: column; gap: 4px; }
  .rate__ticks { font-size: 12px; height: 32px; }
}
'''
c = open('assets/css/site.css').read()
if 'Health Check: slider answers' not in c:
    c += css
open('assets/css/site.css', 'w').write(c)
