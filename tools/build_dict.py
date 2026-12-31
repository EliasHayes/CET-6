#!/usr/bin/env python3
"""从 ECDICT 构建应用内置的离线英汉词典 app/data/dict.js。

数据来源：
  1. ECDICT（MIT License）：https://github.com/skywind3000/ECDICT
  2. CMUdict（BSD-2-Clause）：https://github.com/cmusphinx/cmudict
     仅用于补齐 ECDICT 缺失的音标（约 3400 词，覆盖原形、屈折词与常见专有名词）。
未下载原始词典时先执行：
    curl -L -o .runtime/dict/ecdict.csv https://raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.csv
    curl -L -o .runtime/dict/cmudict.dict https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict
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
ARPABET = {
    'AA': 'ɑ', 'AE': 'æ', 'AH': 'ʌ', 'AO': 'ɔ', 'AW': 'aʊ', 'AY': 'aɪ',
    'B': 'b', 'CH': 'tʃ', 'D': 'd', 'DH': 'ð', 'EH': 'ɛ', 'ER': 'ɝ', 'EY': 'eɪ',
    'F': 'f', 'G': 'ɡ', 'HH': 'h', 'IH': 'ɪ', 'IY': 'i', 'JH': 'dʒ', 'K': 'k',
    'L': 'l', 'M': 'm', 'N': 'n', 'NG': 'ŋ', 'OW': 'oʊ', 'OY': 'ɔɪ', 'P': 'p',
    'R': 'r', 'S': 's', 'SH': 'ʃ', 'T': 't', 'TH': 'θ', 'UH': 'ʊ', 'UW': 'u',
    'V': 'v', 'W': 'w', 'Y': 'j', 'Z': 'z', 'ZH': 'ʒ',
}


def arpabet_to_ipa(arp):
    """CMUdict 的 ARPAbet 注音转成常见美式 IPA（ˈ 主重音、ˌ 次重音放在元音前）。"""
    out = []
    for tok in (arp or '').split():
        stress = tok[-1] if tok[-1].isdigit() else ''
        sym = tok.rstrip('012')
        val = ARPABET.get(sym, '')
        if not val:
            continue
        if sym == 'AH' and stress == '0':
            val = 'ə'
        if sym == 'ER':
            val = 'ɚ' if stress == '0' else 'ɝ'
        if stress == '1':
            val = 'ˈ' + val
        elif stress == '2':
            val = 'ˌ' + val
        out.append(val)
    return ''.join(out)


def load_cmu(path):
    """读取 CMUdict，返回 小写单词 → IPA 的映射；文件不存在时返回空字典。"""
    table = {}
    if not path or not os.path.isfile(path):
        return table
    with open(path, encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(';;;'):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            word = re.sub(r'\(\d+\)$', '', parts[0]).lower()
            if KEY_RE.match(word) and word not in table:
                ipa = arpabet_to_ipa(' '.join(parts[1:]))
                if ipa:
                    table[word] = ipa
    return table


def inflection_candidates(w):
    """与 app.js 相同的常见词尾还原规则，用于把原形音标借用给缺失音标的变化形式。"""
    out = []

    def add(x):
        if x and len(x) >= 2 and x != w and x not in out:
            out.append(x)

    if w.endswith('ies') or w.endswith('ied'):
        add(w[:-3] + 'y')
    if w.endswith('es'):
        add(w[:-2])
    if w.endswith('s'):
        add(w[:-1])
    if w.endswith('ed'):
        b = w[:-2]
        add(b)
        add(b + 'e')
        if re.search(r'([bcdfgklmnprstvz])\1$', b):
            add(b[:-1])
    if w.endswith('ing'):
        g = w[:-3]
        add(g)
        add(g + 'e')
        if re.search(r'([bcdfgklmnprstvz])\1$', g):
            add(g[:-1])
    if w.endswith('er'):
        r = w[:-2]
        add(r)
        add(r + 'e')
        if r.endswith('i'):
            add(r[:-1] + 'y')
    if w.endswith('est'):
        t = w[:-3]
        add(t)
        add(t + 'e')
        if t.endswith('i'):
            add(t[:-1] + 'y')
    if w.endswith('ily'):
        add(w[:-3] + 'y')
    if w.endswith('ly'):
        add(w[:-2])
    if w.endswith('ness'):
        add(w[:-4])
    if w.endswith('ment'):
        add(w[:-4])
    return out


def normalize_phonetic(p):
    """ECDICT 音标使用西里尔字母 ә、冒号与撇号，这里统一成常见 IPA 写法。"""
    p = (p or '').strip()
    p = p.replace('\u04d9', '\u0259').replace(':', '\u02d0').replace("'", '\u02c8')
    p = p.replace('\u0454', '\u025b').replace('\u03b5', '\u025b')   # 西里尔/希腊字母误入的音标 → ɛ
    p = p.replace('\uff08', '').replace('\uff09', '')             # 去掉误入的全角括号
    p = re.sub(r'^\.+|\.+$', '', p).strip()
    return re.sub(r'\s+', ' ', p)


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
    ap.add_argument('--cmu', default=os.path.join(root, '.runtime', 'dict', 'cmudict.dict'),
                    help='CMUdict 路径（可选，用于补齐 ECDICT 缺失的音标）')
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

    # ---- 补齐缺失音标：CMUdict → 词形索引原形 → 常见词尾规则 → 连字符组合 ----
    missing_before = [k for k, v in picked.items() if not v[0]]
    cmu = load_cmu(args.cmu)
    phones = {k: v[0] for k, v in picked.items()}
    filled = {'cmu': 0, 'lemma': 0, 'rule': 0, 'compound': 0}

    for word in missing_before:
        ipa = cmu.get(word)
        if ipa:
            phones[word] = ipa
            filled['cmu'] += 1

    # 词形索引（took→take）与词尾规则迭代传播，直到没有新增
    for _ in range(6):
        progressed = False
        for word in missing_before:
            if phones[word]:
                continue
            info = forms.get(word)
            if info:
                lemma = info.split(':')[0]
                if phones.get(lemma):
                    phones[word] = phones[lemma]
                    filled['lemma'] += 1
                    progressed = True
                    continue
            for cand in inflection_candidates(word):
                if phones.get(cand):
                    phones[word] = phones[cand]
                    filled['rule'] += 1
                    progressed = True
                    break
        if not progressed:
            break

    for word in missing_before:
        if phones[word] or '-' not in word:
            continue
        parts = [x for x in word.split('-') if x]
        if len(parts) >= 2 and all((cmu.get(x) or phones.get(x)) for x in parts):
            phones[word] = '-'.join(cmu.get(x) or phones[x] for x in parts)
            filled['compound'] += 1

    for k in picked:
        picked[k][0] = phones.get(k, '')
    still_missing = [k for k in missing_before if not phones.get(k)]

    words_out = {k: [v[0], v[1]] for k, v in sorted(picked.items())}
    payload = json.dumps({'w': words_out, 'f': forms}, ensure_ascii=False, separators=(',', ':'))
    header = ('/* 离线英汉词典：由 tools/build_dict.py 从 ECDICT（MIT License, '
              'https://github.com/skywind3000/ECDICT）筛选生成；缺失音标由 CMUdict（BSD-2-Clause, '
              'https://github.com/cmusphinx/cmudict）与词形规则补齐。请勿手工编辑。 */\n')
    body = header + 'window.CET6_DICT = ' + payload + ';\n'
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(body)

    mb = os.path.getsize(args.out) / 1024 / 1024
    print('ECDICT 总词条：%d' % total)
    print('筛选入包：%d 词条，%d 条词形索引' % (len(words_out), len(forms)))
    print('音标补齐：原缺 %d 条 → CMUdict %d、词形原形 %d、词尾规则 %d、连字符组合 %d；仍缺 %d 条（多为缩写/专有名词）'
          % (len(missing_before), filled['cmu'], filled['lemma'], filled['rule'], filled['compound'], len(still_missing)))
    print('输出：%s（%.2f MB）' % (os.path.relpath(args.out, root), mb))


if __name__ == '__main__':
    main()
