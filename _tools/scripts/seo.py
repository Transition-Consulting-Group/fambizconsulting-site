"""Search titles, descriptions, and structured data (JSON-LD) for every page.
Run from the repo root after changing anything here or rebuilding articles/the model page:
    python3 _tools/scripts/seo.py
Safe to re-run. Edits only the <head>. og:title keeps the page's own name (used for
social shares and by syd_content.py); og:description follows the description."""
import html, json, re
from pathlib import Path

SITE = 'https://fambizconsulting.com'
TCG = ' | Transition Consulting Group'
# path: (search title or None to keep, description or None to keep)
PAGES = {
 '/': (None, 'Third-generation family business consultants. We help families communicate, resolve conflict, plan leadership and ownership transitions and build governance structures.'),
 '/services/': ('Family Business Consulting Services'+TCG, 'Family business consulting for communication, conflict resolution, leadership transition, ownership succession, governance, and strategic planning.'),
 '/services/communication/': ('Family Business Communication'+TCG, 'We help families in business build the skills, habits, and shared expectations that keep everyday conversations clear, before challenges arise.'),
 '/services/conflict/': ('Family Business Conflict Resolution'+TCG, 'We help family businesses manage differing perspectives in a productive way, and learn to disagree without being disagreeable.'),
 '/services/leadership/': ('Family Business Leadership Transition'+TCG, 'Who leads the family business next? We help families set clear expectations for who comes in, how leaders are chosen, and how successors get ready.'),
 '/services/succession/': ('Family Business Succession Planning'+TCG, 'Family business succession planning for families facing complex questions, from blended families to owners who aren’t ready to let go.'),
 '/services/governance/': ('Family Business Governance and Boards'+TCG, 'From family meetings and family councils to a formal board, we help family businesses set up a clear way to have conversations and make decisions.'),
 '/services/strategy/': ('Family Business Strategic Planning'+TCG, 'We help families agree on where the business should go and what the family wants from it, then build the plan to get there together.'),
 '/how-we-work/': ('How Our Family Business Consulting Works'+TCG, 'What working with a family business consultant can include: a first family meeting, confidential interviews, recommendations, and ongoing support.'),
 '/peergroups/': ('Family Business Peer Groups: The Peer Alliance'+TCG, 'Confidential peer groups for family business members: Current & Emerging Leaders, in person in Massachusetts, and Next-Gen, ages 25 to 32, online.'),
 '/about/': ('Our Story: Advising Families Since 1991'+TCG, None),
 '/about/team/': ('Our Family: David, Adam, and Paul Karofsky'+TCG, 'Meet David Karofsky, Adam Karofsky, and founder Paul Karofsky, three generations of family business consultants at Transition Consulting Group.'),
 '/about/clients/': ('Family Business Clients and Testimonials'+TCG, None),
 '/speaking-media/': ('Family Business Speakers and Media'+TCG, None),
 '/resources/': ('Family Business Resources'+TCG, 'Resources for family businesses: the free Family Business Health Check, articles, the Multi-Roles Model, our book, and speaking and media.'),
 '/multi-roles-model/': ('The Multi-Roles Model for Family Businesses'+TCG, None),
 '/articles/': ('Family Business Articles'+TCG, None),
 '/book/': ('So You’re in the Family Business: Our Book'+TCG, 'So You’re in the Family Business: A Guide to Sustainability, by Paul and David Karofsky. Case studies and guidelines on good communication.'),
 '/articles/giving-back/': ('Family Philanthropy: Five Tips for Giving Back | TCG', None),
 '/articles/family-vacation-house-rules/': ('Family Vacation House Rules: Eight to Agree On First | TCG', None),
 '/articles/good-governance-case-studies/': ('Family Business Governance: Two Case Studies | TCG', None),
 '/articles/the-difficult-conversation/': ('How to Talk to Your Parents About Estate Planning | TCG', None),
 '/articles/five-best-practices/': ('Five Best Practices for Running a Family Business | TCG', None),
 '/articles/family-council/': ('What Is a Family Council, and Do You Need One? | TCG', None),
 '/articles/family-governance-board/': ('Family Council, Board of Directors, or Advisors? | TCG', None),
 '/articles/top-5-mistakes-next-generation/': ('Preparing the Next Generation: Top 5 Mistakes | TCG', None),
 '/articles/hope-not-a-promise/': ('When a Hope Is Not a Promise: A Succession Story | TCG', None),
 '/articles/effective-communication/': ('Effective Communication in a Family Business | TCG', None),
 '/articles/entitlement/': ('Entitlement in the Family Business | TCG', None),
 '/articles/roles-and-responsibilities/': ('Roles and Responsibilities in a Family Business | TCG', None),
 '/articles/rules-of-engagement/': ('Rules for Family Members Joining the Business | TCG', None),
 '/articles/strategic-positioning/': ('Strategic Planning for Family Businesses | TCG', None),
 '/articles/successful-succession/': ('How to Help a Reluctant CEO Plan for Succession | TCG', None),
 '/articles/the-dress-rehearsal/': ('The Dress Rehearsal: An Estate-Planning Ritual | TCG', None),
 '/articles/the-family-gathering/': ('Family Meetings: A Foundation of Stewardship | TCG', None),
 '/articles/when-its-time-to-sell/': ('When It’s Time to Sell the Family Business | TCG', None),
}
ORG = {'@id': SITE+'/#organization'}
PEOPLE = {
 'David Karofsky': {'@type':'Person','@id':SITE+'/about/team/#david','name':'David Karofsky','jobTitle':'CEO','worksFor':ORG,'url':SITE+'/about/team/','sameAs':['https://www.linkedin.com/in/davidkarofsky/']},
 'Adam Karofsky': {'@type':'Person','@id':SITE+'/about/team/#adam','name':'Adam Karofsky','jobTitle':'Consultant','worksFor':ORG,'url':SITE+'/about/team/','sameAs':['https://www.linkedin.com/in/adamkarofsky/']},
 'Paul Karofsky': {'@type':'Person','@id':SITE+'/about/team/#paul','name':'Paul Karofsky','jobTitle':'Founder','url':SITE+'/about/team/'},
}
def person(n): return {'@type':'Person','@id':PEOPLE[n]['@id'],'name':n,'url':PEOPLE[n]['url']}
org = {'@type':'Organization','@id':ORG['@id'],'name':'Transition Consulting Group','alternateName':'TCG','url':SITE+'/',
       'logo':SITE+'/favicon-192.png','slogan':'A family business working with family businesses','foundingDate':'1991',
       'founder':person('Paul Karofsky'),'telephone':'+1-508-308-5591','email':'info@fambizconsulting.com'}
def crumbs(*items):
    return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':n,'item':SITE+u} for i,(n,u) in enumerate(items,1)]}

def graph(u, name, desc, s):
    if u == '/':
        return [org, {'@type':'WebSite','@id':SITE+'/#website','name':'Transition Consulting Group','alternateName':'TCG','url':SITE+'/','publisher':ORG}]
    if u == '/about/team/':
        return [org]+[PEOPLE[n] for n in ('David Karofsky','Adam Karofsky','Paul Karofsky')]
    if u == '/book/':
        return [{'@type':'Book','name':'So You’re in the Family Business: A Guide to Sustainability','isbn':'9781599327495','url':SITE+u,'author':[person('Paul Karofsky'),person('David Karofsky')]}]
    if re.fullmatch(r'/services/[a-z]+/', u):
        return [org, {'@type':'Service','name':name,'serviceType':PAGES[u][0].split(' | ')[0],'description':desc,'url':SITE+u,'provider':ORG}, crumbs(('Our Services','/services/'),(name,u))]
    if re.fullmatch(r'/articles/[a-z0-9-]+/', u):
        by = re.search(r'class="art-byline">By ([^<]+)', s).group(1).strip()
        authors = {'Paul and David Karofsky':['Paul Karofsky','David Karofsky'],'David Karofsky':['David Karofsky'],'Paul Karofsky':['Paul Karofsky']}[by]
        return [org, {'@type':'Article','headline':name,'description':desc,'url':SITE+u,'mainEntityOfPage':SITE+u,'image':SITE+'/assets/img/share.png','author':[person(a) for a in authors],'publisher':ORG}, crumbs(('Articles','/articles/'),(name,u))]
    return None

def esc(t): return html.escape(t, quote=True).replace('’','&#8217;')
def main():
    for u in re.findall(r'<loc>'+re.escape(SITE)+r'(/[^<]*)</loc>', Path('sitemap.xml').read_text()):
        p = Path('.'+u)/'index.html'; s = p.read_text(encoding='utf-8')
        title, desc = PAGES.get(u, (None, None))
        def sub(pat, val, s):
            s, n = re.subn(pat, lambda m: m.group(1)+esc(val)+m.group(2), s); assert n == 1, (u, pat); return s
        if title: s = sub(r'(<title>)[^<]*(</title>)', title, s)
        if desc:
            for a in ('name="description"','property="og:description"'): s = sub(r'(<meta '+a+r' content=")[^"]*(">)', desc, s)
        name = html.unescape(re.search(r'property="og:title" content="([^"]*)"', s).group(1)).split(' | ')[0]
        d = html.unescape(re.search(r'name="description" content="([^"]*)"', s).group(1))
        s = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', s, flags=re.S)
        g = graph(u, name, d, s)
        if g:
            j = json.dumps({'@context':'https://schema.org','@graph':g}, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')
            s = s.replace('</head>', f'<script type="application/ld+json">{j}</script>\n</head>', 1)
        p.write_text(s, encoding='utf-8')
if __name__ == '__main__': main()
