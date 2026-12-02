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

## Pages

Home, Services, five practice areas under `/services/`, How We Work, The Peer Alliance, Our Story (`/about/`), Team, Clients & Testimonials, Insights, Podcast, The Book, Speaking & Media, Health Check, Contact, and a thank-you page after the form.

## Forms

The contact form (`inquiry`) and email signups (`newsletter`) use Netlify Forms. In Netlify: Project configuration → Notifications → Form submission notifications → add an email notification for David@FamBizConsulting.com and one for Adam@FamBizConsulting.com.

When the beehiiv newsletter is set up, the `newsletter` forms on `/insights/` and `/podcast/` get swapped for beehiiv's signup embed.

## Still to add before launch

Each of these shows as a dashed "To add before launch" box on the page, so nothing slips through:

- Health Check: TCG's SurveyMonkey link (`/health-check/`)
- Peer Alliance member videos (`/peer-alliance/`)
- First monthly insight and the best 20–30 archive articles (`/insights/`)
- 2–3 anonymized case stories (`/about/clients/`)
- Press highlights and best videos (`/speaking-media/`)
- Book endorsements (`/book/`)

## Launch checklist

1. Back up the WordPress site at GoDaddy.
2. In Netlify, add the custom domain fambizconsulting.com (and www).
3. At GoDaddy, change only the website DNS records (the `A` record for `@` and the `CNAME` for `www`) to the values Netlify gives you. Do not touch the `MX`, `TXT` or other email records.
4. Check that email still arrives, then test a few old addresses to confirm the redirects.
5. Keep the GoDaddy hosting plan until everything has run cleanly for a few weeks.
