# GoDaddy version of the site (branch `godaddy`)

Not part of the public website and never uploaded. Built December 28, 2026; not on GoDaddy yet.
The pages are the same as `site-edits`. Only what Netlify used to do is different:

| Piece | File |
|---|---|
| Receives, checks, scores, and emails both forms (saves nothing) | `forms/send.php` |
| Sends forms without leaving the page, so answers aren't lost on an error | `assets/js/forms.js` |
| Private settings: recipient, sender, reCAPTCHA secret | `tcg-config.php`, kept above the public folder on GoDaddy (sample here) |
| Redirects, 404 page, security headers | `.htaccess`, generated from `_redirects` by `htaccess.py` |
| Upload package | `build.py` (folder and zip in `/home/claude/out/`) |
| Tests, with a local Apache/PHP server and a fake mailbox | `test.py` (as root, from the repo root) |

## Keeping it current
Edit copy on `site-edits`, then merge `site-edits` into `godaddy`. Run `test.py` afterwards. It fails if a Health Check statement no longer matches the one in `forms/send.php`. After changing `_redirects`, run `htaccess.py`.

## Putting it on GoDaddy
1. On a private test address: upload the contents of `godaddy-site.zip`, including `.htaccess`, which file managers hide by default.
2. The account owner copies `tcg-config.sample.php` above the public folder as `tcg-config.php` and fills it in. The sender must be a real mailbox or alias on our domain, and the domain's single SPF record must allow GoDaddy's servers (merge, never add a second record).
3. Replace Google's test site key in `contact/index.html` and `health-check/index.html` with the real one. Its allowed domains must include the test address and fambizconsulting.com. `build.py` warns while the test key is in place.
4. Confirm PHP is 7.4 or later with curl and mbstring. Send real test submissions (ask first) and check the spam folder.
5. At launch, once https works on the domain, remove the `#` from the launch-step lines in `htaccess.py`, rebuild, and upload.

Ask Syd is hidden on every GoDaddy address. He needs a new `/api/ask-syd` there before he can be turned on.
