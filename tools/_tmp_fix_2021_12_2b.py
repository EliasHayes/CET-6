# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
fix = {
 38: "C 段首句说，舍伦贝格长期怀疑（skeptical）支持“音乐教育能提高儿童抽象推理、数学或语言能力”的科学研究。题干 doubtful 即 skeptical，children's intelligence 概括 abstract reasoning, math, or language skills，故答案 C。B 段只交代 2004 年实验设计。",
 39: "G 段首句说，计算评估后舍伦贝格得出结论：大部分文章错误地声称音乐训练有因果效应。题干 came to the conclusion、most of the papers 分别对应 concluded、the majority of the articles，故答案 G。E 段只说同行确实这么做，未提“多数文章”这一统计结论。",
 41: "H 段末句说，许多实验（many experiments）表明音乐训练能提高某些听觉能力，如从背景噪音中过滤声音、区分辅音 b 和 g，与题干 lots of experiments、demonstrated、better differentiate 一一对应，故答案 H。J 段主旨是纵向研究的必要性。",
 42: "D 段第三、四句说，约十年后的 2013 年，教育捐赠基金会资助了一项规模更大的研究，结果未能证实舍伦贝格的发现。题干 a larger study、some ten years later 分别对应 a bigger study、nearly a decade later，故答案 D。B 段讲的是 2004 年他本人 144 人的实验。",
 43: "J 段说，詹克同意“这些研究大多不允许因果推论”，并认为像舍伦贝格一样，真正了解音乐课效果的唯一办法是 run longitudinal studies。题干 shares Schellenberg's view、long-term developmental studies 对应 like Schellenberg、longitudinal studies，故答案 J。K、L 段是已有人在做纵向研究。",
 45: "I 段末句说，他承认练习确实会改变大脑，但值得怀疑的是“这些改变会影响其他脑区”这一断言。题干 admits、change certain areas of the brain 对应 he allows、Practice does change the brain，doubts 对应 what is questionable，故答案 I。H 段未质疑可塑性。",
 51: "第一段说，新近研究发现，人数虽少但在增长的劳动者在某种程度上受“权益感”（a sense of entitlement）影响：工作对他们“不在于能贡献什么，而更在于能得到什么”，他们总认为自己应得特殊待遇与丰厚奖励，即应得多于实际所得，故 B 正确。A 项与“更看重索取”相反；C 项偏离，原文说权益感会降低其满意度；D 项把后果当成目的。",
}
p = 'data/analysis/2021-12-2_reading.json'
d = json.load(open(p, encoding='utf-8'))
for it in d:
    if it['no'] in fix:
        it['a'] = fix[it['no']]
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('max', max(len(x['a']) for x in d), 'min', min(len(x['a']) for x in d))
for it in d:
    if len(it['a']) > 182:
        print(it['no'], len(it['a']))
