# GoDaddy version of the site (branch `godaddy`)

Not part of the public website and never uploaded. Built December 28, 2026; not on GoDaddy yet.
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
1. On a private test address: upload the contents of `godaddy-site.zip`, including `.htaccess`, which file managers hide by default.
2. The account owner copies `tcg-config.sample.php` above the public folder as `tcg-config.php` and fills it in. The sender must be a real mailbox or alias on our domain, and the domain's single SPF record must allow GoDaddy's servers (merge, never add a second record).
3. Replace Google's test site key in `contact/index.html` and `health-check/index.html` with the real one. Its allowed domains must include the test address and fambizconsulting.com. `build.py` warns while the test key is in place.
4. Confirm PHP is 7.4 or later with curl and mbstring. Send real test submissions (ask first) and check the spam folder.
5. At launch, once https works on the domain, remove the `#` from the launch-step lines in `htaccess.py`, rebuild, and upload.

## Turning Ask Syd on
He is hidden on every GoDaddy address until these are done:
1. Adam makes a GoDaddy key in Claude Console (linked to a service account, no expiration) and puts it in `tcg-config.php` as `claude_key`.
2. Open the test address with `?syd=test` at the end: the button appears in that tab only. Ask him several questions.
3. Set `LIVE = true` in `assets/js/ask-syd.js`, raise its `?v=` in every page, rebuild, and upload.
To stop his answers at once, empty `claude_key`; visitors then see David's and Adam's contact details. If he can't answer, the reason (wrong key, no credit left) is in the site's PHP error log.
Limits in `syd/ask.php`: 10 questions a minute per visitor, 2,000 a day in total (`syd_daily_limit` in the settings file), 30 per conversation.
