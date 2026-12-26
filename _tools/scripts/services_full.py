"""Build the fuller service pages (Conflict-page template) for five services. Run from repo root."""
import re

A = "&#8217;"   # apostrophe
LQ, RQ = "&#8220;", "&#8221;"

def esc(t):
    return t.replace("'", A)

PAGES = {
"communication": dict(
  name="Strengthening Family Communication",
  h1="Clearer conversations, before problems harden.",
  lede="Sometimes even the simplest conversation is hard in a family business. We help families build the skills, habits, and shared expectations that keep everyday business conversations clear, so small misunderstandings don't grow into conflict.",
  why_h2="Most family business problems start as conversations that never happened.",
  why=["In a family business, the same people sit at the dinner table and the conference table. Old roles follow them to work: the oldest child is still the oldest child, even with a title. Things go unsaid to keep the peace, and assumptions fill the gaps.",
       "Over time, those gaps become the problem. Decisions get made in hallways instead of meetings, family members outside the business feel shut out, and a simple question about pay or performance turns into an old family argument. Good communication is the foundation for everything else a family business needs to do."],
  q_h2="Most conflict starts as a conversation that never happened.",
  cards=[("In the family", ["Why does every business discussion turn into an old family argument?",
                            "How do we talk about money and fairness without hurting each other?",
                            "How do we keep family members outside the business informed?"]),
         ("In the business", ["Who decides what, and who just gets a say?",
                              "How do we hold a family member accountable at work?",
                              "How should family members be paid?"])],
  help_intro="We've worked with hundreds of families on the way they talk to each other about the business. We help family members separate the emotion from the message, so they hear each other more clearly. As people learn to anticipate each other's reactions, assumptions shrink and conversations become more reflective and respectful.",
  crosslink=("/services/conflict/", "Already in a disagreement? See Navigating Family Conflict"),
  features=[("Communication workshops", "Hands-on sessions that help people listen well and deliver hard messages clearly, across generations."),
            ("Separating family and business", "Getting clear on which conversations belong at the family table and which belong at work."),
            ("Clarifying roles", "Defining roles, responsibilities, and compensation so fewer things are left to assumption."),
            ("Codes of conduct", "Family and business ground rules everyone helped write, from how meetings run to how email is used."),
            ("Team-building", "Shared experiences that help family members, and the non-family leaders who work with them, work as one team.")],
  work_h2="We start by listening, then build new habits together.",
  work_note="Most engagements run 12 to 18 months. Many families then move into sustainment: lighter, ongoing support as new habits take hold.",
  phases=[("Confidential conversations", "We meet one-on-one with each person involved to understand how communication works in the family today, and where it breaks down."),
          ("Sharing what we heard", "We bring the themes back to the family as a group, without attributing anything to any one person, along with our recommendations."),
          ("Workshops and facilitated meetings", "We build skills and practice them on real topics, so new ways of talking are tested on the issues that matter."),
          ("Sustainment", "We check in as the family puts its new habits to work, and help when an old pattern starts to return.")],
  have_h2="Better conversations, and the structure to keep having them.",
  have=["A shared picture of how the family communicates today, and what needs to change",
        "Communication skills every family member can use",
        "A family and business code of conduct",
        "Clear roles, responsibilities, and decision rights",
        "Agreed ways to keep family members outside the business informed",
        "Conversations that stay about the business, not old family history"],
  quote=(f"{LQ}It is essential for any family in business together to learn how to distinguish between what is family and what is business. Transition Consulting Group helped us do just that; it has made our family time better and our business discussions more productive.{RQ}", "McKeel Hagerty", "CEO, Hagerty Insurance"),
  faq=[("We get along. Do we still need this?", "Often that's the best time to start. Families that work on communication while relationships are good build habits that hold up when a hard decision arrives."),
       ("Who takes part?", "Everyone the conversation affects. That usually means family members in the business, and often spouses, the next generation, and family owners who don't work in the company."),
       ("Do non-family employees get involved?", "Sometimes. When non-family leaders work closely with the family, including them in workshops can help the whole leadership team communicate better."),
       ("How is this different from Navigating Family Conflict?", "This work builds skills and habits before problems harden. If a disagreement is already stuck or personal, start with Navigating Family Conflict; we often do both."),
       ("How long does it take?", "Most engagements run 12 to 18 months. Many families then continue with lighter, ongoing support.")],
  close_h2="Start the conversation.",
  close_p="A confidential first call with David or Adam. No commitment, just a clearer view of how your family talks about the business.",
),

"succession": dict(
  name="Preparing for Succession",
  h1="Who leads next, who owns what, and when.",
  lede="Succession is harder than it used to be. Blended families, next-generation members who value quality of life, and owners who aren't ready to let go all make the questions more complex. We help families answer them together.",
  why_h2="Succession is a process, not an event.",
  why=["Many families treat succession as a single day: the day the founder retires or the keys change hands. In reality it unfolds over years, and the families who start early have the most choices. Successors have time to grow, the senior generation has time to plan its next chapter, and hard questions get answered before a crisis forces them.",
       "Waiting has a cost. A sudden illness, an unclear promise, or a successor who was never really prepared can put both the business and the family at risk. A plan the whole family understands protects both."],
  q_h2="Ownership and leadership are two different handoffs.",
  cards=[("Succession of ownership", ["When should ownership pass to the next generation?",
                                      "How do we balance the senior generation's financial security with the next generation's future?",
                                      "What is fair when some children work in the business and some don't?"]),
         ("Succession of leadership", ["Should the next leader come from the family?",
                                       "Can there be more than one leader?",
                                       "Does our successor need a leadership development plan?"])],
  help_intro="We've guided hundreds of families through succession. We aren't lawyers or accountants. We act as the family's quarterback: clarifying goals, working through differences, and coordinating with your existing advisors on ownership transfer and estate planning, or assembling a team of attorneys, accountants, and insurance and investment advisors when you need one.",
  crosslink=("/services/leadership/", "Preparing a successor? See Developing Confident Leadership"),
  features=[("Opening communication", "Getting the hard questions on the table, with every generation heard."),
            ("Separating the two handoffs", "Planning ownership succession and leadership succession on their own timelines, so neither waits on the other."),
            ("Reconciling differences", "Bringing spouses and generations with different views to a shared plan."),
            ("The senior generation's next chapter", "Helping owners define a meaningful role after they step back, which makes letting go easier."),
            ("Ownership and estate planning", "Working alongside your attorneys and accountants so the family's decisions and the legal plans line up."),
            ("Planning for contingencies", "Preparing for the unexpected so the business and family are protected.")],
  work_h2="We help the family agree on a plan, then stay with it as the plan unfolds.",
  work_note="Most engagements run 12 to 18 months. Many families then move into sustainment: ongoing support as the transition itself plays out over the following years.",
  phases=[("Confidential conversations", "We meet one-on-one with the senior generation, potential successors, spouses, and owners, so we understand every hope and concern."),
          ("Sharing what we heard", "We bring the themes back to the family as a group, without attributing anything to any one person, along with our recommendations."),
          ("Facilitated planning meetings", "We guide the family through the decisions about leadership, ownership, timing, and the senior generation's role, and coordinate with your advisors."),
          ("Sustainment", "We stay involved through the transition, helping the family adjust the plan as people, the business, and circumstances change.")],
  have_h2="A succession plan the whole family understands.",
  have=["A written succession plan with a timeline",
        "Clear decisions on who leads next, and how they'll be prepared",
        "Agreement on how ownership will pass, coordinated with your estate plan",
        "A defined role for the senior generation after the handoff",
        "A contingency plan if something unexpected happens",
        "A family that knows the plan, and why it was chosen"],
  casebook=("When a hope is not a promise", "Tom, 67, hopes his son Sandy will take over one day, but doubts he is ready. Sandy, 36, joined the business 13 years ago believing it was promised to him. The first step is separating the hope from the promise, then agreeing on what the business needs and what Sandy's path looks like."),
  quote=(f"{LQ}It has been a pleasure working with you on our family business transition plan. At first, I tried working with one of our business attorneys and our accountant. After several months, it became apparent that we needed a specialist. Fortunately, we were referred to you and our relationship worked out well. You have been responsive to and understanding of our goals. Your experience and personalities have worked well to facilitate dialogue relating to sensitive issues.{RQ}", "Larry Berman", "CEO, Berman Adjusters"),
  faq=[("When should we start planning?", "Earlier than most families think. Starting years ahead gives successors time to grow and the senior generation time to plan, and it keeps the family's options open."),
       ("Do you replace our attorney or accountant?", "No. We help the family decide what it wants; your attorney, accountant, and financial advisors turn those decisions into documents. We coordinate with them, or help assemble a team if you need one."),
       ("What if no one in the next generation wants to lead?", "That's more common than people expect. Family ownership can continue with non-family leadership, and we help families weigh that option, along with others, openly."),
       ("What about family members who don't work in the business?", "They're part of the plan. Fairness for children inside and outside the business is one of the most important questions we help families answer."),
       ("How long does it take?", "Most engagements run 12 to 18 months. The transition itself often takes longer, and many families keep working with us as it unfolds.")],
  close_h2="Start planning the handoff.",
  close_p="A confidential first call with David or Adam. No commitment, just a clearer view of where your family stands on succession.",
),

"leadership": dict(
  name="Developing Confident Leadership",
  h1="Clear paths in, and leaders ready to take hold.",
  lede="Joining the family business should be a choice, not an assumption. We help families set clear expectations for who comes in, how they grow, and how leaders are chosen, so the next generation earns its place and everyone can see how.",
  why_h2="A family name opens the door. It doesn't make a leader.",
  why=["When the path into the business is unclear, everyone loses. Next-generation family members aren't sure what's expected of them, non-family employees wonder whether merit counts, and parents end up making decisions that feel personal instead of fair.",
       "Clear criteria and real development change that. Rising leaders know what they need to learn, the family can judge readiness honestly, and the people who take over are trusted because they've shown they're ready, not just because of their last name."],
  q_h2="A clear path in is fairer to everyone.",
  cards=[("Entering the business", ["What should a family member need to join: education, outside experience, an open role?",
                                    "How do we talk about it when the answer is no?",
                                    "How should family members be evaluated and paid?"]),
         ("Developing leaders", ["Is our next leader ready, and how would we know?",
                                 "How do we compare candidates fairly, family and non-family?",
                                 "What does a development plan with real benchmarks look like?"])],
  help_intro="We've worked with hundreds of families on preparing the next generation. Some leadership qualities are innate; others are learned over time. And leadership is situational: what works in one business may not work in another. We help families assess leadership objectively and build development plans with clear milestones.",
  crosslink=("/services/succession/", "Planning the handoff itself? See Preparing for Succession"),
  features=[("Entry and exit criteria", "Agreed rules for how family members join the business, and how they leave."),
            ("Leadership assessment", "Our Attributes of Leadership&#8482; assessment, developed with the late Harry Levinson, Ph.D., benchmarks leaders against what the business needs, so readiness is judged on evidence, not hope."),
            ("Development and mentoring", "Career tracking, coaching, and mentoring for incoming leaders."),
            ("Non-family executives", "Deciding when an outside leader is the right choice, and helping family and non-family leaders work well together."),
            ("Next-generation engagement", "Helping rising family members find their voice and their role, whether or not they work in the business, including what it means to be a responsible owner.")],
  work_h2="We assess where leaders are today, then build the path forward.",
  work_note="Most engagements run 12 to 18 months. Many families then move into sustainment: ongoing coaching and check-ins as leaders grow into new roles.",
  phases=[("Confidential conversations", "We meet one-on-one with the current leaders, rising family members, and others involved, to understand expectations on every side."),
          ("Assessment", "Where it helps, we use our Attributes of Leadership&#8482; assessment to benchmark leaders against what the business needs."),
          ("Criteria and development plans", "We facilitate the family's agreement on entry criteria, then build individual development plans with clear milestones."),
          ("Sustainment", "We stay involved with coaching and mentoring, and revisit plans as leaders take on more responsibility.")],
  have_h2="A clear path, and leaders the family can trust.",
  have=["A written family employment policy with entry and exit criteria",
        "An objective assessment of current and future leaders",
        "Individual development plans with milestones",
        "Fair, agreed approaches to evaluating and paying family members",
        "A plan for how family and non-family leaders work together",
        "Next-generation family members who know where they stand"],
  quote=(f"{LQ}This was an extremely positive experience! David is &#8216;The Great Facilitator of Communication&#8217; and truly understands all the challenging facets and personal dynamics of a family business. We highly recommend Transition Consulting Group to any business struggling with this daunting process of the transitioning of leadership to the next generation.{RQ}", "The Sullivan Family", "Founders, Arrow Fence"),
  faq=[("Should our children work somewhere else first?", "Often, yes. Outside experience builds confidence and credibility. We help families decide what to require, and how to talk about it, so it feels fair rather than like a hurdle."),
       ("What if a family member isn't ready, or isn't the right fit?", "We help the family have that conversation honestly and kindly, and find a role, inside or outside the business, that fits."),
       ("Do you work with non-family leaders too?", "Yes. Many family businesses depend on non-family executives, and we help family and non-family leaders build trust and work as one team."),
       ("What is the Attributes of Leadership assessment?", "A tool we developed with the late Harry Levinson, Ph.D., that benchmarks a leader against what your business actually needs. It gives the family an objective basis for decisions about readiness."),
       ("How long does it take?", "Most engagements run 12 to 18 months. Leadership development continues longer, and many families keep working with us as leaders grow.")],
  close_h2="Build the next generation of leaders.",
  close_p="A confidential first call with David or Adam. No commitment, just a clearer view of the path ahead for your next generation.",
),

"governance": dict(
  name="Building Effective Governance",
  h1="Family meetings, councils, boards, and a clear way to decide.",
  lede="For many senior-generation owners, decision making was simple: you wanted to do something, and you did it. With another generation involved, more people have a say. Good governance, from a first family meeting to a formal board, gives them a clear way to have it.",
  why_h2="Governance grows with the family.",
  why=["When a business has one owner, decisions are simple. As the family grows, with siblings, cousins, spouses, and owners who don't work in the business, informal ways of deciding stop working. People feel left out, decisions get second-guessed, and family matters spill into business meetings.",
       "Governance doesn't have to start with a board. For most families it starts with a well-run family meeting, grows into a family council, and adds an advisory board or board of directors when the business is ready. The right structure is the one that fits your family today, and can grow with it."],
  q_h2="When more people have a say, you need a way to decide.",
  cards=[("Family meetings", ["We've never had a family meeting. Where do we start?",
                             "Who should be in the room: spouses, in-laws, the next generation?",
                             "How do we make sure decisions actually happen afterward?"]),
         ("Boards and councils", ["Should we have a board of directors, a board of advisors, or both?",
                                  "How many family members should serve on our board? What about outsiders?",
                                  "Do we need a family council, and what would it do?"])],
  help_intro="We've helped hundreds of families put governance in place. We help families understand the different roles of family members, owners, and directors, choose the structures that fit, and put them to work. For many families it starts with a well-run family meeting or retreat, which we design and facilitate, from a first conversation around the table to multi-generational gatherings.",
  crosslink=None,
  features=[("Family meetings and retreats", "Designing and facilitating meetings where every voice is heard and hard topics can be raised safely."),
            ("Family councils", "A place for the family to talk about its history, values, and commitment to the business, separate from running it."),
            ("Family constitution", "A written agreement on the family's values, how decisions are made, and the policies that guide family members in the business."),
            ("Choosing the right board", "The difference between boards of directors and advisory boards, and what each would mean for your family."),
            ("Building boards", "Creating, recruiting, orienting, and evaluating boards, including independent directors.")],
  work_h2="We start where your family is, and build structure step by step.",
  work_note="Most engagements run 12 to 18 months. Many families then move into sustainment: we continue to facilitate family meetings and councils as they become routine.",
  phases=[("Confidential conversations", "We meet one-on-one with family members and owners to understand how decisions are made today, and what people want from governance."),
          ("Sharing what we heard", "We bring the themes back to the family as a group, without attributing anything to any one person, and recommend the structures that fit."),
          ("Facilitated meetings and design", "We facilitate the first family meetings, then help the family design and launch its council, policies, and board."),
          ("Sustainment", "We stay involved as the new structures settle in, facilitating meetings and adjusting as the family and business grow.")],
  have_h2="Structures that help the family make decisions together.",
  have=["Regular, well-run family meetings with clear agendas and follow-through",
        "A family council with a defined purpose and membership",
        "A family constitution or charter the family wrote together",
        "Clear decision rights for family members, owners, and directors",
        "A board structure that fits the business, with the right mix of family and independent members",
        "A plan for how governance will grow as the family does"],
  quote=(f"{LQ}Once we realized that all the shareholders were not quite &#8216;on the same page,&#8217; we felt we needed help in conducting family meetings to reach consensus. Transition Consulting Group was able to assist us with some of the more sensitive issues on a very discreet basis. With their help, we established a three-generation Family Council which allowed us to openly discuss the family{A}s history, culture, and the values of a legacy brand as well as the next generation{A}s commitment to our family business. They helped us to move forward in a positive way with a clearer sense of direction.{RQ}", "Craigie Zildjian", "President and CEO, Zildjian Company"),
  faq=[("We're a small family business. Do we need governance?", "Every family business has governance, even if it's informal. The question is whether it's working. For smaller families, a regular, well-run family meeting is often all that's needed to start."),
       ("What's the difference between a family council and a board?", "A board oversees the business. A family council is where the family talks about its values, its relationship with the business, and family matters, so they stay out of business meetings."),
       ("Who should come to family meetings?", "It depends on the purpose. Many families include spouses and the next generation for some topics and not others; we help you decide."),
       ("Will you run our meetings?", "We facilitate them, especially at the start, so every voice is heard. Over time we help the family build the skills to run its own meetings, and stay available when it helps to have a neutral guide."),
       ("How long does it take?", "Most engagements run 12 to 18 months. Many families keep working with us afterward to facilitate meetings and councils.")],
  close_h2="Find the structure that fits your family.",
  close_p="A confidential first call with David or Adam. No commitment, just a clearer view of how your family makes decisions today.",
),

"strategy": dict(
  name="Aligning on Strategy",
  h1="Growing the business the family wants to own.",
  lede="A family business has to answer two questions at once: where the business should go, and what the family wants from it. We help families agree on a direction, then build the plan to get there together.",
  why_h2="A plan only works if the family is behind it.",
  why=["In a family business, strategy isn't only a business decision. How much to reinvest, whether to grow or sell, and which risks to take all depend on what the family wants: income, growth, legacy, or all three. When owners disagree on those goals, even a good plan stalls.",
       "Conditions also change faster than they used to. A strategic plan should be cast in Jell-O, not in cement: firm enough to guide decisions, flexible enough to adjust. We call that strategic intent, a clear direction the family and the business keep working toward as circumstances change."],
  q_h2="Two questions every family business has to answer.",
  cards=[("Direction", ["Where should the business be in ten years, and who will be leading it?",
                        "Should we grow, diversify, acquire, or stay focused on what we do best?",
                        "How do we decide whether to back a new venture a family member brings forward?"]),
         ("Alignment", ["What does the family want from the business: income, growth, legacy, or all three?",
                        "How much should we reinvest, and how much should go to the owners?",
                        "Should we stay in business together at all?"])],
  help_intro="We've helped hundreds of families plan for the future of their business. We start by helping the family put its own goals into words. Then we work with owners and leaders to turn those goals into a strategy for the business, with clear priorities, responsibilities, and a way to check progress.",
  crosslink=("/services/governance/", "Need a way to make these decisions together? See Building Effective Governance"),
  features=[("Shared vision and values", "Helping the family agree on what it wants the business to be, and what it will and won't do to get there."),
            ("Owner alignment", "Reconciling different goals among owners, and balancing reinvestment with what owners need from the business."),
            ("Strategic planning", "Facilitated planning sessions that bring owners, family leaders, and key non-family executives to one plan, with short- and long-term goals."),
            ("Growth, acquisitions, and divestitures", "Thinking through expansion, diversification, buying or selling parts of the business, and next-generation ideas with the whole family in view."),
            ("Monitoring and adjusting", "Regular reviews so the plan keeps pace with the business, the market, and the family.")],
  work_h2="We start with what the family wants, then build the plan around it.",
  work_note="Most engagements run 12 to 18 months. Many families then move into sustainment: periodic planning reviews to keep the strategy current.",
  phases=[("Confidential conversations", "We meet one-on-one with owners, family leaders, and key executives to understand their goals for the business, and where they differ."),
          ("Sharing what we heard", "We bring the themes back as a group, without attributing anything to any one person, and show where the family agrees and where it doesn't."),
          ("Facilitated planning", "We guide the family and leadership team through choosing a direction, setting goals, and assigning responsibilities."),
          ("Sustainment", "We help monitor progress and lead regular reviews, so the plan adjusts as conditions change.")],
  have_h2="A direction the family agrees on, and a plan to pursue it.",
  have=["A shared statement of what the family wants from the business",
        "A strategic plan with short- and long-term goals",
        "Clear priorities, responsibilities, and measures of progress",
        "Agreement on reinvestment and distributions",
        "A way to evaluate growth opportunities, acquisitions, and new ventures",
        "A regular review so the plan stays current"],
  quote=None,
  faq=[("How is this different from ordinary strategic planning?", "Ordinary planning focuses on the business. In a family business, the owners' goals shape every strategic choice, so we start there and build the business plan around what the family wants."),
       ("Who takes part?", "Owners and family leaders, and often key non-family executives. Family owners who don't work in the business usually take part in setting goals, if not the detailed planning."),
       ("What if we're considering selling the business?", "We help the family think it through openly: what each owner wants, what continuing together would require, and what a sale would mean for the family. We work alongside your financial and legal advisors on the transaction itself."),
       ("Do you write the plan for us?", "We guide the process and help put it in writing, but the plan belongs to the family and its leaders. That's why it gets used."),
       ("How long does it take?", "Most engagements run 12 to 18 months. Many families then keep working with us on periodic reviews.")],
  close_h2="Agree on where you're headed.",
  close_p="A confidential first call with David or Adam. No commitment, just a clearer view of what your family wants from the business.",
),
}

def build_main(slug, p, other_tiles):
    secs = []
    secs.append(f'''<section class="page-hero bg-navy">
<div class="wrap">
<p class="kicker breadcrumb"><a href="/services/">Services</a> / {p["name"]}</p>
<h1 class="h1">{esc(p["h1"])}</h1>
<p class="lede">{esc(p["lede"])}</p>
<div><a class="btn btn--light" href="/contact/">Schedule a conversation</a></div>
</div>
</section>''')
    body = []  # (inner_html, class) pairs; backgrounds assigned by alternation
    why = "".join(f"<p>{esc(t)}</p>" for t in p["why"])
    body.append(("section", f'''<div class="wrap split">
<div class="stack"><p class="kicker">Why it matters</p><h2 class="h2">{esc(p["why_h2"])}</h2></div>
<div class="prose">{why}</div>
</div>'''))
    cards = "".join(f'<div class="card"><h3 class="h3" style="font-size:24px">{esc(t)}</h3><ul class="qlist">' + "".join(f"<li>{esc(q)}</li>" for q in qs) + "</ul></div>" for t, qs in p["cards"])
    body.append(("section", f'''<div class="wrap">
<div class="stack" style="margin-bottom:48px"><p class="kicker">Questions families ask us</p><h2 class="h2">{esc(p["q_h2"])}</h2></div>
<div class="card-pair">{cards}</div>
</div>'''))
    cross = f'<p><a class="text-link" href="{p["crosslink"][0]}">{esc(p["crosslink"][1])}</a></p>' if p.get("crosslink") else ""
    feats = "".join(f"<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>" for a, b in p["features"])
    body.append(("section", f'''<div class="wrap split">
<div class="stack"><h2 class="h2">How we help</h2><p class="muted" style="font-size:17px;line-height:1.7">{esc(p["help_intro"])}</p>{cross}</div>
<dl class="features" style="margin:0">{feats}</dl>
</div>'''))
    phases = "".join(f"<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>" for a, b in p["phases"])
    body.append(("section", f'''<div class="wrap split">
<div class="stack"><p class="kicker">What working together looks like</p><h2 class="h2">{esc(p["work_h2"])}</h2><p class="muted" style="font-size:17px;line-height:1.7">{esc(p["work_note"])}</p></div>
<dl class="features" style="margin:0">{phases}</dl>
</div>'''))
    have = "".join(f"<li>{esc(h)}</li>" for h in p["have"])
    body.append(("section", f'''<div class="wrap split">
<div class="stack"><p class="kicker">What you{A}ll have</p><h2 class="h2">{esc(p["have_h2"])}</h2></div>
<ul class="checklist">{have}</ul>
</div>'''))
    if p.get("casebook"):
        t, txt = p["casebook"]
        body.append(("section", f'''<div class="wrap split">
<div class="stack"><p class="kicker">From our casebook</p><h2 class="h2">{esc(t)}</h2></div>
<div class="prose"><p>{esc(txt)}</p></div>
</div>'''))
    if p.get("quote"):
        q, who, role = p["quote"]
        body.append(("section", f'<div class="wrap"><figure class="quote quote--lead"><blockquote>{q}</blockquote><figcaption><strong>{esc(who)}</strong>{esc(role)}</figcaption></figure></div>'))
    faq = "".join(f"<details><summary>{esc(qq)}</summary><p>{esc(aa)}</p></details>" for qq, aa in p["faq"])
    body.append(("section", f'''<div class="wrap split">
<div class="stack"><p class="kicker">Common questions</p><h2 class="h2">Before you call</h2></div>
<div class="faq">{faq}</div>
</div>'''))
    body.append(("section--tight", f'''<div class="wrap">
<p class="kicker" style="margin-bottom:24px">Other ways we help</p>
{other_tiles}
</div>'''))
    for i, (cls, inner) in enumerate(body):
        bg = " bg-mist" if i % 2 == 1 else ""
        secs.append(f'<section class="{cls}{bg}">\n{inner}\n</section>')
    secs.append(f'''<section class="closing bg-deep">
<div class="wrap">
<h2>{esc(p["close_h2"])}</h2>
<p>{esc(p["close_p"])}</p>
<div class="btn-row"><a class="btn btn--light" href="/contact/">Schedule a conversation</a></div>
</div>
</section>''')
    return '<main id="main">\n' + "\n".join(secs) + "\n</main>"

for slug, p in PAGES.items():
    path = f"services/{slug}/index.html"
    s = open(path).read()
    tiles = re.search(r'Other ways we help</p>\n(<div class="tiles">.*?</div>)\n', s, re.S).group(1)
    s = re.sub(r'<main id="main">.*?</main>', lambda m: build_main(slug, p, tiles), s, flags=re.S)
    open(path, "w").write(s)
    print("built", slug)
