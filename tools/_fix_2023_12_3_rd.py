# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
p = "data/analysis/2023-12-3_reading.json"
d = json.load(open(p, encoding="utf-8"))
m = {x["no"]: x for x in d}
m[43]["ev"] = "bilingual individuals outperform their monolingual counterparts on a variety of cognitive tasks"
m[54]["ev"] = "conservationists are most concerned about those varieties that are threatened due to habitat loss and fragmentation"
m[26]["a"] = "城市改良带来巨大好处，但也___健康成本。but also 后需与 provide 并列的动词原形并带宾语 health costs；impose 可表“使承受”，即让人承受健康代价。foster（促进）、deter（阻止）语义不合；navigate、vibrate 为不及物动词，不能带宾语。"
m[30]["a"] = "need to 后接动词原形，宾语是 standard public health practices。Of course...still 表让步：城市仍须“促进”标准公共卫生做法，foster 即促进、推行。impose（强加）、deter（阻止）与 such as 后的正面举例不符；navigate、vibrate 不能带该宾语。"
m[35]["a"] = "that 引导定语从句修饰 fees，作从句主语，后接“…sb. from doing”结构，需动词原形。月费很高，故高额费用“阻止”不太富裕的人加入，deter sb. from doing sth. 即阻止某人做某事。foster（促进）相反；impose 不与 from doing 搭配；vibrate、navigate 不及物。"
m[37]["a"] = "F 段第二句指出，据估计世界上只说一种语言的人比会两种及以上语言的人更少；题干以 the number...is greater than 反面转述 fewer...than，people who speak two languages or more 对应 bilinguals and multilinguals，答案 F。E 段只讲双语如何形成，未作人数估计。"
m[39]["a"] = "K 段末句说，我们无法断定究竟是社交活跃能预防痴呆，还是没有痴呆的人更可能社交活跃；题干 It is hard to determine 对应 can't really say，people who are free from dementia 对应 people who don't have dementia，答案 K。"
m[45]["a"] = "H 段开头说，若双语的好处能扩展到认知的其他方面，就应看到双语者患阿尔茨海默氏病几率低于单语者，或至少发病更晚，随后称“这一说法有证据支持”；题干 more monolinguals suffer...than bilinguals 正是原文 lower incidence 的反面转述，答案 H。"
m[46]["a"] = "第一段第二句说，要让研究充分发挥作用，成果必须走出研究实验室和学术期刊的范围，即须在学术界之外传播，D 项 properly communicated beyond the academic circle 与之对应。A 项无中生有；B 项“发表在著名期刊”恰是作者认为不够的做法；C 项照抄首句 creating products，答非所问。"
m[47]["a"] = "第三段说，没几家期刊允许所有人阅读这些成果，即使免费文章也通常用普通读者无法理解的学术语言写成；A 项 cannot understand the academic language 对应 incomprehensible to the average reader。B 项“被行话吓到”无中生有；C、D 两项的原因原文均未提及。"
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in d:
    e = len(x["ev"]); a = len(x["a"]); f = ""
    if not (40 <= e <= 160): f += " EV_LEN"
    if not (80 <= a <= 180): f += " A_LEN"
    print(x["no"], e, a, f)
