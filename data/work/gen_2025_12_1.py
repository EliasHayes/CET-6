# -*- coding: utf-8 -*-
"""生成 2025-12-1 的 listening / reading 逐题解析与 extras（译文+范文）。"""
import json, os

ROOT = r"D:\allproject\trae\CET-6"

LIS = [
(1, "细节辨认",
 "Today's special guest is Lord Blackwell, one of our country's most experienced and distinguished career diplomats.",
 "主持人开场介绍嘉宾布莱克威尔勋爵是“我国资历最深、最杰出的职业外交官”，distinguished career diplomats 正对应 A 项“在外交领域卓有建树”。B 项“驻维诺皮亚大使”与原文相反，他明言从未涉足该国事务；C 项“现为电气工程师”只是他早年学历，此后他读了法学院并已入外交界 22 年；D 项“渴望媒体关注”原文无据。"),
(2, "细节辨认",
 "It looks like the Government of Winopia seems to be undergoing some sort of crisis of legitimacy",
 "女士问维诺皮亚局势，男士说该国政府“似乎正经历某种合法性危机”，并已成立临时过渡政府，D 项为原词复现。A 项“政府人事改组”、B 项“根本性改革”、C 项“某种政治转向”在对话中均无对应表述，属无中生有。"),
(3, "细节辨认",
 "There are many different paths one can take.",
 "女士问如何从事外交职业，男士答“可以走的路径有很多”，并以自己电气工程、空军六年、再读法学院的经历说明各人有各人的路，C 项“不同的人可以走不同的道路”与之同义。A 项把“各有各的故事”绝对化为“经历都相似”；B 项“外交实践是前提”、D 项“必须先取得法律学位”与他的经历不符。"),
(4, "主旨大意",
 "What would you say are the key skills one needs for the job?",
 "对话结尾主持人提问“您认为这份工作所需的关键技能是什么”，男士随即列举勤奋、持续学习、善于言辞与沟通能力等，故结尾讨论的是外交官必备的关键技能，A 项正确。B 项“资深外交官的成长之路”是前半段话题；C 项“外交辞令与修辞”只是技能之一；D 项“外交使节的贡献”未涉及。"),
(5, "细节辨认",
 "It's getting late, and we're both displaying signs of weariness.",
 "男士开口便说“天不早了，我们俩都面露疲态”，故提议当天到此为止，B 项“两人看起来都累了”是 signs of weariness 的同义转述。A 项“工作已完成”与后文仍需修订、校对矛盾；C 项“反正明天还能见面”是提议的结果而非原因；D 项“都急于回家”只涉及男士一人。"),
(6, "细节辨认",
 "Yeah, two months working on nothing but the same contract is a little tough.",
 "女士回应男士的抱怨说“整整两个月只围着同一份合同转，确实有点难熬”，B 项“为同一份合同投入两个月”与原文一致。A 项“董事会支持不足”是男士后文的担忧且原文说董事会近乎一致支持；C 项“两个月毫无进展”与正在推进的事实不符；D 项把“两个月做同一合同”曲解为男士的注意力问题。"),
(7, "观点态度",
 "Sections 4, 5, 8 and 9 still have to be aligned to the new framework.",
 "女士乐观地认为下周就能完工，男士当即回“你准是异想天开”（You must be delusional），并列出第四、五、八、九部分尚未对齐、还要校对等理由，D 项为原词。A 项“不专业”、B 项“鼓舞人心的”、C 项“杰出的”都与男士的否定语气相反或无关。"),
(8, "细节辨认",
 "You'll see, the entire managerial hierarchy wants to see this project implemented as soon as possible.",
 "女士反驳男士的悲观说“整个管理层都希望这个项目尽早落地实施”，C 项“项目早日实施”与之对应。A 项“减少合同修改次数”与男士所说董事会会要求整改相反；B 项“获得董事会更多支持”原文说董事会 virtually unanimous in its support；D 项“合同各部分达成一致”是待做的工作，非管理层的期待。"),
(9, "细节辨认",
 "When two people have different versions of the same event, it can be hard to know whom to believe.",
 "短文开篇指出“当两个人对同一件事有不同说法时，很难知道该相信谁”，D 项“对同一事件讲述不同版本”正是原意复述。A 项“提出相反的解决办法”、B 项“分别听命于各自经理”、C 项“行为明显冲突”都不是原文给出的条件，属偷换概念。"),
(10, "细节辨认",
 "I no longer even recall what the dispute was about, but I definitely recall the resolution.",
 "说话者说那场争执“内容已记不清，却清楚记得它的解决方式”，A 项“它是如何被解决的”即对 the resolution 的同义转述。B 项“如何发生”与 C 项“争执内容”同 no longer even recall what the dispute was about 矛盾；D 项“何时被解决”短文未提及。"),
(11, "细节辨认",
 "We assumed the best about both of them and moved on.",
 "两位经理约定不再深究、只继续观察，最终“往最好处设想两人，然后向前看”，C 项为同义转述。B 项“试图查明真相”与 might never ascertain the actual facts 相反；A 项“迅速介入以免升级”与 to intervene no further 相反；D 项“劝两人搁置冲突”原文未提。"),
(12, "细节辨认",
 "And that second group of people is becoming the majority, as the number of Americans who enjoy cooking is declining.",
 "短文说“外出就餐只是日常”的第二类人正成为多数，因为喜欢烹饪的美国人不断减少，故 A 项“每天外出就餐”正确。B 项“合理做预算”只适用于把外出就餐当作享受的第一类人；C 项“享受烹饪”与 declining 相反；D 项“去食品杂货店购物”原文未提。"),
(13, "细节辨认",
 "Yoon asserts cooking is akin to sewing.",
 "尹恩断言“烹饪类似于缝纫”，并以美国人过去自己做衣服、如今只剩极少数把缝纫当爱好为例，推断在家做饭的人也会减少，B 项正确。A 项“购物”是如今美国人的行为而非类比对象；C 项“自我娱乐”、D 项“时装设计”短文均未提及。"),
(14, "推理判断",
 "One survey found people only spend on average $6 .30 when they bring lunch prepared at home.",
 "短文以工作日午餐为例：外买平均每餐 10 美元，自带家中做好的午餐平均只花 6.3 美元，可见自制午餐能省钱，B 项“减少开支”正确。A 项“满足口味”、C 项“吃得更健康”、D 项“培养新爱好”原文均未提及，属无中生有。"),
(15, "细节辨认",
 "Americans growing aversion to spending time in the kitchen signifies a host of challenges for the grocery industry.",
 "末段明说“美国人越来越不愿花时间下厨，这给食品杂货业带来诸多挑战”，D 项为同义转述。A 项 convenience 与 B 项 family finances 在文中虽有对应词，但“省了便利赔了钱”、家庭财务受损并非杂货业挑战的原因；C 项“反感垃圾食品”属偷换。"),
(16, "细节辨认",
 "But the number one reason a bag ends up lost is that it has no ID tag and airlines don't know to whom it belongs.",
 "讲话指出行李最终遗失的首要原因是“没有身份标签，航空公司无从知道它属于谁”，B 项为原句复述。A 项恶劣天气与航班延误、C 项目的地标签编码错误、D 项主人忘记提取，原文都只说是一 a few of the reasons，并非首要原因。"),
(17, "细节辨认",
 "Even so, all that technology may not save your baggage tag from being torn off on the conveyor belt, making you the owner of a bag with no name.",
 "讲话说即便有扫描仪、自动装卸车与分拣机，这些技术也未必能让标签不在传送带上被撕掉，A 项为原词复现。B 项“卡在分拣机里”、C 项“被送往错误目的地”、D 项“被他人取走”原文均无，属无中生有。"),
(18, "细节辨认",
 "So, never pack anything of real value in your checked baggage and make sure your name is on the bag along with your phone number so an agent can contact you.",
 "讲话结尾建议“切勿在托运行李里放真正贵重的物品”，并在行李上写明姓名和电话，D 项与原文一致。A 项“去拍卖会买回遗失物品”原文只说这类行李被捐给慈善机构、拍卖或转售，并未建议旅客竞拍；B 项“联系机场员工找行李”、C 项“登机前索要电话”与原文不符。"),
(19, "细节辨认",
 "There's also evidence that this behavior is socially harmful.",
 "讲话开头指出“有证据表明，面对面交谈时使用手机会对社会交往有害”，C 项“对社交产生不利影响”为同义转述。A 项“行为上具危害性”、B 项“格外令人失望”、D 项“令人十分尴尬”讲话中均未提及，属无中生有。"),
(20, "细节辨认",
 "The participants had a negative view of phone use during social interactions.",
 "实验结果显示，受试者“对社交中使用手机持负面看法”，B 项“持否定态度”为原词复现。A 项“认为不可避免”、C 项“担忧其影响”、D 项“视为社会发展的标志”讲话中均未出现，属无中生有。"),
(21, "推理判断",
 "This common behavior can create vicious cycles of detachment, even as we try to connect with others.",
 "讲话结尾说这种普遍行为“会造成社交疏离的恶性循环，即便我们本意是想与人联结”，D 项为原词复现。A 项“社交形式复杂化”无据；B 项“损害自豪感”只是文中 self-esteem 的局部细节，非结论；C 项“与他人关系不睦”是中间环节而非最终后果。"),
(22, "细节辨认",
 "Whatever the reason for travelling, a common complaint of travellers is the impersonal accommodations they find.",
 "讲话开头指出，无论旅行原因为何，旅客普遍抱怨的是“住宿缺乏人情味”，C 项为同义转述。A 项“作为游客受到恶劣待遇”、B 项“看到不专业的经营”、D 项“旅途中的诸多冒险”原文均未提及。"),
(23, "细节辨认",
 "For decades B &Bs have been the classic ways of visit Europe, especially the British Isles, and in fact they are not really a new idea in America.",
 "讲话说“几十年来 B&B 一直是游历欧洲尤其是英伦诸岛的经典方式”，A 项与之对应。B 项“靠地段和装饰吸引游客”是文中描述住宿雷同与房产条件的细节，非对 B&B 的界定；C 项“与连锁酒店竞争”原文未提；D 项“在美国是全新概念”与 not really a new idea 相反。"),
(24, "细节辨认",
 "The first consideration is your property, not only the building itself but the location.",
 "讲话后半部分列出经营 B&B 要考虑的因素，第一条就是“你的房产，不仅包括建筑本身还有地理位置”，C 项为原词复现。A 项“财务状况”是最后一条；B 项原文谈的是家人的生活方式与是否真喜欢来客，而非“同意”；D 项“个性”未提及。"),
(25, "细节辨认",
 "Potential B &B hosts must be realistic about opportunities for income.",
 "讲话末尾谈财务因素时说“潜在的 B&B 经营者必须对收入机会有现实的认知”，D 项与原句一致。A 项“启动成本”原文说 B&B 初始成本通常较低，正因如此才要认清收入有限；B 项“接待客人数”、C 项“提供的设施”只是文中细节，不是需要“现实认知”的事项。"),
]

RD = [
(26, "词义辨析",
 "But is it ___26___ too late to start? New research looked at people who increased their exercise levels after their 40s",
 "前句说长期规律锻炼有益健康，本句以 But 转折提问“但开始锻炼会不会太晚”。空处位于 is it 与 too late 之间，需副词加强疑问语气，Is it ever too late to...? 是英语常用表达，故填 ever。concede、drop 为动词，与结构不合；particularly 修饰 too late 语义不通。"),
(27, "词义辨析",
 "those individuals showed declines in their risk of early ___27___ which were similar to those of people who exercised consistently throughout their lives.",
 "空处位于形容词 early 之后、介词 of 之后，需名词作宾语；研究衡量的是健康终点指标，risk of early mortality 意为“早逝风险”，与后文 32%～35% 的降幅呼应，故填 mortality。cognitive、chronic 是形容词，不能作 of 的宾语；patterns、stereotype 与 early 搭配不通。"),
(28, "词义辨析",
 "This was a ___28___ of 32% to 35% compared to people who did not exercise.",
 "空处前有不定冠词 a、后有介词 of，需单数可数名词作表语；This 指上文“风险下降”这一事实，a drop of 32% to 35% 即“下降了 32% 至 35%”，故填 drop。mortality、maneuver 与 of 搭配表意不通；stereotype 与数据语境无关。"),
(29, "词义辨析",
 "Those who began exercising in middle age also saw reductions in their incidence of ___29___ diseases, such as heart disease and cancer",
 "空处修饰 diseases，需形容词；后文所举 heart disease and cancer 都是病程长、难根治的疾病，chronic diseases（慢性病）是医学固定表述，与 acute 相对，故填 chronic。cognitive 虽为形容词但“认知疾病”与举例不符；mortality 是名词，不能作定语。"),
(30, "词义辨析",
 "The authors of the study ___30___ that some might interpret the study's findings to mean that they can delay starting an exercise program",
 "空处作主句谓语，后接 that 宾语从句，需动词原形；作者先承认有人会误读结论“可以推迟锻炼”，随即指出这是错误的，concede（承认）正合这种让步—纠正的论证语气，故填 concede。refute 意为“反驳”，与后文内容不符；disregard 与句子结构不合。"),
(31, "词义辨析",
 "There are other benefits, both mental and physical, to staying consistently active that we should not ___31___.",
 "空处位于情态动词 should not 之后，需动词原形；句意为坚持运动还有身心益处，是“我们不应忽视”的，disregard 含“故意不予以考虑”之意，程度恰当，故填。concede 语义相反；drop 不能表“忽视”；arbitrarily 是副词，词性不符。"),
(32, "词义辨析",
 "These real health benefits include better ___32___ functioning and lowered risk of gaining weight.",
 "空处修饰名词 functioning，需形容词；该句列举坚持运动的具体益处，“更好的认知功能”与“更低的增重风险”构成身心两方面的好处，故填 cognitive。chronic 指疾病性质，不能修饰 functioning；mortality 是名词，词性不符。"),
(33, "词义辨析",
 "The latter is ___33___ important given the global obesity epidemic.",
 "空处位于系动词 is 与形容词 important 之间，需副词修饰 important；在全球肥胖流行的背景下，控制体重的重要性被特别凸显，particularly 意为“尤其”，故填。arbitrarily（任意地）语义不合；ever 只用于疑问、否定或比较结构，此处为陈述句，不能用。"),
(34, "词义辨析",
 "if you make a habit of exercising when you are young, you are more likely to keep up those ___34___ later in life.",
 "空处前有指示代词 those，需复数名词；句意是年轻时养成的运动“模式”能否延续到日后，keep up those patterns 搭配自然，故填 patterns。adolescents 指人，与 keep up 搭配不通；mortality 不可数且语义不符。"),
(35, "词义辨析",
 "It is ideal, then, for people to start exercising when they are children or ___35___",
 "空处由 or 与 children 并列，需表示人生阶段的名词；从儿童到青少年是养成终身习惯的关键阶段，adolescents（青少年）与 children 在年龄上顺承，故填。patterns 与 children 不属同一语义范畴；chronic、cognitive 为形容词，不能并列作表语。"),
(36, "同义转述",
 "Fully automated burger restaurants managed with minimal human oversight",
 "题干“几乎无需人工监管、完全自动化的汉堡餐厅已成为可能”对应 C 段末句：fully automate a burger restaurant 与 Fully automated burger restaurants、little human supervision 与 minimal human oversight 同义。D、H 两段均与题干不吻合。"),
(37, "同义转述",
 "At the robot-powered US pizza-delivery company Zume, the more difficult jobs, such as topping pizzas, are still done by humans.",
 "题干“在由机器人驱动的美国公司里，复杂工作仍须由人完成”对应 H 段第三句：Zume 的 the more difficult jobs 仍由人类完成，robot-powered US pizza-delivery company 即 a robot-powered US company。C 段说全自动餐厅已成可能、G 段谈高端餐厅，均与题干无关。"),
(38, "同义转述",
 "In an industry keen to slash labour costs and increase profits, further automation seems inevitable.",
 "题干“急于削减人工成本、提高利润的行业，进一步自动化似乎不可避免”对应 D 段第二句：appears to be a certainty 与 seems inevitable、eager to cut labour costs 与 keen to slash labour costs 同义。C 段讲技术成熟与价格，O 段讲岗位流失，均非“行业急于降本”。"),
(39, "同义转述",
 "Embarrassing failures in restaurant tech frequently hit the headlines.",
 "题干“餐饮业技术创新失败的报道常登上头条”对应 L 段首句：Embarrassing failures in restaurant tech frequently hit the headlines，front-page reports 与 hit the headlines 对应。M 段讲工会担心员工，N 段讲岗位调整，均无关。"),
(40, "同义转述",
 "Like most chefs, Flippy is not afraid of hard work.",
 "题干“机器人厨师 Flippy 不怕辛苦，也从不抱怨”是对 A 段的概括：首句 is not afraid of hard work，第四句 you won't hear Flippy complain。B 段讲研发公司 Miso Robotics 与另一款机器人 Penny，只是背景；H 段说目前机器人功能有限，与“不怕辛苦”无关。"),
(41, "同义转述",
 "For the first time in a few hundred years, digital is allowing us to create new versions of restaurants.",
 "题干“数字技术使企业得以创新餐厅模式”对应 F 段末句引语：digital 原词重现，create new versions of restaurants 与 innovate restaurant models 同义。E 段讲个性化推荐，属技术应用而非“创造新形态餐厅”；K 段讲在线订座，只是顾客体验的一个环节。"),
(42, "同义转述",
 "That attachment to the human art of hospitality will be heartening for staff who see automation as a threat to jobs.",
 "题干“对人情味待客之道的珍视会让担心被机器人抢走工作的员工看到希望”对应 M 段首句：fondness for human warmth 与 attachment to the human art of hospitality、give hope 与 heartening 同义。G 段讲高端餐厅，N 段讲岗位重组，均未提给员工希望。"),
(43, "同义转述",
 "The restaurant industry is currently suffering a severe shortage of skilled chefs — a deficit of 11,000, according to the skills agency People 1st.",
 "题干“餐饮业资深厨师严重短缺，自动化烹饪有望填补空缺”对应 J 段：先说 skilled chefs 缺口 11,000 人，再引 Chomka 说自动化系统正试图 bridge that gap。D 段讲削减人工成本，L 段讲技术失败，都不是“缺厨师、靠自动化补缺”。"),
(44, "同义转述",
 "over the next 10 years, jobs will go in conventional bricks-built restaurants, not least because automation will boost their rapidly growing rival: delivery.",
 "题干“未来十年传统餐厅大量岗位将因机器人配送消失”对应 O 段第二句：jobs will go 与 jobs will disappear、bricks-built restaurants 与 traditional restaurants、boost delivery 与 due to robot delivery 同义。N 段说岗位会变化但不一定减少。"),
(45, "同义转述",
 "\"It'll probably be a very long time before we see a five-star robot-chef,\" says Noel Sharkey, professor of AI and robotics at the University of Sheffield.",
 "题干“顶尖机器人厨师还要很久才出现”对应 G 段第二句：AI 与机器人学教授 Noel Sharkey 说 a very long time before we see a five-star robot-chef，与 quite some time before a master robot-chef appears 同义。H 段说 Moley 已能按程序做菜，方向相反。"),
(46, "推理判断",
 "However, more often than not, in our eagerness to seek individual success, we lose friends along the way and that has become part of the process.",
 "首段第二句说，人们在急于追求个人成功时往往会“在路上失去朋友”。由果推因，失去朋友是因为忽视了与朋友的联系，D 项符合。A、B、C 三项描述的是一种“没有朋友”的静态处境，而原文写的是从有朋友到失去朋友的动态过程，属偷换概念。"),
(47, "同义转述",
 "We must reevaluate the harm of radical, individual freedom.",
 "第三段末句建议“必须重新审视极端个人自由所带来的危害”，A 项 Reexamine its detrimental effects 是对 reevaluate the harm 的同义转述。B 项是作者批判的现象；C、D 两项只是借用 chaos、turmoil、aggressive obstacle 等原文词汇的干扰项。"),
(48, "细节辨认",
 "commend it based on the assumption that winning or succeeding is a consequence of working harder than the next person.",
 "第五段第二句解释了这一 assumption：获胜或成功是“比他人更努力”的结果，D 项“反映个人非凡的努力”正合此意。A 项“应受颂扬和称赞”是社会行为而非假设内容；B 项“实现个人梦想的可靠途径”原文未提；C 项“围绕个人主义文化”是背景，不是假设本身。"),
(49, "细节辨认",
 "Invest time in your relationships? Invest time in your work instead.",
 "第六段指出许多成功故事都在宣扬“别担心失去友谊，专心学业”这一观点，段末以问答形式重申：花时间经营人际关系？不如把时间花在工作上，B 项即此句的同义转述。A、D 两项只取了“专心学习、考上大学”这一具体例子，且未提友谊；C 项与所宣扬的观点相反。"),
(50, "推理判断",
 "We cannot be complacent with losing friendships because they are our anchors.",
 "第八段说不能对失去友谊无动于衷，因为友谊是我们的“精神支柱”；末段又说有人支持你、爱你“远比任何最终结果重要”，可见挚友不可忽视，B 项正确。A 项把“突破极限”说成成功的必要条件，属绝对化；C 项“集体主义优于个人主义”是过度推断；D 项“把人引向毁灭”无中生有。"),
(51, "主旨大意",
 "More than five decades later, our society is still struggling to separate truth from fantasy, fact from fiction.",
 "第二段说五十余年后美国社会仍在辨别真伪中挣扎、“正站在十字路口”，第三段又以数据说明不公的严重后果，都暗示真正公平的实现仍任重道远，C 项准确。A 项把 separate truth from fantasy 曲解为“把虚构变成现实”；B 项只是现象描述而非作者观点；D 项“几乎在每个问题上都有分歧”过于绝对。"),
(52, "推理判断",
 "\"Black students could have increased their lifetime incomes $90-$113 billion\" if equity issues related to higher education had been adequately addressed",
 "第三段引花旗 2020 年报告：若过去二十年高等教育领域的公平问题得到妥善解决，黑人学生的终身收入本可增加 900 亿至 1130 亿美元。虚拟语气 could have increased 反证他们因不公而受损，A 项正确。B 项“奋力抗争”原文未提；C 项与虚拟语气矛盾；D 项“开始意识到歧视后果”非文中直接说明。"),
(53, "推理判断",
 "However, by honoring King's legacy, we can get our country back on the path toward true equity.",
 "第四段末句说“只要传承马丁·路德·金的精神遗产，我们便能让国家重新踏上通往真正公平的道路”，第五段再谈理解历史、真诚对话，全文也以其精神作结，C 项准确。A 项“解决棘手问题”过于宽泛，未点明“如何”；B 项“抓住每个促进种族和谐的机会”原文未提；D 项是对 missing out on valuable opportunities 的误读。"),
(54, "细节辨认",
 "A recent survey found that 77 percent of Americans believe the nation is \"more divided than ever before\".",
 "第七段说近期一项调查显示 77% 的美国人认为国家“正处于前所未有的分裂状态”，D 项“分裂日益加剧”直接对应。A 项“被迫解决历史遗留问题”是作者观点；B 项“拖延种族平等进程”是作者对现象的分析；C 项“避免了自身两极分化”与调查结果完全相反。"),
(55, "推理判断",
 "On this Martin Luther King Day and beyond, let's commit to working together to disrupt the status quo.",
 "倒数第二段要求面对种族不公“绝不能再视而不见”，末段又号召“共同承诺努力打破僵化的现状”，可见作者建议的是集体行动解决公平问题，B 项概括合理。A 项“保障子孙后代福祉”是愿景而非行动；C 项“克制不容忍”只是行动的一部分；D 项“恢复社会秩序”原文未提。"),
]

TRANS = ("Respecting the elderly is a traditional virtue of the Chinese nation, deeply rooted in the thoughts "
"and actions of Chinese people, acting as a widely observed behavioral norm and social principle. In contemporary "
"China, this virtue continues to be widely passed down. All sectors of society actively foster a social atmosphere "
"of valuing and supporting the elderly. Providing convenient services for older adults has become a societal "
"consensus: communities have established dedicated senior canteens, and priority seating is available in public "
"spaces. The government has also implemented a series of policies to provide strong safeguards for the rights and "
"interests of the elderly. Respecting the elderly serves as a crucial cornerstone for social harmony and "
"development, contributing to the cultivation of a positive social atmosphere and promoting social progress and "
"civilization.")

ESSAY = ("Living in an increasingly competitive world, college students should better prepare themselves to confront "
"various challenges. Whether it is the fierce job competition, the demand for creative thinking in academic "
"research, or the pressure of adapting to rapid social changes, these challenges require practical and comprehensive "
"preparations to navigate successfully.\n\n"
"First and foremost, mastering professional expertise is the foundation. College students should attach importance to "
"not only their courses but also practical applications. Secondly, developing basic practical skills can improve "
"competitiveness. Skills like computer operation, English communication, and time management are useful in almost "
"any job. Finally, keeping a positive attitude is very important. When facing difficulties such as failing exams or "
"being rejected in job interviews, students should not give up easily. Instead, they should learn from failures and "
"keep trying.\n\n"
"In conclusion, by solidifying professional foundations, learning practical skills, and nurturing a tough mentality, "
"college students can not only cope with current challenges but also lay a solid foundation for long-term career "
"development in the competitive environment.")

OUTLINE = [
 "开头：照抄给定句，并从就业竞争、学术创新要求、社会快速变化三方面列出挑战",
 "主体：用 First and foremost / Secondly / Finally 分述专业功底、实用技能与积极心态",
 "结尾：总结三项准备，呼应竞争背景，落到长远职业发展",
]


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print("wrote", path, os.path.getsize(path))


lis = [{"no": n, "t": t, "ev": ev, "a": a} for n, t, ev, a in LIS]
rd = [{"no": n, "t": t, "ev": ev, "a": a} for n, t, ev, a in RD]

dump(os.path.join(ROOT, "data", "analysis", "2025-12-1_listening.json"), lis)
dump(os.path.join(ROOT, "data", "analysis", "2025-12-1_reading.json"), rd)
dump(os.path.join(ROOT, "data", "extras", "2025-12-1.json"),
     {"translation": {"reference_en": TRANS},
      "writing": {"sample_essay": ESSAY, "outline_points": OUTLINE}})

print("essay words", len(ESSAY.split()), "trans words", len(TRANS.split()))
