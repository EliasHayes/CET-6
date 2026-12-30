# -*- coding: utf-8 -*-
import json, os, re

SEG = json.load(open(r'D:\allproject\trae\CET-6\data\jingting\2024-12-1.json', encoding='utf-8'))['segments']
EN = [s['en'] for s in SEG]

def norm(x):
    return re.sub(r'\s+', ' ', x).strip().lower()

ITEMS = [
 (1, "场景判断", 2, "Ok then, this here is your yearly performance review.",
  "对话开头男士说 this here is your yearly performance review（这是你的年度绩效评估），随后逐项点评她的工作并指出待改进之处。这是典型的年度考核面谈，故D正确；A面试、B合写报告、C讨论公司面临的几个问题，均与“评估个人表现”不符。"),
 (2, "细节辨认", 14, "I appreciate the recognition.",
  "女士在听到对方肯定她的工作后回答 I appreciate the recognition，即感谢对方对她成绩的认可，与D“对她优点的认可”一致；B“主管的指示”并非她感谢的对象，A“公司整体文化”和C“经理的诚实”原文均未提及。"),
 (3, "细节辨认", 24, "This mostly centers around one behavioural aspect, your ability to work with others.",
  "男士说明考核中的问题集中在一个行为层面——your ability to work with others（与他人共事的能力），后文又提到同事投诉她的沟通方式，可见投诉源于她与同事相处不畅，B正确；A语言水平、C会上举止、D待人方式过于简单，原文均无依据。"),
 (4, "因果关系", 29, "Simply put, I don't like to write long emails because, frankly, I think they're a waste of time.",
  "女士直接说明自己不写长邮件的原因是“我觉得那纯属浪费时间”，后文还补充“简洁就是效率”，所以她图的是省时，C正确；A“避免冒犯收信人”、B“显示独特文风”、D“为求坦率”都不是她给出的理由。"),
 (5, "细节辨认", 43, "As a child, I remember thinking how great it would be to serve the community and cure people.",
  "女士说小时候就觉得 serve the community and cure people（服务社区、治病救人）非常了不起，与A“为社区提供医疗服务”一致；B“让家乡医疗成为最好”、C“取得内科博士学位”、D“对周围人产生深远影响”都是对原文的过度改写。"),
 (6, "细节辨认", 47, "They always pushed me to study hard, and I certainly wouldn't be here without their support.",
  "女士说父母 always pushed me to study hard（一直督促她努力学习），还说自己离不开他们的支持，故A正确；B“努力挣钱供她读书”、C“营造积极的学习环境”（那是老师朋友带来的）、D“与她一起追逐家庭梦想”原文都未提到。"),
 (7, "因果关系", 53, "I know it's no picnic, but I find it the most intriguing because it covers so much and ties together so many other specialties.",
  "女士解释选内科是因为它“覆盖面很广，还能把许多其他专科联系起来”，即B“以广泛的覆盖面联结诸多专科”；A“有助于实现梦想”、C“在该机构历史悠久”、D“父母都是这一科专家”均属无中生有。"),
 (8, "细节辨认", 62, "You do get top grades here and there, but you are not very, shall we say, consistent.",
  "男士看完成绩单后说“你这里那里能拿高分，但算不上稳定”，故C“inconsistent（不稳定、不一致）”正确；A“有问题”、B“有竞争力”、D“可信赖”都不是他对成绩单的评价。"),
 (9, "细节辨认", 77, "you then have to choose photos that include a street sign, as this are, in fact, a human being.",
  "原文（转写略有错乱）说登录时常要挑出含路牌的照片，理由是借此证明操作者是 a human being（真人），即人机验证，故D正确；A“防黑客破解密码”、B“证明遵守规范”、C“证明密码被忘”原文都没有这层意思。"),
 (10, "细节辨认", 79, "Now a new peer -reviewed study by researchers at Alto University in Finland is attempting to figure out why we forget our passwords in order to help put an end to this frustrating phenomenon.",
  "原文说芬兰阿尔托大学研究者的新研究想弄清我们为什么会忘记密码，目的是“帮助终结这一恼人现象”，也就是帮人记住密码，B正确；A“终结黑客现象”、C“简化密码本身”、D“解释为何需要多个邮箱账号”都与研究目的不符。"),
 (11, "细节辨认", 82, "The researchers advise websites to include more of an incentive for users to log in more often in order to help them remember their secret codes.",
  "文章结尾说研究者建议网站“为更频繁登录的用户提供更多激励”，以帮用户记住密码，即D“采取措施鼓励用户更多登录”；A“创新技术保障账户安全”、B“奖励有创意的密码”、C“探索更简单的密码”都不是其建议。"),
 (12, "细节辨认", 87, "Four years ago, Jenny Weiner was in a fitness slump.",
  "短文开头直接说四年前她 was in a fitness slump（健身陷入低谷），与C“她的健身状态陷入低谷”一致；A“对工作失去兴趣”、B“训练App不适合她”、D“生意变差”原文均未提及，属偷换概念。"),
 (13, "细节辨认", 96, "A virtual coach then uses that information to suggest a personalized training regime.",
  "文中说用户先输入训练经历、偏好与目标，随后虚拟教练据这些信息 suggest a personalized training regime，即量身定制训练方案，B正确；A“记录用户健身水平”、C“加强全球用户间的联系”、D“挑选合格的人类教练”都不是该App的功能。"),
 (14, "因果关系", 99, "This is because no two are ever the same.",
  "短文说 Ms. Weiner 现在觉得训练很带劲，原因是“没有两次训练是一样的”，即内容从不重复，故A正确；B“丰富她的生活”、C“强度都不极端”、D“让她专注目标”原文都不是她兴奋的原因。"),
 (15, "观点态度", 103, "However, some experts think that apps cannot replace human personal trainers.",
  "结尾说专家认为 apps cannot replace human personal trainers，即无法取代真人教练，A正确；B“看不懂用户填的资料”、C“数学方法达不到最佳效果”、D“无法安排细致训练计划”均与原文相反，原文说App能排更细计划并取得最佳效果。"),
 (16, "主旨大意", 118, "All societies are held together by seven universal moral rules which include deferring to superiors and respecting the property of others",
  "开头给出研究结论：所有社会都由七条普遍道德规则维系，如敬重上级、尊重他人财产，与C一致；A“七项基本价值是基石”偏离，B“人人都有七种性格特征”把规则说成个人特征，D“人人共享普遍道德标准”是文中受访者的引述，不是开头结论的准确表述。"),
 (17, "细节辨认", 127, "aimed to find out whether different societies had different versions of morality.",
  "原文说这项“史上规模最大最全面的道德调查”旨在查明不同社会是否有不同版本的道德，B正确；A“右翼的人是否也敬重权威”、D“左翼的人是否仍有群体忠诚”只是文中举例说明，C“是否面临相同道德问题”是研究给出的原因而非目的。"),
 (18, "观点态度", 135, "In future, if social scientists are serious about testing theories of morality, they will need to gather new data more systematically out in the field.",
  "怀特豪斯指出既有研究依赖历史描述，今后社会科学家若要检验道德理论，就必须“到实地更系统地收集新数据”，D正确；A“独立描述各地文化”、B“理解民族间的基本差异”、C“重视现有数据的价值”都与他的主张不符。"),
 (19, "细节辨认", 146, "For all the talk of the tongue, our eyes really might be the most important part of the eating experience.",
  "讲者指出 our eyes really might be the most important part of the eating experience，即眼睛可能是进食体验中最重要的部分，A正确；B“最直接激活大脑”、C“灵魂之窗”、D“多方面误导我们”原文均未提及。"),
 (20, "细节辨认", 147, "the result is that color actually changes how we taste food.",
  "讲者指出大脑功能大量用于处理视觉，用于味觉的只有百分之一二，结果是“颜色实际上改变了我们尝食物的方式”，D正确；A“吸引食品公司越来越多关注”、B“负面影响进食体验”、C“总是决定食物销路”都不是本讲关于颜色作用的结论。"),
 (21, "细节辨认", 158, "The brain makes predictions using color.",
  "讲者明确说大脑借助颜色来做出预测，随后解释这些预测依赖由经验形成的期待，故B“做出预测”正确；A“提升味道”、C“辨别不同风味”、D“丰富进食体验”是颜色造成的效果或结果，而不是大脑使用颜色的方式。"),
 (22, "细节辨认", 167, "searching for meaning is something many of us experience throughout our lives.",
  "讲者开篇即说寻找意义是许多人一生都在经历的事，即人们毕生寻找的是“意义”，C正确；A“社会地位”、B“经济资源”、D“幸福”虽在后文出现，但都是与意义相互关联的变量，并非人们终身寻找的对象。"),
 (23, "细节辨认", 172, "suggesting economic resources can impact how we experience meaning.",
  "研究发现对富人来说意义对幸福的预测力远弱于穷人，说明经济资源会影响人们体验意义的方式，C正确；A“其影响长期被夸大”、B“其影响随社会情境变化”、D“能确保人的整体幸福”原文均无依据。"),
 (24, "细节辨认", 181, "The second study looked at worldwide data.",
  "讲者说第二项研究使用的是“全球数据”，即D“考察了从多个国家收集的数据”；A“所用问题与第一项完全不同”与原文“沿用第一项研究的同样问题”矛盾，B“只关注法国被试的意义感”是第三项研究，C“美国居民日常调查”属第一项研究。"),
 (25, "因果关系", 189, "This might be the case because richer individuals have more access to other sources of happiness, many of which will be external, like lack of stress or community.",
  "结尾解释：富人能获得更多其他幸福来源，其中许多是外在的，如压力小、社区支持，所以意义的作用相对变弱，A正确；B“更关注个人的满足感或意义”、C“更不易受群体整体情绪影响”、D“受目标未达成的不利影响更小”原文都没有依据。"),
]

out = []
errs = []
for no, t, idx, ev, a in ITEMS:
    if norm(ev) not in norm(EN[idx]):
        errs.append((no, idx))
    out.append({"no": no, "t": t, "ev": ev, "a": a})

print("EV errors:", errs)
for it in out:
    n = len(re.sub(r'\s', '', it['a']))
    print(it['no'], 'achars=%d' % n, 'evwords=%d' % len(it['ev'].split()))

os.makedirs(r'D:\allproject\trae\CET-6\data\analysis', exist_ok=True)
if not errs:
    with open(r'D:\allproject\trae\CET-6\data\analysis\2024-12-1_listening.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('WRITTEN')
