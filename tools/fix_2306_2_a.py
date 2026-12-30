# -*- coding: utf-8 -*-
"""补足 2023-06-2 被截短的 6 条 a 字段（80~180 字），依据答案册精析/避错。"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
NEW = {
 8: "女士问男士凭什么胜任这份工作，男士先提热爱足球，再说公司在体育咨询方面的工作很酷、自己的语言技能将来有用；句（8）明确给出他精通英语、西班牙语，法语可工作交流，故 B 正确。C 项把公司业务当成他的知识储备，A、D 项原文未提。",
 18: "讲者说本研究的结果与近期其他研究相吻合：短暂休息与更高水平的日常工作表现相关，即网络偷懒可能是一种短暂休息、有助于恢复，故 A 正确。D 项与原文相反，原文说沉迷上网的员工 less likely to want to quit；B、C 项曲解了研究的着眼点。",
 21: "句（21）说 1872 年 4 月 10 日内布拉斯加庆祝了第一个非官方植树节，向植树最多的县市和个人颁奖，当天全州共种下一百万棵树，故 B 正确。D 项的“Tree Planters State”别称是 1885 年以后才有的，与这一天不对应。",
 22: "题干问 1990 年代被普遍接受的假设。句（22）指出“走出非洲”模型认为现代人约 20 万年前起源于非洲，约 6 万年前之后扩散到欧亚，故 D 正确。A 项“数十年内扩散”与 sometime after 60,000 years ago 不符，B、C 项原文无据。",
 24: "讲者先问人类为何离开非洲：若已适应环境、资源充足就无迁徙理由；非洲猴子的牙齿数百万年不变，正因它们找到了适合的地方。故举此例是为说明人类迁徙必有原因，A 正确。D 项把“食物充足”当成例子结论，属因果倒置。",
 48: "第四段指出，心理学家、儿童发展专家和教育工作者援引的研究表明，这种从摇篮延续至坟墓的消费主义正导致自卑、抑郁等精神疾病发病率上升，即终生消费主义带来更多心理问题，故 A 正确。B、C、D 项均取自第五段末句，属答非所问。",
}
for part in ['listening', 'reading']:
    fp = f'{ROOT}/data/analysis/2023-06-2_{part}.json'
    items = json.load(open(fp, encoding='utf-8'))
    for it in items:
        if it['no'] in NEW:
            it['a'] = NEW[it['no']]
            print(it['no'], len(it['a']))
    json.dump(items, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
