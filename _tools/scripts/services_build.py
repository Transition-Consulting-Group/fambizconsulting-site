"""Rebuild the six service pages from one template (run from the repo root)."""
import os, re, html

R = "&#8217;"  # right single quote
L, RQ = "&#8220;", "&#8221;"

SERVICES = [
  dict(slug="communication", name="Strengthening Family Communication",
       tile="Clearer conversations about the business, before problems harden.",
       h1="Clearer conversations, before problems harden.",
       lede=f"Sometimes even the simplest conversation is hard in a family business. We help families build the skills, habits, and shared expectations that keep everyday business conversations clear, so small misunderstandings don{R}t grow into conflict.",
       q_h2="Most conflict starts as a conversation that never happened.",
       cards=[("In the family", ["Why does every business discussion turn into an old family argument?",
                                 "How do we talk about money and fairness without hurting each other?",
                                 "How do we keep family members outside the business informed?"]),
              ("In the business", ["Who decides what, and who just gets a say?",
                                   "How do we hold a family member accountable at work?",
                                   "How should family members be paid?"])],
       help=f"We help family members separate the emotion from the message, so they hear each other more clearly. As people learn to anticipate each other{R}s reactions, assumptions shrink and conversations become more reflective and respectful.",
       crosslink=("/services/conflict/", "Already in a disagreement? See Navigating Family Conflict"),
       features=[("Building communication skills", "Workshops and coaching that help people listen and deliver hard messages well."),
                 ("Separating family and business", "Getting clear on which conversations belong at the family table and which belong at work."),
                 ("Clarifying roles", "Defining roles, responsibilities, and compensation so fewer things are left to assumption."),
                 ("Agreeing on how to work together", "Family and business codes of conduct and accountability standards everyone helped write.")],
       quote=(f"{L}It is essential for any family in business together to learn how to distinguish between what is family and what is business. Transition Consulting Group helped us do just that; it has made our family time better and our business discussions more productive.{RQ}", "McKeel Hagerty", "CEO, Hagerty Insurance")),

  dict(slug="conflict", name="Navigating Family Conflict",
       tile="Learning to disagree without being disagreeable.",
       h1="Learning to disagree without being disagreeable.",
       lede=f"The goal isn{R}t to eliminate conflict. A certain amount is healthy when it comes from strongly held views. When a disagreement has become stuck or personal, we act as a neutral guide to help the family work through it and find a way forward.",
       q_h2="When a disagreement gets stuck, everyone needs a neutral voice.",
       cards=[("Between family members", ["My siblings and I disagree about where the company should go. What now?",
                                          "How do we get past an old hurt that keeps coming back?",
                                          f"Can we agree on how we{R}ll disagree?"]),
              ("Between family and business", [f"What happens when a family member isn{R}t performing?",
                                               "How do we settle a dispute between owners before it ends up in court?",
                                               "How do we keep a family disagreement from spilling into the company?"])],
       help=f"We start by listening to each person separately and confidentially, so we understand what{R}s underneath the argument. Then we bring people together, with a neutral facilitator, to work toward an agreement everyone can live with.",
       crosslink=("/services/communication/", "Want to prevent the next one? See Strengthening Family Communication"),
       features=[(f"Understanding what{R}s underneath", "Getting to the issues beneath the argument, and how family issues affect the business and the reverse."),
                 ("Confidential conversations", "One-on-one conversations with each person involved, so everyone can speak freely."),
                 ("Facilitated resolution", "Structured meetings that keep everyone at the table and focused on a way forward."),
                 ("A process for next time", "Agreed steps for raising and resolving disagreements before they escalate.")],
       quote=(f"{L}Transition Consulting Group has worked with our family for over fifteen years. They have earned the trust of my parents and all of my siblings. Our family unity today is due in a large part to the efforts of TCG. They have helped us separate family issues from business issues. I don{R}t believe we would be enjoying Thanksgiving dinner together without their efforts and I don{R}t believe we would be running a successful restaurant company today without their efforts.{RQ}", f"Austin O{R}Connor", "CEO and family member, Briar Group")),

  dict(slug="succession", name="Preparing for Succession",
       tile="Who leads next, who owns what, and when.",
       h1="Who leads next, who owns what, and when.",
       lede=f"Succession is harder than it used to be. Blended families, next-generation members who value quality of life, and owners who aren{R}t ready to let go all make the questions more complex. We help families answer them together.",
       q_h2="Ownership and leadership are two different handoffs.",
       cards=[("Succession of ownership", ["When should ownership pass to the next generation?",
                                           f"How do we balance the senior generation{R}s financial security with the next generation{R}s future?",
                                           f"What is fair when some children work in the business and some don{R}t?"]),
              ("Succession of leadership", ["Should the next leader come from the family?",
                                            "Can there be more than one leader?",
                                            "Does our successor need a leadership development plan?"])],
       help=f"We aren{R}t lawyers or accountants. We act as the family{R}s quarterback: clarifying goals, working through differences, and coordinating with your existing advisors on ownership transfer and estate planning, or assembling a team of attorneys, accountants, and insurance and investment advisors when you need one.",
       crosslink=None,
       features=[("Opening communication", "Getting the hard questions on the table, with every generation heard."),
                 ("Reconciling differences", "Bringing spouses and generations with different views to a shared plan."),
                 ("Ownership and estate planning", "Working alongside your attorneys and accountants so the family decisions and the legal plans line up."),
                 ("Planning for contingencies", "Preparing for the unexpected so the business and family are protected."),
                 ("Philanthropy and family office", "Strategic giving and family office structures that serve the family long term.")],
       casebook=("When a hope is not a promise", f"Tom, 67, hopes his son Sandy will take over one day, but doubts he is ready. Sandy, 36, joined the business 13 years ago believing it was promised to him. The first step is separating the hope from the promise, then agreeing on what the business needs and what Sandy{R}s path looks like."),
       quote=(f"{L}It has been a pleasure working with you on our family business transition plan. At first, I tried working with one of our business attorneys and our accountant. After several months, it became apparent that we needed a specialist. Fortunately, we were referred to you and our relationship worked out well. You have been responsive to and understanding of our goals. Your experience and personalities have worked well to facilitate dialogue relating to sensitive issues.{RQ}", "Larry Berman", "CEO, Berman Adjusters")),

  dict(slug="leadership", name="Developing Confident Leadership",
       tile="Clear paths in for the next generation, and leaders ready to take hold.",
       h1="Clear paths in, and leaders ready to take hold.",
       lede="Joining the family business should be a choice, not an assumption. We help families set clear expectations for who comes in, how they grow, and how leaders are chosen, so the next generation earns its place and everyone can see how.",
       q_h2="A clear path in is fairer to everyone.",
       cards=[("Entering the business", ["What should a family member need to join: education, outside experience, an open role?",
                                         "How do we talk about it when the answer is no?",
                                         "How should family members be evaluated and paid?"]),
              ("Developing leaders", ["Is our next leader ready, and how would we know?",
                                      "How do we compare candidates fairly, family and non-family?",
                                      "What does a development plan with real benchmarks look like?"])],
       help="Some leadership qualities are innate; others are learned over time. And leadership is situational: what works in one business may not work in another. We help families assess leadership objectively and build development plans with clear milestones.",
       crosslink=None,
       features=[("Entry and exit criteria", "Agreed rules for how family members join the business, and how they leave."),
                 ("Leadership assessment", f"Our Attributes of Leadership&#8482; assessment, developed with the late Harry Levinson, Ph.D., benchmarks leaders against what the business needs."),
                 ("Development and mentoring", "Career tracking, coaching, and mentoring for incoming leaders."),
                 ("Next-generation engagement", "Helping rising family members find their voice and their role, whether or not they work in the business.")],
       quote=(f"{L}This was an extremely positive experience! David is &#8216;The Great Facilitator of Communication&#8217; and truly understands all the challenging facets and personal dynamics of a family business. We highly recommend Transition Consulting Group to any business struggling with this daunting process of the transitioning of leadership to the next generation.{RQ}", "The Sullivan Family", "Founders, Arrow Fence")),

  dict(slug="governance", name="Building Effective Governance",
       tile="Family meetings, councils, boards, and a clear way to decide.",
       h1="Family meetings, councils, boards, and a clear way to decide.",
       lede="For many senior-generation owners, decision making was simple: you wanted to do something, and you did it. With another generation involved, more people have a say. Good governance, from a first family meeting to a formal board, gives them a clear way to have it.",
       q_h2="When more people have a say, you need a way to decide.",
       cards=[("Family meetings", [f"We{R}ve never had a family meeting. Where do we start?",
                                   "Who should be in the room: spouses, in-laws, the next generation?",
                                   "How do we make sure decisions actually happen afterward?"]),
              ("Boards and councils", ["Should we have a board of directors, a board of advisors, or both?",
                                       "How many family members should serve on our board? What about outsiders?",
                                       "Do we need a family council, and what would it do?"])],
       help="We help families understand the different roles of family members, owners, and directors, choose the structures that fit, and put them to work. For many families it starts with a well-run family meeting or retreat, which we design and facilitate, from a first conversation around the table to multi-generational gatherings.",
       crosslink=None,
       features=[("Family meetings and retreats", "Designing and facilitating meetings where every voice is heard and hard topics can be raised safely."),
                 ("Family councils", "A place for the family to talk about its history, values, and commitment to the business, separate from running it."),
                 ("Choosing the right structure", "The difference between boards of directors and advisory boards, and what each would mean for your family."),
                 ("Building boards", "Creating, recruiting, orienting, and evaluating boards."),
                 ("Follow-through", "Clear next steps after every meeting, and support as the family puts them into practice.")],
       quote=(f"{L}Once we realized that all the shareholders were not quite &#8216;on the same page,&#8217; we felt we needed help in conducting family meetings to reach consensus. Transition Consulting Group was able to assist us with some of the more sensitive issues on a very discreet basis. With their help, we established a three-generation Family Council which allowed us to openly discuss the family{R}s history, culture, and the values of a legacy brand as well as the next generation{R}s commitment to our family business. They helped us to move forward in a positive way with a clearer sense of direction.{RQ}", "Craigie Zildjian", "President and CEO, Zildjian Company")),

  dict(slug="strategy", name="Aligning on Strategy",
       tile="A direction for the business the whole family can get behind.",
       h1="Growing the business the family wants to own.",
       lede="A family business has to answer two questions at once: where the business should go, and what the family wants from it. We help families agree on a direction, then build the plan to get there together.",
       q_h2="A plan only works if the family is behind it.",
       cards=[("Direction", ["Where should the business be in ten years, and who will be leading it?",
                             "Should we grow, diversify, acquire, or stay focused on what we do best?",
                             "How do we decide whether to back a new venture a family member brings forward?"]),
              ("Alignment", ["What does the family want from the business: income, growth, legacy, or all three?",
                             "How much should we reinvest, and how much should go to the owners?",
                             f"How do we keep family members who aren{R}t in the business connected to its future?"])],
       help="We start by helping the family put its own goals into words. Then we work with owners and leaders to turn those goals into a strategy for the business, with clear priorities, responsibilities, and a way to check progress.",
       crosslink=None,
       features=[("Shared vision and values", f"Helping the family agree on what it wants the business to be, and what it will and won{R}t do to get there."),
                 ("Strategic planning", "Facilitated planning sessions that bring owners, family leaders, and key non-family executives to one plan."),
                 ("Growth and new ventures", "Thinking through expansion, diversification, acquisitions, and next-generation ideas with the whole family in view."),
                 ("Owner alignment", "Balancing reinvestment with what owners need from the business, so the plan works for the family as well as the company.")],
       quote=None),
]

def tile(s):
    return f'<a class="tile" href="/services/{s["slug"]}/"><span class="tile__title">{s["name"]}</span><span class="tile__text">{s["tile"]}</span></a>'

def tiles(exclude=None, cls="tiles"):
    return f'<div class="{cls}">' + "".join(tile(s) for s in SERVICES if s["slug"] != exclude) + "</div>"

def main(s):
    out = [f'''<main id="main">
<section class="page-hero bg-navy">
<div class="wrap">
<p class="kicker breadcrumb"><a href="/services/">Services</a> / {s["name"]}</p>
<h1 class="h1">{s["h1"]}</h1>
<p class="lede">{s["lede"]}</p>
<div><a class="btn btn--light" href="/contact/">Schedule a conversation</a></div>
</div>
</section>''']
    cards = "".join(f'<div class="card"><h3 class="h3" style="font-size:24px">{t}</h3><ul class="qlist">' + "".join(f"<li>{q}</li>" for q in qs) + "</ul></div>" for t, qs in s["cards"])
    out.append(f'''<section class="section">
<div class="wrap">
<div class="stack" style="margin-bottom:48px"><p class="kicker">Questions families ask us</p><h2 class="h2">{s["q_h2"]}</h2></div>
<div class="card-pair">{cards}</div>
</div>
</section>''')
    feats = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in s["features"])
    cross = f'<p><a class="text-link" href="{s["crosslink"][0]}">{s["crosslink"][1]}</a></p>' if s.get("crosslink") else ""
    out.append(f'''<section class="section bg-mist">
<div class="wrap split">
<div class="stack"><h2 class="h2">How we help</h2><p class="muted" style="font-size:17px;line-height:1.7">{s["help"]}</p>{cross}</div>
<dl class="features" style="margin:0">{feats}</dl>
</div>
</section>''')
    shaded = True  # last section was bg-mist
    if s.get("casebook"):
        t, body = s["casebook"]
        out.append(f'''<section class="section">
<div class="wrap split">
<div class="stack"><p class="kicker">From our casebook</p><h2 class="h2">{t}</h2></div>
<div class="prose"><p>{body}</p></div>
</div>
</section>''')
        shaded = False
    if s.get("quote"):
        q, who, role = s["quote"]
        bg = "section" if shaded else "section bg-mist"
        out.append(f'<section class="{bg}"><div class="wrap"><figure class="quote quote--lead"><blockquote>{q}</blockquote><figcaption><strong>{who}</strong>{role}</figcaption></figure></div></section>')
        shaded = not shaded
    tight_bg = "section--tight bg-mist" if not shaded else "section--tight"
    out.append(f'''<section class="{tight_bg}">
<div class="wrap">
<p class="kicker" style="margin-bottom:24px">Other ways we help</p>
{tiles(exclude=s["slug"])}
</div>
</section>''')
    out.append('''<section class="closing bg-deep">
<div class="wrap">
<h2>Start with a conversation.</h2>
<p>A confidential first call with David or Adam. No commitment, just a clearer view of what your family is facing.</p>
<div class="btn-row"><a class="btn btn--light" href="/contact/">Schedule a conversation</a></div>
</div>
</section>
</main>''')
    return "\n".join(out)

def plain(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t))

def meta_desc(s):
    d = f'{s["name"]}: {s["lede"]}'
    if len(plain(d)) > 160:
        cut = d[:200]
        cut = cut[:cut.rfind(" ")]
        d = cut.rstrip(",;:") + "&#8230;"
    return d

template = open("services/strategic-development/index.html").read()
for s in SERVICES:
    page = re.sub(r'<main id="main">.*?</main>', lambda m: main(s), template, flags=re.S)
    page = re.sub(r"<title>.*?</title>", f'<title>{s["name"]} | Transition Consulting Group</title>', page)
    page = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + f'{s["name"]} | Transition Consulting Group"', page)
    page = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*"', lambda m: m.group(1) + meta_desc(s) + '"', page)
    url = f'https://fambizconsulting.com/services/{s["slug"]}/'
    page = re.sub(r'(<link rel="canonical" href=")[^"]*"', lambda m: m.group(1) + url + '"', page)
    page = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m.group(1) + url + '"', page)
    os.makedirs(f'services/{s["slug"]}', exist_ok=True)
    open(f'services/{s["slug"]}/index.html', "w").write(page)

# home and services grids
for f in ("index.html", "services/index.html"):
    p = open(f).read()
    p, n = re.subn(r'<div class="tiles tiles--3x2">.*?</div>(?=\n)', lambda m: tiles(cls="tiles tiles--3x2"), p, count=1, flags=re.S)
    assert n == 1, f
    open(f, "w").write(p)
print("built", [s["slug"] for s in SERVICES])
