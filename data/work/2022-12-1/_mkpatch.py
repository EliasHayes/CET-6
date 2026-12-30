import json, sys, copy
sys.stdout.reconfigure(encoding='utf-8')

p = json.load(open('data/papers/2022-12-1.json', encoding='utf-8'))

# ---------- listening ----------
lq = copy.deepcopy(p['listening']['questions'])
by = {q['no']: q for q in lq}

by[11]['options'] = [
    "Produce a surprising healing effect.",
    "Weaken one's immunity in the long run.",
    "Make people more susceptible to illness.",
    "Provide protection against mental illnesses.",
]
by[25]['options'] = [
    "He was arrested for stealing money from four fountain cleaners.",
    "He was sentenced to 34 years' imprisonment.",
    "He collected rare coins from around the world.",
    "He stole a lot of money from a fountain with a magnetic stick.",
]
by[10]['options'][3] = "To reflect on their causes."
by[15]['options'][3] = "Check only when necessary."
by[22]['options'][1] = "Blocking the fountains' works."

ans = {1:'A',2:'B',3:'A',4:'D',5:'C',6:'C',7:'D',8:'B',9:'B',10:'A',
       11:'C',12:'D',13:'D',14:'B',15:'A',16:'D',17:'A',18:'B',19:'C',
       20:'A',21:'B',22:'B',23:'C',24:'C',25:'D'}
for q in lq:
    q['answer'] = ans[q['no']]

listening = {'has_audio': p['listening']['has_audio'],
             'audio': p['listening']['audio'],
             'questions': lq}

# ---------- reading ----------
reading = copy.deepcopy(p['reading'])

cloze = reading['banked_cloze']
cloze['passage'] = (
    "During the summer, when I was a visiting poet at a residency out of state, an angry, confused woman "
    "wandered into my class and said: I have three guns and I want to use them.\" We all ___26___. It was not "
    "clear if she had the guns, but we each know that, when we teach in America, we are already in danger. "
    "I was dizzy with fear. The woman, who later turned out to be a schizophrenic (精神分裂症患者) "
    "without ___27___ to her medications, was, by some force, wrestled out and ___28___ away, then put in a "
    "hospital for observation, in a step that was actually safer for everyone than any one of us pressing charges. "
    "My class went on; we talked about poems. But despite the fact that the rest of our days on campus passed "
    "___29___, I was rattled. I couldn't shake the sense that in this country we always live at ___30___ risk. "
    "A few months later, crisis ___31___ again. While my husband was locking his bike to drop off our "
    "___32___ reason, she bent down, picked up our daughter, and began to carry her down the street. It was so "
    "fast and confusing that my daughter ___33___ cried. My husband, in a burst of speed, chased the woman "
    "and reclaimed our daughter. The woman, clearly confused, retreated into the public library. A ___34___ of "
    "homeless people who generally know the other homeless in the area said they did not recognize the "
    "woman. The woman was so clearly unwell that when she was taken into custody she was incoherent. "
    "Heartbreakingly, she called our daughter by the name of someone else's child. Each part of the episode "
    "was as haunting as it was ___35___."
)
cloze['answers'] = {"26":"F","27":"A","28":"E","29":"K","30":"G","31":"N","32":"B","33":"C","34":"I","35":"O"}

# ---- paragraph matching: split merged H into H + I + J + K + L ----
pm = reading['paragraph_matching']
old = {x['label']: x['text'] for x in pm['paragraphs']}
H = old['H']
i_i = H.index('Instead, 43-year-old')
i_j = H.index('J) On a chilly December afternoon')
i_k = H.index('K) But in some ways')
i_l = H.index('L) player.')
tH = H[:i_i].strip()
tI = H[i_i:i_j].strip()
tJ = H[i_j:i_k].strip()
tK = H[i_k:i_l].strip()
tL = H[i_l:].strip()
assert tJ.startswith('J) ')
tJ = tJ[3:]
assert tK.startswith('K) ')
tK = tK[3:]
assert tL.startswith('L) player. ')
tL = tL[len('L) player. '):]
tK = tK.rstrip("'")
tI = tI.rstrip()

paras = []
for lab in ['A','B','C','D','E','F','G']:
    paras.append({'label': lab, 'text': old[lab]})
paras.append({'label':'H','text':tH})
paras.append({'label':'I','text':tI})
paras.append({'label':'J','text':tJ})
paras.append({'label':'K','text':tK})
paras.append({'label':'L','text':tL})

man = {36:'E',37:'I',38:'D',39:'A',40:'F',41:'K',42:'H',43:'I',44:'C',45:'G'}
qs = []
for q in pm['questions']:
    q2 = dict(q)
    q2['answer'] = man[q['no']]
    qs.append(q2)
pm['paragraphs'] = paras
pm['questions'] = qs

# ---- careful reading answers ----
cr = reading['careful_reading']
can = {46:'A',47:'B',48:'B',49:'A',50:'D',51:'B',52:'C',53:'A',54:'C',55:'D'}
for ps in cr['passages']:
    for q in ps['questions']:
        q['answer'] = can[q['no']]
        if q['no'] == 55:
            q['options'][3] = "They improve people's livelihood without harming the environment."

# ---------- keys ----------
keys = {}
for q in lq:
    keys[str(q['no'])] = q['answer']
for k, v in cloze['answers'].items():
    keys[k] = v
for q in qs:
    keys[str(q['no'])] = q['answer']
for ps in cr['passages']:
    for q in ps['questions']:
        keys[str(q['no'])] = q['answer']
keys = {str(i): keys[str(i)] for i in range(1, 56)}

patch = {'listening': listening, 'reading': reading, 'keys': keys}
with open('data/work/2022-12-1/patch.json', 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=2)

print('keys:', keys)
print('paras:', [(x['label'], len(x['text'])) for x in paras])
print('cloze blanks ok:', all(cloze['passage'].count('___%d___' % n) == 1 for n in range(26, 36)))
