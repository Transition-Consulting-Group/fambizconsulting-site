"""Tests the GoDaddy version on a local Apache + PHP server with a fake mailbox. No real email is sent.
Needs: Node; apt-get install apache2 libapache2-mod-php php-curl php-mbstring. Run as root from the repo root: python3 _godaddy/test.py [--keep]"""
import base64, email, email.policy, glob, html, http.server, json, os, re, shutil, subprocess, sys, threading, time, urllib.parse, urllib.request, urllib.error
W = '/tmp/tcgtest'; P = 8099; BASE = f'http://localhost:{P}'
subprocess.run(['pkill', '-f', 'tcgtest/apache.conf']); time.sleep(.5)
shutil.rmtree(W, ignore_errors=True); os.makedirs(W + '/mail'); os.chmod(W + '/mail', 0o777)
subprocess.run([sys.executable, '_godaddy/build.py'], check=True)
shutil.copytree('/home/claude/out/godaddy-site', W + '/public_html')
CFG = W + '/tcg-config.php'
def config(**k):
    c = dict(to='owner@example.com', **{'from': 'site@example.com'}, recaptcha_secret='s', recaptcha_verify_url='http://127.0.0.1:8098/'); c.update(k)
    open(CFG, 'w').write('<?php return ' + '[' + ','.join(f"'{a}'=>'{b}'" for a, b in c.items()) + '];')
config()
open(W + '/sendmail', 'w').write(f'#!/bin/bash\n[ -e {W}/mailfail ] && exit 75\nf=$(mktemp {W}/mail/XXXXXX)\necho "X-Args: $*" > $f\ncat >> $f\n'); os.chmod(W + '/sendmail', 0o755)
class G(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        q = urllib.parse.parse_qs(s.rfile.read(int(s.headers['Content-Length'])).decode()); t = q['response'][0]
        r = {'success': True} if t == 'good' else {'success': False, 'error-codes': ['invalid-input-secret' if t == 'badsecret' else 'timeout-or-duplicate']}
        s.send_response(200); s.end_headers(); s.wfile.write(json.dumps(r).encode())
    def log_message(s, *a): pass
seen = []; claude = {}
class A(http.server.BaseHTTPRequestHandler):   # stands in for Claude
    def do_POST(s):
        seen.append((dict(s.headers), json.loads(s.rfile.read(int(s.headers['Content-Length'])))))
        s.send_response(claude.get('status', 200)); s.end_headers(); s.wfile.write(json.dumps(claude['body']).encode())
    def log_message(s, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1', 8097), A).serve_forever, daemon=True).start()
g = http.server.ThreadingHTTPServer(('127.0.0.1', 8098), G); threading.Thread(target=g.serve_forever, daemon=True).start()
M = '/etc/apache2/mods-available/'
mods = ['mpm_prefork', 'authz_core', 'dir', 'mime', 'rewrite', 'headers', 'filter', 'deflate', 'setenvif']
php = glob.glob(M + 'php*.load')[0]
open(W + '/apache.conf', 'w').write('\n'.join(f'IncludeOptional {M}{m}.*[fd]' for m in mods) + f'''
Include {php}
Include {php[:-4]}conf
ServerRoot /etc/apache2
ServerName localhost
Listen {P}
User www-data
Group www-data
PidFile {W}/pid
ErrorLog {W}/error.log
DocumentRoot {W}/public_html
php_admin_value opcache.enable 0
php_admin_value sendmail_path "{W}/sendmail -t -i"
<Directory {W}/public_html>
AllowOverride All
Require all granted
</Directory>
''')
r = subprocess.run(['apache2', '-f', W + '/apache.conf'], capture_output=True, text=True); print(r.stderr.strip()); time.sleep(1)
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(*a): return None
op = urllib.request.build_opener(NR)
def req(path, data=None, **h):
    q = urllib.request.Request(path if path.startswith('http') else BASE + path, data=urllib.parse.urlencode(data).encode() if data is not None else None, headers=h)
    try: x = op.open(q, timeout=20)
    except urllib.error.HTTPError as e: x = e
    return x.status if hasattr(x, 'status') else x.code, dict(x.headers), x.read().decode('utf-8', 'replace')
bad = 0; done = 0
def ok(name, cond, info=''):
    global bad, done; done += 1
    if not cond: bad += 1; print('  FAIL', name, info)
def mails(): return sorted(glob.glob(W + '/mail/*'), key=os.path.getmtime)
def clear():
    for f in mails() + glob.glob('/tmp/tcg-form-*') + glob.glob('/tmp/tcg-syd-*') + glob.glob('/tmp/systemd-private*/tmp/tcg-*-*'): os.remove(f)
J = {'Accept': 'application/json'}
C = {'form-name': 'inquiry', 'bot-field': '', 'name': 'Test Person', 'email': 'visitor@example.com', 'phone': '', 'topic': 'peer-alliance-next-gen', 'message': 'Hello — we need help.\nSecond line “quoted”.', 'g-recaptcha-response': 'good'}
def send(d, **h):
    s, hd, b = req('/forms/send.php', d, **{**J, **h}); return s, json.loads(b)
def last(): return email.message_from_binary_file(open(mails()[-1], 'rb'), policy=email.policy.default)
# --- forms
clear(); s, d = send(C); ok('contact sends', s == 200 and d['redirect'] == '/contact/thanks/', (s, d)); m = last(); b = m.get_content()
ok('to/reply/from', m['To'] == 'owner@example.com' and m['Reply-To'] == 'visitor@example.com' and 'site@example.com' in m['From'], m.items())
ok('text intact', 'Hello — we need help.' in b and 'Second line “quoted”.' in b and 'Next-Gen group' in b, b); ok('envelope sender', '-fsite@example.com' in m['X-Args'])
if '--show' in sys.argv: print(m['Subject'], '\n' + b)
clear(); s, h, _ = req('/forms/send.php', C); ok('works without script', s == 303 and h['Location'].endswith('/contact/thanks/') and len(mails()) == 1, (s, h))
clear(); s, d = send({**C, 'bot-field': 'x'}); ok('trap field: nothing sent', d['ok'] and not mails())
for n, ch, st in [('no captcha', {'g-recaptcha-response': ''}, 422), ('bad captcha', {'g-recaptcha-response': 'no'}, 422), ('bad secret', {'g-recaptcha-response': 'badsecret'}, 503), ('no name', {'name': ' '}, 422), ('bad email', {'email': 'nope'}, 422), ('no message', {'message': ''}, 422), ('unknown form', {'form-name': 'x'}, 400)]:
    clear(); s, d = send({**C, **ch}); ok(n, s == st and not d['ok'] and d['message'] and not mails(), (s, d))
clear(); s, d = send({**C, 'name': 'Eve\r\nBcc: victim@example.com', 'email': 'a@example.com\r\nBcc: v@example.com'}); ok('header trick refused', not d['ok'] and not mails(), (s, d))
clear(); s, d = send({**C, 'name': 'Eve\r\nBcc: victim@example.com'}); ok('header trick in name harmless', d['ok'] and last()['Bcc'] is None and last()['To'] == 'owner@example.com')
clear(); s, d = send({**C, 'message': 'http://a http://b http://c http://d'}); ok('spam labeled', d['ok'] and last()['Subject'].startswith('[Possible spam]'))
clear(); s, d = send({**C, 'name': 'José Núñez-' + 'Ω' * 60}); ok('long accented name', d['ok'] and 'José Núñez' in last()['Subject'], last()['Subject'] if mails() else d)
clear(); s, d = send(C, Origin='https://evil.example'); ok('other site refused', s == 403 and not mails())
clear(); s, d = send(C, Origin=BASE); ok('own site allowed', s == 200)
clear(); R = [send(C)[0] for _ in range(11)]; ok('too many', R == [200] * 10 + [429], R)
clear(); open(W + '/mailfail', 'w'); s, d = send(C); os.remove(W + '/mailfail'); ok('mail failure reported', s == 500 and not d['ok'], (s, d))
clear(); config(recaptcha_verify_url='http://127.0.0.1:1/'); s, d = send(C); ok('Google unreachable', s == 503 and not mails()); os.remove(CFG); s, d = send(C); ok('no settings file', s == 503 and not mails()); config()
ok('GET refused', req('/forms/send.php')[0] == 405)
# --- Health Check
t = open('health-check/index.html', encoding='utf-8').read(); src = open('forms/send.php', encoding='utf-8').read()
for q in re.findall(r'<legend id="\w+-q">(.*?)</legend>', t): ok('statement in step', "'" + html.unescape(re.sub('<[^>]+>', '', q)).replace("'", "\\'") + "'" in src, q)
names = set(re.findall(r'<(?:input|textarea|select)[^>]* name="([^"]+)"', t)); used = {'form-name', 'bot-field', 'name', 'email', 'phone', 'company', 'follow_up', 'anything_else', 'generation_business', 'generation_you', 'generation_you_other', 'family_working', 'family_owners', 'employees'} | {f'{a}_{i}' for a in ('family', 'business', 'ownership', 'governance') for i in range(1, 6)}
ok('every question handled', {n for n in names if not n.startswith('score_')} == used, names ^ used)
H = {'form-name': 'health-check', 'name': 'Test Person', 'company': 'Smith & Sons', 'email': 'visitor@example.com', 'generation_business': '1–2', 'follow_up': 'Yes', 'g-recaptcha-response': 'good', 'score_overall': '999'}
H.update({f'family_{i}': 'Agree' for i in range(1, 6)}); H.update({'business_1': 'Strongly Agree', 'business_2': 'Neither Disagree nor Agree', 'business_3': 'Not Applicable', 'ownership_1': 'Strongly Disagree'})
clear(); s, d = send(H); b = last().get_content(); ok('health check', d['redirect'] == '/health-check/thanks/' and 'Overall: 50 / 100 (Developing)' in b and 'Family: 75 / 100 (Strong, 5 of 5' in b and 'Business: 75 / 100 (Strong, 2 of 5' in b and 'Governance: Not scored' in b and '999' not in b and '1–2' in b, b)
if '--show' in sys.argv: print(last()['Subject'], '\n' + b)
# --- Ask Syd
def syd(msgs, raw=None, **h):
    q = urllib.request.Request(BASE + '/api/ask-syd', data=raw if raw is not None else json.dumps({'messages': msgs}, ensure_ascii=False).encode(), headers={'Content-Type': 'application/json', 'Origin': BASE, **h})
    try: x = op.open(q, timeout=20)
    except urllib.error.HTTPError as e: x = e
    return x.status, json.loads(x.read() or b'{}')
def says(t, **k): claude.clear(); claude.update(body={'content': [{'type': 'thinking', 'thinking': ''}, {'type': 'text', 'text': t}], 'stop_reason': 'end_turn'}, **k)
def u(t): return {'role': 'user', 'content': t}
def a(t): return {'role': 'assistant', 'content': t}
K = dict(claude_key='sk-ant-test', claude_url='http://127.0.0.1:8097/')
says('x'); clear(); s, d = syd([u('Hi')]); ok('Syd off without a key', s == 503 and not seen, (s, d))
config(**K); says('Start **early**.\n\nSee [our model](/multi-roles-model/) — “soon”.\n\n[Succession](/services/succession/)\n[Bad](https://evil.test)\n[[CONTACT]]')
clear(); s, d = syd([u('Größe “ok”?')]); ok('Syd answers', s == 200 and d == {'paras': ['Start early.', 'See our model — “soon”.'], 'links': [{'label': 'our model', 'path': '/multi-roles-model/'}, {'label': 'Succession', 'path': '/services/succession/'}], 'contact': True}, d)
h, b = seen[-1]; h = {k.lower(): v for k, v in h.items()}
ok('Claude request', h['x-api-key'] == 'sk-ant-test' and h['anthropic-workspace-id'].startswith('wrkspc_') and b['model'] == 'claude-sonnet-5-6' and b['messages'] == [u('Größe “ok”?')] and b['system'][0]['cache_control'] == {'type': 'ephemeral'}, h)
same = subprocess.run(['node', '--input-type=module', '-e', "import {SYSTEM} from './netlify/syd/prompt.mjs'; process.stdout.write(SYSTEM)"], capture_output=True, encoding='utf-8').stdout
ok('same rules and site text as the preview', b['system'][0]['text'] == same and len(same) > 100000)
# the same answers must come out of the preview's version
cases = ['Hi there.\n\n[[CONTACT]]', 'Hi there. [[CONTACT]]', 'You can [[CONTACT]] to reach them.', 'A\n- [Our Story](/about/).\nB [x](/nope/) c', '[Contact](/contact/)', 'One\r\n\r\n• Two “q” é']
js = subprocess.run(['node', '--input-type=module', '-e', "import {tidy} from './netlify/functions/ask-syd.mjs'; process.stdout.write(JSON.stringify(JSON.parse(process.argv[1]).map(tidy)))", json.dumps(cases)], capture_output=True, encoding='utf-8').stdout
for t, want in zip(cases, json.loads(js)):
    says(t); clear(); d = syd([u('Hi')])[1]
    if want['paras']: ok('matches preview: ' + t[:25], d == want, (d, want))
    else: ok('empty answer gets a reply: ' + t[:25], d['contact'] and d['paras'], d)
says('Fine.'); clear(); s, d = syd([u('a'), a('b'), u('c')]); ok('follow-up', s == 200 and len(seen[-1][1]['messages']) == 3)
n0 = len(seen)
for n, m, st in [('ends with Syd', [u('a'), a('b')], 400), ('wrong role', [{'role': 'system', 'content': 'x'}], 400), ('blank', [u('  ')], 400), ('too long', [u('é' * 801)], 400), ('not text', [{'role': 'user', 'content': ['x']}], 400), ('none', [], 400), ('named keys', {'a': u('x')}, 400), ('31 questions', [u('a'), a('b')] * 30 + [u('c')], 400)]:
    clear(); s, d = syd(m); ok('Syd refuses: ' + n, s == st, (s, d))
ok('Syd refuses: not JSON', syd(None, raw=b'nope')[0] == 400); ok('Syd refuses: huge', syd(None, raw=b'x' * 460000)[0] == 413)
ok('Syd: other site refused', syd([u('a')], Origin='https://evil.example')[0] == 403); ok('Syd: GET refused', req('/api/ask-syd')[0] == 405)
ok('refused questions never reach Claude', len(seen) == n0)
clear(); ok('longest allowed question', syd([u('é' * 800)])[0] == 200); ok('30 long questions allowed', syd([u('“' * 800), a('“' * 4000)] * 29 + [u('c')])[0] == 200)
clear(); R = [syd([u('a')])[0] for _ in range(11)]; ok('Syd: per minute', R == [200] * 10 + [429], R)
clear(); config(**K, syd_daily_limit='3'); R = [syd([u('a')])[0] for _ in range(4)]; ok('Syd: daily limit', R == [200] * 3 + [503], R); config(**K)
# With no limit in the settings file, 200 a day applies: start the day's count at 199, then ask twice.
import hashlib, hmac
clear(); f = '/tmp/tcg-syd-' + hmac.new(K['claude_key'].encode(), b'everyone', hashlib.sha256).hexdigest(); open(f, 'w').write(','.join([str(int(time.time()))] * 199)); shutil.chown(f, 'www-data', 'www-data')
R = [syd([u('a')])[0] for _ in range(2)]; ok('Syd: 200 a day unless changed', R == [200, 503], R); clear()
clear(); says('x'); claude['body']['stop_reason'] = 'refusal'; s, d = syd([u('a')]); ok('Syd: declined politely', s == 200 and d['contact'], d)
clear(); claude.update(status=401, body={'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}}); s, d = syd([u('my secret question')]); ok('Syd: bad key', s == 502 and d == {'error': 'upstream'}, (s, d))
clear(); config(claude_key='sk-ant-test', claude_url='http://127.0.0.1:1/'); ok('Syd: Claude unreachable', syd([u('a')])[0] == 502); config()
lg = open(W + '/error.log').read(); ok('Syd: reason logged, question and key are not', 'invalid x-api-key' in lg and 'secret question' not in lg and 'sk-ant' not in lg)
ok('Syd: temporary files hold no address', all('127.0.0.1' not in f + open(f).read() for f in glob.glob('/tmp/tcg-syd-*')))
o = open('netlify/syd/content.mjs', encoding='utf-8').read(); subprocess.run([sys.executable, '_tools/scripts/syd_content.py'], check=True, capture_output=True)
ok('Syd knows the current copy (if not, commit the refreshed content.mjs)', open('netlify/syd/content.mjs', encoding='utf-8').read() == o)
# --- redirects
n = 0
for l in open('_redirects', encoding='utf-8'):
    f = l.split()
    if len(f) != 3 or f[2] != '301': continue
    for u in ([f[0][:-2], f[0][:-1], f[0][:-1] + 'some/old-page'] if f[0].endswith('/*') else [f[0], f[0] + '/']):
        s, h, _ = req(u); n += 1; ok('redirect ' + u, s == 301 and urllib.parse.urlsplit(h.get('Location', '')).path == f[1], (s, h.get('Location'), f[1]))
for d in {l.split()[1] for l in open('_redirects', encoding='utf-8') if l.strip().endswith('301')}: ok('target ' + d, req(d)[0] == 200)
print(n, 'old addresses checked')
# --- pages, private files, headers
for f in glob.glob('/home/claude/out/godaddy-site/**/*', recursive=True):
    if f.endswith(('.html', '.js', '.css', '.php', '.xml')): x = open(f, encoding='utf-8').read(); ok('no merge leftovers ' + f, not re.search(r'^(<{7}|>{7}|={7})', x, re.M)); f.endswith('.html') and ok('one Syd script ' + f, x.count('/assets/js/ask-syd.js?v=') == 1)
L = re.findall(r'<loc>https://fambizconsulting.com(.*?)</loc>', open('sitemap.xml').read())
for u in L: ok('page ' + u, req(u)[0] == 200)
print(len(L), 'pages in the sitemap opened')
s, h, b = req('/no-such-page/'); ok('404 page', s == 404 and 'find that page' in b)
for u in ['/_tools/README.md', '/_godaddy/test.py', '/netlify/syd/prompt.mjs', '/.git/config', '/.htaccess', '/README.md', '/netlify.toml', '/_redirects', '/tcg-config.php', '/assets/', '/syd/', '/syd/knowledge.php']: ok('private ' + u, req(u)[0] in (403, 404), req(u)[0])
s, h, b = req('/'); ok('headers', h.get('X-Frame-Options') == 'SAMEORIGIN' and h.get('X-Content-Type-Options') == 'nosniff' and 'must-revalidate' in h.get('Cache-Control', ''), h)
ok('test address not listed', 'noindex' in (req('/', Host='new.fambizconsulting.com')[1].get('X-Robots-Tag') or ''))
ok('real address listed', not req('/', Host='fambizconsulting.com')[1].get('X-Robots-Tag'))
# What cPanel deploys from GitHub is exactly the upload package, and a deploy only removes its own old files.
import filecmp, tempfile
D = tempfile.mkdtemp(); P = D + '/public_html'; os.makedirs(P + '/cgi-bin'); open(P + '/keep.txt', 'w').close(); open(D + '/tcg-config.php', 'w').close()
dep = lambda: subprocess.run(['bash', '_godaddy/deploy.sh', P], capture_output=True, text=True)
r = dep(); open(P + '/gone.html', 'w').close(); open(D + '/.tcg-deployed-files', 'a').write('zz-gone.html\n'); open(P + '/zz-gone.html', 'w').close(); r2 = dep()
fs = lambda b: {os.path.relpath(os.path.join(x, n), b) for x, _, y in os.walk(b) for n in y}
A, B = fs('/home/claude/out/godaddy-site'), fs(P)
ok('deploy runs twice', r.returncode == r2.returncode == 0, r.stderr + r2.stderr)
ok('deploy matches the package', B - A == {'keep.txt', 'gone.html'} and not A - B and all(filecmp.cmp(f'/home/claude/out/godaddy-site/{f}', f'{P}/{f}', False) for f in A), (A ^ B))
ok('deploy keeps the settings file', os.path.exists(D + '/tcg-config.php'))
ok('compressed', req('/', **{'Accept-Encoding': 'gzip'})[1].get('Content-Encoding') == 'gzip')
# --- the launch-step lines, switched on
f = W + '/public_html/.htaccess'; o = open(f).read(); open(f, 'w').write(re.sub(r'^#(Rewrite)', r'\1', o, flags=re.M))
for host, u, want in [('www.fambizconsulting.com', '/contact/', 'https://fambizconsulting.com/contact/'), ('fambizconsulting.com', '/contact/?topic=other', 'https://fambizconsulting.com/contact/?topic=other'), ('test.example.com', '/contact/', None), ('fambizconsulting.com', '/.well-known/x', None)]:
    s, h, _ = req(u, Host=host); ok('https ' + host + u, h.get('Location') == want, (s, h.get('Location')))
open(f, 'w').write(o); clear()
log = open(W + '/error.log').read(); ok('no PHP warnings', not re.search(r'PHP (Warning|Notice|Deprecated|Fatal)', log), log[-600:]); ok('no personal info in log', 'visitor@' not in log)
print(f'{done - bad} of {done} checks passed')
if '--keep' in sys.argv:
    print('Server left running at', BASE); 
    while True: time.sleep(60)
subprocess.run(['apache2', '-f', W + '/apache.conf', '-k', 'stop']); sys.exit(bool(bad))
