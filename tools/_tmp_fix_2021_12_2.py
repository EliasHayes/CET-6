# -*- coding: utf-8 -*-
import json, sys, io
sys.stdout.reconfigure(encoding='utf-8')
fix = {
 'listening': {
  11: "短文结尾说，某些蝙蝠更多用听觉是 adaptation to a particular lifestyle（适应特定生活方式）的结果，眼睛仍有功能，B 项正确。A 项“弥补天生无视觉”与原文“没有蝙蝠天生失明”矛盾；C 项“便于长途飞行”错，视觉才用于长途；D 项“适应多变天气”无依据。",
 },
 'reading': {
  38: "C 段首句说，舍伦贝格长期怀疑（skeptical）支持“音乐教育能提高儿童抽象推理、数学或语言能力”的科学研究。题干 doubtful 即 skeptical，children's intelligence 概括 abstract reasoning, math, or language skills，故答案 C。B 段只交代 2004 年的实验设计，未涉其怀疑态度。",
  39: "G 段首句说，计算评估后舍伦贝格得出结论：大部分文章错误地声称音乐训练有因果效应。题干 came to the conclusion、most of the papers、wrong claim 分别对应 concluded、the majority of the articles、erroneously claimed，故答案 G。E 段只说结果表明同行确实这么做，未提“多数文章”这一统计结论。",
  41: "H 段末句说，许多实验（many experiments）表明音乐训练能提高某些听觉能力，如从背景噪音中过滤声音、区分辅音 b 和 g。题干 lots of experiments、demonstrated、better differentiate certain sounds 分别对应 many experiments、shown 与 distinguishing the consonants，故答案 H。J 段主旨是纵向研究的必要性。",
  42: "D 段第三、四句说，约十年后的 2013 年，教育捐赠基金会资助了一项规模更大的研究，结果未能证实舍伦贝格的发现。题干 a larger study、some ten years later、were not supported 分别对应 a bigger study、nearly a decade later、failed to confirm，故答案 D。B 段讲的是 2004 年他本人 144 人的实验。",
  43: "J 段说，神经心理学家詹克同意“这些研究大多不允许因果推论”，并指出像舍伦贝格一样，真正了解音乐课效果的唯一办法是 run longitudinal studies（做长期追踪比较）。题干 shares Schellenberg's view、long-term developmental studies 分别对应 like Schellenberg、longitudinal studies，故答案 J。K、L 段是已有人在做纵向研究。",
  45: "I 段末句说，他承认练习确实会改变大脑，但值得怀疑的是“这些改变会影响其他脑区”这一断言。题干 admits、change certain areas of the brain、doubts 分别对应 he allows、Practice does change the brain、what is questionable，故答案 I。H 段讲可塑性作为因果解释依据，并未质疑。",
 },
}
for part, m in fix.items():
    p = 'data/analysis/2021-12-2_%s.json' % part
    d = json.load(open(p, encoding='utf-8'))
    for it in d:
        if it['no'] in m:
            it['a'] = m[it['no']]
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(part, 'updated')
for part in ('listening', 'reading'):
    d = json.load(open('data/analysis/2021-12-2_%s.json' % part, encoding='utf-8'))
    print(part, 'max', max(len(x['a']) for x in d), 'min', min(len(x['a']) for x in d))
