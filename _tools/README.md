# _tools: build scripts and source data for future Claude chats

This folder is **not part of the website**. `_redirects` returns a 404 for any `/_tools/` address, so visitors can't open these files. They're here so a new chat can rebuild or check pages the same way earlier chats did. Read `claude/website-edits-handoff.md` in the Website project first; it describes the site and Adam's rules.

## Getting started in a new chat
1. Clone the repo to `/home/claude/fambizconsulting-site` (the scripts use that path) and `git checkout site-edits`.
2. Run `bash _tools/setup.sh` once. It installs axe-core and the site's fonts (Fraunces and Inter from @fontsource) and creates `/home/claude/out/` for screenshots and PDFs.
3. For anything that loads pages, start a local server first and stop it afterwards:
   `(python3 -m http.server 8765 --directory /home/claude/fambizconsulting-site >/dev/null 2>&1 &)` … `pkill -f "http.server 8765"`
4. Run page builders **from the repo root** (`cd /home/claude/fambizconsulting-site`); they read and write paths relative to it.

## Safe to re-run (checked Dec 25, 2026: output matches the current pages exactly)
- **Articles pipeline.** To add or change an article, edit the source and rebuild:
  - `articles/md/<slug>.txt`: text extracted from the ten two-page PDFs in Adam's Drive folder "for website" (`articles/extract.py` did the extraction; the PDFs themselves stay in Drive).
  - `articles/clean.py`: turns those texts into `articles/articles.json` (titles, topics, subtitles, light wording edits Adam approved). Then run `articles/blog5.py` and `articles/blog3.py`, which add the eight articles taken from the old blog (their text is inside those files). Run all three in that order; together they reproduce `articles.json` exactly.
  - `scripts/articles_page.py`: builds `/articles/` and every `/articles/<slug>/` page from `articles.json`, using the Privacy page as the page shell (so the current header and footer carry over). Also holds the Share menu markup and script.
  - Block markers in article text: `<H>` heading, `<Q>` pull quote, `<FIGURE>` the communication rings graphic (drawn by `scripts/cycles_svg.py`). Articles can carry `byline` (default "Paul and David Karofsky").
- **Multi-Roles Model page:** `scripts/mrm_page.py` builds `/multi-roles-model/` from `mrm/geom.json` (oval and label geometry; `mrm/geom.py` made it). The home page band and the How We Work section hold copies of the graphic; update them by hand if the model page's graphic changes.
- **PDF exports:** `scripts/hc_pdf.py` (blank Family Business Health Check sample PDF) and `scripts/onepager_pdf.py` (Next-Gen Peer Group one-pager from `nextgen/onepager.html`; it still uses the Peer Alliance logo with the pillar icon). Both write to `/home/claude/out/`.

- **Search titles and structured data:** `scripts/seo.py` holds the Google titles, descriptions, and JSON-LD for every page, and edits only each page's `<head>`. Change that wording there, then run it. **Also run it after rebuilding articles or the Multi-Roles Model page.** `og:title` keeps the page's own name, which `syd_content.py` reads.
- **Ask Syd chatbot:** `scripts/syd_content.py` rebuilds `netlify/syd/content.mjs`, the site text Syd answers from. **Run it after any copy change**, or Syd will quote the old wording. Syd's rules are in `netlify/syd/prompt.mjs`, the live server script is `syd/ask.php` on the `godaddy` branch (`netlify/functions/ask-syd.mjs` was the preview's and is no longer used), and the chat window is `assets/js/ask-syd.js` (bump its `?v=` in every page when it changes; its `LIVE` flag is on only on `godaddy`).
- **Website Copy Editor:** `scripts/copy_editor.py OUT_DIR` reads the live site (`origin/godaddy`; run `git fetch` first) and writes one JSON file per page for the "Website Copy Editor" artifact. Run it after every publish and load the files into the artifact's database; the steps are in the website handoff. If a page's markup changes, check that its lines still come through.

## Checks
- `scripts/axe_all.py`: accessibility check (WCAG 2.1 AA) on every page; needs the local server; takes several minutes.
- `scripts/audit.py`: internal link check against the pages and `_redirects`.
- `scripts/measure.py`, `scripts/menu_check.py`: header and menu measurements with the real fonts (the menu must stay on one line down to 1091px wide).
- `scripts/share_test.py`: tests the article Share menu and prints an article to PDF.

## Reference only: do not re-run
These built pages that have been edited by hand since. Re-running them would undo later changes, and some no longer run at all. Read them to see how something was made, then edit the HTML directly.
- `scripts/wheel_build.py` (service wheel), `scripts/sliders.py` and `scripts/hc_scoring.py` (Health Check sliders and scoring), `scripts/healthcheck.py` (the original Health Check form), `scripts/resources.py` (Resources page), `scripts/privacy.py` (Privacy page), `scripts/clients_mockup.py` (Clients & Testimonials layout), `scripts/services_build.py` and `scripts/services_full.py` (service pages), `scripts/og.py` (share image), `scripts/headshots.py`, `scripts/headshots_color.py`, `scripts/texture.py` (headshot cropping and color matching; source photos aren't stored here).
