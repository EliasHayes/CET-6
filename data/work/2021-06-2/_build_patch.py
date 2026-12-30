# -*- coding: utf-8 -*-
import json, sys, os
sys.stdout.reconfigure(encoding='utf-8')
p = 'data/papers/2021-06-2.json'
d = json.load(open(p, encoding='utf-8'))

# ---------------- listening ----------------
L = [
 (1,'A',['Weird.','Efficient.','Tolerant.','Toxic.'],'D'),
 (2,'A',['They are arrogant.','They are ignorant.','They are ambitious.','They are accommodating.'],'D'),
 (3,'A',['They can think big.','They can air their views.','They can break conventions.','They can work flexible hours.'],'B'),
 (4,'A',["It can alter people's mindsets.",'It can lead to new discoveries.','It enables people to learn and grow.','It is conducive to critical thinking.'],'C'),
 (5,'A',['He kept looking for the best place to stay.','He met many tourists from other countries.','He had a great time sightseeing and relaxing.','He managed to visit a different city each day.'],'A'),
 (6,'A',['Prioritize what is essential to their best advantage.','Stretch out the process in search of the optimal.','Deliberate the consequences that may occur.','Take all relevant factors into consideration.'],'B'),
 (7,'A',['Time pressure.','Tight budget.','Modern technology.','Fierce competition.'],'C'),
 (8,'A',['Research as many different options as possible.','Avoid going over the same options repeatedly.','Focus on what is practical.','Trust their gut instinct.'],'B'),
 (9,'B',['It is beneficial to poor as well as rich communities.',"It is conducive to children's future development.",'It is welcome to parents but not to children.','It is not of much help to younger children.'],'D'),
 (10,'B',['It may put some students in remote areas at a disadvantage.','It gives the majority of students ready access to their teachers.','It effectively improves the learning quality of students in rural areas.','It can bridge the learning gap between kids of different backgrounds.'],'A'),
 (11,'B',['Diligent students tend to do their homework independently.','The focus of homework should always be on school subjects.',"Doing homework exerts a positive effect on kids' personality development.",'The benefits of doing homework vary widely from individual to individual.'],'C'),
 (12,'B',['It was something he apologized for later.','It was ridiculed by the New York Times.','It was a forty-nine-year plan.','It was considered visionary.'],'B'),
 (13,'B',['It was of great significance to rocket science.','It was completed in the state of New Mexico.','It was somehow delayed about 12 minutes.','It failed due to a sudden change of weather.'],'A'),
 (14,'B',['A laboratory and test range was already set up there.','Its climate was ideal for year-round rocket launching.','A weather expert invited him to go there for his mission.','Its remote valleys were appealing to him and his family.'],'B'),
 (15,'B',['He won an award from the US government for his work.','He gained recognition from rocket scientists worldwide.','He was granted over 200 patents in rocket technology.','He boosted the military strength of the United States.'],'C'),
 (16,'C',['It requires entrepreneurial experience.','It is usually financially rewarding.','It can be quite frustrating.','It can be rather risky.'],'D'),
 (17,'C',['It contributes to rapid business expansion.','It inspires willingness to make sacrifices.','It reduces conflict among team members.','It encourages creation and innovation.'],'C'),
 (18,'C',['They have unrealistic expectations.','They often work without any pay.','Few can find willing investors.','Many are idealistic dreamers.'],'B'),
 (19,'C',['They have better dietary habits.','They bear fewer social responsibilities.','They are born with a stronger ability to socialize.','They are better able to survive or handle disease.'],'D'),
 (20,'C',['They have a limited reproductive ability.','They depend on adequate sleep to thrive.',"They keep dividing throughout one's life.",'They strengthen with regular exercise.'],'A'),
 (21,'C',['The process of ageing can ultimately be brought under control.','Improved health care for the elderly will contribute to longevity.','Prevention of heart disease and stroke will increase life expectancy.','The resolution of age-related diseases will solve the mystery of ageing.'],'D'),
 (22,'C',['They are reluctant to follow instructions.','They fail to answer emails promptly.','They cannot understand directives.','They do not show due respect.'],'A'),
 (23,'C',['They have not been trained to follow the rules.','They are not satisfied with the management.','They want to avoid unnecessary losses.','They find their voice go unheeded.'],'B'),
 (24,'C',['When they are on good terms with their managers.','When they find their job goals easily attainable.','When they find their supervisors helpful.','When they are financially motivated.'],'C'),
 (25,'C',['They are a useless tool for managers to change employee behavior.','They prove to be a good means for managers to give instructions.','They should be reserved for urgent communication.','They are seldom used for sharing confidential data.'],'A'),
]
lq = [{'no': no, 'section': sec, 'options': opts, 'answer': ans} for no, sec, opts, ans in L]

# ---------------- cloze ----------------
bc = d['reading']['banked_cloze']
ps = bc['passage']
ps = ps.replace(' 六级2021年6月26 ', ' ')
ps = ps.replace(' F) expended', '')
ps = ps.replace('____35___', '___35___')
ps = ps.replace('if all begins', 'it all begins')
bc['passage'] = ps
for w in bc['word_bank']:
    if w['key'] == 'F':
        w['word'] = 'expended'
cloze_ans = dict(zip(range(26, 36), ['O','F','A','E','G','D','B','L','J','C']))
bc['answers'] = {str(n): a for n, a in cloze_ans.items()}

# ---------------- matching ----------------
pm = d['reading']['paragraph_matching']
stmts = [
 (36,'The total amount of damage to Notre Dame Cathedral can be assessed only when its structure is considered safe.','I'),
 (37,'Once again people began to argue whether Notre Dame Cathedral was going to collapse even without the fire.','C'),
 (38,'The Notre Dame Cathedral catastrophe was said to have helped unite the French nation.','K'),
 (39,'The roof of Notre Dame Cathedral was built with large numbers of densely laid-out wood beams.','F'),
 (40,'Renovation workers of Notre Dame Cathedral were questioned to find out the cause of the accident.','B'),
 (41,"Had the bell towers' wooden frames burned down, the heavy bells would have crashed down.",'H'),
 (42,"The timely action of the firefighters prevented the fire from reaching the Cathedral's bell towers.",'A'),
 (43,'Apart from the fire, the water used to extinguish it also caused a lot of damage to Notre Dame Cathedral.','J'),
 (44,'There has been argument over the years as to who should pay for the restoration of Notre Dame Cathedral.','D'),
 (45,'News of the Notre Dame Cathedral catastrophe instantly caught media attention throughout the world.','G'),
]
pm['questions'] = [{'no': n, 'statement': s, 'answer': a} for n, s, a in stmts]

# ---------------- careful ----------------
cr = d['reading']['careful_reading']
q = {}
for ps_ in cr['passages']:
    for x in ps_['questions']:
        q[x['no']] = x
q[47]['answer'] = 'C'
q[48]['stem'] = 'What does Professor D. B. Dowd argue in his book?'
q[48]['options'] = [
 'Everybody is born with the capacity to draw.',
 'Drawing is a skill that requires special training.',
 'The value of drawing tends to be overestimated.',
 'Drawing should be redefined as a realistic illusion.',
]
q[48]['answer'] = 'A'
q[54]['answer'] = 'B'
q[53]['options'] = [o.replace(', It benefits', 'It benefits').strip() for o in q[53]['options']]

# ---------------- keys ----------------
keys = {}
for no, sec, opts, ans in L:
    keys[str(no)] = ans
for n, a in cloze_ans.items():
    keys[str(n)] = a
for n, s, a in stmts:
    keys[str(n)] = a
careful_ans = {46:'A',47:'C',48:'A',49:'D',50:'D',51:'B',52:'C',53:'A',54:'B',55:'C'}
for n, a in careful_ans.items():
    keys[str(n)] = a

patch = {
 'listening': {'questions': lq},
 'reading': {'banked_cloze': bc, 'paragraph_matching': pm, 'careful_reading': cr},
 'keys': {str(n): keys[str(n)] for n in range(1, 56)},
}
os.makedirs('data/work/2021-06-2', exist_ok=True)
with open('data/work/2021-06-2/patch.json', 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('patch written; cloze passage len =', len(ps))
print(json.dumps(patch['keys'], ensure_ascii=False))
