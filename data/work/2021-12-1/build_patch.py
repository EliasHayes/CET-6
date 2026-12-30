# -*- coding: utf-8 -*-
import json, sys

sys.stdout.reconfigure(encoding='utf-8')
PAPER = r'D:\allproject\trae\CET-6\data\papers\2021-12-1.json'
OUT = r'D:\allproject\trae\CET-6\data\work\2021-12-1\patch.json'
old = json.load(open(PAPER, encoding='utf-8'))

# ---------------- listening ----------------
L = [
    (1, 'A', ['He was enjoying his holiday.', 'He was recovering in hospital.',
              'He was busy writing his essays.', 'He was fighting a throat infection.'], 'A'),
    (2, 'A', ['He broke his wrist.', 'He lost his antibiotics.',
              'He slipped on ice and fell.', 'He was laughed at by some girls.'], 'C'),
    (3, 'A', ['Turn to her father for help.', 'Call the repair shop to fix it.',
              'Ask the manufacturer for repairs.', 'Replace it with a brand-new one.'], 'B'),
    (4, 'A', ['Help David retrieve his essays.', 'Introduce David to her parents.',
              'Offer David some refreshments.', 'Accompany David to his home.'], 'C'),
    (5, 'A', ['She is a critic of works on military affairs.', 'She is an acclaimed hostess of Book Talk.',
              'She is a researcher of literary genres.', 'She is a historian of military history.'], 'D'),
    (6, 'A', ['It is about the military history of Europe.', 'It is set in the 18th and 19th centuries.',
              'It is her fifth book of military history.', 'It is a war novel set in the future.'], 'D'),
    (7, 'A', ["She visited soldiers' wives and mothers.", 'She conducted surveys of many soldiers.',
              'She met a large number of soldiers in person.', 'She looked into the personal lives of soldiers.'], 'D'),
    (8, 'A', ["She doesn't have much freedom for imagination.", 'It is not easy to make her readers believe in her.',
              'It is difficult to attract young readers.', 'She has to combine fact with fiction.'], 'A'),
    (9, 'B', ['Santa Claus.', 'A polar bear.', 'Cocoa seeds.', 'A glass bottle.'], 'D'),
    (10, 'B', ['To attract customer attention.', 'To keep up with the times.',
               'To combat counterfeits.', 'To promote its sales.'], 'C'),
    (11, 'B', ['It resembles a picture in the encyclopedia.', 'It appears in the shape of a cocoa seed.',
               "It has the drink's logo in the middle.", 'It displays the image of Santa Claus.'], 'B'),
    (12, 'B', ['It often occurs among commuters.', 'It promotes mutual understanding.',
               'It improves their mood considerably.', 'It takes a great deal of effort to sustain.'], 'C'),
    (13, 'B', ['Social anxiety.', 'Excessive caution.', 'Lack of social skills.', 'Preference for solitude.'], 'A'),
    (14, 'B', ['People usually regard it as an unforgettable lesson.',
               'Human brains tend to dwell on negative events.',
               'Negative events often hurt people deeply.',
               'People generally resent being rejected.'], 'B'),
    (15, 'B', ['Contagious.', 'Temporary.', 'Unpredictable.', 'Measurable.'], 'A'),
    (16, 'C', ['It depends heavily on tourism.', 'It is flourishing in foreign trade.',
               'It is mainly based on agriculture.', 'It relies chiefly on mineral export.'], 'C'),
    (17, 'C', ['Tobacco.', 'Bananas.', 'Coffee.', 'Sugar.'], 'D'),
    (18, 'C', ['They toil on farms.', 'They live a poor life.',
               'They live in Spanish-style houses.', 'They hire people to do housework.'], 'B'),
    (19, 'C', ['They will be more demanding of their next generation.',
               'They will end up lonely, dependent and dissatisfied.',
               'They will experience more setbacks than successes.',
               'They will find it difficult to get along with others.'], 'B'),
    (20, 'C', ['Failure to pay due attention to their behavior.',
               'Unwillingness to allow them to play with toys.',
               'Unwillingness to satisfy their wishes immediately.',
               'Failure to spend sufficient quality time with them.'], 'D'),
    (21, 'C', ['It will enable them to learn from mistakes.',
               'It will help them to handle disappointment.',
               'It will do much good to their mental health.',
               'It will build their ability to endure hardships.'], 'B'),
    (22, 'C', ['Failing to make sufficient preparations.', 'Looking away from the hiring manager.',
               'Saying the wrong thing at the wrong time.',
               'Making a wrong judgment of the interview.'], 'C'),
    (23, 'C', ['Complaining about their previous job.', 'Inquiring about their salary to be paid.',
               'Exaggerating their academic background.', 'Understating their previous achievements.'], 'A'),
    (24, 'C', ['Those who have both skill and experience.', 'Those who get along well with colleagues.',
               'Those who take initiative in their work.', 'Those who are loyal to their managers.'], 'C'),
    (25, 'C', ['Ability to shoulder new responsibilities.', 'Experience of performing multiple roles.',
               'Readiness to work to flexible schedules.',
               'Skills to communicate with colleagues.'], 'A'),
]
listening = {'has_audio': True, 'audio': old['listening'].get('audio', ''),
             'questions': [{'no': n, 'section': s, 'options': o, 'answer': a} for n, s, o, a in L]}

# ---------------- banked cloze ----------------
cloze_passage = (
    "If you think life is wonderful and expect it to stay that way, then you may have a good chance of living to a ripe "
    "old age, at least that is what the findings of a new study suggest. That study found that participants who reported "
    "the highest levels of optimism were far more likely to live to age 85 or ___26___. This was compared to those "
    "participants who reported the lowest levels of optimism. It is ___27___ that the findings held even after the "
    "researchers considered factors that could ___28___ the link, including whether participants had health conditions "
    "such as heart disease or cancer, or whether they experienced depression. The results add to a growing body of "
    "evidence that certain psychological factors may predict a longer life ___29___. For example, previous studies have "
    "found that more optimistic people have a lower risk of developing chronic diseases, and a lower risk of ___30___ "
    "death. However, the new study appears to be the first to ___31___ look at the relationship between optimism and "
    "longevity. The researchers ___32___ that the link found in the new study was not as strong when they factored in "
    "the effects of certain health behaviors, including exercise levels, sleep habits and diet. This suggests that these "
    "behaviors may, at least in part, explain the link. In other words, optimism may ___33___ good habits that bolster "
    "health. It is also important to note that the study found only a ___34___, as researchers did not prove for certain "
    "that optimism leads to a longer life. However, if the findings are true, they suggest that optimism could serve as a "
    "psychological ___35___ that promotes health and a longer life."
)
cloze = {
    'passage': cloze_passage,
    'word_bank': old['reading']['banked_cloze']['word_bank'],
    'answers': {'26': 'B', '27': 'H', '28': 'A', '29': 'L', '30': 'J',
                '31': 'M', '32': 'C', '33': 'E', '34': 'D', '35': 'O'},
}

# ---------------- paragraph matching ----------------
paras = [
 ("A", "Last week, Burberry's annual report revealed that \u00a328.6 million worth of stock was burnt last year. "
       "The news has left investors and consumers outraged but comes as little surprise to those in the fashion industry."),
 ("B", "The practice of destroying unsold stock, and even rolls of unused fabric, is commonplace for luxury labels. "
       "Becoming too widely available at a cheaper price through discount stores discourages full-price sales. "
       "Sending products for recycling leaves them vulnerable to being stolen and sold on the black market. "
       "Jasmine Bina, CEO of brand strategy agency Concept Bureau explains, \"Typically, luxury brands rally around "
       "exclusivity to protect their business interests, namely intellectual property and preservation of brand equity "
       "(\u8d44\u4ea7).\" She stated she had heard rumors of stock burning but not specific cases until this week."),
 ("C", "Another reason for the commonplace practice is a financial incentive for brands exporting goods to America. "
       "United States Customs states that if imported merchandise is unused and destroyed under their supervision, "
       "99% of the duties, taxes or fees paid on the merchandise may be recovered. It is incredibly difficult to "
       "calculate how much dead stock currently goes to waste. While there are incentives to do it, there's no legal "
       "obligation to report it."),
 ("D", "A source, who chose to remain anonymous, shared her experience working in a Burberry store in New York in "
       "October 2016. \"My job was to toss items in boxes so they could be sent to be burned. It was killing me inside "
       "because all that leather and fur went to waste and animals had died for nothing. I couldn't stay there any "
       "longer, their business practices threw me off the roof.\" In May this year, Burberry announced it was taking "
       "fur out of its catwalk shows and reviewing its use elsewhere in the business. \"Even though we asked the "
       "management, they refused to give us detailed answers as to why they would do this with their collection,\" "
       "continued the source, who left her role within two weeks. She has since worked with another high-profile, "
       "luxury label."),
 ("E", "In an online forum post, which asked if it's true that Louis Vuitton burned its bags, Ahmed Bouchfaa, who "
       "claimed to work for Louis Vuitton, responded that the brand holds sales of old stock for staff members twice a "
       "year. Items which have still not sold after several sales are destroyed. \"Louis Vuitton doesn't have public "
       "sales. They either sell a product at a given price or discontinue it. This is to make sure that everybody pays "
       "the same price for an item,\" he says. He goes on to disclose the strict guidelines around the employee sales: "
       "\"You may buy gifts for someone, but they track each item, and if your gift ends up online they know who to "
       "ask.\" One investor commenting on the Burberry figures was reportedly outraged that the unsold goods were not "
       "even offered to investors before they were destroyed."),
 ("F", "Richemont, who owns several luxury brands, hit the headlines in May for taking back \u00a3437 million of watches "
       "for destruction in the last two years to avoid marked-down prices. It's not just luxury brands either. In "
       "October last year, a Danish TV show exposed H&M for burning 12 tonnes of unsold clothing since 2013. In a "
       "statement, the high street retailer defended itself by saying that the burnt clothing had failed safety tests: "
       "\"The products to which the media are referring have been tested in external laboratories. The test results "
       "show that one of the products is mold infested and the other product contains levels of lead that are too "
       "high. Those products have rightly been stopped in accordance with our safety routines.\" In March, a report "
       "revealed that H&M was struggling with $4.3 billion worth of unsold stock. The brand told The New York Times "
       "that the plan was to reduce prices to move the stock, arguably encouraging consumers to buy and throw away "
       "with little thought."),
 ("G", "Over-production is perhaps the biggest concern for Burberry. While there has been much outrage at the elitist "
       "connotation of burning goods rather than making them affordable, executives at the British fashion house are "
       "no doubt struggling to defend how they miscalculated production. The waste has been put down to burning old "
       "cosmetic stock to make way for their new beauty range. However, while the value of destroyed stock is up from "
       "\u00a326.9 million last year, it's an even more significant increase from 2016's figure of \u00a318.8 million, "
       "highlighting that this is an ongoing issue."),
 ("H", "In September 2016, Burberry switched to a \"see now, buy now\" catwalk show format. The move was a switch to "
       "leverage on the coverage of their fashion week show to make stock available immediately to consumers. This is "
       "opposed to the traditional format of presenting to the industry, taking orders for production and becoming "
       "available in six months' time. While Burberry announced \"record-breaking\" online reach and engagement, there "
       "has been little evidence to suggest that the strategy has had a significant effect on sales, particularly as "
       "the hype slows across the season. In February they made adjustments to the format, dropping some catwalk items "
       "immediately and promising that others would launch in the coming months."),
 ("I", "In a statement, Burberry denied that switching to \"see now, buy now\" has had an impact on waste. A Burberry "
       "spokesperson further said, \"On the occasions when disposal of products is necessary, we do so in a responsible "
       "manner. We are always seeking ways to reduce and revalue our waste. This is a core part of our strategy and we "
       "have forged partnerships and committed support to innovative organizations to help reach this goal.\""),
 ("J", "One such partnership is with Elvis & Kresse, an accessories brand working with reclaimed materials. Co-founder "
       "Kresse Wesling said, \"Late last year we launched an ambitious five-year partnership with the Burberry "
       "Foundation. The main aim of this is to scale our leather rescue project, starting with off-cuts from the "
       "production of Burberry leather goods. We are working tirelessly to expand our solutions and would love to "
       "welcome anyone to our workshop to come and see what we are doing.\" At the moment, the partnership only "
       "addresses waste at the production stage and not unsold goods."),
 ("K", "While these are honorable schemes, it makes it harder for Burberry to defend these latest figures. Fifteen "
       "years ago, Burberry was at crisis point as their signature check pattern was widely imitated by cheap, "
       "imitation brands. It deterred luxury consumers who found their expensive clothing more closely associated with "
       "working-class youth culture than a prestigious heritage fashion house. In the year 2004, at the height of "
       "over-exposure of the Burberry check, the brand's turnover was \u00a3715.5 million. Under Christopher Bailey as "
       "creative director they turned the brand around and this past year revenue hit \u00a32.73 billion."),
 ("L", "Bina believes that brands need to readdress their exclusivity tactic. Exclusivity is starting to be "
       "challenged. Access to fashion, and the brands who police it, are becoming less and less relevant. Things like "
       "health, enlightenment, and social and environmental responsibility are the new luxuries. These all come from "
       "within, not without. That's the challenge that traditional luxury brands will have to contend with in the "
       "mid-to long-term future."),
]
stmts = [
 (36, "Burberry's executives are trying hard to attribute their practice of destroying old products to miscalculated production.", 'G'),
 (37, "Selling products at a discount will do greater harm to luxury brands than destroying them.", 'B'),
 (38, "Imitated Burberry products discouraged luxury consumers from buying its genuine products.", 'K'),
 (39, "Staff members of a luxury brand may buy its old stock at cheaper prices, but they are not allowed to resell them.", 'E'),
 (40, "In future traditional luxury brands will have to adapt their business strategies to the changing concepts of luxury.", 'L'),
 (41, "One luxury brand employee quit her job because she simply couldn't bear to see the destruction of unsold products.", 'D'),
 (42, "Destroying old stock is a practice not just of luxury brands but of less prestigious fashion brands.", 'F'),
 (43, "Burberry is working with a partner to make full use of leather materials to reduce waste.", 'J'),
 (44, "Burberry's plan to destroy its unsold products worth millions of dollars aroused public indignation.", 'A'),
 (45, "Burberry's change of marketing strategy to make a product available as soon as consumers see it on the fashion show did not turn out to be as effective as expected.", 'H'),
]
matching = {
    'paragraphs': [{'label': l, 'text': t} for l, t in paras],
    'questions': [{'no': n, 'statement': s, 'answer': a} for n, s, a in stmts],
}

# ---------------- careful reading ----------------
p1 = old['reading']['careful_reading']['passages'][0]
p2 = old['reading']['careful_reading']['passages'][1]

q1 = [
 (46, "What does the author mainly discuss in the passage?",
  ["The advantage of using social media in screening job candidates.",
   "The potentially invasive nature of social media in everyday life.",
   "Whether the benefits of social media outweigh the drawbacks.",
   "Whether social media should be used to screen job candidates."], 'D'),
 (47, "What might happen when social media is used to screen job candidates?",
  ["Moral or legal issues might arise.", "Company reputation might suffer.",
   "Sensational information might surface.", "Hiring decisions might be complicated."], 'A'),
 (48, "When could online personal information be detrimental to candidates?",
  ["When it is separated from context.", "When it is scrutinised by an employer.",
   "When it is magnified to a ruinous degree.", "When it is revealed to the human resources."], 'A'),
 (49, "How can employers use social media information to their advantage while avoiding unnecessary risks?",
  ["By tipping the delicate balance.", "By using it in a legitimate way.",
   "By keeping personal information on record.", "By separating relevant from irrelevant data."], 'B'),
 (50, "What does the author suggest doing before screening job candidates on social media?",
  ["Hiring professionals to navigate the whole process.",
   "Anticipating potential risks involved in the process.",
   "Seeking advice from management and legal experts.",
   "Stipulating a set of rules for asking specific questions."], 'C'),
]
q2 = [
 (51, "What trend has been observed in a report?",
  ["Food manufacturers' rising awareness of product safety.",
   "Food manufacturers' changing strategies to bolster profits.",
   "Consumers' growing demand for eye-catching food labels.",
   "Consumers' increasing desire for clear product information."], 'D'),
 (52, "What is the new marketing strategy of food manufacturers?",
  ["Stressing the absence of certain elements in their products.",
   "Articulating the unique nutritional value of their products.",
   "Supplying detailed information of their products.",
   "Designing transparent labels for their products."], 'A'),
 (53, "What point does the author make about non-GMO labels?",
  ["They are increasingly attracting customers' attention.",
   "They create lots of trouble for GMO food producers.",
   "They should be used more for vegetables and milk.",
   "They cause anxiety about food among consumers."], 'D'),
 (54, "What does the author say absence claims labels will do to food manufacturers?",
  ["Cause changes in their marketing strategies.", "Help remove stigma around their products.",
   "Erode consumer trust and reduce sales.", "Decrease support from food scientists."], 'C'),
 (55, "What does the author suggest food manufacturers do?",
  ["Take measures to lower the cost of food products.",
   "Exercise caution about the use of absence claims.",
   "Welcome new innovations in food processing.",
   "Promote efficiency and increase food variety."], 'B'),
]
careful = {'passages': [
    {'id': 1, 'text': p1['text'],
     'questions': [{'no': n, 'stem': s, 'options': o, 'answer': a} for n, s, o, a in q1]},
    {'id': 2, 'text': p2['text'],
     'questions': [{'no': n, 'stem': s, 'options': o, 'answer': a} for n, s, o, a in q2]},
]}

reading = {'banked_cloze': cloze, 'paragraph_matching': matching, 'careful_reading': careful}

# ---------------- keys ----------------
seq = {
    1: 'A', 2: 'C', 3: 'B', 4: 'C', 5: 'D', 6: 'D', 7: 'D', 8: 'A', 9: 'D', 10: 'C',
    11: 'B', 12: 'C', 13: 'A', 14: 'B', 15: 'A', 16: 'C', 17: 'D', 18: 'B', 19: 'B', 20: 'D',
    21: 'B', 22: 'C', 23: 'A', 24: 'C', 25: 'A',
    26: 'B', 27: 'H', 28: 'A', 29: 'L', 30: 'J', 31: 'M', 32: 'C', 33: 'E', 34: 'D', 35: 'O',
    36: 'G', 37: 'B', 38: 'K', 39: 'E', 40: 'L', 41: 'D', 42: 'F', 43: 'J', 44: 'A', 45: 'H',
    46: 'D', 47: 'A', 48: 'A', 49: 'B', 50: 'C', 51: 'D', 52: 'A', 53: 'D', 54: 'C', 55: 'B',
}
keys = {str(k): v for k, v in sorted(seq.items())}

patch = {'listening': listening, 'reading': reading, 'keys': keys}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('patch written', OUT)
print('cloze passage len', len(cloze_passage))
print('paragraph lens', [(l, len(t)) for l, t in paras])
