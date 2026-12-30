# -*- coding: utf-8 -*-
"""为 2020-12-1 生成 patch.json（答案全部来自 data/raw/2020-12-1_ans.txt 的答案详解）。"""
import json, os, sys, copy

sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
PID = '2020-12-1'
paper = json.load(open(os.path.join(ROOT, 'data', 'papers', PID + '.json'), encoding='utf-8'))

# ---------------- listening ----------------
LIS_ANS = {
    1: 'B', 2: 'B', 3: 'A', 4: 'D', 5: 'C', 6: 'D', 7: 'C', 8: 'A', 9: 'C', 10: 'D',
    11: 'B', 12: 'A', 13: 'D', 14: 'B', 15: 'C', 16: 'B', 17: 'A', 18: 'C', 19: 'D',
    20: 'B', 21: 'C', 22: 'A', 23: 'D', 24: 'A', 25: 'D',
}
lis = copy.deepcopy(paper['listening'])
for q in lis['questions']:
    q['answer'] = LIS_ANS[q['no']]
    if q['no'] == 19:
        q['options'][0] = 'All respondents were afraid of making a high expense claim.'
    if q['no'] == 25:
        q['options'][3] = "Teenagers' emotions are more intense."

# ---------------- reading ----------------
rd = copy.deepcopy(paper['reading'])

# --- banked cloze answers ---
rd['banked_cloze']['answers'] = {
    '26': 'A', '27': 'E', '28': 'J', '29': 'N', '30': 'G',
    '31': 'M', '32': 'B', '33': 'L', '34': 'H', '35': 'O',
}

# --- paragraph matching ---
old = {p['label']: p['text'] for p in rd['paragraph_matching']['paragraphs']}
paras = [
    ('A', old['A']),
    ('B', old['B']),
    ('C', old['C']),
    ('D', old['D']),
    ('E', old['E']),
    ('F', old['F']),
    ('G', "physical interaction of all things within a defined or contained environment by using artificial intelligence and machine learning."),
    ('H', "Remote sensors enable algorithms (算法) to interpret a field's environment as statistical data that can be understood and useful to farmers for decision-making. Algorithms process the data, adapting and learning based on the data received. The more inputs and statistical information collected, the better the algorithm will be at predicting a range of outcomes. And the aim is that farmers can use this artificial intelligence to achieve their goal of a better harvest through making better decisions in the field."),
    ('I', "In 2011, IBM, through its R&D Headquarters in Haifa, Israel, launched an agricultural cloud-computing project. The project, in collaboration with a number of specialized IT and agricultural partners, had one goal in mind-to take a variety of academic and physical data sources from an agricultural environment and turn these into automatic predictive solutions for farmers that would assist them in making real-time decisions in the field."),
    ('J', "Interviews with some of the IBM project team members at the time revealed that the team believed it was entirely possible to \"algorithm\" agriculture, meaning that algorithms could solve any problem in the world. Earlier that year, IBM's cognitive learning system, Watson, competed in the game Jeopardy against former winners Brad Rutter and Ken Jennings with astonishing results. Several years later, Watson went on to produce ground-breaking achievements in the field of medicine."),
    ('K', "So why did the project have such success in medicine but not agriculture? Because it is one of the most difficult fields to contain for the purpose of statistical quantification. Even within a single field, conditions are always changing from one section to the next. There's unpredictable weather, changes in soil quality, and the ever-present possibility that pests and diseases may pay a visit. Growers may feel their prospects are good for an upcoming harvest, but until that day arrives, the outcome will always be uncertain."),
    ('L', "By comparison, our bodies are a contained environment. Agriculture takes place in nature, among ecosystems of interacting organisms and activity, and crop production takes place within that ecosystem environment. But these ecosystems are not contained. They are subject to climatic occurrences such as weather systems, which impact upon hemispheres as a whole, and from continent to continent. Therefore, understanding how to manage an agricultural environment means taking literally many hundreds if not thousands of factors into account."),
    ('M', "What may occur with the same seed and fertilizer program in the United States' Midwest region is almost certainly unrelated to what may occur with the same seed and fertilizer program in Australia or South Africa. A few factors that could impact on variation would typically include the measurement of rain per unit of a crop planted, soil type, patterns of soil degradation, daylight hours, temperature and so forth."),
    ('N', "So the problem with deploying machine learning and artificial intelligence in agriculture is not that scientists lack the capacity to develop programs and protocols to begin to address the biggest of growers' concerns; the problem is that in most cases, no two environments will be exactly alike, which makes the testing, validation and successful rollout of such technologies much more laborious than in most other industries."),
    ('O', "Practically, to say that AI and Machine Learning can be developed to solve all problems related to our physical environment is to basically say that we have a complete understanding of all aspects of the interaction of physical or material activity on the planet. After all, it is only through our understanding of 'the nature of things' that protocols and processes are designed for the rational capabilities of cognitive systems to take place. And, although AI and Machine Learning are teaching us many things about how to understand our environment, we are still far from being able to predict critical outcomes in fields like agriculture purely through the cognitive ability of machines."),
    ('P', "Backed by the venture capital community, which is now investing billions of dollars in the sector, most agricultural technology startups today are pushed to complete development as quickly as possible and then encouraged to flood the market as quickly as possible with their products."),
    ('Q', "This usually results in a failure of a product, which leads to skepticism from the market and delivers a blow to the integrity of Machine Learning technology. In most cases, the problem is not that the technology does not work, the problem is that industry has not taken the time to respect that agriculture is one of the most uncontained environments to manage. For technology to truly make an impact on agriculture, more effort, skills, and funding is needed to test these technologies in farmers' fields."),
    ('R', "There is huge potential for artificial intelligence and machine learning to revolutionize agriculture by integrating these technologies into critical markets on a global scale. Only then can it make a difference to the grower, where it really counts."),
]
rd['paragraph_matching']['paragraphs'] = [{'label': l, 'text': t} for l, t in paras]

MATCH_ANS = {36: 'D', 37: 'L', 38: 'E', 39: 'N', 40: 'F', 41: 'Q', 42: 'H', 43: 'C', 44: 'K', 45: 'M'}
MATCH_STMT = {
    36: "Farmers will not profit from replanting once they have applied most of the fertilizer and other chemicals to their fields.",
    37: "Agriculture differs from the medical science of the human body in that its environment is not a contained one.",
    38: "The agronomist is sure that he will obtain a near accurate count of plant population with his software.",
    39: "The application of artificial intelligence to agriculture is much more challenging than to most other industries.",
    40: "Even the farmers know the data provided by the UAV is not correct.",
    41: "The pressure for quick results leads to product failure, which, in turn, arouses doubts about the applicability of AI technology to agriculture.",
    42: "Remote sensors are aimed to help farmers improve decision-making to increase yields.",
    43: "The farmer expects the software to tell him whether he will have to replant any parts of his farm fields.",
    44: "Agriculture proves very difficult to quantify because of the constantly changing conditions involved.",
    45: "The same seed and fertilizer program may yield completely different outcomes in different places.",
}
rd['paragraph_matching']['questions'] = [
    {'no': n, 'statement': MATCH_STMT[n], 'answer': MATCH_ANS[n]} for n in range(36, 46)
]

# --- careful reading answers ---
CAREFUL_ANS = {46: 'B', 47: 'A', 48: 'C', 49: 'D', 50: 'C', 51: 'D', 52: 'A', 53: 'D', 54: 'C', 55: 'B'}
for ps in rd['careful_reading']['passages']:
    for q in ps['questions']:
        q['answer'] = CAREFUL_ANS[q['no']]
        if q['no'] == 55:
            q['options'][3] = 'Study the long-term impact of climate change on food production.'

# ---------------- keys ----------------
keys = {}
for n in range(1, 26):
    keys[str(n)] = LIS_ANS[n]
for n in range(26, 36):
    keys[str(n)] = rd['banked_cloze']['answers'][str(n)]
for n in range(36, 46):
    keys[str(n)] = MATCH_ANS[n]
for n in range(46, 56):
    keys[str(n)] = CAREFUL_ANS[n]

patch = {'listening': lis, 'reading': rd, 'keys': keys}
out = os.path.join(ROOT, 'data', 'work', PID, 'patch.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('written', out)
print('keys', json.dumps(keys, ensure_ascii=False))
