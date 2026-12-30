# -*- coding: utf-8 -*-
"""临时脚本 v2：继续压缩 2026-06-1 解析条目 a 字段长度。"""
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
    for no, kv in changes.items():
        print(no, len(m[no]['a']), len(m[no]['ev']))


patch('listening', {
 25: {"a": "原文说近期引人关注的事故增多（attention-grabbing accidents），司机如今认为自动驾驶车不如过去安全，C 项为同义转述。A 项 Level 3 之争只是背景争论；B 项与 advances in technology 相反；D 项把 some way to go 改成“办法很少”。"},
})

patch('reading', {
 36: {"a": "D 段说他发现像他这样的人需要线上基础设施，于是创建了 #nomads 会员制聊天系统，用户可问同城人一些“游客不太会问”的实际问题。题干的 created a chat system、tourists normally don't seek 均对应此处。C 段只写身份与择地标准，F 段讲游民与游客之别，均未提该系统。"},
 39: {"a": "K 段末尾说，游民相信这种生活方式提升了他们能提供的价值（elevates what they're able to offer），因为它带来更广的视角并拓宽世界观。题干 broaden their vision、do a better job 分别对应 broader perspective 与 elevates...offer。L 段讲灵感，M 段讲公民身份，均非此意。"},
 40: {"a": "B 段说普通旅行者抵达曼谷、柏林等城市后，第一步（first step）可能是放下行李，再登录 TripAdvisor 查热门景点开放时间。题干的 first thing、search for information online 与之对应。A 段是总述，C 段强调 Levels 不是普通旅行者，均未写“抵达后的第一步”。"},
 45: {"a": "J 段说，去当地诊所、移民局、洗衣店，或与当地房东起冲突，再不方便也往往比去国家博物馆更有文化教益（far more culturally instructive）。题干的 Interactions with local people and institutions 与之对应。H 段讲弊端，K 段讲特权，均未比较文化收获。"},
 47: {"a": "原文说英国女孩抑郁率高得惊人，且与她们使用社交媒体的时间密切相关（closely correlated to time spent on social media），即花时间越多越可能抑郁，B 项为同义转述。A 项“互动越频繁受骚扰越多”未提；C 项 two in five 仅 40%，够不上 Most；D 项与原文相反。"},
 52: {"a": "原文说大幅增长的主要原因有二：20 世纪 80 年代避税产业壮大，以及美国出台的使利润更易从高税国转出的政策（U.S. policies that made it easier...），B 项 lenient policies of the U.S. 为概括。A、D 两项原文未提；C 项把 high-tax countries 误读为“因课重税而转移”。"},
 53: {"a": "原文说迄今各国总体上是以 very gradual way 逐步降低甚至取消企业税（cutting or scrapping corporate taxes）来应对，A 项 reducing corporate taxes step by step 为同义转述。B 项把“企业税”换成“消费税”；C 项与各国竞相降税的实情相反；D 项只是降税结果。"},
})
