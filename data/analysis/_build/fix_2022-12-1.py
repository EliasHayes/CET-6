# -*- coding: utf-8 -*-
import json, sys

sys.stdout.reconfigure(encoding="utf-8")

p = "data/analysis/2022-12-1_listening.json"
L = json.load(open(p, encoding="utf-8"))
upd = {
    27: "空格夹在 without 与 to 之间，须填名词，构成 access to sth.（获得、使用……的机会）。句意为该女子后来被证实是精神分裂症患者，却没有条件接受药物治疗，故填 access。dedication（献身）虽也接 to，但指对事业的投入；network 为可数名词，无冠词不能用单数；overriding 是形容词。",
    28: "and 前是过去分词 wrestled out，空后又有 away，故此处应为与之并列的过去分词，与 was 构成被动。句意按动作先后：女人先被摔倒、被带走，再送进医院观察，escorted away（被押送离开）符合。froze、struck 均为不及物动词过去式，不能与 wrestled out 并列；stifled、terrifying 语义不合。",
    35: "as...as 结构中空格须与 haunting（令人难忘的）并列，填形容词。句意为这段插曲的每个细节之所以令人难忘，正因为同样令人恐惧，故填 terrifying。indignant（愤慨的）只形容人的情绪；apparent（明显的、表面上的）与 haunting 构不成并列因果；incredible 语义不合。",
}
for x in L:
    if x["no"] in upd:
        x["a"] = upd[x["no"]]
    if x["no"] == 4:
        x["ev"] = "I'll start by including folklore from other regions of the country."
        x["a"] = "男士建议把过于狭窄的题目扩大，女士称“把题目放宽是个好主意”，并说会先把其他地区的民间传说纳入进来，可见她采纳了男士的建议，D 对。A 项“改变研究方法”、B 项“把题目缩小”都与男士 broaden 的建议相反；C 项“多咨询教授”原文未提。"
json.dump(L, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("listening updated")

p2 = "data/analysis/2022-12-1_reading.json"
R = json.load(open(p2, encoding="utf-8"))
upd2 = {
    32: "空前有介词 for 和限定词 no，空后是名词 reason，须填形容词修饰 reason。此处指丈夫锁车、准备送女儿时，一个女人毫无明显缘由地抱起孩子往街上走，no apparent reason 为惯用表达，故填 apparent。incredible、overriding、indignant 均不能与 no...reason 搭配表“无明显原因”。",
    36: "E 段末尾沃迪恩说“我喜欢多样而独特的挑战”，想看自己能应付什么、身体能接受什么，把挑战视为对体能的检验。题干 various extraordinary challenges 对应 diverse and unique challenges，a test of his physical endurance 对应 what my body can accept。D 段讲赛程安排，L 段讲为求成长而尝试新事物，均非“考验体能”。",
    37: "I 段倒数第二句说，沃迪恩也希望自己的参与能给他一个推动某项事业的平台，随后提到他出任联合国妇女署 HeForShe 大使。题干 his participation 对应 his involvement，contribute to a worthy cause 对应 give him a platform to promote a cause。E 段讲纪录与极限，G 段讲费用行程，均未涉公益。",
    38: "D 段末句说，他将在南极与另外 32 名探险者一同出发，参赛者要在 7 天内跨越不同时区与气候，在 7 大洲跑 7 场马拉松。over thirty other runners 对应 32 other adventure seekers，a week-long marathon series 对应 seven marathons in seven days。G 段虽提七个赛点，重点在费用与行程；E 段谈个人纪录目标。",
    39: "A 段第二句说，沃迪恩被告知过度发力会出汗，而出汗只会增加体温过低（hypothermia）的风险，即寒冷中过度用力会把体温降到危险水平。over-exertion 对应 too much effort，lower one's body temperature 对应 increase the risk of hypothermia。B 段写气温与北极熊，C 段写冲线成绩，均不相关。",
    40: "F 段开头说多诺万的举止吸引了沃迪恩，接着点明吸引他的或许是 2010 年两人在爱尔兰戈尔韦 50 公里锦标赛初遇时多诺万表现出的冒险气质，而多诺万正是该赛事总监。very much impressed 对应 appealed to，race director 与 sense of adventure 与原文一一对应。E 段讲沃迪恩自己的目标，H 段讲今年阵容。",
    41: "K 段引沃迪恩妹妹玛丽勒的评价：他一旦决定做某件事，就会一直做下去直到做成，“一旦决定要做，那件事通常都会发生”。sets his mind on 对应 decides to do，make it happen 对应 works at it until he does it。L 段说他到 2004 年奥运选拔赛才自认是真正的跑者，E 段讲他的纪录，均不涉“决心”。",
    42: "H 段说美国最快的马拉松选手 Ryan Hall 也在参赛之列，但他没有成绩目标，因为仍受当年迫使他 2015 年退出职业赛场（leave the professional ranks）的疲劳问题困扰。quit his running career 对应 leave the professional ranks，physical condition 对应 fatigue issues。I 段讲捷克对手，G 段讲赛程艰苦。",
    43: "I 段第二句说，对同行的其他参赛者来说，只要能跑完，本身就是一种奖赏。many of the participants 对应 others on the trip，a success in itself 对应 simply finishing will be its own reward。同段后文举的盲人选手和抗癌募捐者只是特例；H 段说 Hall 不设时间目标，也只是个人情况。",
    44: "C 段末句说，对沃迪恩来说，这场比赛与其说关乎成绩，不如说是为了克服自己对寒冷的厌恶（overcoming his aversion to the cold）。more about 对应 less about...than，the marathon in the Arctic 对应前文的北极马拉松。A、B 两段虽写严寒，却只讲风险与路况；D 段讲即将开始的南极赛程。",
    45: "G 段首句说，沃迪恩从 2014 年起为这趟旅程存钱、联系赞助商，并在正式报名前征得妻子詹妮弗的同意。raise a lot of money 是对 started saving 与 connecting with sponsors 的概括，have his wife's support 对应 getting approval from his wife。D 段只说他与 32 人同行，E 段讲纪录目标，均不涉经费与家人。",
}
for x in R:
    if x["no"] in upd2:
        x["a"] = upd2[x["no"]]
json.dump(R, open(p2, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("reading updated")
