"""Makes the exact set of files that goes on GoDaddy, as a folder and a zip. Run from the repo root:
  python3 _godaddy/build.py            -> /home/claude/out/godaddy-site/ and godaddy-site.zip
Leaves out everything that isn't part of the public website."""
import os, shutil, subprocess, sys
import syd_knowledge
OUT = '/home/claude/out/godaddy-site'
SKIP = {'_tools', '_godaddy', 'netlify', 'netlify.toml', '_redirects', 'README.md', '.git', '.gitignore', '.cpanel.yml'}
TEST_KEY = '6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI'   # Google's public test key: lets everyone through
subprocess.run([sys.executable, '_godaddy/htaccess.py'], check=True)
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
for n in sorted(os.listdir('.')):
    if n in SKIP: continue
    (shutil.copytree if os.path.isdir(n) else shutil.copy2)(n, os.path.join(OUT, n))
shutil.copy2('404.html', OUT + '/404.shtml')   # GoDaddy shows 404.shtml, whatever .htaccess says
syd_knowledge.make('_godaddy/knowledge.php')   # Ask Syd's rules and site text. Commit it: deploy.sh copies it to syd/
shutil.copy2('_godaddy/knowledge.php', OUT + '/syd/knowledge.php')
shutil.make_archive(OUT, 'zip', OUT)
print(sum(len(f) for _, _, f in os.walk(OUT)), 'files,', round(os.path.getsize(OUT + '.zip') / 1e6, 1), 'MB zipped')
if any(TEST_KEY in open(f'{OUT}/{p}/index.html', encoding='utf-8').read() for p in ('contact', 'health-check')):
    print('WARNING: the forms still use Google\'s TEST reCAPTCHA key. Fine for testing, never for launch.')
