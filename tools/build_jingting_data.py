# -*- coding: utf-8 -*-
"""把 CET6-Listening 精听数据（data/jingting/*.json）转成 demo 用的 window.CET6_JINGTING。

除逐句数据外，还会从原文里推断出「Section / 对话 / 短文 / 讲座」的分段锚点（sections），
供精听页做快速定位。ASR 原文里的标记不统一，所以每一步都带兜底规则。
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'jingting')
OUT = os.path.join(ROOT, 'demo', 'data', 'jingting.js')

AUDIO = {
    '2024-06-1': 'audio/cet6_2024_06_1.mp3',
    '2024-12-1': 'audio/cet6_2024_12_1.mp3',
}

NUM = {'1': '1', '2': '2', '3': '3', 'one': '1', 'two': '2', 'too': '2', 'three': '3'}

# 题目朗读句的常见开头（ASR 有时不写 "Question N"）
QUESTION_START = re.compile(
    r'^\s*["\u201c]?\s*(question\b|\d+\s*[\.\):]|what|why|how|which|when|where|who|whom|whose|according|for what|in what)',
    re.I,
)

# 只有“Conversation 2.”“Passage 1.”“Recording 2.”“two.”之类的标签残句
MARKER_ONLY = re.compile(
    r'^\s*(?:(?:conversation|passage|patige|recording|recordings|section|part)\s*'
    r'(?:one|two|three|four|too|1|2|3|4|i{1,3}|iv|v)?|(?:one|two|three|four|too|1|2|3|4))'
    r'\s*[\.,;:!?"\'\u201d\u2019]*\s*$',
    re.I,
)


def find(segs, pat, start=0):
    for i in range(max(0, start), len(segs)):
        if re.search(pat, segs[i]['en'], re.I):
            return i
    return -1


def skip_directions(segs, i):
    """跳过 'In this section you will hear...' / 'directions' 这类指令句。"""
    j = i
    while j < len(segs) and re.search(r'(in this section|directions)', segs[j]['en'], re.I):
        j += 1
    return j


def after_questions(segs, i):
    """某个 item 的题目念完之后的下一句 = 下一个 item 的正文起点。"""
    q = find(segs, r'questions?\s*\d', i + 1)
    if q < 0:
        return min(i + 1, len(segs) - 1)
    j = q
    while j < len(segs) and re.match(r'^(questions?|\d)', segs[j]['en'].strip(), re.I):
        j += 1
    return min(j, len(segs) - 1)


def skip_questions(segs, start, limit):
    """从 start 起跳过一段题目朗读（最多 6 句），返回正文起点。"""
    j = start
    end = min(limit, len(segs))
    steps = 0
    while j < end and steps < 6 and QUESTION_START.match(segs[j]['en']):
        j += 1
        steps += 1
    return min(j, len(segs) - 1)


def conversation2_start(segs, i_c1):
    """原文缺少「Conversation 2」标记时：跳过 Conversation 1 的 4 道题，落到第二篇正文。

    CET-6 听力题号固定：Conversation 1 = Q1–4、Conversation 2 = Q5–8。
    「Questions 1–4」之后连续朗读的题目跳过，之后就是第二篇对话正文；
    部分 ASR 会把「Conversation two」拆成独立残句，此时以该残句为锚点。
    """
    if i_c1 < 0:
        return -1
    a = find(segs, r'questions?\s*\d', i_c1 + 1)
    if a < 0:
        return -1
    b = find(segs, r'questions?\s*(5|five)\b', a + 1)
    limit = b if b > a else min(len(segs), a + 16)
    start = skip_questions(segs, a + 1, limit)
    return start if start < limit else a + 1


def content_start(segs, idx, max_skip=3):
    """锚点若落在纯标签残句上（如 'two.' / 'conversation'），前进到真正的正文起点。"""
    j = idx
    steps = 0
    while 0 <= j < len(segs) and steps < max_skip and MARKER_ONLY.match((segs[j]['en'] or '').strip()):
        j += 1
        steps += 1
    return j if 0 <= j < len(segs) else idx


def build_sections(segs):
    n = len(segs)
    out = [{'label': 'Section A · 长对话', 'kind': 'sec', 'start': 0}]

    i_c1 = find(segs, r'^conversation[\s,]*?(1|one)\b', 1)
    if i_c1 < 0:
        i_c1 = find(segs, r'conversation', 1)
    i_c2 = find(segs, r'^conversation[\s,]*?(2|two|too)\b', (i_c1 if i_c1 >= 0 else 0) + 1)
    if i_c2 < 0:
        i_c2 = conversation2_start(segs, i_c1)

    i_secb = find(segs, r'section\s*b|two passages', (i_c2 if i_c2 >= 0 else 0) + 1)
    i_p1 = find(segs, r'^passage[\s,]*?(1|one)\b', (i_secb if i_secb >= 0 else 0) + 1)
    if i_p1 < 0 and i_secb >= 0:
        i_p1 = skip_directions(segs, i_secb + 1)
    i_p2 = find(segs, r'^passage[\s,]*?(2|two)\b', (i_p1 if i_p1 >= 0 else 0) + 1)
    if i_p2 < 0 and i_p1 >= 0:
        i_p2 = after_questions(segs, i_p1)

    i_secc = find(segs, r'three recordings|section\s*c', (i_p2 if i_p2 >= 0 else 0) + 1)
    i_r1 = find(segs, r'^recording[\s,]*?(1|one)\b', (i_secc if i_secc >= 0 else 0) + 1)
    if i_r1 < 0 and i_secc >= 0:
        i_r1 = skip_directions(segs, i_secc + 1)
    i_r2 = find(segs, r'^recording[\s,]*?(2|two|too)\b', (i_r1 if i_r1 >= 0 else 0) + 1)
    if i_r2 < 0 and i_r1 >= 0:
        i_r2 = after_questions(segs, i_r1)
    i_r3 = find(segs, r'^recording[\s,]*?(3|three)\b', (i_r2 if i_r2 >= 0 else 0) + 1)
    if i_r3 < 0 and i_r2 >= 0:
        i_r3 = after_questions(segs, i_r2)

    def add(label, idx):
        if 0 <= idx < n:
            out.append({'label': label, 'kind': 'item', 'start': content_start(segs, idx)})

    add('对话 1', i_c1)
    add('对话 2', i_c2)
    if i_secb >= 0:
        out.append({'label': 'Section B · 短文', 'kind': 'sec', 'start': i_secb})
    add('短文 1', i_p1)
    add('短文 2', i_p2)
    if i_secc >= 0:
        out.append({'label': 'Section C · 讲座/讲话', 'kind': 'sec', 'start': i_secc})
    add('讲座 1', i_r1)
    add('讲座 2', i_r2)
    add('讲座 3', i_r3)

    # 去重 + 按 start 排序（同一位置只保留第一个）
    seen = set()
    uniq = []
    for s in sorted(out, key=lambda x: (x['start'], 0 if x['kind'] == 'sec' else 1)):
        if s['start'] in seen:
            continue
        seen.add(s['start'])
        uniq.append(s)
    return uniq


def short_title(pid, title):
    m = re.match(r'^(\d{4})-(\d{2})-(\d+)$', pid)
    if m:
        return '%s年%d月 第%s套' % (m.group(1), int(m.group(2)), m.group(3))
    return title


def main():
    sets = []
    for pid in sorted(AUDIO):
        path = os.path.join(SRC, pid + '.json')
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        segs = []
        for s in d.get('segments', []):
            segs.append({
                's': round(float(s.get('s', 0)), 2),
                'e': round(float(s.get('e', 0)), 2),
                'en': (s.get('en') or '').strip(),
                'zh': (s.get('zh') or '').strip(),
            })
        title = d.get('title') or pid
        sets.append({
            'id': pid,
            'year': pid.split('-')[0],
            'short': short_title(pid, title),
            'title': title,
            'audio': AUDIO[pid],
            'duration': round(float(d.get('duration') or 0), 1),
            'sections': build_sections(segs),
            'segments': segs,
        })
    body = json.dumps(sets, ensure_ascii=False, separators=(',', ':'))
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('/* CET-6 逐句精听数据（来源：CET6-Listening 精听台，仅保留 demo 用到的 2 套） */\n')
        f.write('window.CET6_JINGTING = ' + body + ';\n')
    print('wrote', OUT, os.path.getsize(OUT), 'bytes;', [(s['id'], len(s['segments'])) for s in sets])
    for s in sets:
        print('--', s['id'], s['short'])
        for c in s['sections']:
            seg = s['segments'][c['start']]
            print('   %-22s %3d  %6.1fs  %s' % (c['label'], c['start'], seg['s'], seg['en'][:60]))


if __name__ == '__main__':
    main()
