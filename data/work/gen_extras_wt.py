# -*- coding: utf-8 -*-
import sys, os, re, json

sys.stdout.reconfigure(encoding='utf-8')

WORK = r'D:\allproject\trae\CET-6'
OUT = os.path.join(WORK, 'data', 'extras')
PAPERS = os.path.join(WORK, 'data', 'papers')

T2020 = (
    "Dream of the Red Chamber is a novel written by Cao Xueqin in the 18th century. "
    "Based on his own miserable personal experience, Cao Xueqin tells a tragic love story "
    "between Jia Baoyu and Lin Daiyu. There exist about 30 main characters and more than "
    "400 minor characters in the book, each of whom is portrayed vividly with distinctive "
    "personalities. The novel gives a detailed description of the rise and fall of the four "
    "aristocratic families, reflecting the hidden crises and complex social conflicts of "
    "the feudal society.\n\n"
    "Dream of the Red Chamber, which combines realism and romanticism, has strong artistic "
    "appeal. It is universally regarded as the greatest novel in China as well as one of the "
    "greatest literary creations in the world."
)

E2020 = (
    "The famous saying \"Beauty of the soul is the essential beauty.\" has long been accepted "
    "by the public, which tells us that a person's inner beauty is much more important than "
    "his outer beauty.\n\n"
    "Firstly, inner beauty is something that will last forever in the person. But outer beauty "
    "is all about your appearance, which will not remain the same as time goes by. Secondly, "
    "there is no way outer beauty can exist without inner beauty. It is the soul of the person "
    "that reflects in his face. And a dark heart will never be able to reflect the sincerity "
    "and the joy that a heart full of light can. Thirdly, the way you look is not the key "
    "factor that will ensure you have harmonious relationships in your life. The inner beauty "
    "could make sure you go about creating blissful and healthy relationships.\n\n"
    "In a word, beauty is not in your appearance, not in your identity, but in your soul."
)

T2022 = (
    "The Zhaozhou Bridge, which was constructed in the Sui Dynasty around 605 AD, is 50.82 "
    "meters long, 9.6 meters wide with a span of 37.37 meters. Li Chun, a genius architect, "
    "designed and supervised its construction. The Zhaozhou Bridge features a novel structure "
    "and graceful shape. The bridge has a main arch with two minor arches on its ends to help "
    "release floodwater, reduce the total weight of the bridge and save the stone. Since its "
    "completion, the bridge has stood the tests of numerous floods and earthquakes, but its "
    "main structure remains intact and still in use today. The Zhaozhou Bridge is a pioneering "
    "undertaking in the history of world bridge construction, and an outstanding achievement "
    "in the history of the Chinese ancient civilization. Bridges with similar design did not "
    "appear in Europe until the 14th century, 700 years later than the Zhaozhou Bridge."
)

E2022 = (
    "Nowadays more and more people take delight in offering help to the needy. Helping others "
    "in need is one of the traditional virtues of the Chinese nation. Thus it deserves more "
    "attention and applause.\n\n"
    "In the first place, people who give a helping hand to others are more likely to gain a "
    "sense of accomplishment and happiness. Besides, the most remarkable significance of "
    "helping the needy is that people who have received warmness and kindness are more likely "
    "to pass on this love to others. Last but not least, this sort of exemplary behavior plays "
    "a vital role in cultivating children's awareness of caring for others, which makes a lot "
    "of sense in creating a more civilized and harmonious society.\n\n"
    "As the old saying goes, roses given, fragrance in hand. I really believe that a brighter "
    "future is awaiting us as long as everyone is ready for giving a hand to other people at "
    "any time."
)

DATA = {
    '2020-09-3': {
        'translation': {'reference_en': T2020},
        'writing': {
            'sample_essay': E2020,
            'outline_points': [
                '开头：引出谚语“灵魂之美才是本质之美”，说明内在美远比外在美重要',
                '主体：分三点阐述内在美持久不变、映照于外表、成就和谐人际关系',
                '结尾：用 In a word 总结，重申美不在外表与身份，而在于灵魂',
            ],
        },
    },
    '2022-06-3': {
        'translation': {'reference_en': T2022},
        'writing': {
            'sample_essay': E2022,
            'outline_points': [
                '开头：照抄给定句，指出助人是中华民族传统美德，值得更多关注与赞扬',
                '主体：以三组过渡词分述助人带来成就感、善意得以传递、培养关爱他人之心',
                '结尾：引用谚语“赠人玫瑰，手留余香”，展望人人互助的美好未来',
            ],
        },
    },
}

CJK = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')


def words(s):
    return len(re.findall(r"[A-Za-z][A-Za-z'\-]*", s))


def check(pid):
    d = DATA[pid]
    ref = d['translation']['reference_en']
    ess = d['writing']['sample_essay']
    paras = [p for p in ess.split('\n\n') if p.strip()]
    paper = json.load(open(os.path.join(PAPERS, pid + '.json'), encoding='utf-8'))
    opening = (paper.get('writing') or {}).get('opening_sentence') or ''
    ok_open = True
    if opening:
        ok_open = ess.strip().startswith(opening)
    print('---', pid)
    print('  reference_en words:', words(ref), 'CJK:', len(CJK.findall(ref)), 'ok:', 120 <= words(ref) <= 200)
    print('  sample_essay words:', words(ess), 'paras:', len(paras),
          'CJK:', len(CJK.findall(ess)), 'ok:', 150 <= words(ess) <= 200 and len(paras) == 3)
    print('  opening_sentence match:', ok_open, '|', opening[:60])
    for i, o in enumerate(d['writing']['outline_points'], 1):
        print('  outline', i, 'len:', len(o), 'ok:', 20 <= len(o) <= 35)
    return True


def main():
    for pid in DATA:
        p = os.path.join(OUT, pid + '.json')
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(DATA[pid], f, ensure_ascii=False, indent=1)
            f.write('\n')
        print('written', p)
    for pid in DATA:
        check(pid)


main()
