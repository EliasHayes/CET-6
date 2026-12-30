# -*- coding: utf-8 -*-
import json, sys, io, re
sys.stdout.reconfigure(encoding='utf-8')

PID = '2023-12-3'
cur = json.load(open(f'data/papers/{PID}.json', encoding='utf-8'))

# ---------------- banked cloze ----------------
passage = cur['reading']['banked_cloze']['passage']
reps = [
    ('____26___', '___26___'),
    ('____27___encou- rages', '___27___ encourages'),
    ('___28___suggests', '___28___ suggests'),
    ('and it is _ ___29___ that', 'and it is ___29___ that'),
    ('through _3l _ residential', 'through ___31___ residential'),
    ('studies of ___32___show', 'studies of ___32___ show'),
    ('more ____33___ spaces', 'more ___33___ spaces'),
    ('promotes ____34___,', 'promotes ___34___,'),
    ('that - ___35___less wealthy', 'that ___35___ less wealthy'),
]
for a, b in reps:
    assert a in passage, a
    passage = passage.replace(a, b)

for n in range(26, 36):
    c = passage.count(f'___%d___' % n)
    assert c == 1, (n, c)
print('cloze passage markers OK')

cloze = {
    'passage': passage,
    'word_bank': cur['reading']['banked_cloze']['word_bank'],
    'answers': {
        '26': 'G', '27': 'M', '28': 'A', '29': 'F', '30': 'E',
        '31': 'B', '32': 'I', '33': 'K', '34': 'D', '35': 'C',
    },
}

# ---------------- paragraph matching ----------------
paras = [
 ('A', "postponing the onset of dementia. Dementia refers to the loss of cognitive abilities, and one of its most common forms is Alzheimer's disease (\u963f\u5c14\u8328\u6d77\u9ed8\u6c0f\u75c5). At this time, the causes of the disease are not well understood, and consequently, there are no proven steps that people can take to prevent it. Nonetheless, some researchers have suggested that learning a foreign language might help delay the onset of dementia."),
 ('B', "To explore this possibility more deeply, let's look at some of the common misconceptions about dementia and the aging brain. First of all, dementia is not an inevitable part of the normal aging process. Most older adults do not develop Alzheimer's disease or other forms of dementia. It is also might experience difficulty finding the exact word we want or have trouble remembering the name of the person we just met. People with dementia have more serious problems, like feeling confused or getting lost in a familiar place. Think of it this way: If you forget where you parked your car at the mall, that's normal; if you forget how to drive a car, that may be a signal that something more serious is going on."),
 ('C', "The idea that dementia can be prevented is based on the comparison of the brain to a muscle. When people talk about the brain, they sometimes say things like \u201cIt is important to exercise your brain\" or \"To stay mentally fit, you have to give your brain a workout.\" Although these are colorful analogies, in reality the brain is not a muscle. Unlike muscles, the brain is always active and works even during periods of rest and sleep. In addition, although some muscle cells have a lifespan of only a few days, brain cells last a lifetime. Not only that, but it has been shown that new brain cells are being created throughout one's lifespan."),
 ('D', "While it makes for a colorful analogy, comparing the brain to a muscle is inaccurate and misleading. So, if the brain is not a muscle, can it still be exercised? Once again, researchers don't know for sure. There are now many computer, online, and mobile device applications that claim to be able to \u201ctrain your brain,\u201d and they typically tap into a variety of cognitive abilities. However, research suggests that although this type of training may improve one's abilities at the tasks themselves, they don't seem to improve other abilities. In other words, practicing a letter-detection task will, over time, improve your letter-detection skills, but it will not necessarily enhance your other perceptual abilities."),
 ('E', "However, there is some reason to believe that learning languages might be different. The best evidence that foreign language learning confers cognitive benefits comes from research with those who are already bilingual (\u53cc\u8bed\u7684). Bilingualism most commonly occurs when children are exposed to two languages, either in the home (mom speaks Dutch, dad speaks Spanish) or more formally in early schooling. But bilingualism certainly occurs in adulthood as well."),
 ('F', "Bilingualism and multilingualism are actually more common than you might think. In fact, it has been estimated that there are fewer monolingual speakers in the world than bilinguals and multilinguals. Although in many countries most inhabitants share just one language, other countries have several official languages. Switzerland, for example, has four official languages: German, French, Italian, and Romansh. Throughout large parts of Africa, Arabic, Swahili, French, and English are often known and used by individuals who speak a different, native language in their home than they do in the marketplace. So bilingualism and multilingualism are to be found throughout the world. And with regard to cognitive abilities, the research on those who speak more than one language paints an encouraging picture."),
 ('G', "For one thing, bilinguals are better at multitasking. One explanation of this superiority is that speakers of two languages are continually inhibiting one of their languages, and this process of inhibition confers general cognitive benefits to other activities. In fact, bilingual individuals outperform their monolingual counterparts on a variety of cognitive tasks, such as following complex instructions, and switching to new instructions. For the sake of completeness, it should be noted that the advantages of being bilingual are not universal across all cognitive domains. Bilingual individuals have been shown to have smaller vocabularies and to take longer in retrieving words from memory when compared to monolinguals. In the long run, however, the cognitive and linguistic advantages of being bilingual far outweigh these two drawbacks."),
 ('H', "If the benefits of being bilingual spill over to other aspects of cognition, then we would expect to see a lower incidence of Alzheimer's disease in bilinguals than in monolinguals, or at least a later onset of Alzheimer's for bilinguals. In fact, there is evidence to support this claim. The psychologist Ellen Bialystok and her colleagues obtained the histories of 184 individuals who had made use of a memory clinic in Toronto. For those who showed signs of dementia, the monolinguals in the sample had an average age of 71.4 years at time of onset. The bilinguals, in contrast, received their diagnosis at 75.5 years, on average. In a study of this sort, a difference of four years is highly significant, and could not be explained by other systematic differences between the two groups. For example, the monolinguals reported, on average, a year and a half more schooling than their bilingual counterparts, so the effect was clearly not due to formal education."),
 ('I', "A separate study, conducted in India, found strikingly similar results: bilingual patients developed symptoms of dementia 4.5 years later than monolinguals, even after other potential factors, such as gender and occupation, were controlled for. In addition, researchers have reported other positive effects of bilingualism for cognitive abilities in later life, even when the person acquired the language in adulthood. Crucially, Bialystok suggested that the positive benefits of being bilingual were only found in those who used both languages all the time."),
 ('J', "But encouraging as these kinds of studies are, they still have not established exactly how or why differences between bilinguals and monolinguals exist. Because these studies looked back at the histories of people who were already bilingual, the results can only say that a difference between the two groups was found, but not why that difference occurred. Further research is needed to determine what caused the differences in age of onset between the two groups."),
 ('K', "Other studies of successful aging suggest that being connected to one's community and having plenty of social interaction is also important in delaying or even preventing the onset of dementia. Once again, however, the results are far less clear than the popular media might lead you to believe. Older individuals who lead active social lives are, almost by definition, healthier than their counterparts who rarely leave their homes or interact with others. So we can't really say whether being socially active prevents the onset of dementia, or if people who don't have dementia are more likely to be socially active."),
 ('L', "But even if studying a foreign language is not a magical cure-all, there is one thing it will do: It will make you a better speaker of a foreign language. Doing that confers a whole host of advantages we do know about."),
]
for lab, txt in paras:
    assert len(txt) >= 60, (lab, len(txt))

match_ans = {'36': 'D', '37': 'F', '38': 'A', '39': 'K', '40': 'E',
             '41': 'I', '42': 'C', '43': 'G', '44': 'B', '45': 'H'}

matching_questions = []
for q in cur['reading']['paragraph_matching']['questions']:
    no = str(q['no'])
    matching_questions.append({'no': q['no'], 'statement': q['statement'], 'answer': match_ans[no]})
assert [q['no'] for q in matching_questions] == list(range(36, 46))

matching = {
    'paragraphs': [{'label': l, 'text': t} for l, t in paras],
    'questions': matching_questions,
}

# ---------------- careful reading ----------------
p1_text = cur['reading']['careful_reading']['passages'][0]['text']
p2_text = cur['reading']['careful_reading']['passages'][1]['text']
# strip appended Q51 stem+options from passage 2
cut = p2_text.find('5l. What do we learn')
assert cut > 0
p2_text = p2_text[:cut].rstrip()

p1_qs = []
p1_ans = {46: 'D', 47: 'A', 48: 'B', 49: 'A', 50: 'C'}
for q in cur['reading']['careful_reading']['passages'][0]['questions']:
    opts = list(q['options'])
    if q['no'] == 50:
        opts[1] = "To translate research reports into a language overseas readers can understand."
    p1_qs.append({'no': q['no'], 'stem': q['stem'], 'options': opts, 'answer': p1_ans[q['no']]})

p2_qs = [
    {'no': 51,
     'stem': "What do we learn about spiders in the UK since the middle ages?",
     'options': ["They have been generally misconceived.",
                 "They have adversely impacted crop growth.",
                 "They have been a constant reminder of bad luck.",
                 "They have made their presence felt when spinning webs."],
     'answer': 'A'},
    {'no': 52,
     'stem': "What have spiders been associated with in the UK for centuries?",
     'options': ["Harm.", "Evil.", "Suffering.", "Aggression."],
     'answer': 'B'},
    {'no': 53,
     'stem': "What partly accounts for the reduction in spiders' food supply?",
     'options': ["The long tradition of collecting insects.",
                 "Fast reproduction of their competitors.",
                 "Chemicals used for killing insects.",
                 "The extinction of a lot of wildlife."],
     'answer': 'C'},
    {'no': 54,
     'stem': "What is conservationists' biggest worry according to the passage?",
     'options': ["A variety of spiders are threatened due to pollution of marshes and wasteland.",
                 "Certain species of spiders are endangered due to loss of their natural homes.",
                 "An increasing number of spiders are being killed by deadly pesticides.",
                 "More and more spider species are found losing their ability to migrate."],
     'answer': 'B'},
    {'no': 55,
     'stem': "What wish does the author express close to the end of the passage?",
     'options': ["More people would recognise spiders' unique status in the ecosystem.",
                 "People would show greater enthusiasm for spiders than for butterflies.",
                 "There would be sufficient corridors for spiders to move along.",
                 "There would be more people appreciating spiders' splendour."],
     'answer': 'D'},
]

careful = {'passages': [
    {'id': 1, 'text': p1_text, 'questions': p1_qs},
    {'id': 2, 'text': p2_text, 'questions': p2_qs},
]}

# ---------------- keys ----------------
keys = {}
keys.update({str(n): v for n, v in zip(range(26, 36), ['G', 'M', 'A', 'F', 'E', 'B', 'I', 'K', 'D', 'C'])})
keys.update(match_ans)
keys.update({'46': 'D', '47': 'A', '48': 'B', '49': 'A', '50': 'C',
             '51': 'A', '52': 'B', '53': 'C', '54': 'B', '55': 'D'})
assert sorted(keys, key=int) == [str(i) for i in range(26, 56)]

patch = {
    'reading': {
        'banked_cloze': cloze,
        'paragraph_matching': matching,
        'careful_reading': careful,
    },
    'keys': keys,
}

with io.open(f'data/work/{PID}/patch.json', 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=2)
print('patch written')
