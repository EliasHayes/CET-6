# -*- coding: utf-8 -*-
"""临时脚本：修正 2026-06-1 解析条目的字数（a 长度、ev 长度）。"""
import json
import io


def patch(part, changes):
    p = 'data/analysis/2026-06-1_%s.json' % part
    d = json.load(open(p, encoding='utf-8'))
    m = {it['no']: it for it in d}
    for no, kv in changes.items():
        m[no].update(kv)
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('patched', part, len(changes))


lis = {
 1: {"a": "男士开场介绍嘉宾、职业发展顾问 Lucy Williams，主题是 how to get ahead at work（在职场取得进展），B 项为同义转述。A 项“经营企业”、C 项“为何很少有人能充分发挥能力”原文均未提；D 项把 Many of us never seem to get promoted 窄化为“年轻人没得到预期晋升”，属偷换对象。"},
 2: {"a": "女士指出人们常犯的一个错误是只和上司沟通（limit communication only to their bosses），C 项以 superiors 替换 bosses，为同义转述。A 项“与同龄人互动”未提；B 项“只和同事沟通”与原文正相反；D 项由另一句 underestimate your colleagues 改写，但那不是“一个错误”。"},
 9: {"a": "斯特灵大学新研究指出，化妆还能 alter others' perceptions of you（改变他人对你的看法），A 项为同义转述。B 项 gain others' trust and admiration 是了解此点的用处；C 项“增强自信”未提；D 项 change your appearance 只是最表层的功能，非该研究结论。"},
 25: {"a": "原文说近期引人关注的事故增多（an increase in attention-grabbing accidents），司机如今认为自动驾驶车不如过去安全，C 项为同义转述。A 项 strong debate about Level 3 只是背景争论；B 项与 advances in technology 相反；D 项把 some way to go 改成“办法很少”。"},
}
patch('listening', lis)

rd = {
 36: {"a": "D 段说他发现像他这样的人需要线上基础设施，于是创建了 #nomads 会员制聊天系统，用户可在频道里问同城人一些“游客不太会问”的实际问题（a tourist would unlikely need to ask）。题干的 created a chat system、tourists normally don't seek 均对应此处。C 段只写身份与择地标准，F 段讲游民与游客之别，均未提该系统。"},
 37: {"a": "I 段引 Adams 的话说，身为数字游民，其实并没有大多数人以为的那么自由——他们有 deadline、有人依赖、还要养家。题干的 do not enjoy as much freedom as most people suppose 正是同义转述。F 段辨析游民身份，K 段讲特权来源，均未谈“自由被高估”。"},
 38: {"a": "F 段指出，与游客不同，数字游民抵达异国城市时并非毫无牵挂（without any responsibilities），即带着工作而来。题干的 Different from tourists 与 with work to do 正对应此句。E 段只说他们不受国界限制、与城市互动方式不同；H 段讲游民生活的弊端，均未作此对比。"},
 39: {"a": "K 段末尾说，游民相信这种生活方式提升了他们能提供的价值（elevates what they're able to offer），因为它带来更广阔的视角并拓宽世界观。题干 broaden their vision、do a better job 分别对应 broader perspective 与 elevates...offer。L 段讲“保持灵感”，M 段讲公民身份认同，均非“把工作做得更好”。"},
 40: {"a": "B 段说普通旅行者抵达曼谷、柏林等城市后，第一步（first step）可能是把行李放在酒店，再登录 TripAdvisor 查热门景点开放时间。题干的 first thing、search for information online about tourist attractions 与之对应。A 段是总述，C 段强调 Levels 不是普通旅行者，均未写“抵达后的第一步”。"},
 42: {"a": "L 段引述 Adams 的话：能够四处旅行走动，很容易保持灵感（stay inspired）。题干的 Travelling around、keep inspired 分别对应 Being able to travel and get around 与 stay inspired。G 段说旅行不为工作、只因成本考虑，K 段讲特权与视野，均未提“灵感”。"},
 44: {"a": "M 段说 Levels 表示，游民生活不仅改变了他对公民身份的看法（notions of citizenship），也改变了他选择与谁相处。题干 transformed...his idea of citizenship 与 choice of companions 正对应此句。E 段讲游民群体特征，K 段讲特权与视野，均未提“交往对象”的变化。"},
 45: {"ev": "a trip to a local doctor, immigration office or laundry—or a conflict with a local Airbnb host (the accommodation style of choice for most nomads)",
      "a": "J 段说，去当地诊所、移民局、洗衣店，或与当地房东发生矛盾，再不方便也往往比去国家博物馆更有文化教益（far more culturally instructive）。题干的 Interactions with local people and institutions 与 far more cultural information 即对应此处。H 段讲弊端，K 段讲特权，均未比较文化收获。"},
 46: {"ev": "it is neither practical nor desirable to imagine a world in which teenagers are prevented from accessing the platforms and messaging systems"},
 47: {"a": "原文说英国女孩抑郁率高得惊人，且与她们使用社交媒体的时间密切相关（closely correlated to time spent on social media），即花时间越多越可能抑郁，B 项为同义转述。A 项“互动越频繁受骚扰越多”未提，文中只说超三分之一抑郁女孩遭遇网络骚扰；C 项 two in five 仅 40%，够不上 Most；D 项与原文相反。"},
 51: {"ev": "reining in the use of tax havens—countries such as the Bahamas and Cayman Islands with very low or no effective tax rates—the problem has only gotten worse"},
 52: {"a": "原文说大幅增长的主要原因有二：20 世纪 80 年代避税产业的壮大，以及美国出台的使利润更易从高税国转出的政策（U.S. policies that made it easier...），B 项 lenient policies of the U.S. 为概括。A 项“税率波动”、D 项“业务快速增长”未提；C 项把 high-tax countries 误读为“因课重税而转移”。"},
 53: {"a": "原文说迄今各国总体上是以 very gradual way 逐步降低甚至取消企业税（cutting or scrapping corporate taxes）来应对，A 项 reducing corporate taxes step by step 为同义转述。B 项把“企业税”换成“消费税”；C 项与各国竞相降税的实情相反；D 项“调整全球实际税率”只是降税结果。"},
 54: {"a": "原文说若各国能就全球最低企业税率（a global minimum corporate tax rate，如 20%）达成一致，利润转移问题将基本消失，因为避税天堂会不复存在（cease to exist），D 项为同义转述。A 项“企业税与消费税一致”未提；B 项 generous rates 恰是转移诱因；C 项偷换为“就根本原因达成一致”。"},
}
patch('reading', rd)
