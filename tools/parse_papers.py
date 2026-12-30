# -*- coding: utf-8 -*-
"""把 data/raw/<pid>_paper.txt (+ _ans.txt) 解析为 data/papers/<pid>.json。

用法:
  python tools/parse_papers.py                # 解析全部非合并套（sets.json 中 merged=False）
  python tools/parse_papers.py 2024-06-1 ...  # 只解析指定套
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "papers")
META = os.path.join(ROOT, "data", "meta", "sets.json")
os.makedirs(OUT, exist_ok=True)

FOOTER = re.compile(
    r"第\s*\d+\s*页|微信公众号|公众号|AMYOU|^\s*第\d+页\s*$|年\s*\d{1,2}\s*月六级真题第[一二三]套第"
    r"|CET6\s*\(\s*第\s*\d+\s*套\s*\)|^\s*\d{4}-\d{2}-CET6"
)


def norm(t: str) -> str:
    t = t.replace("\u00a0", " ")
    t = re.sub(r"={3,}\s*PAGE\s*\d+\s*={3,}", "\n", t)
    t = re.sub(r"<<<PAGE\s*\d+>>>", "\n", t)
    t = "\n".join(l for l in t.split("\n") if not FOOTER.search(l))
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = t.replace("Y ou", "You").replace("par t", "part")
    for a, b in (("Ⅰ", "I"), ("Ⅱ", "II"), ("Ⅲ", "III"), ("Ⅳ", "IV"), ("Ⅴ", "V"), ("Ⅵ", "VI")):
        t = t.replace(a, b)
    t = re.sub(r"Part\s*\]\[", "Part III", t)
    t = re.sub(r"\bSection\s*([ABC])(?![A-Za-z])", r"Section \1", t)
    t = re.sub(r"Directions\s*:", "Directions:", t)
    # "1.A)" -> "1. A)"；"26_" 保留由 fix_cloze_blanks 处理
    t = re.sub(r"(?<![\d.])(\d{1,2})\.([A-D])\)", r"\1. \2)", t)
    return t


def squeeze(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def parse_options(block: str):
    """从一块文本中按 A/B/C/D 标记抽取四个选项（两栏混排会自动重排）。"""
    ms = list(re.finditer(r"(?<![A-Za-z])([A-D]|O)[).]\s*", block))
    opts = {}
    for i, m in enumerate(ms):
        letter = m.group(1)
        end = ms[i + 1].start() if i + 1 < len(ms) else len(block)
        txt = squeeze(block[m.end():end])
        if letter not in opts:
            opts[letter] = txt
    if "C" not in opts and "O" in opts:
        opts["C"] = opts.pop("O")
    return [opts.get(k, "") for k in "ABCD"]


FIXES = [
    ("ln the ", "In the "), ("ln ", "In "), ("1t ", "It "), ("1t'", "It'"),
    ("witnes s", "witness"), ("dece nt", "decent"), ("praise worthy", "praiseworthy"),
    ("V ermont", "Vermont"), ("Y ou", "You"), ("par t", "part"),
]


def polish(s: str) -> str:
    s = squeeze(s)
    s = re.sub(r"\s*Section\s+[ABC]\s*$", "", s)
    s = re.sub(r"^Section\s+[ABC]\s*", "", s)
    for a, b in FIXES:
        s = s.replace(a, b)
    if not re.search(r"[\u4e00-\u9fff]", s):
        s = s.replace("。", ".")
    return s.strip()


def deep_polish(obj):
    if isinstance(obj, str):
        return polish(obj)
    if isinstance(obj, list):
        return [deep_polish(x) for x in obj]
    if isinstance(obj, dict):
        return {k: deep_polish(v) for k, v in obj.items()}
    return obj


def clean_cjk(s: str) -> str:
    """中文段落里去掉 PDF 换行带来的字间空格。"""
    s = squeeze(s)
    s = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[()（）])", "", s)
    s = re.sub(r"(?<=[)）])\s+(?=[\u4e00-\u9fff])", "", s)
    s = re.sub(r"\s+([.,;:])", r"\1", s)
    return s


def split_questions(text: str, start_no: int, end_no: int):
    """把一段（含若干题）文本按题号切成 {no: block}"""
    nums = "|".join(str(n) for n in range(start_no, end_no + 1))
    pat = re.compile(r"(?<![\d.])(%s)\.\s*" % nums)
    marks = [(m.start(), int(m.group(1))) for m in pat.finditer(text)]
    out = {}
    for i, (pos, no) in enumerate(marks):
        if not (start_no <= no <= end_no):
            continue
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        block = text[pos:end]
        block = re.split(r"Questions\s+\d+\s+to\s+\d+", block)[0]
        out.setdefault(no, block)
    return out


def parse_keys(seg: str):
    """解析 KEYS 段：数字与字母成对，兼容横排（1 2 3 / B A C）与竖排（每个 token 一行）。"""
    keys = {}
    tokens = seg.split()
    pending = []
    i = 0
    while i < len(tokens):
        tk = tokens[i]
        if re.fullmatch(r"\d{1,2}", tk) and 1 <= int(tk) <= 55:
            pending.append(int(tk))
            i += 1
            continue
        if re.fullmatch(r"[A-O]", tk):
            j = i
            run = []
            while j < len(tokens) and re.fullmatch(r"[A-O]", tokens[j]):
                run.append(tokens[j])
                j += 1
            if pending and len(run) == len(pending):
                for n, a in zip(pending, run):
                    keys.setdefault(n, a)
                pending = []
            i = j
            continue
        i += 1
    return keys


def extract_ans_keys(ans_text: str):
    """从答案解析书里抽取答案字母，按最近的上文题号配对。

    兼容多种写法：`【答案】B`、`故答案为B)`、`答案为 B）`、`答案为N).`。
    """
    keys = {}
    cur = None
    pat = re.compile(
        r"(?:^|\n)\s*(\d{1,2})\s*[.．、]\s*"
        r"|(?:【答案[】\]]|故答案为|故答案|答案为|答案应为|答案[为是])\s*([A-O])"
        r"|(?<![A-Za-z])([A-O])\s*[)）.]?\s*[（(［\[【]?\s*精析"
    )
    for m in pat.finditer(ans_text):
        if m.group(1):
            n = int(m.group(1))
            if 1 <= n <= 55:
                cur = n
        elif m.group(2) and cur and cur not in keys:
            keys[cur] = m.group(2)
        elif m.group(3) and cur and cur not in keys:
            keys[cur] = m.group(3)
    return keys


def parse_key_ranges(text: str):
    """解析【1-5】ADBCB 这种按 5 题一组的答案区间（2020-07 卷末参考答案）。"""
    keys = {}
    groups = re.findall(r"[】\]）)]\s*([A-O]{5})(?![A-Za-z])", text)
    if len(groups) < 4:
        return keys
    for gi, g in enumerate(groups[:11]):
        for i, ch in enumerate(g):
            n = gi * 5 + i + 1
            if 1 <= n <= 55:
                keys.setdefault(n, ch)
    return keys


def fix_cloze_blanks(text: str) -> str:
    """把 26~35 的题号占位（"26"、"27_"、"___26___"）统一成 ___N___。"""
    out = text
    pos = 0
    for n in range(26, 36):
        if re.search(r"___%d___" % n, out):
            pos = out.index("___%d___" % n) + len("___%d___" % n)
            continue
        pat = re.compile(r"(?<![\d.])" + str(n) + r"(?!\d)\s*_{0,4}")
        m = pat.search(out, pos)
        if not m:
            m = pat.search(out)
        if m:
            out = out[: m.start()] + "___%d___" % n + out[m.end():]
            pos = m.start() + len("___%d___" % n)
    return out


def slice_sections(text: str):
    """按关键字切出 Writing / Listening / Reading / Translation 四块。"""

    def first(pat, start=0):
        m = re.compile(pat).search(text, start)
        return m.start() if m else -1

    i_w = first(r"Writing\s*\n?\s*\(\s*30\s*minutes\s*\)")
    if i_w < 0:
        i_w = first(r"Part\s*I\b[^\n]{0,10}\n?\s*Writing")
    i_l = first(r"Listening\s+Comprehension")
    i_r = first(r"Reading\s+Comprehension")
    i_t = first(r"Translation\s*\n?\s*\(\s*30\s*minutes\s*\)")
    if i_t < 0:
        i_t = first(r"Part\s*(?:IV|N)\b[^\n]{0,10}\n?\s*Translation")
    return i_w, i_l, i_r, i_t


def parse_paper(pid: str, year: int, month: int, set_no: int):
    raw = norm(open(os.path.join(RAW, pid + "_paper.txt"), encoding="utf-8", errors="replace").read())

    key_pos = raw.rfind("KEYS")
    body = raw[:key_pos] if key_pos > 0 else raw
    keys = parse_keys(raw[key_pos:]) if key_pos > 0 else {}
    if len(keys) < 30:
        for n, a in parse_key_ranges(raw).items():
            keys.setdefault(n, a)

    ans_path = os.path.join(RAW, pid + "_ans.txt")
    ans_keys = {}
    if os.path.exists(ans_path):
        ans_keys = extract_ans_keys(open(ans_path, encoding="utf-8", errors="replace").read())
    for n, a in ans_keys.items():
        keys.setdefault(n, a)

    i_w, i_l, i_r, i_t = slice_sections(body)

    # ---------- writing ----------
    w_end = i_l if i_l > i_w else (i_r if i_r > i_w else len(body))
    writing_block = squeeze(body[i_w:w_end]) if i_w >= 0 else ""
    writing_block = re.sub(r"^Part\s*I\b\s*", "", writing_block)
    writing_block = re.sub(r"^Writing\s*", "", writing_block)
    mq = re.search(r"begins with the sentence\s*\"(.+?)\"", writing_block, re.S)
    if not mq:
        mq = re.search(r"write an essay on the (?:saying|topic)\s*\"(.+?)\"", writing_block, re.S)
    if not mq:
        mq = re.search(r"essay on\s*\"(.+?)\"", writing_block, re.S)
    writing_sentence = squeeze(mq.group(1)) if mq else ""
    writing = {
        "prompt": writing_block,
        "opening_sentence": writing_sentence,
        "min_words": 150,
        "max_words": 200,
    }

    # ---------- listening ----------
    lis_block = body[i_l:i_r] if (i_l >= 0 and i_r > i_l) else ""
    no_listening = (not lis_block) or ("不再提供听力" in lis_block) or ("不再重复出现" in lis_block)
    if no_listening:
        listening = {"has_audio": False, "audio": "", "questions": []}
    else:
        lis_clean = re.sub(r"Directions:.*?heard\.", " ", lis_block, flags=re.S)
        lis_clean = re.sub(r"Directions:.*?centre\.", " ", lis_clean, flags=re.S)
        lis_clean = re.sub(r"Questions\s+\d+\s+to\s+\d+\s+are based on.*?heard\.", " ", lis_clean, flags=re.S)
        lis_qs = split_questions(lis_clean, 1, 25)
        listening = {"has_audio": True, "audio": "", "questions": []}
        for no in range(1, 26):
            block = lis_qs.get(no, "")
            block = re.sub(r"^.*?\d{1,2}\.\s*", "", block, count=1, flags=re.S)
            opts = parse_options(block)
            section = "A" if no <= 8 else ("B" if no <= 15 else "C")
            listening["questions"].append({"no": no, "section": section, "options": opts, "answer": keys.get(no, "")})

    # ---------- reading ----------
    read_block = body[i_r:i_t] if (i_r >= 0 and i_t > i_r) else ""
    sa_start = read_block.find("Section A")
    sb_start = read_block.find("Section B")
    sc_start = read_block.find("Section C")
    if sa_start < 0:
        sa_start = 0
    sa_block = read_block[sa_start:sb_start] if sb_start > sa_start else ""
    sa_body = re.sub(r"Directions:.*?more than once\.", " ", sa_block, flags=re.S)
    sa_body = squeeze(sa_body)
    bank_positions = [mm.start() for mm in re.finditer(r"(?<![A-Za-z])[A-O][).]", sa_body)]
    a_marks = [mm.start() for mm in re.finditer(r"(?<![A-Za-z])A[).]\s*[a-z]", sa_body)]
    if a_marks:
        bank_pos = a_marks[-1]
    elif len(bank_positions) >= 15:
        bank_pos = bank_positions[-15]
    else:
        bank_pos = len(sa_body)
    cloze_passage = fix_cloze_blanks(sa_body[:bank_pos].strip())
    bank_text = sa_body[bank_pos:]
    bank = {}
    for mm in re.finditer(r"([A-O0])[).]\s*([A-Za-z][A-Za-z\-]*)", bank_text):
        k = "O" if mm.group(1) == "0" else mm.group(1)
        bank.setdefault(k, mm.group(2))
    word_bank = [{"key": k, "word": bank.get(k, "")} for k in "ABCDEFGHIJKLMNO"]
    cloze_answers = {str(n): keys.get(n, "") for n in range(26, 36)}

    sb_block = read_block[sb_start:sc_start] if sc_start > sb_start else ""
    sb_raw = re.sub(r"Directions:.*?Answer Sheet 2\.", " ", sb_block, flags=re.S)
    sb_body = squeeze(sb_raw)
    mq36 = re.search(r"(?<!\d)(3[6-9])\.\s*", sb_body)
    passage_part = sb_body[: mq36.start()] if mq36 else sb_body
    question_part = sb_body[mq36.start():] if mq36 else ""
    para_marks = [(mm.start(), mm.group(1)) for mm in re.finditer(r"(?<![A-Za-z])([A-O])[).]\s*", passage_part)]
    ordered = []
    expect = "A"
    for pos, letter in para_marks:
        if letter == expect:
            ordered.append((pos, letter))
            expect = chr(ord(expect) + 1)
        if expect > "O":
            break
    paragraphs = []
    if len(ordered) >= 8:
        for i, (pos, letter) in enumerate(ordered):
            end = ordered[i + 1][0] if i + 1 < len(ordered) else len(passage_part)
            txt = passage_part[pos:end]
            txt = re.sub(r"^[A-O][).]\s*", "", txt)
            paragraphs.append({"label": letter, "text": txt.strip()})
    else:
        # 回退：按行首标记切段（OCR 文本保留换行时更可靠）
        m36r = re.search(r"(?m)^\s*36[.)]\s", sb_raw)
        passage_raw = sb_raw[: m36r.start()] if m36r else sb_raw
        line_marks = [(mm.start(), mm.group(1)) for mm in re.finditer(r"(?m)^\s*([A-O])[).]", passage_raw)]
        ordered2 = []
        expect = "A"
        for pos, letter in line_marks:
            if letter == expect:
                ordered2.append((pos, letter))
                expect = chr(ord(expect) + 1)
            if expect > "O":
                break
        for i, (pos, letter) in enumerate(ordered2):
            end = ordered2[i + 1][0] if i + 1 < len(ordered2) else len(passage_raw)
            txt = passage_raw[pos:end]
            txt = re.sub(r"^\s*[A-O][).]\s*", "", txt)
            paragraphs.append({"label": letter, "text": squeeze(txt).strip()})
        if len(ordered2) >= 8 and m36r:
            question_part = squeeze(sb_raw[m36r.start():])
    stm_marks = [(mm.start(), int(mm.group(1))) for mm in re.finditer(r"(?<![\d.])(3[6-9]|4[0-5])\.\s*", question_part)]
    statements = []
    for i, (pos, no) in enumerate(stm_marks):
        end = stm_marks[i + 1][0] if i + 1 < len(stm_marks) else len(question_part)
        txt = question_part[pos:end]
        txt = re.sub(r"^\s*\d{1,2}\.\s*", "", txt).strip()
        statements.append({"no": no, "statement": txt, "answer": keys.get(no, "")})

    sc_block = read_block[sc_start:] if sc_start >= 0 else ""
    sc_body = re.sub(r"Directions:.*?Answer Sheet 2\.", " ", sc_block, flags=re.S)
    sc_body = squeeze(sc_body)
    p1 = sc_body.find("Passage One")
    p2 = sc_body.find("Passage Two")
    passages = []
    for idx, (start, end) in enumerate([(p1, p2), (p2, len(sc_body))]):
        seg = sc_body[start:end] if start >= 0 else ""
        seg = re.sub(r"^Passage\s+(One|Two)\s*", "", seg)
        seg = re.sub(r"^Questions\s+\d+\s+to\s+\d+\s+are based on the following passage\.\s*", "", seg)
        q_start_no = 46 if idx == 0 else 51
        q_end_no = 50 if idx == 0 else 55
        qs = split_questions(seg, q_start_no, q_end_no)
        first_q_pos = min((seg.find(f"{n}.") for n in qs if seg.find(f"{n}.") > 0), default=len(seg))
        text_part = seg[:first_q_pos].strip()
        questions = []
        for no in range(q_start_no, q_end_no + 1):
            block = qs.get(no, "")
            block = re.sub(r"^\s*\d{1,2}\.\s*", "", block, count=1)
            ms = list(re.finditer(r"(?<![A-Za-z])([A-D])[).]\s*", block))
            if not ms:
                continue
            stem = block[: ms[0].start()].strip()
            opts = parse_options(block[ms[0].start():])
            questions.append({"no": no, "stem": stem, "options": opts, "answer": keys.get(no, "")})
        passages.append({"id": idx + 1, "text": text_part, "questions": questions})

    # ---------- translation ----------
    tr_block = squeeze(body[i_t:]) if i_t >= 0 else ""
    tr_block = re.sub(r"^Part\s*(?:IV|N)\b\s*", "", tr_block)
    tr_block = re.sub(r"^Translation\s*", "", tr_block)
    tr_block = re.sub(r"^\(\s*30\s*minutes\s*\)\s*", "", tr_block)
    tr_block = re.sub(r"^Directions:.*?Answer Sheet 2\.\s*", "", tr_block)
    translation = {"source_zh": tr_block.strip()}

    paper = {
        "paper_id": pid,
        "year": year,
        "month": month,
        "set": set_no,
        "title": f"{year}年{month}月 第{set_no}套",
        "has_audio": listening["has_audio"],
        "listening": listening,
        "reading": {
            "banked_cloze": {
                "passage": cloze_passage,
                "word_bank": word_bank,
                "answers": cloze_answers,
            },
            "paragraph_matching": {
                "paragraphs": paragraphs,
                "questions": statements,
            },
            "careful_reading": {"passages": passages},
        },
        "translation": translation,
        "writing": writing,
        "keys": {str(k): v for k, v in sorted(keys.items())},
    }
    paper = deep_polish(paper)
    paper["translation"]["source_zh"] = clean_cjk(paper["translation"]["source_zh"])
    paper["writing"]["opening_sentence"] = squeeze(paper["writing"]["opening_sentence"])
    return paper


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sets = json.load(open(META, encoding="utf-8"))
    want = set(sys.argv[1:])
    for s in sets:
        pid = s["paper_id"]
        if s["merged"]:
            continue
        if want and pid not in want:
            continue
        if not os.path.exists(os.path.join(RAW, pid + "_paper.txt")):
            print(f"SKIP {pid}: no raw paper")
            continue
        p = parse_paper(pid, s["year"], s["month"], s["set"])
        out = os.path.join(OUT, pid + ".json")
        json.dump(p, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote", pid)


if __name__ == "__main__":
    main()
