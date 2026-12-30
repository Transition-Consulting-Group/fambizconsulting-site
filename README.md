# fambizconsulting.com

The website for Transition Consulting Group, live at https://fambizconsulting.com and hosted at GoDaddy. Plain HTML and CSS, no build step.

## How edits are published

**Anything pushed to the `godaddy` branch goes live within about a minute.** https://fambizconsulting.com/version.txt shows the version that is live.

1. Edit on the `site-edits` branch. After any copy change, run `python3 _tools/scripts/syd_content.py` so Ask Syd has the new wording.
2. Merge `site-edits` into `godaddy` and run `python3 _godaddy/test.py`. Every check must pass.
3. Push both branches, then check the change on the live site.
4. To undo a change, push a revert. Never force-push.

Don't edit the `main` branch. It is a copy of the live site from December 29, 2026, and nothing is published from it.

## Where things are

| What | Where |
|---|---|
| Pages | Each page is an `index.html` in its own folder, so `/about/team/index.html` is fambizconsulting.com/about/team/ |
| Look and feel (colors, fonts, spacing) | `assets/css/site.css` |
| Logo mark | `assets/img/tcg-mark.svg` (header) and `assets/img/tcg-mark-reverse.svg` (footer) |
| Photos | `assets/img/` |
| Old-address redirects | `_redirects`. After changing it, run `_godaddy/htaccess.py` on `godaddy` |
| Forms, server settings, publishing, and tests | `godaddy` branch; start with `_godaddy/README.md` |
| Ask Syd's rules and site text | `netlify/syd/` |
| Build scripts and page checks | `_tools/`; start with `_tools/README.md` |

The header and footer are repeated on every page, so change them on every page together.

The site was previewed on Netlify until launch on December 29, 2026. Netlify is no longer used, but keep the `netlify/` folder and `_redirects`: the live site is built from them.

## Private information

This repository is public. Never add passwords, keys, prices that aren't on the site, or client information. Keys live only in a private settings file on GoDaddy.

The site's style rules, current status, and open questions are in the Claude project doc `claude/website-edits-handoff.md`.
