# -*- coding: utf-8 -*-
"""生成 2019-06-2 的三份产出：listening/reading 解析 + extras。

ev 一律用「起始短语 → 结束短语」从源文本切片，保证逐字定位。
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"D:\allproject\trae\CET-6"
PID = "2019-06-2"

paper = json.load(open(os.path.join(ROOT, "data", "papers", PID + ".json"), encoding="utf-8"))
SEG = [s["en"] for s in json.load(open(os.path.join(ROOT, "data", "jingting", PID + ".json"), encoding="utf-8"))["segments"]]
BC = paper["reading"]["banked_cloze"]["passage"]
PARA = {p["label"]: p["text"] for p in paper["reading"]["paragraph_matching"]["paragraphs"]}
CR = [ps["text"] for ps in paper["reading"]["careful_reading"]["passages"]]


def cut(text, start, end=None, tag=""):
    i = text.find(start)
    if i < 0:
        raise SystemExit("!! start not found [%s]: %r" % (tag, start))
    if end is None:
        return text[i:]
    j = text.find(end, i)
    if j < 0:
        raise SystemExit("!! end not found [%s]: %r" % (tag, end))
    return text[i:j + len(end)]


# ---------------------------------------------------------------- 听力 1-25
LIS = [
    (1, "细节辨认", 3, None, None,
     "男士说 I never really understood why so many girls were such big fans of her，即不明白为何那么多女孩迷恋赫本，D 项 big fans 与 adore 同义、why so many girls 原词复现。C 项是女士说的 be more like（想变得和她一样），不是男士的困惑，且 like 并非“喜欢”；A 项两部影片名气比较、B 项男女粉丝数量对比，原文均未提。"),
    (2, "因果关系", 12, None, None,
     "女士说赫本在战争期间 suffered from inadequate nutrition（营养不良），当职业舞蹈演员 would have been too demanding on her body，即身体状况不允许，B 项 physical condition 与 body 对应。A 项独特性格、C 项兴趣转向表演、D 项家庭资助中断，原文都没有作为原因提出，D 项还把后文“家庭曾获国际援助”挪作原因。"),
    (3, "同义转述", 21, None, None,
     "女士说银幕上她的角色 very outgoing and charming，可现实中 Audrey always described herself as shy and quiet，shy and quiet 即 A 项 not an outgoing person。B 项 easy-going（好相处）原文未谈她与人的关系；C 项谦虚勤奋、D 项不乐观均无依据。"),
    (4, "因果关系", 24, None, None,
     "女士说赫本成长时 her family received international aid during the war，家人受过国际援助，这给她留下很深印象，故她后来投身儿童慈善，D 项 benefited from other people's help 为同义转述。A 项受所演角色影响、B 项父母教导她同情弱者、C 项儿时学过志愿服务，原文均未提及。"),
    (5, "细节辨认", 35, None, None,
     "女士问 our presentation about the restructuring of the company 进展如何，男士答正在做最后润色，可知他马上要做公司重组的报告，A 项正确。C 项 start a new company 只借用了 company 一词，原文说的是 restructuring 而非创办新公司；B 项提问是报告后的环节；D 项董事会会议未提。"),
    (6, "同义转述", 43, None, None,
     "男士说需要强调：虽会有 some job changes，但 there won't be anyone getting dismissed，即无人被解雇，C 项 No staff will be dismissed 为同义转述。D 项与原文“正在招聘更多员工”相反；A 项降低成本、B 项提高生产率原文未提。"),
    (7, "细节辨认", 50, None, None,
     "男士说开场先 I'll start with a brief review of the reasons for the change，即先讲改革原因，B 项 the reasons for restructuring 对应 the reasons for the change。A 项时间线是后面交给女士讨论的部分；C 项沟通渠道由女士提出；D 项公司新使命原文未提。"),
    (8, "细节辨认", 56, None, None,
     "女士提议把演示与问题放到 the company's own computer network 上，男士补充会在网络建页面供员工下载全部细节，故员工可通过公司内部网络了解重组，D 项正确。C 项 channels of communication 虽是原文内容，但 explore（探究）这一动作未提；A 项问部门经理、B 项发邮件提问原文均未提。"),
    (9, "同义转述", 70, None, None,
     "短文说在辛辛那提/北肯塔基国际机场，小型马 deliver a calming force two times a month，为紧张旅客带来安抚，C 项 soothe nervous passengers 为同义转述，nervous passengers 原词复现。B 项误用 luggage，原文说的是旅客丢行李；A 项照看宠物、D 项允许带动物登机均未提。"),
    (10, "细节辨认", 79, None, None,
     "短文说这些受过训练的专业动物 better at finding their way in the airports than the most frequent of travellers，比常飞旅客更会认路，B 项 finding their way around 原词复现。A 项避免危险、C 项识别毒贩、D 项照顾生病乘客，原文均未提及。"),
    (11, "细节辨认", 82, None, None,
     "短文说有些乘客太喜欢这些动物，会 call the airport to schedule flights around their visits，即围着动物来机场的时间订航班，A 项为原句复现。B 项拍照、C 项自己养治疗动物、D 项带宠物登机，原文均未提及。"),
    (12, "地点场景", 92, None, None,
     "说话人说自己站在 a 2000-year-old Roman-era site，这里 once decorated a mansion 的彩绘正被发掘，即古罗马宅院遗址，C 项 ancient 对应 2000-year-old，Roman 与 mansion 原词复现。A 项阿尔勒是画作出土地而非说话人所站之处；B 项罗马城门、D 项罗马接待厅入口原文未提。"),
    (13, "细节辨认", 97, None, None,
     "短文说碎片被细心拼回后 display a variety of images，A 项 a number of different images 为同义转述。B 项神话英雄、C 项乐器只是其中个别图像（a woman playing a stringed instrument），不能代表整体；D 项法国著名画家的画作原文未提。"),
    (14, "细节辨认", 99, None, None,
     "短文说这些画 done with such skill and with such expensive dyes，技巧高超、颜料昂贵，专家因此推断画家 originally came from Italy，D 项正对应 skill 与 dyes。B 项 worldly sophistication 是宅主炫耀心态的推测，与设问无关；A 项原创性、C 项生动图像原文未提。"),
    (15, "推理判断", 103, None, None,
     "短文对宅主身份只给猜测：Perhaps a Roman official…、Or, maybe a wealthy local…，末尾更用 Whoever it was 收束，说明身份无法确定，B 项正确。A 项艺术品位高、C 项古董收藏家原文未提；D 项意大利富商只是众多猜测之一，不能坐实。"),
    (16, "细节辨认", 119, None, None,
     "讲座说欧盟在跨国合著上 taking the lead，在 funding policies 推动下 2007 年欧洲一半论文有国际合作者，可见资助政策鼓励国际合作，A 项正确，collaboration 与 cooperation、spur on 与 encourage 同义。B 项基础研究、C 项重视实证研究（原文只是讲实证研究的新方法）均未提；D 项偏向成员国科学家未提。"),
    (17, "因果关系", 126, None, None,
     "讲座说合作增多 partly out of necessity，源于 big science 兴起：Many scientific endeavours have become more complicated，需要多国的财力与人力，D 项 projects 对应 endeavours，complicated 原词复现。A 项争取国际认可、B 项人多好办事、C 项紧跟国际潮流，原文均未提及。"),
    (18, "细节辨认", 142, None, None,
     "讲座说 Mathematicians, by contrast, tend historically towards solitude，因此 they lag behind other disciplines，即在合作上落后于其他学科，C 项 lag behind other disciplines 原词复现。A 项说“要求”数学家独立工作，原文只是历来倾向，且后文说数学界合作也在增加；B 项前所未有挑战、D 项需更多经费原文未提。"),
    (19, "细节辨认", 155, "how their discovery of water", "living things there.",
     "讲座说《生活》杂志报道科学家乘气球升至 8 万英尺观测金星大气，their discovery of water raised hopes that there could be living things there，即发现金星有水，B 项正确。A 项是科学家乘气球（rode a balloon）而非发射气球；C 项是观测大气而非发现大气；D 项是气球观测而非宇宙飞船。"),
    (20, "同义转述", 159, "It is nearly identical", "mass, density, and size",
     "讲座说金星 is nearly identical to our own planet in bulk properties, such as mass, density, and size，即质量、密度、体积与地球几乎相同，A 项 resembles Earth in many aspects 为同义转述。B 项与原文 not at all the earthly paradise that fiction had portrayed 相反；C 项浪漫天堂是对小说描写的误读；D 项地质变化未作此比较。"),
    (21, "细节辨认", 170, None, None,
     "讲座说俄美探测器发现金星古代气候 wetter, cooler, and possibly even friendly to life，且当时太阳更暗，Venus was arguably a cozier habitat for life than Earth，B 项 a cozy habitat for life 原词复现。A 项“比今天更热”与 cooler 相反；C 项 much more water 说的是金星自身而非与地球比较；D 项雨林原文未提。"),
    (22, "细节辨认", 176, None, None,
     "讲话者开篇说我 specialize in cultural psychology，研究东亚人与北美人的异同，C 项 cultural psychology 原词复现。A 项睡眠成因、B 项跨文化交际、D 项动机与积极情绪都只是其研究中的具体课题（self-enhancing motivations、sleep），并非主要研究领域。"),
    (23, "同义转述", 184, "what's noteworthy", "than North Americans do.",
     "讲话者说东亚人每晚平均比北美人少睡约一个半小时，反过来即北美人比东亚人睡得久，D 项正确。C 项 more attention to sleep efficiency 属无中生有，原文只说这种短睡并非效率更高；A 项重视睡眠、B 项常难入睡原文均未提。"),
    (24, "细节辨认", 188, None, None,
     "讲话者说实验不在睡眠实验室进行，而是 lend people motion detecting watches，让他们连戴一周，C 项 motion-detecting watches 原句复现。B 项实验室观察被原文明确否定；A 项自报睡眠习惯、D 项录像记录均未提。"),
    (25, "同义转述", 195, "something that has really been", "cross -culturally.",
     "讲话者说睡眠 has really been an unexplored topic cross-culturally，B 项 not yet explored the cross-cultural aspect of sleep 为同义转述。A 项几十年显著进步、C 项尚无任何结论、D 项引起全世界关注，原文均未提及。"),
]

lis_out = []
def cap(s):
    return s[0].upper() + s[1:] if s and s[0].islower() else s

for no, t, si, st, en, a in LIS:
    ev = SEG[si] if st is None else cut(SEG[si], st, en, tag="L%d" % no)
    ev = cap(ev)
    lis_out.append({"no": no, "t": t, "ev": ev, "a": a})
    print("L%-2d ev=%3d %s" % (no, len(ev), ev[:70]))

# ---------------------------------------------------------------- 选词填空 26-35
CLOZE = [
    (26, "固定搭配", "For years, nutritionists have recommended", "___27___ up.",
     "原文说营养学家多年来建议把意大利面的摄入控制在最低限度（keep sth to a minimum），空格前有 a、后有逗号，须填名词，I minimum 构成固定搭配。K ration（定量）不能构成 to a ration 表此义；其余多为动词或形容词，词性不符。"),
    (27, "固定搭配", "to cut calories", "___27___ up.",
     "原文说这样做可减少热量、防止脂肪堆积并 stop blood sugar ___ up，即阻止血糖飙升；stop sth doing sth 后需 -ing 形式，L shooting 与 up 构成 shooting up（急升）。J radiating（散发）不与 up 搭配表血糖上升；H magnified 为过去式、M subscribe 须接 to，形式或语义不合。"),
    (28, "词义辨析", "More recently the trend", "clean-eating experts.",
     "原文说“用蔬菜替换意大利面”的趋势已被清洁饮食专家___，has been 后需过去分词且能接 by，B championed 作动词意为“拥护、支持”。H magnified（夸大）语义相反；G lumped 须与 together 或 in with 搭配；M subscribe 是不带 -ed 的原形且须接 to。"),
    (29, "词义辨析", "But now a ___29___", "not cause weight gain",
     "原文说加拿大研究者对 30 项研究做了___的回顾与分析，a 与名词 review 之间需形容词，N systematic（系统的）与 review and analysis 搭配。F intimate（亲密的）语义不合；A adverse（不利的）、C clinical（临床的）都不能修饰 review 表“系统综述”。"),
    (30, "词义辨析", "The reviewers found", "more fat-promoting carbohydrates.",
     "原文说意大利面被不公平地妖魔化，因为它被和其他更易致胖的碳水化合物“混为一谈”；had been 后需过去分词且与 in with 搭配，G lumped 符合 lump A in with B。H magnified（夸大）、B championed（支持）语义相反；M subscribe 须接 to。"),
    (31, "固定搭配", "The study found that pasta", "Dr John Sievenpiper.",
     "原文引研究者的话说意大利面不会___体重或体脂增加，didn't 后需动词原形并与 to 搭配，E contribute to 意为“导致、促成”。M subscribe 虽接 to 但意为“订阅、认同”；J radiating、O weighing 形式不符，且 weigh 不与 to 搭配表“导致”。"),
    (32, "语法结构", "In ___32___ the evidence", "body weight outcomes",
     "原文说“在___这些证据时”，介词 In 后需动名词且能带宾语 the evidence，O weighing 意为“权衡、考量”，weigh the evidence 搭配成立。J radiating（散发）不能带 evidence；M subscribe 是原形而非 -ing；G lumped 为过去式，词性不符。"),
    (33, "词义辨析", "we can now say with some confidence", "a healthy dietary pattern.",
     "原文说意大利面不会对体重产生___影响，空格前是 an、后是名词 effect，需元音音素开头的形容词，A adverse（不利的、有害的）构成 an adverse effect。C clinical、D contrary 以辅音开头，不能跟在 an 之后；F intimate（亲密的）虽合语法，却不能修饰 effect 表“不利影响”。"),
    (34, "固定搭配", "So ___34___ to concerns", "part of a healthy diet.",
     "原文说因此___担忧，也许意大利面可以是健康饮食的一部分；空格后接介词 to，D contrary 构成 contrary to（与……相反）固定搭配。A adverse 也常接 to 但意为“对……有害”；C clinical、F intimate 不与 to 构成此义。"),
    (35, "词义辨析", "Those involved in the ___35___", "around half a cup.",
     "原文说参加___试验的人平均每周吃 3.3 份意大利面，the 与名词 trials 之间需形容词，C clinical 构成 clinical trials（临床试验），与“受试者、12 周随访”的语境吻合。A adverse、D contrary、F intimate 都不能与 trials 搭配表“临床试验”。"),
]
rd_out = []
for no, t, st, en, a in CLOZE:
    ev = cap(cut(BC, st, en, tag="C%d" % no))
    rd_out.append({"no": no, "t": t, "ev": ev, "a": a})
    print("C%-2d ev=%3d %s" % (no, len(ev), ev[:70]))

# ---------------------------------------------------------------- 段落匹配 36-45
MATCH = [
    (36, "M", "细节辨认", "Almost half of the sites", "got an A or B.",
     "M 段末说一项研究给 600 多家网络零售商评分，“Almost half of the sites didn't get a passing grade and only 18 percent got an A or B”，与题干 nearly half…fail to receive satisfactory feedback 同义。N 段虽谈普查数据不可靠、C 段谈实体店占比，都没提网络零售商的满意度评分。"),
    (37, "G", "同义转述", "Creative retailers are using", "to getting paid.",
     "G 段说创意零售商正用新技术革新门店几乎一切环节（库存管理、营销、收款），即把互联网技术与传统零售结合，对应题干 integrate internet technologies with conventional retailing。H 段讲线上线下融合的新零售商，未提“用技术革新传统零售”；E 段只泛谈行业正被重塑。"),
    (38, "D", "细节辨认", "the Census data suggest that physical retail", "suggest otherwise.",
     "D 段先引普查数据称 physical retail is thriving，随即用 Of course…the closed stores, depressed executives, and sinking stocks suggest otherwise 转折，说明实体零售股价在跌，对应题干 Despite what the Census data suggest…。N 段质疑普查数据可靠性但未提股价；A 段只说零售利润下滑。"),
    (39, "I", "同义转述", "But many widely anticipated changes", "haven't really started.",
     "I 段说许多被普遍预期的变化并不快、有些甚至尚未真正开始（many widely anticipated changes weren't quick），对应题干 didn't take place as quickly as widely anticipated。F 段讲互联网泡沫时人们曾预言实体零售将被消灭，侧重预言落空，不是讲变化速度。"),
    (40, "C", "细节辨认", "the Census Bureau tells us", "in the first quarter of 2016.",
     "C 段引普查局数据：2016 年第一季度 brick and mortar sales accounted for 92.3 percent of retail sales，即实体店仍占绝大份额，对应题干 made up the lion's share。A 段强调线上销售额激增 15.2%，B 段解释该增幅基数很小，二者都没给占比数据。"),
    (41, "H", "同义转述", "Apple's massively successful", "awake at night.",
     "H 段说苹果大获成功的实体门店与亚马逊朝同方向迈出的小步，才真正让 old-fashioned retailers awake at night，即线上线下结合者令传统零售商忧心，对应题干 a big concern。L 段讲传统零售商开网店却难盈利，未说其构成威胁；D 段只是转折提问。"),
    (42, "F", "同义转述", "The dot.com bust", "confidence in the future increased",
     "F 段说互联网泡沫顶峰时人们预言互联网将迅速消灭实体零售，而 the dot.com bust 使这类预测失信，随后 conventional retailers' confidence in the future increased，对应题干 faith in their business was strengthened。B 段也提到 15.2% 的激增会误导人，但与泡沫破裂无关。"),
    (43, "O", "同义转述", "Despite the turmoil", "any time soon.",
     "O 段开头说 Despite the turmoil, brick and mortar won't disappear any time soon，对应题干 will be here to stay for quite some time。J 段讲客流骤降是重要警告、门店缩小关闭，语气相反；E 段只说许多实体店陷入困境，未断言其长期存在。"),
    (44, "A", "同义转述", "Brick and mortar stores", "the yellow pages.",
     "A 段说 Brick and mortar stores seem to be going the way of the yellow pages，即实体店恐重蹈黄页覆辙，对应题干 suffer the same fate as the yellow pages。L 段拿报纸作类比，说的是线上难赚钱，并非黄页式消亡；E 段只讲创造性毁灭的风暴。"),
    (45, "K", "同义转述", "The rise of the mobile phone", "retail reinvention.",
     "K 段开头说 The rise of the mobile phone has recently added a new level of complexity to the process of retail reinvention，对应题干 more complex…reinvent their business。J 段讲客流下降与关店原因，未提手机；I 段只说重塑不是简单过程、不在“互联网时代”速度上发生。"),
]
for no, lab, t, st, en, a in MATCH:
    ev = cap(cut(PARA[lab], st, en, tag="M%d" % no))
    rd_out.append({"no": no, "t": t, "ev": ev, "a": a})
    print("M%-2d ev=%3d %s" % (no, len(ev), ev[:70]))

# ---------------------------------------------------------------- 仔细阅读 46-55
CARE = [
    (46, 0, "推理判断", "the creation of powerful", "ever to happen to humanity",
     "首段首句霍金警告：强大 AI 的诞生 will be “either the best, or the worst thing, ever to happen to humanity”，即可能是最好的事也可能是最坏的事，B 项 a blessing or a disaster 为同义转述。A 项偷换主语，crucial 说的是 LCFI 这个研究机构；C 项把二选一说成机遇与挑战并列；D 项原文未提。"),
    (47, 0, "细节辨认", "praised the creation of an academic institute", "our civilization and our species",
     "首段说霍金称赞成立研究智能未来的学术机构 as crucial to the future of our civilization and our species，第二段点明该机构即剑桥的 LCFI，C 项 extremely important to the destiny of humankind 为同义转述。A 项“加速 AI 研究”断章取义；B 项 AI 产业、D 项多学科协作的“成果”都不是霍金的评价。"),
    (48, 0, "细节辨认", "which, let's face it", "the future of intelligence.",
     "霍金说我们花大量时间研究历史，而历史多半是愚蠢史，So it's a welcome change that people are studying instead the future of intelligence，即可喜变化是研究重心从过去转向未来智能，A 项正确。B 项理论与实施之分原文未提；C 项强调负面影响与原文相反；D 项曲解 the history of stupidity。"),
    (49, 0, "细节辨认", "raising concerns that humanity", "a will of its own",
     "第三段说霍金担忧：若人类造出有自我意志的超级智能，humanity could be the architect of its own destruction，即人类可能自取灭亡，D 项 ruin mankind 为同义转述。A 项“迟早超越人类智慧”程度偏弱且非其担忧所在；B 项放大人类心智是霍金所说的好处；C 项把人类毁灭说成超级智能自我毁灭。"),
    (50, 0, "推理判断", "most famously the entrepreneur Elon Musk", "could do to humanity.",
     "末段说科技界许多先驱，最著名的是企业家马斯克，have also expressed their concerns about the damage that a super-intelligent AI could do to humanity，即他们与学者一样担忧 AI，C 项正确。A 项把“态度受影响”扩大成受学术界影响；B 项“最可能受益”与担忧基调相反；D 项“能控制 AI”无依据。"),
    (51, 1, "细节辨认", "The market for products", "want in on the action.",
     "首段说专为老年人设计的产品市场规模明年可达 300 亿美元，and startups want in on the action，即初创公司想分一杯羹，B 项 have a share of the seniors' goods market 为同义转述。D 项“数字产品”属过度推导；A 项“从不浪费时间升级产品”、C 项“邀老人到公司试用”与原文（企业家搬进退休社区）相反。"),
    (52, 1, "细节辨认", "has been inviting a few select entrepreneurs", "the residents have to say.",
     "首段末句说布鲁克代尔 inviting a few select entrepreneurs just to move in for a few days, show off their products and hear what the residents have to say，即请企业家入住以收集居民对产品的反馈，C 项正确。D 项“教老人用 IT 产品”在定位句中未提；A 项面谈、B 项调查退休社区均非原文表述。"),
    (53, 1, "细节辨认", "enables older adults", "a remote control.",
     "第二段说 Sentab TV 让不熟悉电脑的老人 access email, video chat and social media using just their televisions and a remote control，即借电视与遥控器实现的通信系统，D 项为同义转述。A 项“电视节目”、C 项“专为老人看电视设计”混淆了电视终端与电视节目；B 项“深受欢迎”无依据（93 岁的 Mary 就说这对她没用）。"),
    (54, 1, "细节辨认", "When they get to know me", "honest feedback from them.",
     "罗德里格斯说关键是居民不觉得他在推销，When they get to know me and to trust me…there'll be more honest feedback，即先赢得信任，A 项正确。B 项了解客户好恶、C 项当场演示优势、D 项及时回应反馈，原文都没有作为推广要点提出。"),
    (55, 1, "细节辨认", "This one is located in the heart", "academic circles.",
     "倒数第二段说这里位于南加州航空走廊中心，many residents have backgrounds in engineering, business and academic circles，末段又说 People are more tech-proficient than we thought，可见该社区老人对高科技相当适应，B 项正确。A 项“多数对 Sentab 感兴趣”与 Mary 的拒绝相反；C 项与他人无异、D 项更长寿均无依据。"),
]
for no, pi, t, st, en, a in CARE:
    ev = cap(cut(CR[pi], st, en, tag="R%d" % no))
    rd_out.append({"no": no, "t": t, "ev": ev, "a": a})
    print("R%-2d ev=%3d %s" % (no, len(ev), ev[:70]))

# ---------------------------------------------------------------- 写出解析
lis_out.sort(key=lambda x: x["no"])
rd_out.sort(key=lambda x: x["no"])
p1 = os.path.join(ROOT, "data", "analysis", PID + "_listening.json")
p2 = os.path.join(ROOT, "data", "analysis", PID + "_reading.json")
with open(p1, "w", encoding="utf-8", newline="\n") as f:
    json.dump(lis_out, f, ensure_ascii=False, indent=2)
with open(p2, "w", encoding="utf-8", newline="\n") as f:
    json.dump(rd_out, f, ensure_ascii=False, indent=2)
print("written", p1, len(lis_out), "|", p2, len(rd_out))

# ---------------------------------------------------------------- extras
TRANSLATION = ("Chinese idioms are a unique way of expression in the Chinese language, and most of them are "
               "composed of four Chinese characters. Although they are highly concise and fixed in form, they "
               "usually express profound meanings in a vivid and figurative way. Most idioms come from ancient "
               "Chinese literary works and are usually related to certain myths, legends or historical events. If "
               "one knows little about the origin of an idiom, it is very difficult to understand its exact "
               "meaning. Therefore, learning idioms is of great help for people to better understand traditional "
               "Chinese culture. Idioms are widely used in "
               "daily conversation and in literary creation. Proper use of idioms can make a person's language "
               "more expressive and help to deliver more effective communication.")

ESSAY = ("As an old saying goes, \"Treat other people as you hope they will treat you.\" The wisdom of this "
         "saying is not lost in our era. It further implies that we should think in others' shoes, which means "
         "understanding and respecting each other in interpersonal communication.\n\n"
         "First of all, from a social standpoint, mutual understanding and respect can help us reduce conflicts "
         "between people with different cultures and beliefs. Before criticizing someone, respect is the key to "
         "avoiding unnecessary quarrels and arguments. Moreover, it also helps you stay calm and make better "
         "choices when you keep this rule in mind. When you show your respect to others, you are taking a deeper "
         "insight into your own ideas and trying to figure out a better conclusion. In addition, the person you "
         "are communicating with will treat you the way you treat him or her. When being understood and "
         "respected, people tend to respond to the positive stimulation and show their respect to you as well.\n\n"
         "For we are living in a multicultural and changeable society, we should attach great importance to "
         "staying humble and respecting diversity. By respecting and uniting each other's strength, we create "
         "opportunities for all people.")

OUTLINE = [
    "开头：以谚语“你希望别人怎样待你，就怎样待别人”切入，点明人际交往中相互理解与尊重的重要性",
    "主体：从减少文化信仰冲突、保持冷静作出更好选择、对方以同样尊重回报三方面分层论证",
    "结尾：在多元多变的社会中保持谦逊、尊重差异，以彼此尊重与团结为所有人创造机会",
]

ex = {"translation": {"reference_en": TRANSLATION},
      "writing": {"sample_essay": ESSAY, "outline_points": OUTLINE}}
p3 = os.path.join(ROOT, "data", "extras", PID + ".json")
with open(p3, "w", encoding="utf-8", newline="\n") as f:
    json.dump(ex, f, ensure_ascii=False, indent=1)
print("written", p3)
print("translation words:", len(TRANSLATION.split()), "| essay words:", len(ESSAY.split()),
      "| paragraphs:", len(ESSAY.split("\n\n")))
