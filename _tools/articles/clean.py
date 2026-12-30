import re, json, unicodedata
D='/home/claude/fambizconsulting-site/_tools/articles/md/'
META = [
 # slug, title, dek, topic, summary, service(link,label)
 ('hope-not-a-promise','When a Hope Is Not a Promise',None,'Succession',
  'A son has waited 13 years to take over. His father never promised he would. How families can close the gap between a hope and a promise.'),
 ('effective-communication','Create Sustainability through Effective Communication',None,'Communication',
  'Why hard conversations escalate, and how feeling heard turns a cycle of frustration into real dialogue.'),
 ('entitlement','Entitlement: Epidemic of Our Era','How does entitlement present itself? What are its causes and consequences? And how do we cure it?','Next Generation',
  'When privilege turns into expectation, the whole business notices. Where entitlement comes from, and how families can cure it.'),
 ('roles-and-responsibilities','Undefined Roles and Responsibilities Can Generate Chaos',None,'Governance',
  'A son with a desk, a salary, and no defined role. What happens when no one is clear on who does what, and how one family fixed it.'),
 ('rules-of-engagement','The Rules of Engagement',None,'Next Generation',
  'Entry criteria are the business equivalent of a prenup. Two stories show how bringing in a family member can go very wrong, or very right.'),
 ('strategic-positioning','Strategic Positioning: The Power of a Plan',None,'Strategy',
  'Strategic plans are best cast in Jell-O, not in cement. Seven practices that make any family&#8217;s plan work.'),
 ('successful-succession','Planning for a Successful Succession',None,'Succession',
  'Five steps to help a reluctant CEO plan for succession, from making the issue discussable to including the next generation.'),
 ('the-dress-rehearsal','The Dress Rehearsal','The time to start planning for succession is not on the way home from the funeral.','Succession',
  'What happens if Mom and Dad are &#8220;eaten by a lion&#8221;? Inside the Karofsky family&#8217;s own estate-planning ritual.'),
 ('the-family-gathering','The Family Gathering: A Foundation of Stewardship',None,'Governance',
  'Shared stories build stewardship. How family meetings help each generation carry the family&#8217;s values forward.'),
 ('when-its-time-to-sell','When It&#8217;s Time to Sell',None,'Succession',
  'Selling the family business isn&#8217;t necessarily a failure. Two families, two hard decisions, and what helped them decide.'),
]
NAMES_CHANGED={'hope-not-a-promise','effective-communication','roles-and-responsibilities','rules-of-engagement','when-its-time-to-sell','the-family-gathering'}
# light edits: (slug or '*', old, new)
EDITS=[
 ('effective-communication','as a dual generation father-son team','as a dual-generation father-son team'),
 ('entitlement','educators, advisers and consultants','educators, advisers, and consultants'),
 ('the-family-gathering','his wife, Andy, his children and grandchildren','his wife, Andy, and his children and grandchildren'),
 ('successful-succession','with his wife and children.\n\nBut sometimes','with his wife and children. But sometimes'),
 ('*',' -- ','&#8212;'), ('*','--','&#8212;'),
 ('hope-not-a-promise','and had put his whole','and he had put his whole'),
 ('hope-not-a-promise','any more.','anymore.'),
 ('hope-not-a-promise','360 degree performance appraisal','360-degree performance appraisal'),
 ('hope-not-a-promise','a shared commitment to make it work are prerequisites','a shared commitment to make it work is a prerequisite'),
 ('hope-not-a-promise','(and as a family business ourselves) we’ve','(and as a family business ourselves), we’ve'),
 ('effective-communication','Enterprise* is','Enterprise is'),
 ('effective-communication','In their book, which will be available this summer, So You’re in the Family Business: A Guide to Sustainability, Paul and David present','In their book, <a href="/book/"><em>So You’re in the Family Business: A Guide to Sustainability</em></a>, Paul and David present'),
 ('effective-communication','validate, yet not necessarily agree with one another.','validate, yet not necessarily agree with, one another.'),
 ('effective-communication','i.e. he or she has been heard,','that is, he or she has been heard,'),
 ('effective-communication','has over twentyfive years of professional and consulting experience','has decades of professional and consulting experience'),
 ('effective-communication','referring out, as appropriate, family members dealing with addiction issues,','family members dealing with addiction issues (whom they referred to the right specialists),'),
 ('effective-communication','with open, candid, and respectful dialogue and to accept the challenges','with open, candid, and respectful dialogue, and to accept the challenges'),
 ('entitlement','TV’s Desperate Housewives','TV’s <em>Desperate Housewives</em>'),
 ('entitlement','“owed” or “deserving,” it’s about','“owed” or “deserving”; it’s about'),
 ('entitlement','when members of younger generation','when members of the younger generation'),
 ('entitlement','employees, suppliers and even the banker','employees, suppliers, and even the banker'),
 ('entitlement','Range Rovers, Mercedes-Benzes and BMWs','Range Rovers, Mercedes-Benzes, and BMWs'),
 ('entitlement','additional degrees, qualifications and personal attributes','additional degrees, qualifications, and personal attributes'),
 ('entitlement','a sense of stewardship and respect for the contributions of their seniors','a sense of stewardship, and respect for the contributions of their seniors'),
 ('entitlement','keep compensation at fair market value and make sure','keep compensation at fair market value, and make sure'),
 ('entitlement','In her book Reweaving the Family Tapestry,','In her book <em>Reweaving the Family Tapestry</em>,'),
 ('entitlement','it is “matter of fact”; simply','it is “matter of fact,” simply'),
 ('entitlement','Gen Xers, Gen Yers and those who follow','Gen Xers, Gen Yers, and those who follow'),
 ('entitlement','If business families hope for their business to not simply survive, but rather prosper','If business families hope for their business not simply to survive, but rather to prosper'),
 ('roles-and-responsibilities','When he did try and assert himself','When he did try to assert himself'),
 ('roles-and-responsibilities','The employees who worked with him who saw him in action','The employees who saw him in action'),
 ('roles-and-responsibilities','360 degree assessment','360-degree assessment'),
 ('roles-and-responsibilities','we were able help the family','we were able to help the family'),
 ('roles-and-responsibilities','his incompetence directly, which put','his incompetence directly, and that put'),
 ('roles-and-responsibilities','Rich has a tremendously','Richard has a tremendously'),
 ('rules-of-engagement','Hint; it’s not','Hint: it’s not'),
 ('rules-of-engagement','the rules of engagement - are','the rules of engagement – are'),
 ('rules-of-engagement','and lead a frank conversation','and led a frank conversation'),
 ('rules-of-engagement','in the business; nonfamily employees','in the business: non-family employees'),
 ('rules-of-engagement','What does it look like when you do this right?','<H>What does it look like when you do this right?'),
 ('rules-of-engagement','basketball but he wasn’t','basketball, but he wasn’t'),
 ('strategic-positioning','both yields more than two hundred million links.','both yields hundreds of millions of links.'),
 ('strategic-positioning','economic, technological and social','economic, technological, and social'),
 ('strategic-positioning','this clearly becomes more complex when more variables need to be considered.','this clearly becomes more complex, with more variables to consider.'),
 ('strategic-positioning','Our point here is simple: There is','Our point here is simple: there is'),
 ('strategic-positioning','at that moment in time and needs to be revisited','at that moment in time, and it needs to be revisited'),
 ('successful-succession','a peer, or advisor','a peer, or an advisor'),
 ('successful-succession','there are two distinct, but related tasks','there are two distinct but related tasks'),
 ('successful-succession','Make the issue discussible','Make the issue discussable'),
 ('the-dress-rehearsal','According to a recent article in Forbes,','According to an article in <em>Forbes</em>,'),
 ('the-dress-rehearsal','not for profit','nonprofit'),
 ('the-dress-rehearsal','positive non business experiences','positive non-business experiences'),
 ('the-dress-rehearsal','openness, respect and ease','openness, respect, and ease'),
 ('the-dress-rehearsal','First item is to address is','The first item to address is'),
 ('the-dress-rehearsal','the 50’s TV series Gunsmoke','the 1950s TV series <em>Gunsmoke</em>'),
 ('the-dress-rehearsal','Mom is ok with','Mom is OK with'),
 ('the-dress-rehearsal','predilection to M&Ms','predilection for M&amp;Ms'),
 ('the-dress-rehearsal','marriage certificate, passports','marriage certificates, passports'),
 ('the-dress-rehearsal','“paper work”','“paperwork”'),
 ('the-dress-rehearsal','like them continue a program','like them to continue a program'),
 ('the-dress-rehearsal','All feel this as a good way','All feel this is a good way'),
 ('the-dress-rehearsal','arguments over value, maintenance and usage','arguments over value, maintenance, and usage'),
 ('the-dress-rehearsal','homes, cars, furnishings, artwork, jewelry, etc.','homes, cars, furnishings, artwork, jewelry, and so on.'),
 ('the-dress-rehearsal','leaves the other “incapacitated?”','leaves the other “incapacitated”?'),
 ('the-dress-rehearsal','longterm care','long-term care'),
 ('the-dress-rehearsal','worry about our being at home','worry about their being at home'),
 ('the-dress-rehearsal','Again, the goal clarity','Again, the goal is clarity'),
 ('the-dress-rehearsal','life sustaining efforts','life-sustaining efforts'),
 ('the-dress-rehearsal','health care related decisions','health-care-related decisions'),
 ('the-dress-rehearsal','But what if the lion only opts','<H>But what if the lion only opts'),
 ('the-family-gathering','There’s a great saying; “The family','There’s a great saying: “The family'),
 ('the-family-gathering','book, Reweaving the Family Tapestry: Stories are the fabric from which the family is woven.','book, <em>Reweaving the Family Tapestry</em>: “Stories are the fabric from which the family is woven.”'),
 ('the-family-gathering','Now in Norwell Massachusetts','Now in Norwell, Massachusetts'),
 ('the-family-gathering','a one and a half-day retreat','a one-and-a-half-day retreat'),
 ('the-family-gathering','a boat committee, etc. The next','and a boat committee. The next'),
 ('the-family-gathering','The next generation proved to be ready to step up and take ownership of their inheritance and the family retreat accomplished','The next generation proved to be ready to step up and take ownership of their inheritance, and the family retreat accomplished'),
 ('when-its-time-to-sell','approached him but Harold','approached him, but Harold'),
 ('when-its-time-to-sell','We linked him up to','We linked him up with'),
 ('when-its-time-to-sell','some specific goals; preservation of family history, relationships and values, happiness, and preservation of wealth.','some specific goals: preservation of family history, relationships, and values; happiness; and preservation of wealth.'),
 ('when-its-time-to-sell','she now saw the sale','she now saw that the sale'),
 ('when-its-time-to-sell','family history, culture, values and wealth','family history, culture, values, and wealth'),
 ('when-its-time-to-sell','Sustainability isn’t just about','<P>Sustainability isn’t just about'),
]
def parse(slug):
    raw=unicodedata.normalize('NFKC',open(D+slug+'.txt').read())
    parts=[p.strip() for p in raw.split('\n\n') if p.strip()]
    parts=parts[1:]  # drop title
    # join paragraphs broken by columns/pages
    out=[]
    for p in parts:
        p=re.sub(r'\s{2,}',' ',p)
        if out and not re.search(r'[.?!”:"…)]$',out[-1]) and not re.match(r'^(\d+\.|•)',p) and not out[-1].startswith(('KEYS','#')):
            out[-1]=out[-1]+' '+p
        else: out.append(p)
    return out
def build(slug):
    ps=parse(slug)
    if slug=='effective-communication':
        i=[k for k,p in enumerate(ps) if p.startswith('AVA I L')][0]; ps=ps[:i]
        ps=[('<FIGURE>' if p.startswith('e e u u') else p) for p in ps if p!='KEYS TO EFFECTIVE COMMUNICATION']
    if slug=='entitlement':
        ps=[x for p in ps for x in (['<H>Finding a cure',p[len('Finding a cure '):]] if p.startswith('Finding a cure ') else [p])]
    if slug=='successful-succession':
        # move the closing thought from section 3 to the end
        k=[i for i,p in enumerate(ps) if p.startswith('By taking the lead role')][0]; closing=ps.pop(k); ps.append(closing)
        ps=[('<H>'+re.sub(r'^\d\.\s*','',p).rstrip('.') if re.match(r'^\d\.\s.{5,55}\.$',p) else p) for p in ps]
    txt='\n\n'.join(ps)
    for s,a,b in EDITS:
        if s in ('*',slug):
            if s!='*' and a not in txt: raise SystemExit(f'EDIT MISS {slug}: {a}')
            txt=txt.replace(a,b)
    ps=[]
    for p in txt.split('\n\n'):
        if '<P>' in p:
            a,b=p.split('<P>',1); ps+= [a.strip(),b.strip()]
        else: ps.append(p)
    ps2=[]
    for p in ps:
        if p.startswith('<H>') or ('<H>' in p):
            a,b=p.split('<H>',1)
            if a.strip(): ps2.append(a.strip())
            # heading may be followed by text in same paragraph (question style) -> keep heading only if short sentence
            m=re.match(r'^(.+?[?.])\s+(.*)$',b) if not b.startswith('Finding a cure') else None
            if m and m.group(2): ps2+=['<H>'+m.group(1), m.group(2)]
            else: ps2.append('<H>'+b)
        else: ps2.append(p)
    return ps2
arts=[]
for slug,title,dek,topic,summ in META:
    ps=build(slug)
    words=sum(len(re.sub('<[^>]+>','',p).split()) for p in ps)
    arts.append(dict(slug=slug,title=title,dek=dek,topic=topic,summary=summ,blocks=ps,words=words,minutes=max(3,round(words/230)),names_changed=slug in NAMES_CHANGED))
json.dump(arts,open('/home/claude/fambizconsulting-site/_tools/articles/articles.json','w'),indent=1,ensure_ascii=False)
for a in arts: print(a['slug'],a['words'],a['minutes'],len(a['blocks']))
