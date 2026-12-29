"""Three more old blog posts, lightly edited, added to articles.json (Dec 7, 2026). Run after clean.py and blog5.py."""
import json, re

NEW = [
 dict(slug='good-governance-case-studies', title='Case Studies in Good Governance', dek=None,
      topic='Governance', byline='Paul and David Karofsky', source='/case-studies-in-good-governance',
      summary='Two families, two governance structures, and the questions every family should ask before bringing outsiders onto a board.',
      blocks=[
 'Family business researchers, educators, and advisors have long urged families to extend governance beyond the family to include outside members. But there are certain questions families need to ask themselves before starting that process. Whom does the governance structure in a family business serve? Is the job of those who govern to represent their own views, or the perspective of those who elected them? And does governance focus on the immediate needs of some shareholders, or on the longer-term best interests of the business?',
 '<H>Two councils for seven siblings',
 'One family we worked with owns a portfolio of investment assets shared equally by seven brothers and sisters, ages 31 to 47, and managed by one of the siblings. Their father has aged with significant health challenges and needs several caregivers. The siblings chose a two-part governance structure: a family council and an investment council.',
 'The family council, made up of all seven siblings, aims to “ensure that the family maintains harmonious relationships and that the portfolio of assets is maintained and enhanced to sustain the financial needs of the aging father.”',
 'The investment council serves to “ensure transparency, accountability and continuity in high quality decision making based on sound business practices and family values.” It has three family members, one of whom is the portfolio manager, and four non-family members with knowledge, skill, and experience in traditional and alternative investments, the needs of elderly parents, and the governance and dynamics of family enterprise. The outside members are appropriately compensated and indemnified.',
 'One more provision helps ensure objectivity and minimize the potential for conflict. Their guidelines state that the outside advisors cannot currently work for, or provide services to, the immediate family. The chair of the investment council is ideally someone with a substantial understanding of family enterprise, who can also help facilitate the work of the family council.',
 'This pair of structures has a very good chance of minimizing family conflict. Rather than risk the siblings’ relationships, the family agreed to engage non-family experts as advisors. The investment council makes decisions on annual budgets and oversees the investment management contract, and it also decides on any partial or full sale of the portfolio, though those decisions must be confirmed by the family council.',
 'What makes these structures work is that the non-family council members have specific expertise in the areas most critical to the success of the family enterprise.',
 '<H>Whom does the board serve?',
 'Another family we worked with has a more traditional governance structure. In an all-too-familiar situation, sibling shareholders working in the business are at odds with those who are not. Those in the business are focused on legacy, growth, reinvestment, long-term returns, and value, while those outside it want distributions and dividends to meet current and anticipated family needs. It’s a version of the lifelong question, “Does the family serve the business, or does the business serve the family?”',
 'So what is the role of this family’s governance structure? Is it to serve the business, or the needs of the shareholders? It’s reasonable to expect family members on the board to represent their own positions, but what is the responsibility of the non-family board members?',
 'The non-family members of this board, who have expertise in the critical success factors of the business, wisely encouraged the family shareholders (all of whom sit on the board) to bring in a neutral resource. The aim is to understand the perspectives of all the key stakeholders, help family members address their differing needs and wants, and, ideally, reconcile their differing goals.',
 'Here the family board members represent their own opinions, while the non-family members act on behalf of the shareholders as a whole rather than the individuals who elected them. It reflects a changing dynamic in governance, in which non-family members provide a check and balance so that the board meets its fiduciary responsibility to the enterprise as a whole and to all its shareholders.',
 '<H>Choosing board members',
 'Finally, there is one more pitfall for families to watch for when they rethink their governance. All too often, when creating a board, leading-generation shareholders think first of people they know and people who have supported their own interests. In contrast, we’re seeing members of the younger generation look for outside board members whose expertise matches the critical success factors of the enterprise.',
 ]),
 dict(slug='family-vacation-house-rules', title='Family Vacation House Rules', dek=None,
      topic='Governance', byline='Paul and David Karofsky', source='/family-vacation-house-rules-2',
      summary='Leaving a vacation home to several children can test any family. Three cautionary tales, and eight house rules to agree on first.',
      blocks=[
 'In general, we discourage families from leaving their homes to multiple children, because it can often lead to family conflict.',
 'For example, we worked with three generations of a family that had a couple of vacation homes. The grandparents had a waterfront home, and the parents had their own waterfront home nearby. Knowing that their children didn’t need another house, and looking for a tax-effective strategy, the grandparents left their home directly to their grandchildren, three sisters in their 30s.',
 'The sisters had a wonderful relationship, but that changed when the grandparents died. One sister wanted to live in the house, another wanted to fix it up and rent it out, and the third wanted to sell it. To complicate matters, two of the sisters had recently married, and none of them had the personal means to fix up, maintain, or buy the house.',
 'Plenty of conflict followed. On top of that, the parents, who still controlled the family enterprise, refused to provide any funding until the sisters could reach agreement. The result: stalemate.',
 'Another client family often vacationed with their elderly, widowed father at his mountain retreat, and ended up arguing about when to go and who should maintain the property. Add grandchildren who came home late and woke Grandpa, and two sibling families with dogs while another had children with allergies. The result: the fur flew.',
 'A third family had a son-in-law who was constantly cleaning up the kitchen and moving things around while others were trying to cook. The elderly grandmother could never find things where she left them and began to think she was losing her memory. Quarreling among spouses and siblings was the norm. The result: everyone put up with it to enjoy the free lodging and the ocean.',
 'If you are determined to leave a property to more than one person, we encourage the family to meet and write a set of Family Vacation House Rules together. They might cover the following:',
 '1. <strong>Whose home is it?</strong> If it truly belongs to the leading generation, and they haven’t handed decision making to the next generation, shouldn’t they be part of the discussion? And what about the youngest generation? Perhaps they should have a voice too. There needs to be a structure for making decisions, and limits of authority.',
 '2. <strong>Dates of use.</strong> The family should agree on who uses the house when, including exceptions for special events. Planning well in advance may matter to everyone.',
 '3. <strong>Care of the property.</strong> Agree on routine housecleaning, linen changes, use and maintenance of recreational vehicles, repairs, maintenance, and capital improvements.',
 '4. <strong>Funding.</strong> How will upkeep, taxes, and insurance be paid for? Who will oversee it?',
 '5. <strong>Opening and closing.</strong> Who is responsible for opening and closing the house each season?',
 '6. <strong>Pets.</strong> Are they welcome, and who cleans up after them?',
 '7. <strong>Guests.</strong> Can family members bring guests? Is there a limit? Is there an age requirement before unmarried couples can share a room?',
 '8. <strong>Boundaries.</strong> Are any rooms off-limits? Must shoes come off? Can feet go up on the furniture? Is eating allowed in the living room?',
 'There is no greater joy than spending time with loved ones in peace and harmony, and many families think that should happen automatically, without attention, effort, and care. Our experience shows that families who meet to talk through individual concerns and agree on guidelines have a far better chance of achieving that joy.',
 ]),
 dict(slug='giving-back', title='Giving Back: The Responsibility of Family Enterprise', dek=None,
      topic='Next Generation', byline='Paul Karofsky', source='/giving-back-responsibility-family-enterprise',
      summary='How business families can raise the next generation to see wealth as an opportunity: five tips for philanthropy and conversations about money.',
      blocks=[
 'Several years ago, a cousin of mine who founded and led The Philanthropic Initiative presented a program for a university-based group I ran for family members in business together. The title was “The Burden of Wealth: An Insurmountable Opportunity.” With its wonderfully provocative title, the event was full of stories about business families and how they came together around the then-emerging practice of strategic philanthropy.',
 'With trillions of dollars expected to pass from one generation to the next, there is more than enough opportunity for families to have meaningful discussions. Family office and family enterprise leaders have the opportunity to educate the next generation and build alignment. Here are a few tips along the way.',
 '<H>Avoid “sudden wealth” syndrome',
 'Some years ago, I spent time with a young woman who was struggling with the meaning of wealth. At 21, she was suddenly told that she had a $20 million trust fund. Although her family’s business was among the largest in their small town, the family lived modestly. She told me she had never thought of her family as particularly wealthy; her father drove a 10-year-old Pontiac, and all the children went to public school. Now she was startled, and understood neither the meaning of her new wealth nor how to handle it. We encourage “progressive revelation,” sharing information with the younger generation gradually, at appropriate ages.',
 '<H>Have meaningful conversations',
 'Share stories with your children about wealth: how it was acquired, what it means to you, how it can be preserved, and how it can make the world a better place. At a family council meeting, one client asked his grandchildren, ages 12 to 16, what money meant to them. Their answers ranged from “a chance to save up for something special” to “security” and “the opportunity to help those who are less advantaged.” The discussion that followed led to a road trip through some of their city’s poorest neighborhoods, and ultimately to the family’s decision to fund a small park with a basketball court and play equipment for toddlers.',
 '<H>Have a process for decision making',
 'More recently, a friend and his wife died within a short time of each other, leaving their two children, both in their early 20s, jointly responsible for a nine-figure philanthropic trust. The children knew they had a fiduciary role, but they disagreed sharply about how the funds should be given away. The siblings, who had always gotten along, were now in conflict, with no process to resolve it. In the end, a third trustee was brought in to mediate their differences.',
 '<H>Give the kids some skin in the game',
 'A leading financial advisor recently told me how he gives each of his three children an equal amount of money over which they make their own philanthropic decisions. He also sets aside a second amount that they decide on together, which leads to meaningful discussions among them and strengthens their relationship with one another.',
 '<H>Don’t go it alone',
 'There is plenty of support available, both in your family office and beyond. Seek out experts in wealth management and philanthropy, and let them guide you and your children through discussions and events that can help your values endure for another generation and beyond.',
 'Follow these basic steps: share stories early, keep the dialogue going, set a process for decision making, involve the younger generation actively, and seek support. Then the opportunity need not be insurmountable.',
 ]),
]

p = '/home/claude/fambizconsulting-site/_tools/articles/articles.json'
arts = [a for a in json.load(open(p)) if a['slug'] not in {n['slug'] for n in NEW}]
for n in NEW:
    words = sum(len(re.sub('<[^>]+>', '', b).split()) for b in n['blocks'])
    n.update(words=words, minutes=max(2, round(words / 230)), names_changed=False)
arts += NEW
json.dump(arts, open(p, 'w'), indent=1, ensure_ascii=False)
print([(a['slug'], a['minutes']) for a in arts][-3:], len(arts))
