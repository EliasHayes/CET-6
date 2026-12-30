# -*- coding: utf-8 -*-
import json, io

ROOT = r"D:\allproject\trae\CET-6"

L = {
    1: '女士开场说"这太难以置信了，和我以前玩过的任何电子游戏都不一样"，无聊却又放松，随后问对方怎么知道这款驾驶模拟器，全篇围绕一款电子游戏展开，故B。A项"驾照考试"混淆——男士报名的是安全驾驶课程；C项"交通路线"只是游戏沿途风景的细节；D项"货运物流"是女士由游戏联想到的行业。',
    2: '男士说"我惊讶地发现它既有教育意义又非常逼真"，educational and realistic 与A项 instructive and realistic 同义。B项"去欧洲旅行时买的"错，原文只说有 America 等其他版本；C项"被其他版本吸引"错，他吸引的是 scenery；D项"介绍给弟弟"方向反了，是哥哥介绍给他。',
    6: '男士说"并非所有管理者都知道该如何激励人（not all managers have a clue how to motivate people）"，D项同义。A项"不关心员工行为"、B项"很少了解员工感受"、C项"很少表扬奖励员工"均属延伸：原文只说并非每位管理者都如此有意识，"身边没人表扬"说的是自雇者处境。',
    24: '原文说，为给不同面试问题准备多个职业成就或例证（multiple career accomplishments, or examples），求职者应与他人交流，尤其是了解自己的人，B项对应。A项"成就与失败"只提成就未提失败；C项"讨论重要细节"、D项"确定笼统的优点"与原文相反——原文明确说不要选 broad, general strength。',
}

R = {
    26: '空格前是 experiencing，后接 rates，需填名词与 rates 构成名词词组。上文说订票量下降50%、取消量上升300%，出行锐减使酒店业萧条，故填 vacancy，vacancy rates 即"（客房）空置率"，与70%至80%的高空置率吻合。I) scale、H) preference、G) predictions 均不能表示"入住率低"。',
    30: '空格前是名词所有格 technologists\'，后接 to the contrary，需填名词。句意说迄今没有"分散化"技术削弱人们握手的欲望，这与技术专家当初的___恰恰相反，故填 predictions"预测"。A) credentials"资历"、I) scale"规模"、N) vacancy"空缺"语义不合；H) preference 不表"预言"。',
    35: '空格夹在 without 与名词 assistance 之间，句子成分完整，需填形容词。本文背景是美国，without federal assistance 即"没有联邦（政府）的援助"，故填 federal。C) cumulative"累积的"、F) foreseeable"可预见的"、K) subtle"微妙的"修饰 assistance 均不合语境。',
    37: 'I段引用主要未来哲学家之一恩斯特·布洛赫《希望的原理》中的话："最悲惨的损失形式……是丧失想象事物可能不同的能力"，与题干"丧失不同思考的能力最为不幸"对应：one great thinker 对应 Ernst Bloch，most unfortunate 对应 the most tragic form of loss。G、H段虽也讲希望，却无思想家论断。',
    38: 'C段首句说"今天我们再也无法忽视自己在追求温暖与舒适时释放出的生态诅咒"，no longer ignore 对应题干 urgent attention should be paid，in our search for warmth and comfort 对应 our pursuit of a comfortable life，故C。B段讲技术的代价，F段批驳技术救世，都无"必须正视生态问题"之意。',
    41: 'G段首句说"有一点很清楚：我们需要找到办法，把那条反映我们日益加快的生态破坏与社会加速步伐的\'曲棍球棒曲线\'拉平"，This much is clear 对应 It is obvious，flatten 对应 curb。F段结尾虽有"So what do we do?"的提问，但答案在G段，故不选F。',
    42: 'A段指出，我们的世界充满"缓慢希望"的故事，其动力正是"改变是可能的（change is possible）"；这些故事展开得"缓慢"，之所以缓慢是因为伴随挫折（come with setbacks）。题干 it may take time and involve setbacks 即对 slow 与 setbacks 的同义转述。H段讲需要什么样的故事，I段讲希望哲学，都不是这一总起。',
    43: 'F段说，即便我们现在把地球想象成一个整体，也不意味着"拯救"地球会靠天才与技术的一次全球性大动作（one big global stroke of genius and technology）实现，它更可能来自许多小的行动；段首还提醒，指望"解围之神"式技术救星可能 looking in the wrong place。E段只是描述技术救世的幻想，并未否定。',
    44: 'I段末尾说，使我们成为"真正的"人的是对自身"潜力"的愿景，"换言之，生活在希望中使我们成为人（living in hope makes us human）"；前文还提到人类心智的产物含"一个更美好世界的轮廓"。题干 hopes for a better world 与 human nature 正对应这两处。H段只是提出需要缓慢希望的故事。',
    45: 'B段说，技术（从火与石器到农业、蒸汽机、化石燃料、核能）"使我们能够改变和控制自然世界"；神话同时提醒这些进步"是有代价的（come at a price）"，潘多拉盒子里的邪恶与诅咒就是惩罚。题干 given us the power to change 与 paid a price 正是这两处的转述。C段重点在"今天无法再忽视"。',
    46: '首段前两句说，素食者不愿被强迫吃肉，而对新的"星球饮食"提议却隐含着"反向强迫"（reverse compulsion）——即强迫人们吃素；这种情形"在印度最为明显"，故B"人们不愿被强迫吃植物性食物"正确。A项"积极看法"、C项"食物偏好"、D项"不愿放弃饮食习惯"都不是原文所指。',
    47: '报告呼吁全球转向以植物为主的饮食，原文说在印度这样的国家，"这一呼吁可能成为加剧本已紧张的政治局势、给本已营养不良的人群再添压力的工具"，故C"使他们更加营养不良"。A项"彻底改变饮食习惯"属过度推断；B项"远离政治"反向；D项"大幅减少食物选择"曲解原意。',
    51: '原文说习惯性抱怨者不停抱怨（moan about it ceaselessly），却总能找借口"否决别人提出的任何方案（dismiss any solution that\'s proposed）"，并可"免除任何做出改变的义务"。C项的 dismiss others\' proposals 与 taking no responsibility 即此转述；A、B、D三项所述原文均未提及。',
    52: '作者举"家门口发现新生儿"的例子：这不是我的错（not my fault），但一定是我的责任（my responsibility）；前一句"But there\'s a confusion here"点明这一混淆就是本段所说的"责任/过错谬误"，故举例意在说明责任与过错应区分，D项。A、B、C三项均非该例用意。',
    54: '原文说，习惯性抱怨者面对"过度确认"时常重新听见自己的抱怨并开始反驳，"自己完全无能为力"的念头突然显得不现实，于是"反而被促使去思考如何改变现状（generate ideas about how they might change things）"，B项对应。C项曲解 complaints afresh；D项只是中间反应；A项原文无据。',
}

for part, patch in (("listening", L), ("reading", R)):
    p = ROOT + "\\data\\analysis\\2020-12-2_%s.json" % part
    data = json.load(open(p, encoding="utf-8"))
    for it in data:
        if it["no"] in patch:
            it["a"] = patch[it["no"]]
        if part == "listening" and it["no"] == 7:
            it["ev"] = "I've learned not to sacrifice my prized autonomy by working all hours of the day and by saying yes to every client request."
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print("wrote", p)

# length report
for part in ("listening", "reading"):
    p = ROOT + "\\data\\analysis\\2020-12-2_%s.json" % part
    data = json.load(open(p, encoding="utf-8"))
    bad = [(it["no"], len(it["ev"]), len(it["a"])) for it in data
           if not (40 <= len(it["ev"]) <= 165) or not (80 <= len(it["a"]) <= 180)]
    print(part, "outliers:", bad)
