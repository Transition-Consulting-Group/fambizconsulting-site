# fambizconsulting.com

The website for Transition Consulting Group. Plain HTML and CSS, no build step. Netlify publishes this folder exactly as it is.

## Where things are

| What | Where |
|---|---|
| Pages | Each page is an `index.html` in its own folder, so `/about/team/index.html` is fambizconsulting.com/about/team/ |
| Look and feel (colors, fonts, spacing) | `assets/css/site.css` |
| Logo mark | `assets/img/tcg-mark.svg` (header) and `assets/img/tcg-mark-reverse.svg` (footer): the four-swirl mark, logo option G. Replace these two files to change the logo everywhere. |
| Photos | `assets/img/` |
| Old-URL redirects | `_redirects` |
| Netlify settings | `netlify.toml` |

The header and footer are repeated on every page. When you change one (a new phone number, a new menu item), ask Claude to change it on every page.

## Site rules

Decisions that every edit should keep to:

- Transition Consulting Group is presented as a standalone firm. Never mention FBCG.
- Logo: the four-swirl mark with "Transition Consulting Group" in Fraunces and the slogan "A family business working with family businesses" (logo option G, chosen December 1, 2026).
- Services are never numbered: consulting isn't a sequence of steps.
- Contact details show cities only (Framingham, MA and Santa Barbara, CA), never street addresses.
- Team order: David, Adam, then Paul (founder).
- Peer Alliance pricing is public: $1,500 one-time commitment fee plus $6,800 a year.
- Only name clients who were named on the old site.
- Use the Oxford comma in lists of three or more ("succession, ownership, and estate planning"), including service names. Leave client testimonials exactly as the client wrote them.

## How edits are published

Netlify's Free plan charges credits for every publish to `main` (15 credits each), while previews are free. So:

- Edits go to the `site-edits` branch. Review them at https://site-edits--fambizconsulting-site.netlify.app (sign in to Netlify to view).
- When a batch is approved, merge `site-edits` into `main` to publish it in one deploy.
- Don't push small edits straight to `main`.

## Pages

Home, Services, five practice areas under `/services/`, How We Work, The Peer Alliance, Our Story (`/about/`), Team, Clients & Testimonials, The Book, Speaking & Media, Contact, and a thank-you page after the form.

## Forms

The contact form (`inquiry`) uses Netlify Forms. Form detection is on, and submissions are emailed to David@FamBizConsulting.com and Adam@FamBizConsulting.com (set at https://app.netlify.com/projects/fambizconsulting-site/forms → Submission notifications).


## On hold (add back later)

These were taken out on December 1, 2026 until their content is ready. Git history has the earlier versions, so Claude can restore them: ask for the version before the commit "Take unfinished pages and sections off the site" (and, for the podcast, "Take the podcast and newsletter signup off the site").

- Insights page (`/insights/`): monthly insight and archive articles. Also removed: the Insights menu item, the footer "Monthly insights" column and the Insights panel on the home page.
- Health Check page (`/health-check/`): needs TCG's own SurveyMonkey link. Also removed: the footer link and the "Take the Health Check" buttons.
- Peer Alliance member videos (`/peergroups/`)
- Case stories (`/about/clients/`)
- Press highlights and videos (`/speaking-media/`)
- Book endorsements (`/book/`)
- Podcast page (`/podcast/`) and its "Notify me" email signup (the `newsletter` form), plus the Podcast footer link and home-page panel. Newsletter not set up yet (plan: beehiiv).

Until then, `/insights/`, `/health-check/` and `/podcast/` (and the old blog addresses) send visitors to the home page with temporary (302) redirects in `_redirects`. When the pages come back, delete those lines and point the old blog addresses at `/insights/` again.

## Launch checklist

1. Back up the WordPress site at GoDaddy.
2. In Netlify, add the custom domain fambizconsulting.com (and www).
3. At GoDaddy, change only the website DNS records (the `A` record for `@` and the `CNAME` for `www`) to the values Netlify gives you. Do not touch the `MX`, `TXT` or other email records.
4. Check that email still arrives, then test a few old addresses to confirm the redirects.
5. Keep the GoDaddy hosting plan until everything has run cleanly for a few weeks.

## Build scripts
The `_tools/` folder holds the scripts and source data earlier Claude chats used to build and check pages (articles, the Multi-Roles Model page, PDF exports, accessibility checks). It is not served on the site (`_redirects` returns 404). See `_tools/README.md`.
