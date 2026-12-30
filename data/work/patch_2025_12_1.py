# -*- coding: utf-8 -*-
import io

p = r"D:\allproject\trae\CET-6\data\work\gen_2025_12_1.py"
s = io.open(p, encoding="utf-8").read()

reps = [
 ("You must be delusional.",
  "No chance. Sections 4, 5, 8 and 9 still have to be aligned to the new framework."),
 ("The authors of the study ___30___ that some might interpret the study's findings to mean that they can delay starting an exercise program, but this would be a mistake.",
  "The authors of the study ___30___ that some might interpret the study's findings to mean that they can delay starting an exercise program"),
 ("Fully automated burger restaurants managed with minimal human oversight \u2014 where customers order at screens, pay electronically and eat food cooked and delivered by robots \u2014 are now a possibility.",
  "Fully automated burger restaurants managed with minimal human oversight"),
 ("Invariably, over the next 10 years, jobs will go in conventional bricks-built restaurants, not least because automation will boost their rapidly growing rival: delivery.",
  "over the next 10 years, jobs will go in conventional bricks-built restaurants, not least because automation will boost their rapidly growing rival: delivery."),
 ("Society tends to celebrate personal achievement and commend it based on the assumption that winning or succeeding is a consequence of working harder than the next person.",
  "commend it based on the assumption that winning or succeeding is a consequence of working harder than the next person."),
 ('\\"Black students could have increased their lifetime incomes $90-$113 billion\\" if equity issues related to higher education had been adequately addressed over the past two decades.',
  '\\"Black students could have increased their lifetime incomes $90-$113 billion\\" if equity issues related to higher education had been adequately addressed'),
 # a 文本精简
 ("题干\u201c几乎无需人工监管、完全自动化的汉堡餐厅已成为可能\u201d对应 C 段末句：fully automate a burger restaurant 与 Fully automated burger restaurants、little human supervision 与 minimal human oversight 分别同义。D 段讲自动化在急于降本的行业里不可避免，未说\u201c已成为可能\u201d；H 段说目前机器人功能有限，方向相反。",
  "题干\u201c几乎无需人工监管、完全自动化的汉堡餐厅已成为可能\u201d对应 C 段末句：fully automate a burger restaurant 与 Fully automated burger restaurants、little human supervision 与 minimal human oversight 同义。D 段只说自动化在降本行业里不可避免；H 段说目前机器人功能有限，方向相反。"),
 ("题干\u201c在由机器人驱动的美国公司里，复杂工作仍须由人完成\u201d对应 H 段第三句：Zume 的 the more difficult jobs 仍由人类完成，a robot-powered US pizza-delivery company 即 a robot-powered US company。C 段说全自动餐厅已成可能、G 段谈高端餐厅自动化缓慢，都与\u201c复杂工作仍靠人\u201d无关；A 段讲的是 Flippy 不怕辛苦。",
  "题干\u201c在由机器人驱动的美国公司里，复杂工作仍须由人完成\u201d对应 H 段第三句：Zume 的 the more difficult jobs 仍由人类完成，robot-powered US pizza-delivery company 即 a robot-powered US company。C 段说全自动餐厅已成可能、G 段谈高端餐厅，均与题干无关。"),
 ("题干\u201c急于削减人工成本、提高利润的行业，进一步自动化似乎不可避免\u201d对应 D 段第二句：appears to be a certainty 与 seems inevitable、eager to cut labour costs and raise profits 与 keen to slash labour costs and increase profits 同义。C 段讲技术已成熟及价格，O 段讲未来十年岗位流失，均非\u201c行业急于降本\u201d。",
  "题干\u201c急于削减人工成本、提高利润的行业，进一步自动化似乎不可避免\u201d对应 D 段第二句：appears to be a certainty 与 seems inevitable、eager to cut labour costs 与 keen to slash labour costs 同义。C 段讲技术成熟与价格，O 段讲岗位流失，均非\u201c行业急于降本\u201d。"),
 ("题干\u201c餐饮业技术创新失败的报道常登上头条\u201d对应 L 段首句：Embarrassing failures in restaurant tech frequently hit the headlines，front-page reports of failures 与 hit the headlines 对应，failures 原词复现。M 段讲工会担心员工利益，N 段讲岗位调整，都不涉及\u201c失败上头条\u201d。",
  "题干\u201c餐饮业技术创新失败的报道常登上头条\u201d对应 L 段首句：Embarrassing failures in restaurant tech frequently hit the headlines，front-page reports of failures 与 hit the headlines 对应。M 段讲工会担心员工利益，N 段讲岗位调整，都不涉及失败上头条。"),
 ("题干\u201c对人情味待客之道的珍视会让担心被机器人抢走工作的员工看到希望\u201d对应 M 段首句：fondness for human warmth in catering 与 attachment to the human art of hospitality、will give hope 与 will be heartening 同义。G 段讲高端餐厅自动化缓慢，N 段讲岗位重组，都未提\u201c给员工希望\u201d。",
  "题干\u201c对人情味待客之道的珍视会让担心被机器人抢走工作的员工看到希望\u201d对应 M 段首句：fondness for human warmth in catering 与 attachment to the human art of hospitality、will give hope 与 will be heartening 同义。G 段讲高端餐厅，N 段讲岗位重组，均未提给员工希望。"),
 ("题干\u201c未来十年传统餐厅大量岗位将因机器人配送而消失\u201d对应 O 段第二句：jobs will go 与 many jobs will disappear、conventional bricks-built restaurants 与 traditional restaurants、because automation will boost ... delivery 与 due to robot delivery 同义。N 段说岗位会变化但不一定立即减少，方向相反。",
  "题干\u201c未来十年传统餐厅大量岗位将因机器人配送而消失\u201d对应 O 段第二句：jobs will go 与 many jobs will disappear、conventional bricks-built restaurants 与 traditional restaurants、boost ... delivery 与 due to robot delivery 同义。N 段说岗位会变化但不一定立即减少，方向相反。"),
 ("题干\u201c人工智能与机器人专家认为顶尖机器人厨师还要很久才会出现\u201d对应 G 段第二句：谢菲尔德大学 AI 与机器人学教授 Noel Sharkey 说 a very long time before we see a five-star robot-chef，与 quite some time before a master robot-chef appears 同义。H 段说 Moley 已能按程序用生食材做菜，方向相反。",
  "题干\u201c人工智能与机器人专家认为顶尖机器人厨师还要很久才会出现\u201d对应 G 段第二句：谢菲尔德大学 AI 与机器人学教授 Noel Sharkey 说 a very long time before we see a five-star robot-chef，与 quite some time before a master robot-chef appears 同义。H 段说 Moley 已能按程序做菜，方向相反。"),
 ("第三段末句建议\u201c必须重新审视极端个人自由所带来的危害\u201d，A 项 Reexamine its detrimental effects 是对 reevaluate the harm 的同义转述。B 项\u201c对失去挚爱满不在乎\u201d是作者批判的社会现象；C 项 chaos、turmoil 与 D 项 aggressive obstacle 只是借用原文词汇拼成的干扰项，并非作者的建议。",
  "第三段末句建议\u201c必须重新审视极端个人自由所带来的危害\u201d，A 项 Reexamine its detrimental effects 是对 reevaluate the harm 的同义转述。B 项\u201c对失去挚爱满不在乎\u201d是作者批判的现象；C 项 chaos、turmoil 与 D 项 aggressive obstacle 只是借用原文词汇的干扰项，并非作者建议。"),
 ("空处位于形容词 early 之后、介词 of 之后，需名词作宾语；研究衡量的是健康终点指标，risk of early mortality 意为\u201c早逝风险\u201d，与后文 32%～35% 的下降幅度直接呼应，故填 mortality。cognitive、chronic 是形容词，不能作 of 的宾语；patterns、stereotype 与 early 搭配语义不通。",
  "空处位于形容词 early 之后、介词 of 之后，需名词作宾语；研究衡量的是健康终点指标，risk of early mortality 意为\u201c早逝风险\u201d，与后文 32%～35% 的降幅呼应，故填 mortality。cognitive、chronic 是形容词，不能作 of 的宾语；patterns、stereotype 与 early 搭配不通。"),
]

for a, b in reps:
    n = s.count(a)
    if n != 1:
        print("MISS(%d):" % n, a[:60])
        continue
    s = s.replace(a, b)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
