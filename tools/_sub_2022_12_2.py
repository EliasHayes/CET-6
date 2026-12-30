# -*- coding: utf-8 -*-
"""生成 2022-12-2 的逐题精析与译文范文（子任务产出）。

写出：
  data/analysis/2022-12-2_listening.json
  data/analysis/2022-12-2_reading.json
  data/extras/2022-12-2.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

L = [
    {
        "no": 1, "t": "细节辨认",
        "ev": "I think that's because of my message, which is making happiness a priority over money.",
        "a": "男士问书为何如此成功，女士答是因为她在书里传达的信息——把幸福置于金钱之上（making happiness a priority over money）。A项“把幸福看得比金钱重要”正是其同义转述（prioritize 对应 make...a priority over）。B项加入读书会只为拿新书、C项明智理财、D项赚得更多才消费更多，均非她传达的信息，D恰是她批评的做法。",
    },
    {
        "no": 2, "t": "细节辨认",
        "ev": "I earned millions, but by the time I quit my job four years ago to become a writer, I owed over thirty thousand dollars.",
        "a": "女士自述赚过数百万，但四年前辞职当作家时仍欠下三万多美元（owed over thirty thousand dollars），可见成为作家之前她负债，A项对。B项“她是财务顾问”与原文 executive（高管）不符；C项把三万美元的债务错当成月收入；D项“生活幸福”与原文 made us more miserable 相反。",
    },
    {
        "no": 3, "t": "推理判断",
        "ev": "Once we make the the right things are priority, our goals will change, and so will our financial behavior.",
        "a": "女士说一旦把真正让人快乐的事放在首位，人生目标就会改变，财务行为也随之改变（so will our financial behavior），可见财务行为随人生目标而变，D项对。A项“反映赚钱能力”、B项“随环境变化”、C项“反映幸福感”原文均未如此表述，属无依据的嫁接。",
    },
    {
        "no": 4, "t": "观点态度",
        "ev": "Those sound like major sacrifices.",
        "a": "女士建议与人合住、自带午餐、乘公交出行，男士回应“那听起来是重大牺牲”，并说自己做不到与人合住、需要自己的空间，C项“对他而言意味着重大牺牲”与之一致。A项“能多陪伴亲人”、B项“对重视关系的人有益”都是女士的反驳说法；D项“剥夺个性”原文未提。",
    },
    {
        "no": 5, "t": "细节辨认",
        "ev": "this first piece was a gift to the gallery from the artist herself and it's quite exquisite",
        "a": "男士介绍画廊新增藏品时说，第一幅作品是画家本人赠送给画廊的礼物（a gift to the gallery from the artist herself），C项“由画家本人捐赠”与之同义。A项“画家的第一幅风景画”、B项“克里斯托弗的画”（他是画廊方人员）、D项“在退休派对上展出”（原文只说女士上次来是前任退休时）均属误读。",
    },
    {
        "no": 6, "t": "细节辨认",
        "ev": "It was purchased at auction by an anonymous collector who lent it to the gallery for display.",
        "a": "男士说这幅最受赞誉的作品由一位匿名收藏家在拍卖会上买下，再借给画廊展出，故画作归匿名收藏家所有，D项对。A项“这幅画让她一夜致富”原文未提；B项“他花大钱买下”张冠李戴，买主是收藏家；C项“画廊最近购入”与 lent（出借）矛盾。",
    },
    {
        "no": 7, "t": "推理判断",
        "ev": "There's so much detail in this painting.",
        "a": "女士先感叹这幅画细节极多（so much detail），接着说仿佛能沉浸其中（immerse myself in the scene），可见沉浸的原因是细节丰富，B项对。C项“完全对称”过于绝对，原文只说喜欢山影倒映形成的对称；A项“反映她的情绪”、D项“描绘荒凉之美”虽出现 desolation，却不是她沉浸其中的原因。",
    },
    {
        "no": 8, "t": "观点态度",
        "ev": "I would say she's one of the most easygoing and intelligent people I know.",
        "a": "男士先否认画家古怪（not at all eccentric），又说她是他认识的最随和、最聪明的人之一，B项用 nice 替换 easygoing 并保留 intelligent，与原文一致。A项“和其他艺术家一样古怪”与原文相反；C项“和知名艺术家一样幸运”、D项“最多产的艺术家之一”原文均无依据。",
    },
    {
        "no": 9, "t": "细节辨认",
        "ev": "Forgiveness is vitally important for the mental health of certain victims.",
        "a": "短文说宽恕对某些受害者的心理健康至关重要（vitally important for the mental health），A项与之对应。B项“带来和解与平静”与原文 Forgiveness doesn't mean reconciliation 相反；C项“促进人际关系”、D项“使人免受创伤经历”均非原文，原文说宽恕让人不再沉溺于不公或创伤，而非免于创伤。",
    },
    {
        "no": 10, "t": "细节辨认",
        "ev": "This is especially true when the offending party offers an insincere apology, or maybe they haven't offered anything at all.",
        "a": "短文说宽恕有时很难，尤其当冒犯一方道歉不真诚、甚至根本没道歉时（an insincere apology, or maybe they haven't offered anything at all），B项“冒犯者不愿道歉”正对应此意。A项“冒犯者掌握权力”、C项“未受应有惩罚”、D项“雪上加霜”原文均未提及。",
    },
    {
        "no": 11, "t": "细节辨认",
        "ev": "Reflect on whether the act was due to malicious intent, or whether it was caused by challenging circumstances in the offender's life.",
        "a": "短文建议培养宽恕要对冒犯者产生同情，并反思其行为是出于恶意，还是因其生活中充满挑战的处境所致，即弄清他为何犯错，C项对。A项“平静地与他交谈”、B项“接受道歉”、D项“判断行为的严重程度”原文均未提到。",
    },
    {
        "no": 12, "t": "因果关系",
        "ev": "As a result, the subway saw a rapid decline in ridership.",
        "a": "短文说20世纪60年代造船业衰退、私人交通普及，结果是地铁乘客量迅速下降（a rapid decline in ridership），A项用 passengers dropped sharply 转述，与原文一致。B项“服务越来越多通勤者”、C项“车站增至50个”（原文仅15站）、D项“成为英国最长”均与原文不符。",
    },
    {
        "no": 13, "t": "因果关系",
        "ev": "It ran with little further change until 1977, when its new operators closed it for major modernization investment.",
        "a": "原文说1977年新运营商为进行大规模现代化投资（major modernization investment）而关闭地铁，C项“使其系统现代化”正是这一表述的转述。A项“扩大运力以满足需求”、B项“为其他交通方式让路”、D项“避免进一步亏损”原文均未提及。",
    },
    {
        "no": 14, "t": "细节辨认",
        "ev": "It serves as a viable alternative to other forms of transport and has gone a long way to alleviate traffic jams in the city center.",
        "a": "原文说地铁如今是其他交通方式的可行替代，并大大缓解了市中心的交通拥堵（alleviate traffic jams in the city center），D项与之同义。A项“公认为世界遗产”错，原文说它是世界第三条地下铁路；B项“到城南最快”、C项“为城市创收”原文均无依据。",
    },
    {
        "no": 15, "t": "细节辨认",
        "ev": "Recently, high -tech systems such as Smart Card ticketing machines and Smart Gates are used across all subway stations.",
        "a": "原文说最近所有地铁站都使用智能卡售票机、智能闸机等高科技系统（high-tech systems），B项对。A项“通常很拥挤”未提；C项“只接受智能卡”过度，原文只说乘客可充值刷卡进出站；D项“装饰色彩鲜艳”曲解了1996年为纪念运营百年而更新车厢配色一事。",
    },
    {
        "no": 16, "t": "同义转述",
        "ev": "years of protection have served to break down the wild bear's fear of humans.",
        "a": "原文说国家公园是不许干扰本地动物的野生动物保护区，多年保护逐渐消除了野生熊对人类的恐惧（break down the wild bear's fear of humans），C项“它们不怕人类”是其同义转述。A项“对人类相当友好”过度；B项“数量在减少”与 population runs into the hundreds 不符；D项“特别喜欢垃圾”曲解原文。",
    },
    {
        "no": 17, "t": "细节辨认",
        "ev": "Park rules prohibit the feeding of bears.",
        "a": "原文明确公园规定禁止喂熊（prohibit the feeding of bears），违规者会被逮捕（Violators are arrested），A项“严格禁止”与之一致。B项“罕见景象”未提；C项“人类慷慨的表现”与原文 misguided kindness（错误的善意）相反；D项“只在某些区域允许”与全面禁止不符。",
    },
    {
        "no": 18, "t": "推理判断",
        "ev": "Because bears prefer roads and campgrounds, the possibility of a hiker meeting up with a bear along park trails is small.",
        "a": "原文说熊偏爱公路和营地，徒步者在公园小径遇到熊的可能性很小，但“总有这种可能”，因为熊似乎知道你带着午餐或糖棒，甚至会硬要拿走，可见带食物徒步者应做好遇上饥饿熊的准备，B项对。A项分享食物、C项与熊交好、D项不逗弄带崽的熊均非讲话者的建议。",
    },
    {
        "no": 19, "t": "细节辨认",
        "ev": "Hence, prejudice means to judge before having adequate knowledge.",
        "a": "原文解释 prejudice 由 pre（之前）与 judice（判断）构成，指在获得充分了解之前就下判断，B项“在缺乏足够了解时作出判断”与之一致。A项“激进且普遍的看法”、C项“对某人某事的根深蒂固的信念”、D项“即使被证明有错仍坚持己见”原文均未如此定义。",
    },
    {
        "no": 20, "t": "因果关系",
        "ev": "and they are dangerous because they can keep us from learning the truth about someone or something.",
        "a": "原文说偏见态度常基于神话、半真半假或错误信息，其危险在于使我们无法了解某人或某事的真相（keep us from learning the truth），D项对。A项“常引发宗教群体间的战争”无中生有；B项“使某些职业无法兴旺”是对就业歧视的曲解；C项把“偏见基于神话与半真半假”偷换为“偏见使这些说法延续”。",
    },
    {
        "no": 21, "t": "细节辨认",
        "ev": "If feelings of pride begin to turn to feelings of superiority when we think that our group or our beliefs are better than those around us",
        "a": "原文说当我们认为自己的群体或信念优于周围人、自豪感开始变成优越感（turn to feelings of superiority）时，就开始形成有害的偏见态度，A项对。B项“与有偏见的人交往”、C项“住在封闭社区”、D项“努力与周围人看齐”原文均未提及。",
    },
    {
        "no": 22, "t": "细节辨认",
        "ev": "When I started high school, it was a shock.",
        "a": "讲话者开篇说刚上高中时“it was a shock”，因为从最受欢迎的学生变成被高年级欺负的新生，可见他当时感到震惊，D项对。A项“受到激励”、B项“失望”、C项“困惑”都不合他所描述的心理落差；原文 shock 一词直接对应 Shocked。",
    },
    {
        "no": 23, "t": "细节辨认",
        "ev": "During those teenage years, I built friendships that I thought would last a lifetime.",
        "a": "讲话者回忆青少年时期建立的友谊，当时以为会持续一生（would last a lifetime）；后文才说多数人长大后因工作、家庭和悲剧而疏远。题干问的是 once thought，故应取“会持续一生”那一项（They would last a lifetime）；“随时间推移而改变”是他如今的看法，属偷换时间。",
    },
    {
        "no": 24, "t": "细节辨认",
        "ev": "They still seemed childish, concerned with childish things that weren't important to me.",
        "a": "从越南归来后，讲话者觉得仿佛活了十辈子，无法与高中旧友交流，觉得他们仍很幼稚、所关心的事对我不重要，可见战争经历让他比朋友成熟，A项对。B项“健康不佳”、C项“有很多故事可讲”、D项“后悔离开越南”原文均无依据。",
    },
    {
        "no": 25, "t": "细节辨认",
        "ev": "As a teacher, I try to help them over the rough spots as best I can.",
        "a": "讲话者说如今在美国中学教书，看到学生挣扎于他当年同样的问题，作为教师他尽力帮他们渡过难关（help them over the rough spots），C项用 get through the growing pains 转述 rough spots，故对。A项“与学生交朋友”、B项“教他们如何做到最好”、D项“分享个人经历”原文均未提及。",
    },
]

R = [
    # ---------------- 选词填空 26-35 ----------------
    {
        "no": 26, "t": "词义辨析",
        "ev": "to transplant those capabilities wherever ___26___, and then to systematically upgrade and renew them-ahead of the competition.",
        "a": "空格前是 wherever 引导的让步状语从句，句中省略了主语和 be 动词，故需形容词：把这些能力“迁移到任何合适的地方”，appropriate（合适的）符合。competitive 指“竞争的”，与 wherever 省略结构搭配不通；fiscal（财政的）、strategic（战略的）均不能这样修饰省略主谓的 wherever 从句。",
    },
    {
        "no": 27, "t": "固定搭配",
        "ev": "Apple is an outstanding case of a company whose unique capabilities give it a worldwide ___27___advantage",
        "a": "空格夹在形容词 worldwide 与名词 advantage 之间，需形容词；competitive advantage 是固定搭配“竞争优势”，与上句 ahead of the competition 呼应。aesthetic（审美的）、appropriate（合适的）都不能与 advantage 构成“竞争优势”之意；fiscal（财政的）只与 policy、year 等搭配。",
    },
    {
        "no": 28, "t": "固定搭配",
        "ev": "a product base that integrates functional and ___28___ design",
        "a": "and 连接两个并列形容词共同修饰 design，与 functional（实用的）相对举的是 aesthetic（美学的、审美的），即“实用与美观兼具的设计”。appropriate（合适的）不与 design 构成这种特征并列；strategic、fiscal 与产品设计无关；fiscal 属财政领域。",
    },
    {
        "no": 29, "t": "词义辨析",
        "ev": "capabilities to design, manufacture and ___29___ furniture at low cost and sell it in a novel way in Sweden.",
        "a": "and 前的 design、manufacture 都是动词原形，空格也需动词原形；句意为以低成本设计、制造并“运送”家具再销售，ship 作动词即“（用船、车等）运送”。reproduced 是过去式，形式不符；safeguarding 为现在分词，不能与 design、manufacture 并列；transcend（超越）语义不通。",
    },
    {
        "no": 30, "t": "词义辨析",
        "ev": "Later, IKEA successfully ___30___this formula in many other countries.",
        "a": "句中主语 IKEA 后缺谓语，空格前有副词 successfully，故需及物动词过去式；reproduced 意为“复制、照搬”，指宜家把在瑞典成功的模式复制到许多国家。clusters 是第三人称单数，时态不符；transcend（超越）不能接 this formula；safeguarding 为现在分词，形式不符。",
    },
    {
        "no": 31, "t": "词义辨析",
        "ev": "a Spanish telecommunications company that is now the world's fifth largest telecom by ___31___, first developed its special advantage abroad.",
        "a": "空格前是介词 by，后面再无内容，需填名词构成介词短语；by revenues 即“按营业收入计”，说明其世界第五大电信公司的排名依据。instances（实例）、clusters（群、簇）不能作排名依据；fiscal 是形容词，不能作 by 的宾语；ship 与公司规模无关。",
    },
    {
        "no": 32, "t": "词义辨析",
        "ev": "countries that shared many institutional and cultural characteristics with its home country but that were ___32___more rapid market reform.",
        "a": "从句中 that 作主语，were 后需现在分词构成过去进行时；undergoing 意为“经历”，undergo reform 是常见搭配，指这些国家当时正经历更快的市场化改革。rehabilitated（修复）是过去式；exploiting（利用）、safeguarding（保护）都不能与 market reform 搭配。",
    },
    {
        "no": 33, "t": "词义辨析",
        "ev": "many other ___33___of expensive failed experiments suggest that creating a lasting global advantage actually requires a great deal of ___34___and operational finesse",
        "a": "other 后接复数名词，空格后又接介词 of，需名词复数；instances 意为“例子、实例”，与前一句的 examples 呼应，指“许多其他代价高昂的失败实验的例子”。revenues（收益）与实验搭配不当；clusters（群、簇）语义不通；aesthetic 等形容词不能作主语中心词。",
    },
    {
        "no": 34, "t": "词义辨析",
        "ev": "requires a great deal of ___34___and operational finesse (技 巧).",
        "a": "a great deal of 后需名词，但 and 后已有名词短语 operational finesse，故空格应填形容词与之并列；strategic（战略上的）与 operational（运营层面的）对举，构成“战略与运营技巧”。competitive 与 finesse 并列不通；fiscal（财政的）语义过窄；appropriate 不合语境。",
    },
    {
        "no": 35, "t": "词义辨析",
        "ev": "through a systematic process of ___35___renewing and enhancing their core capabilities.",
        "a": "空格后是 and 连接的现在分词 renewing、enhancing，故空格也需现在分词保持并列；exploiting 意为“开发、利用”，与 renewing、enhancing 构成“开发、更新和增强核心能力”的系统化过程。undergoing（经历）不能接 renewing；safeguarding（保护）与“更新、增强”并列语义偏；reproduced 为过去式。",
    },
    # ---------------- 段落匹配 36-45 ----------------
    {
        "no": 36, "t": "细节辨认",
        "ev": "Many of the surveyed children revealed that their parents also expressed fear or disgust of the same animals.",
        "a": "F 段说这项新研究有个意外发现：许多受调查儿童透露，其父母也对同样的动物表现出恐惧或厌恶，段末又指出上一代对自然持负面态度者增多会让下一代持类似态度者进一步增多，即父母的厌恶会传给孩子，故选 F。D 段虽讲儿童对昆虫的负面感受，但只讲儿童自身经验多寡，未涉父母态度。",
    },
    {
        "no": 37, "t": "同义转述",
        "ev": "as species and ecosystems vanish, it also chips away at our ability to preserve what remains-because we no longer understand what we're losing.",
        "a": "A 段末句说越来越多研究表明，随着物种和生态系统消亡，我们保护剩余资源的能力也被逐步削弱（chips away at our ability to preserve what remains），与题干 erodes our ability to keep what is left 完全对应，故选 A。B 段是漠视自然的三个例子，C 段讲“体验的灭绝”与生物恐惧症，均未提保护能力被削弱。",
    },
    {
        "no": 38, "t": "同义转述",
        "ev": "It found that the public had the most appreciation for-and gained the most value from-the wildest parts of the park.",
        "a": "J 段第二句说研究发现公众对探索公园最荒野的部分最为欣赏、从中获得的价值也最大，题干 the wildest areas...appealed most to the public 正是 the public had the most appreciation for 的同义转述，故选 J。K 段罗列参与者最有价值的具体体验（遇野生动物、走开阔地等），并未作“最荒野处最受欣赏”的整体结论。",
    },
    {
        "no": 39, "t": "同义转述",
        "ev": "it becomes something even more concerning: \"biophobia,\" the fear of living things and a complete aversion to nature.",
        "a": "C 段末句说最糟的情形是变成更令人担忧的“生物恐惧症”（biophobia），即对生物的恐惧和对自然的完全厌恶；题干 the fear of living organisms 对应 the fear of living things，more worrisome 对应 more concerning，故选 C。D 段虽写儿童厌恶昆虫，但讲的是调查结果，未上升到“更令人担忧”的定义层面。",
    },
    {
        "no": 40, "t": "细节辨认",
        "ev": "I think preventing increased bio-phobia is also important for conservation.",
        "a": "G 段末句引研究者 Soga 的话说，许多保护生物学家仍认为防止野生动物栖息地丧失最重要，但他认为防止生物恐惧症增加对保护同样重要，题干 the increase in children's fear of living creatures 对应 increased biophobia，故选 G。E 段讲儿童连无害昆虫也躲避，F 段讲父母态度的代际传递，均未提“对保护生物多样性同样重要”。",
    },
    {
        "no": 41, "t": "推理判断",
        "ev": "this growing field of research illustrates that saving nature requires encouraging people to experience it more often and more deeply.",
        "a": "P 段首句说这一不断发展的研究领域表明，拯救自然需要鼓励人们更频繁、更深入地体验自然，由 requires encouraging 可推知“更多更深的自然体验有助于拯救自然”，故选 P。H 段建议让孩子多接触自然、I 段主张帮家长重新看待身边物种，都只是具体做法，未点出这层结论。",
    },
    {
        "no": 42, "t": "同义转述",
        "ev": "Humans inherently avoid dangerous organisms such as bees, but children these days avoid even harmless insects such as butterflies and dragonflies (蜻蜓)",
        "a": "E 段引 Soga 的话：人类天生会避开蜜蜂这类危险生物，但如今儿童连蝴蝶、蜻蜓这类无害昆虫也躲避；题干 naturally avoid dangerous animals 与 even harmless ones 对应原文 inherently avoid dangerous organisms 与 avoid even harmless insects，故选 E。D 段无此对比。",
    },
    {
        "no": 43, "t": "推理判断",
        "ev": "If anything like that happened, both the park and the people of Seattle could lose something vital.",
        "a": "M 段首句说若发生类似情况（承接 L 段提到的在公园及周边建 34 英亩经济适用房与停车场的提议），公园和西雅图市民都会失去至关重要的东西，题干 cause heavy losses 对应 lose something vital，故选 M。L 段只是提出开发动议的“因”，N 段谈 Lev 对“环境代际遗忘”的看法，均未讲损失。",
    },
    {
        "no": 44, "t": "同义转述",
        "ev": "The less experience the students had with nature, the more negative their feelings.",
        "a": "D 段介绍日本一项针对 5300 多名学龄儿童的大型调查，末句指出学生与自然接触越少、感受就越负面；题干 a large survey of school children 与 their negative feelings grew as their experience diminished 正是该句的同义转述，故选 D。E 段交代研究发表信息，F 段讲父母态度的影响，均无此规律。",
    },
    {
        "no": 45, "t": "推理判断",
        "ev": "if we can get people to understand how much meaning and value can come from having more experiences with more wild forms of nature, then maybe we can stop this cycle",
        "a": "N 段末句引 Lev 的话说，如果能让人们明白与更多类型的野生动植物更多接触能带来多少意义与价值，也许就能停止这一循环、走向保护与恢复，可推知她认为更多接触野生生物有助于保护生物多样性，故选 N。O 段是 Kahn 关于如何建立这种理解的建议，P 段呼吁继续研究与沟通，都未直接表达 Lev 这一信念。",
    },
    # ---------------- 仔细阅读 Passage One 46-50 ----------------
    {
        "no": 46, "t": "细节辨认",
        "ev": "Some people in the US have asserted that forgiving student loan debt is one way to stimulate the economy and give assistance to those in need.",
        "a": "首段首句说一些美国人断言，免除学生贷款债务是刺激经济、帮助有需要者的一种方式，即认为它既有利于经济又有利于弱势群体，B 项对应。A 项“缩小贫富差距”原文未提；C 项把政府提案（为“经济困难”学生免 1 万美元）当成主张者的理由，偷换概念；D 项“教育费用应由政府承担”无中生有。",
    },
    {
        "no": 47, "t": "推理判断",
        "ev": "the highest-income 4O percent of households owe approximately 60 percent of outstanding student debt, while the lowest 40 percent owe just under 20 percent.",
        "a": "第二段引美联储数据：未偿还学生债务中约 60% 由收入最高的 40% 家庭所欠，最低的 40% 家庭不足 20%，加上前一句“该政策只是给大学和最富裕的在校学生送钱”，可知取消学生债务最有利于富裕家庭，B 项对。A 项误解为“60% 的债务未偿还”；C 项与“给大学送钱”相反；D 项与数据相反。",
    },
    {
        "no": 48, "t": "推理判断",
        "ev": "go tens of thousands of dollars in debt to major in impractical or idealistic subjects if they know their loans will be forgiven.",
        "a": "第四段末句说，如果学生知道贷款会被免除，就更会做出“不负责任的决定”，为读不切实际或理想主义的专业而欠下数万美元，可知他们选专业时不再考虑就业前景，A 项对。B 项把“不负责任的决定”美化为自由追求目标；C 项“过度借贷、入不敷出”属过度推断；D 项“能进昂贵大学”未提。",
    },
    {
        "no": 49, "t": "推理判断",
        "ev": "Do we really want to tell colleges that they can get away with providing below-average service for an outrageous cost?",
        "a": "第五段说疫情期间学生每年花数万美元却只能在家上网课，作者反问：难道要告诉大学，他们可以收高昂费用而只提供低于平均水平的服务吗？可见学费与服务质量不相称，C 项对。A 项把 get away with 曲解为“逃不掉严重后果”；B 项“因疫情损失惨重”未提，大学并未降费；D 项“学费暴涨”无中生有。",
    },
    {
        "no": 50, "t": "细节辨认",
        "ev": "working-class Americans who chose not to or could not afford to go to college will be subsidizing the education of the professional class.",
        "a": "倒数第二段说，无论哪种学生债务计划，都是让选择不上大学或负担不起学费的工薪阶层去资助专业阶层的教育，并以管道工、零售工人为医生律师的学位付费为例，即蓝领要为未来的高收入者承担教育成本，C 项对。A、B 两项把“替他人买单”曲解为工薪阶层受益；D 项偏离该段主题。",
    },
    # ---------------- 仔细阅读 Passage Two 51-55 ----------------
    {
        "no": 51, "t": "细节辨认",
        "ev": "As of today, that rule has been thrown out the window.",
        "a": "首段说多数父母坚持的“2 岁前不看屏幕”这条规则如今已被抛到窗外，第二段又说明美国儿科学会根据新研究与人们的新习惯对指南做了大幅更新修订，可见该规则已随新研究被废弃，D 项对。A 项与原文相反（父母原本赞成该规则）；B 项未提供证据；C 项错解了首句 confusing 的修饰对象。",
    },
    {
        "no": 52, "t": "推理判断",
        "ev": "The new guidelines, especially for very young children, shift the focus from WHAT is on the screen to WHO else is in the room.",
        "a": "第四段说新指南（尤其针对幼儿）把重点从“屏幕上是什么”转向“房间里还有谁”，第七段又强调只有父母陪看、复述并引导，孩子才能从教育媒体学到新词，可见新指南主张幼儿看屏幕时应有父母陪伴，A 项对。B 项过度推理；C 项与“看什么不重要、谁在看重要”相悖；D 项与指南放宽的做法不符。",
    },
    {
        "no": 53, "t": "推理判断",
        "ev": "families already popularly believe that \"Face time doesn't count\"",
        "a": "第五段说调查显示美国家庭已普遍认为“实时视频聊天不算数（Face time doesn't count）”，或至少认为云端探望祖辈的好处大于让婴儿接触电子设备的潜在代价，即实时视频聊天不应算作屏幕时间，A 项对。B 项与“无正面证据表明婴儿能获益”矛盾；C 项的比较原文没有；D 项属过度推理。",
    },
    {
        "no": 54, "t": "细节辨认",
        "ev": "The flip side of this is that many studies have actually shown poorer language skills correlated with earlier solo viewing",
        "a": "第八段说另一方面，许多研究实际上表明语言技能较差与更早单独观看“教育类”视频相关，另有研究显示看电视更多、开始更早的孩子出现语言迟缓，可见孩子独自看视频会妨碍语言能力发展，C 项对。A 项与原文相反；B 项把“把视频当图画书”的建议曲解为比较；D 项“获得独立学习技能”无中生有。",
    },
    {
        "no": 55, "t": "同义转述",
        "ev": "there's more evidence that they have the ability to transfer knowledge from screens to the real world, including early literacy and math.",
        "a": "末段说对 2 至 5 岁学龄前儿童有更多证据表明他们能把知识从屏幕迁移到现实世界（transfer knowledge from screens to the real world），D 项与之同义。A 项把“能迁移知识”夸大为“能很好理解屏幕内容”；B 项与“要求照护者共同观看”相反；C 项把 early literacy and math 偷换为 digital literacy。",
    },
]

EX = {
    "translation": {
        "reference_en": "The Loess Plateau is the third largest plateau in China, with an area of about 600,000 square kilometers and an average altitude of 1,000-2,000 meters. Most of the plateau is covered with 50-80 meters thick loess, which has the most concentrated distribution and the greatest thickness in the world. This is a miracle created by nature, and it is unique in the world. The Loess Plateau is one of the birthplaces of the Chinese nation. As early as 5,500 years ago, people had already started farming on the Loess Plateau. With the continuous development of farming, the population of the Loess Plateau continued to increase, and it became the political and economic center of China during the Qin and Han Dynasties. Nowadays, with the implementation of the strategy for large-scale development of western China, the economy of the Loess Plateau has been developing rapidly.",
    },
    "writing": {
        "sample_essay": "In an era of information explosion, it is vitally important to develop the ability to think critically and make rational choices.\n\nIn today's world, we have access to vast amounts of information, data, facts and research than ever before, which may be a blessing to some, but a nightmare to others. A key to solving this problem lies in the ability to use critical thinking skills. For one thing, critical thinking skills are crucial to making well-informed decisions in an age of information overload and fake news. Making a decision solely on the basis of emotion or gut instinct can result in unhealthy lifestyles, dire financial circumstances or unsound investments. Critical thinking, on the other hand, facilitates the development of informed, healthy decisions based on facts rather than faulty assumptions, and also assists in sorting through extra noise. For another, being able to think critically will define one as a problem solver, who can see things from multiple perspectives and come up with creative solutions that others may not have considered.\n\nTo sum up, it is important to develop critical thinking skills so that we can form informed opinions and set ourselves apart from our peers in a competitive environment.",
        "outline_points": [
            "开头：照抄给定句，点明信息爆炸时代批判性思维至关重要",
            "主体：从明智决策与解决问题能力两方面说理并举例",
            "结尾：用 To sum up 重申观点，回扣开头",
        ],
    },
}


def dump(path, obj, indent):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent)
        f.write("\n")
    print("写出", path, os.path.getsize(path), "bytes")


def main():
    dump(os.path.join(ROOT, "data", "analysis", "2022-12-2_listening.json"), L, 2)
    dump(os.path.join(ROOT, "data", "analysis", "2022-12-2_reading.json"), R, 2)
    dump(os.path.join(ROOT, "data", "extras", "2022-12-2.json"), EX, 1)
    for it in L + R:
        n = len(it["ev"])
        if n < 40 or n > 165:
            print("ev 长度提示", it["no"], n)
        m = len(it["a"])
        if m < 80 or m > 200:
            print("a 长度提示", it["no"], m)


if __name__ == "__main__":
    main()
