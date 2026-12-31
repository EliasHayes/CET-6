#!/usr/bin/env python3
"""从 ECDICT 构建应用内置的离线英汉词典 app/data/dict.js。

数据来源：https://github.com/skywind3000/ECDICT （MIT License）
未下载原始词典时先执行：
    curl -L -o .runtime/dict/ecdict.csv https://raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.csv
用法：
    python tools/build_dict.py
    python tools/build_dict.py --src .runtime/dict/ecdict.csv --out app/data/dict.js
"""
import argparse
import csv
import json
import os
import re
import sys

TAGS = {'cet4', 'cet6', 'ky', 'toefl', 'ielts', 'gre', 'gk', 'zk'}
MAX_SENSES = 8
KEY_RE = re.compile(r"^[a-z][a-z'\-]*$")
FORM_TYPES = ('p', 'd', 'i', '3', 's', 'r', 't')


def normalize_phonetic(p):
    """ECDICT 音标使用西里尔字母 ә、冒号与撇号，这里统一成常见 IPA 写法。"""
    p = (p or '').strip()
    return p.replace('\u04d9', '\u0259').replace(':', '\u02d0').replace("'", '\u02c8')


def clean_senses(tr):
    """把字面量 \\n 分隔的释义拆行，过滤 [网络] 噪声行，限制条数。"""
    lines = []
    for raw in re.split(r'\\n|\r?\n', tr or ''):
        line = raw.strip()
        if not line or '[网络]' in line:
            continue
        lines.append(line)
    if not lines:  # 整条只有 [网络] 释义时兜底保留一行
        lines = [x.strip() for x in re.split(r'\\n|\r?\n', tr or '') if x.strip()][:1]
    return '\n'.join(lines[:MAX_SENSES])


def eligible(row):
    """收录范围：考试大纲词（四六级/考研/托福/雅思/GRE/中高考）+ 高频词 + 牛津/柯林斯词典词。"""
    if set((row.get('tag') or '').split()) & TAGS:
        return True
    try:
        bnc = int(row.get('bnc') or 0)
        frq = int(row.get('frq') or 0)
    except ValueError:
        bnc = frq = 0
    if 0 < bnc <= 25000 or 0 < frq <= 25000:
        return True
    if row.get('oxford') == '1':
        return True
    if (row.get('collins') or '0') not in ('', '0'):
        return True
    return False


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser(description='从 ECDICT 生成 app/data/dict.js')
    ap.add_argument('--src', default=os.path.join(root, '.runtime', 'dict', 'ecdict.csv'))
    ap.add_argument('--out', default=os.path.join(root, 'app', 'data', 'dict.js'))
    args = ap.parse_args()

    if not os.path.isfile(args.src):
        sys.exit('未找到 ECDICT 原始文件：%s\n请先下载：\n'
                 '  curl -L -o .runtime/dict/ecdict.csv '
                 'https://raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.csv' % args.src)

    picked = {}
    total = 0
    with open(args.src, encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            total += 1
            if not (row.get('translation') or '').strip():
                continue
            if not eligible(row):
                continue
            key = (row.get('word') or '').strip().lower()
            if not KEY_RE.match(key):
                continue
            senses = clean_senses(row['translation'])
            if not senses.strip():
                continue
            old = picked.get(key)
            if old is None or len(senses) > len(old[1]):
                picked[key] = [normalize_phonetic(row.get('phonetic')), senses, row.get('exchange') or '']

    # 屈折变化 → 原形索引（took → take:p 等），用于 "took" 这类词形还原
    forms = {}
    for lemma, (_ph, _senses, exchange) in picked.items():
        for part in (exchange or '').split('/'):
            if ':' not in part:
                continue
            kind, vals = part.split(':', 1)
            if kind not in FORM_TYPES:
                continue
            for form in vals.split(','):
                form = form.strip().lower()
                if not form or form == lemma or not KEY_RE.match(form):
                    continue
                prev = forms.get(form)
                if prev:
                    if prev.split(':')[0] == lemma:
                        letters = set(prev.split(':')[1].split(',')) | {kind}
                        forms[form] = lemma + ':' + ','.join(t for t in FORM_TYPES if t in letters)
                    continue
                forms[form] = lemma + ':' + kind

    words_out = {k: [v[0], v[1]] for k, v in sorted(picked.items())}
    payload = json.dumps({'w': words_out, 'f': forms}, ensure_ascii=False, separators=(',', ':'))
    header = ('/* 离线英汉词典：由 tools/build_dict.py 从 ECDICT（MIT License, '
              'https://github.com/skywind3000/ECDICT）筛选生成，请勿手工编辑。 */\n')
    body = header + 'window.CET6_DICT = ' + payload + ';\n'
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(body)

    mb = os.path.getsize(args.out) / 1024 / 1024
    print('ECDICT 总词条：%d' % total)
    print('筛选入包：%d 词条，%d 条词形索引' % (len(words_out), len(forms)))
    print('输出：%s（%.2f MB）' % (os.path.relpath(args.out, root), mb))


if __name__ == '__main__':
    main()
