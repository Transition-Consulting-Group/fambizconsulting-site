# GoDaddy version of the site (branch `godaddy`)

Not part of the public website and never uploaded. Built December 28, 2026. Test address: new.fambizconsulting.com (hidden from search engines).
The pages are the same as `site-edits`. Only what Netlify used to do is different:

| Piece | File |
|---|---|
| Receives, checks, scores, and emails both forms (saves nothing) | `forms/send.php` |
| Sends forms without leaving the page, so answers aren't lost on an error | `assets/js/forms.js` |
| Ask Syd's answers: sends questions to Claude, saves nothing | `syd/ask.php`, reached at `/api/ask-syd`; `syd_knowledge.py` packs his rules and the site text from `netlify/syd/` at build time |
| Private settings: recipient, sender, reCAPTCHA secret, Claude key | `tcg-config.php`, kept above the public folder on GoDaddy (sample here) |
| Redirects, 404 page, security headers | `.htaccess`, generated from `_redirects` by `htaccess.py` |
| Upload package | `build.py` (folder and zip in `/home/claude/out/`) |
| Tests, with a local Apache/PHP server and a fake mailbox | `test.py` (as root, from the repo root) |

## Keeping it current
Edit copy on `site-edits`, then merge `site-edits` into `godaddy`. Run `test.py` afterwards. It fails if a Health Check statement no longer matches the one in `forms/send.php`. After changing `_redirects`, run `htaccess.py`. After any copy change, run `_tools/scripts/syd_content.py`, or Syd quotes the old wording (`test.py` checks this).
Syd's rules live only in `netlify/syd/prompt.mjs`, so the preview and GoDaddy always match.

## Putting it on GoDaddy
1. In cPanel > Git Version Control, the repo is cloned to `repositories/fambizconsulting-site` with the `godaddy` branch checked out. **A cron job runs `auto_publish.sh` every minute, so anything pushed to `godaddy` goes live within about a minute: run `test.py` before pushing.** https://fambizconsulting.com/version.txt shows the commit that is live. Log: `~/tcg-publish.log` (updates and errors only). To undo a change, push a revert; never force-push. By hand: Update from Remote, then Deploy HEAD Commit. `.cpanel.yml` runs `deploy.sh`, which copies the public files to `public_html`. Run `test.py` and commit first, so `_godaddy/knowledge.php` (Syd's site text) is current. Fallback: upload the contents of `godaddy-site.zip`.
2. The account owner copies `tcg-config.sample.php` above the public folder as `tcg-config.php` and fills it in. The sender must be a real mailbox or alias on our domain, and the domain's single SPF record must allow GoDaddy's servers (merge, never add a second record).
3. The real reCAPTCHA site key is in `contact/index.html` and `health-check/index.html` (Dec 29). It is allowed on fambizconsulting.com and its subdomains; a test address on any other domain must be added to the key in Google first. `build.py` warns if Google's test key comes back.
4. Confirm PHP is 7.4 or later with curl and mbstring. Send real test submissions (ask first) and check the spam folder.
5. The http and www redirects in `htaccess.py` have been on since launch (December 29, 2026). If a proxy or firewall is ever put in front of the site, check first that it passes the visitor's IP and `HTTPS`, or pages may redirect forever and visitors will share one rate limit.

## Turning Ask Syd on
On since launch, December 29, 2026. How it was done:
1. Adam makes a GoDaddy key in Claude Console (linked to a service account, no expiration) and puts it in `tcg-config.php` as `claude_key`.
2. Open the test address with `?syd=test` at the end: the button appears in that tab only. Ask him several questions.
3. `LIVE = true` in `assets/js/ask-syd.js`. After changing that file, raise its `?v=` in every page, commit, and deploy.
To stop his answers at once, empty `claude_key`; visitors then see David's and Adam's contact details. If he can't answer, the reason (wrong key, no credit left) is in the site's PHP error log.
Limits in `syd/ask.php`: 10 questions a minute per visitor, 200 a day in total (`syd_daily_limit` in the settings file), 30 per conversation.
