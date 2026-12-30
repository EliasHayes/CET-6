# -*- coding: utf-8 -*-
import json, io

ROOT = r"D:\allproject\trae\CET-6"

L = {
    11: '短文结尾指出，网络卖家常用复杂的数学公式来决定"主推哪些产品、如何定价"，若纳入天气数据就能做出更好的决策、提升销量，B项对应。A项"简化数学公式"反向；C项"以更高价出售"原文未提；D项"为更多产品做广告"偏离 determine what to feature。',
    14: '原文说即便天气很热，把空调调高（即少开一点）也是合理的；因为舒适区间有至少三到四度的弹性，在此范围内浮动不会带来任何不良影响（no adverse impact），故A"不会对工作产生负面影响"。B项"会立刻被察觉"、D项"会造成很多不适"与原文相反；C项"大幅降低工作效率"绝对化。',
    15: '原文说，如果人们习惯了有空调的环境，他们往往"更倾向于更低的温度"（tend to refer lower temperatures，refer 应为 prefer），A项对应。B项"因温度骤变而难受"、D项"对高温变得不敏感"原文未提；C项"不受极端温度困扰"与原文相反——研究指出只有温度区间的极端两端才影响生产力。',
    16: '讲座指出早期研究的两个缺陷，其中之一是"它只是简单地把情绪划分为积极或消极（categorized as simply positive or negative）"，忽略了情绪的唤醒度，C项同义。A项"忽视情绪可被控制"、B项"忽视情绪的主观性"原文未提；D项"分别测量正负情绪"恰与早期研究的单一量表相反。',
    17: '第一个实验测量高唤醒情绪，结果显示15分钟独处后"参与者的两类情绪都有所下降（reductions in both types of emotion）"，即独处削弱了高唤醒情绪，D项。C项"坐立不安"、A项"独自静坐很痛苦"原文未提；B项"损害心理健康"是长时孤独的后果，非本实验发现。',
    20: '面对"用脑越多耗能越多吗"的设问，讲话者说"严格说来是的，但只针对认知上困难的任务"，D项对应。A项把"我们意识不到大部分耗能"这一铺垫当成结论；B项只笼统说与活动难度有关，未点明"困难的认知任务"；C项与原文相反——学唱歌弹吉他的耗能与意识活动无关。',
    25: '讲座说第二点准备是"候选人应清楚这个职位对公司的利害（what\'s at stake for the company）"，因为面试官真正问的是"你凭什么能帮到我"，求职者还要弄清公司在做什么、想达成什么、是什么在阻碍它，B项是其概括。A项"熟悉人力资源人员"、C项"弄清福利"、D项"调整期望"原文均未提及。',
}

R = {
    26: '空格前是 experiencing，后接 rates，需填名词与 rates 构成名词词组。上文说订票量下降50%、取消量上升300%，出行锐减使酒店业萧条，故填 vacancy，vacancy rates 即"（客房）空置率"。I) scale、H) preference、G) predictions 均不能表示"入住率低"。',
    28: '空格位于定冠词 the 与名词 future 之间，需填形容词。for the foreseeable future 是固定搭配，意为"在可预见的将来"，与"亚马逊、苹果、纽约时报要求员工居家办公"一致，故填 foreseeable。C) cumulative"累积的"、E) federal"联邦的"、K) subtle"微妙的"均不能与 future 搭配表此意。',
    29: '由并列的 take lives 和 destroy routines 可知空格需动词原形，与 economies 构成动宾短语。全句说疫情"夺走生命、___经济、打乱日常"，需带贬义的动词，故填 strangle"扼杀"。M) survive 语义相反且不及物；L) summoned 是过去式；O) wedge 与 economy 搭配不当。',
    30: '空格前是名词所有格 technologists\'，后接 to the contrary，需填名词。句意说没有"分散化"技术削弱人们握手的欲望，这与技术专家当初的___恰恰相反，故填 predictions"预测"。A) credentials"资历"、I) scale"规模"、N) vacancy"空缺"语义不合；H) preference 不表"预言"。',
    31: '空格前有形容词 Small，后接谓语 create，需填名词复数作主语，且与下文 big ones 呼应。后文举的罢工、流感大流行都是带破坏性的事件，故填 disruptions"扰乱、动荡"。G) predictions 是复数但不表破坏性事件；C) cumulative、K) subtle 是形容词；A) credentials 与语境无关。',
    33: '空格前是介词 of，需填名词作 question 的后置宾语。上文把社会事件分成 small disruptions 与 big ones，此处说"事到如今，这甚至可能不是一个___问题"，即不取决于人们主观上愿把它归为哪一类，故填 preference"偏好"。A) credentials、N) vacancy、O) wedge 均与"归类取舍"无关。',
    38: 'C段首句说"今天我们再也无法忽视自己在追求温暖与舒适时释放出的生态诅咒"，no longer ignore 对应题干 urgent attention should be paid，in our search for warmth and comfort 对应 our pursuit of a comfortable life。B段讲技术的代价，F段批驳技术救世，均无"必须正视生态问题"之意。',
    42: 'A段指出，我们的世界充满"缓慢希望"的故事，其动力正是"改变是可能的（change is possible）"；这些故事展开得"缓慢"，之所以缓慢是因为伴随挫折（come with setbacks）。题干 it may take time and involve setbacks 即其同义转述。H段讲需要什么样的故事，I段讲希望哲学。',
    50: '第五段说"政府似乎对这份报告大加赞赏（given the report a thumbs-up）"，却不去改善获取健康营养食物的途径，而是为依赖企业的方案开门，忽视环境与经济代价，最终会摧毁本地食物体系——即以人民的长远利益为代价，故A。B项"受穷人欢迎"、C项"公开谴责"、D项"在印度遭抵制"均与原文相反或无据。',
    51: '原文说习惯性抱怨者不停抱怨（moan about it ceaselessly），却总能找借口"否决别人提出的任何方案（dismiss any solution that\'s proposed）"，并可"免除任何做出改变的义务"。C项的 dismiss others\' proposals 与 taking no responsibility 即此转述；A、B、D三项原文均未提及。',
    53: '作者说，如果你成了这类抱怨的接收方，有一个巧妙的办法可以"终止它（shut it down）"——就是"热情地赞同它（agree with it, ardently）"，A项"用赞同阻止他们继续"正是此意。B项"热情同情地倾听"是过度引申；C项"要求更多证据"、D项"说服他们澄清混淆"原文均未提及。',
    55: '文章最后一句点出"责任/过错谬误"的反讽：逃避责任（evading responsibility）感觉舒服却像一座监狱，而承担责任令人不快最终却带来解脱（ends up being freeing）。故摆脱习惯性抱怨就要承担责任以解放自己，C项。A项"分析该谬误"、B项"避开社交陷阱"、D项"等待奇迹"均属误读。',
}

for part, patch in (("listening", L), ("reading", R)):
    p = ROOT + "\\data\\analysis\\2020-12-2_%s.json" % part
    data = json.load(open(p, encoding="utf-8"))
    for it in data:
        if it["no"] in patch:
            it["a"] = patch[it["no"]]
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")

for part in ("listening", "reading"):
    p = ROOT + "\\data\\analysis\\2020-12-2_%s.json" % part
    data = json.load(open(p, encoding="utf-8"))
    bad = [(it["no"], len(it["ev"]), len(it["a"])) for it in data
           if not (40 <= len(it["ev"]) <= 165) or not (80 <= len(it["a"]) <= 180)]
    print(part, "outliers:", bad)
