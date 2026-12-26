"""Build /health-check/ (Netlify form 'health-check') and /health-check/thanks/ from the contact page template.
Questions copied from the SurveyMonkey 'Family Business Health Check 5 Questions' survey (id 421572903)."""
import os, re, html

A = "&#8217;"
SCALE = ["Strongly Disagree", "Disagree", "Neither Disagree nor Agree", "Agree", "Strongly Agree", "Not Applicable"]

BACKGROUND = [
    ("generation_business", "In what generation is your family business?", ["1–2", "3–5", "6+"]),
    ("generation_you", "What generation are you in your family business?", ["1", "2", "3", "4", "5", "Other"]),
    ("family_working", "How many family members are working in your business?", ["1–2", "3–5", "6+"]),
    ("family_owners", "How many family members have an ownership stake in your business?", ["1–2", "3–5", "6–10", "11+"]),
    ("employees", "How many employees work in the business?", ["1–10", "11–25", "26–100", "101–250", "251–500", "501+"]),
]

AREAS = [
    ("family", "Family", [
        "The quality of communication among family members is good.",
        "We constructively manage disagreements and conflicts.",
        "We have a shared set of values that guide how the family relates to the business.",
        "We have a clear family business policy, including entry criteria and compensation.",
        "The family is aligned on the long-term direction and purpose of the business.",
    ]),
    ("business", "Business", [
        "The management team is aligned on the future direction of the business.",
        "The business has a formally documented and communicated strategic plan.",
        "The future of leadership is clear, including who will lead, when the transition will occur, and how it will occur.",
        "The next generation has, or is developing, the capabilities and leadership skills needed to run the business.",
        f"The senior generation is emotionally and practically ready to &#8220;let go&#8221; of day-to-day control.",
    ]),
    ("ownership", "Ownership", [
        "Ownership and management are aligned on the vision and future direction of the business.",
        "Owners have a clear understanding of their rights, roles, responsibilities, and decision-making ability.",
        "The ownership group has clearly communicated its expectations around growth, risk, profitability, and liquidity for the business.",
        "There is an appropriate level of transparency between the business and the ownership group (financials, performance, and risk).",
        "The future of ownership is clear, including who will own it, in what proportions, how it will be passed, and over what time frame.",
    ]),
    ("governance", "Governance", [
        "We have a formal governance process in place, including a Board of Advisors or Board of Directors.",
        "We have a fiduciary Board of Directors, including outside, independent members.",
        "Decision making is clear and appropriately communicated among ownership, the Board, and management.",
        "We have clearly defined roles and responsibilities for the Board.",
        "We have clear criteria for Board membership (skills, experience, independence, and family representation).",
    ]),
]

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", html.unescape(t).lower()).strip("-")

def choice_group(name, legend, options, cls="opts"):
    opts = "".join(
        f'<label class="opt"><input type="radio" name="{name}" value="{html.escape(html.unescape(o), quote=True)}"><span>{o}</span></label>'
        for o in options)
    return f'<fieldset class="choice"><legend>{legend}</legend><div class="{cls}">{opts}</div></fieldset>'

def form_html():
    parts = ['<form class="form hc-form" name="health-check" method="POST" action="/health-check/thanks/" data-netlify="true" netlify-honeypot="bot-field">',
             '<input type="hidden" name="form-name" value="health-check">',
             '<p class="hidden-field"><label>Leave this empty <input name="bot-field"></label></p>']
    # background
    parts.append('<div class="hc-part"><p class="kicker">Part 1 of 6</p><h2 class="h3 hc-part__title">About your family business</h2>')
    for name, q, opts in BACKGROUND:
        parts.append(choice_group(name, q, opts))
    parts.append(f'<div class="hc-other"><label for="generation_you_other">If you chose &#8220;Other,&#8221; please specify</label><input id="generation_you_other" name="generation_you_other"></div>')
    parts.append('</div>')
    # four areas
    for i, (key, title, statements) in enumerate(AREAS, start=2):
        parts.append(f'<div class="hc-part"><p class="kicker">Part {i} of 6</p><h2 class="h3 hc-part__title">{title}</h2>'
                     f'<p class="hint hc-part__intro">To what extent do you disagree or agree with each statement about <em>{title.lower()}</em> in your family business?</p>')
        for n, st in enumerate(statements, start=1):
            parts.append(choice_group(f"{key}_{n}", st, SCALE, cls="opts opts--scale"))
        parts.append('</div>')
    # finish
    parts.append('<div class="hc-part"><p class="kicker">Part 6 of 6</p><h2 class="h3 hc-part__title">About you</h2>')
    parts.append(f'<div><label for="anything_else">Is there anything more about your family business that you{A}d like to share? (optional)</label><textarea id="anything_else" name="anything_else"></textarea></div>')
    parts.append('<div class="row-2"><div><label for="name">Your name</label><input id="name" name="name" autocomplete="name" required></div>'
                 '<div><label for="company">Company</label><input id="company" name="company" autocomplete="organization" required></div></div>')
    parts.append('<div class="row-2"><div><label for="email">Email</label><input id="email" type="email" name="email" autocomplete="email" required></div>'
                 '<div><label for="phone">Phone (optional)</label><input id="phone" type="tel" name="phone" autocomplete="tel"></div></div>')
    parts.append(choice_group("follow_up", "Would you like us to contact you to follow up on your results?", ["Yes", "No"]))
    parts.append('<p class="hint">Your answers are confidential. They go only to David and Adam, and are used only to prepare for our conversation with you.</p>')
    parts.append('<button class="btn btn--solid" type="submit">Submit my Health Check</button>')
    parts.append('</div></form>')
    return "\n".join(parts)

MAIN = f'''<main id="main">
<section class="page-hero bg-navy">
<div class="wrap">
<p class="kicker">Family Business Health Check</p>
<h1 class="h1">How healthy is your family business?</h1>
<p class="lede">Just as you see your doctor for a regular check-up, your family business benefits from a periodic health exam. This free, 5-to-10-minute assessment looks at four key areas: family, business, ownership, and governance.</p>
</div>
</section>
<section class="section">
<div class="wrap split">
<div class="stack"><h2 class="h2">What happens next</h2></div>
<dl class="features" style="margin:0">
<div><dt>Practical insights</dt><dd>David and Adam review your answers and share where your family business is strong and where it may need attention, so you can prioritize next steps.</dd></div>
<div><dt>A complimentary 30-minute call</dt><dd>We{A}ll invite you to a call to go over your results together and focus on the areas that matter most to you. No obligation.</dd></div>
<div><dt>Strictly confidential</dt><dd>Your answers are used only to prepare your results and our conversation. Candid answers give you the most useful picture.</dd></div>
</dl>
</div>
</section>
<section class="section bg-mist">
<div class="wrap hc-wrap">
{form_html()}
</div>
</section>
<section class="closing bg-deep">
<div class="wrap">
<h2>Rather just talk?</h2>
<p>A confidential first call with David or Adam. No commitment, just a clearer view of what your family is facing.</p>
<div class="btn-row"><a class="btn btn--light" href="/contact/">Schedule a conversation</a></div>
</div>
</section>
</main>'''

THANKS = f'''<main id="main">
<section class="page-hero bg-navy">
<div class="wrap">
<h1 class="h1">Thank you for completing the Health Check.</h1>
<p class="lede">David and Adam will review your answers and be in touch to set up your complimentary 30-minute call. If you{A}d like to talk sooner, call David at (617) 699-7899 or Adam at (508) 308-5591.</p>
<div><a class="btn btn--light" href="/services/">Explore how we help</a></div>
</div>
</section>
</main>'''

def page(main, title, desc, url, canonical_noindex=False):
    t = open("contact/index.html").read()
    t = re.sub(r'<main id="main">.*?</main>', lambda m: main, t, flags=re.S)
    t = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", t)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + title + '"', t)
    t = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*"', lambda m: m.group(1) + desc + '"', t)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*"', lambda m: m.group(1) + url + '"', t)
    t = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m.group(1) + url + '"', t)
    t = t.replace('<a href="/contact/" aria-current="page">', '<a href="/contact/">')
    if canonical_noindex:
        t = t.replace("</title>", '</title>\n<meta name="robots" content="noindex">', 1)
    return t

os.makedirs("health-check/thanks", exist_ok=True)
open("health-check/index.html", "w").write(page(MAIN, "Family Business Health Check | Transition Consulting Group",
    "A free, 5-to-10-minute Family Business Health Check covering family, business, ownership, and governance, with a complimentary 30-minute call to review your results.",
    "https://fambizconsulting.com/health-check/"))
open("health-check/thanks/index.html", "w").write(page(THANKS, "Thank you | Transition Consulting Group",
    "Thank you for completing the Family Business Health Check.", "https://fambizconsulting.com/health-check/thanks/", True))
print("built")
