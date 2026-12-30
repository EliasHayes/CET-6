# -*- coding: utf-8 -*-
"""把 OCR 试卷文本（data/raw/<pid>_paper.txt，来自扫描件）解析为 data/papers/<pid>.json 的草稿。

OCR 文本比文字层脏：题号可能被读成 "1l."，选项标记可能缺空格，段落标记也可能断行。
这里做一轮规范化后复用 parse_papers 的切分与清洗函数。
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from parse_papers import (  # noqa: E402
    clean_cjk,
    deep_polish,
    parse_options,
    polish,
    squeeze,
    split_questions,
)

RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "papers")

DIGIT_MAP = str.maketrans({"l": "1", "I": "1", "O": "0", "o": "0"})


def norm_ocr(t: str) -> str:
    t = t.replace("\u00a0", " ").replace("\u3000", " ")
    t = re.sub(r"<<<PAGE\s*\d+>>>", "\n", t)
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    # 标题归一化
    t = re.sub(r"Section\s*([ABC])\b", r"Section \1", t)
    t = re.sub(r"Part\s*([IVX]+|[1l]+)\b", lambda m: "Part " + m.group(1).replace("l", "I").replace("1", "I"), t)
    t = re.sub(r"Part\s*IV\b", "Part IV", t)
    t = re.sub(r"Part\s*III\b", "Part III", t)
    # 行首题号 OCR 修复： "1l." -> "11."  "l0." -> "10."  "3o." -> "30."
    def fix_num(m):
        raw = m.group(2).translate(DIGIT_MAP)
        return f"{m.group(1)}{raw}." if raw.isdigit() else m.group(0)

    t = re.sub(r"(?m)^(\s*)([0-9lIoO]{1,2})\.(?=\s|[A-Z])", fix_num, t)
    # 选项标记：A) A） A. 统一成 "A) "
    t = re.sub(r"(?<![A-Za-z])([A-D])\s*[)）]\s*", r"\1) ", t)
    t = re.sub(r"(?<![A-Za-z.])([A-D])\s*[.,]\s*(?=[A-Z])", r"\1) ", t)
    # "8.A)" 之类粘连
    t = re.sub(r"(\d)([A-D]\) )", r"\1 \2", t)
    return t


def slice_by_heading(t: str):
    """按 Listening / Reading / Translation 三个大标题切片。"""
    m_write = re.search(r"Part\s*I\b[^\n]{0,20}\n?\s*Writing", t)
    w_start = m_write.start() if m_write else 0
    m_lis = re.search(r"Listening\s*Comprehension", t)
    m_read = re.search(r"Reading\s*Comprehension", t)
    m_tr = None
    for m in re.finditer(r"Translation", t):
        m_tr = m
    lis_start = m_lis.start() if m_lis else -1
    read_start = m_read.start() if m_read else -1
    tr_start = m_tr.start() if m_tr else -1
    return w_start, lis_start, read_start, tr_start


def parse_ocr_paper(path: str, paper_id: str, year: int, month: int, set_no: int, keys: dict | None = None):
    keys = keys or {}
    raw = norm_ocr(open(path, encoding="utf-8", errors="replace").read())
    w_start, lis_start, read_start, tr_start = slice_by_heading(raw)
    body = raw
    key_pos = raw.rfind("KEYS")
    if key_pos > 0:
        body = raw[:key_pos]

    # writing
    writing_block = squeeze(body[w_start:lis_start]) if lis_start > 0 else ""
    mq = re.search(r"begins with the sentence\s*\"(.+?)\"", writing_block, re.S)
    if not mq:
        mq = re.search(r"on the (?:saying|topic|statement)\s*\"?(.+?)\"?[.\s]", writing_block, re.S)
    writing_sentence = squeeze(mq.group(1)) if mq else ""
    writing = {"prompt": writing_block, "opening_sentence": writing_sentence, "min_words": 150, "max_words": 200}

    # listening
    lis_block = body[lis_start:read_start] if lis_start >= 0 and read_start > lis_start else ""
    has_listening = bool(lis_block) and "不再" not in lis_block[:200]
    listening = {"has_audio": has_listening, "audio": "", "questions": []}
    if has_listening:
        lis_clean = re.sub(r"Directions:.*?heard\.", " ", lis_block, flags=re.S)
        lis_clean = re.sub(r"Directions:.*?centre\.", " ", lis_clean, flags=re.S)
        lis_clean = re.sub(r"Questions\s+\d+\s+to\s+\d+\s+are based on.*?heard\.", " ", lis_clean, flags=re.S)
        lis_qs = split_questions(lis_clean, 1, 25)
        for no in range(1, 26):
            block = lis_qs.get(no, "")
            block = re.sub(r"^.*?\d{1,2}\.\s*", "", block, count=1, flags=re.S)
            opts = parse_options(block)
            section = "A" if no <= 8 else ("B" if no <= 15 else "C")
            listening["questions"].append({"no": no, "section": section, "options": opts, "answer": keys.get(no, "")})

    # reading
    read_block = body[read_start:tr_start] if read_start >= 0 and tr_start > read_start else ""
    sa = re.search(r"Section\s*A", read_block)
    sb = re.search(r"Section\s*B", read_block)
    sc = re.search(r"Section\s*C", read_block)
    sa_block = read_block[sa.start() : sb.start()] if sa and sb else ""
    sb_block = read_block[sb.start() : sc.start()] if sb and sc else ""
    sc_block = read_block[sc.start() :] if sc else ""

    # --- banked cloze ---
    sa_body = re.sub(r"Directions:.*?more than once\.", " ", sa_block, flags=re.S)
    sa_body = squeeze(sa_body)
    bank_positions = [mm.start() for mm in re.finditer(r"(?<![A-Za-z])[A-O]\)\s*[A-Za-z]", sa_body)]
    bank_pos = bank_positions[-15] if len(bank_positions) >= 15 else (bank_positions[0] if bank_positions else len(sa_body))
    cloze_passage = sa_body[:bank_pos].strip()
    bank_text = sa_body[bank_pos:]
    bank = {}
    for mm in re.finditer(r"([A-O])\)\s*([A-Za-z\-]+)", bank_text):
        bank.setdefault(mm.group(1), mm.group(2))
    word_bank = [{"key": k, "word": bank.get(k, "")} for k in "ABCDEFGHIJKLMNO"]
    cloze_answers = {str(n): keys.get(n, "") for n in range(26, 36)}

    # --- paragraph matching ---
    sb_body = re.sub(r"Directions:.*?Answer Sheet 2\.", " ", sb_block, flags=re.S)
    sb_body = squeeze(sb_body)
    mq36 = re.search(r"(?<!\d)(3[6-9])\.\s*", sb_body)
    passage_part = sb_body[: mq36.start()] if mq36 else sb_body
    question_part = sb_body[mq36.start() :] if mq36 else ""
    para_marks = [(mm.start(), mm.group(1)) for mm in re.finditer(r"(?:^|(?<=[\.\s]))([A-O])\)\s", passage_part)]
    ordered, expect = [], "A"
    for pos, letter in para_marks:
        if letter == expect:
            ordered.append((pos, letter))
            expect = chr(ord(expect) + 1)
        if expect > "O":
            break
    paragraphs = []
    for i, (pos, letter) in enumerate(ordered):
        end = ordered[i + 1][0] if i + 1 < len(ordered) else len(passage_part)
        txt = re.sub(r"^[A-O]\)\s*", "", passage_part[pos:end])
        paragraphs.append({"label": letter, "text": txt.strip()})
    stm_marks = [(mm.start(), int(mm.group(1))) for mm in re.finditer(r"(?<![\d.])(3[6-9]|4[0-5])\.\s*", question_part)]
    statements = []
    for i, (pos, no) in enumerate(stm_marks):
        end = stm_marks[i + 1][0] if i + 1 < len(stm_marks) else len(question_part)
        txt = re.sub(r"^\s*\d{1,2}\.\s*", "", question_part[pos:end]).strip()
        statements.append({"no": no, "statement": txt, "answer": keys.get(no, "")})

    # --- careful reading ---
    sc_body = re.sub(r"Directions:.*?Answer Sheet 2\.", " ", sc_block, flags=re.S)
    sc_body = squeeze(sc_body)
    p1 = sc_body.find("Passage One")
    p2 = sc_body.find("Passage Two")
    passages = []
    for idx, (start, end) in enumerate([(p1, p2), (p2, len(sc_body))]):
        if start < 0:
            continue
        seg = sc_body[start:end]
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
            ms = list(re.finditer(r"(?:^|[\s])([A-D])\)\s*", block))
            if not ms:
                continue
            stem = block[: ms[0].start()].strip()
            opts = parse_options(block[ms[0].start() :])
            questions.append({"no": no, "stem": stem, "options": opts, "answer": keys.get(no, "")})
        passages.append({"id": idx + 1, "text": text_part, "questions": questions})

    # --- translation ---
    tr_block = squeeze(body[tr_start:]) if tr_start > 0 else ""
    tr_block = re.sub(r"^.*?Translation\s*", "", tr_block, count=1)
    tr_block = re.sub(r"^\(30 minutes\)\s*", "", tr_block)
    tr_block = re.sub(r"^Directions:.*?Answer Sheet 2\.\s*", "", tr_block)
    translation = {"source_zh": tr_block.strip()}

    paper = {
        "paper_id": paper_id,
        "year": year,
        "month": month,
        "set": set_no,
        "title": f"{year}年{month}月 第{set_no}套",
        "has_audio": listening["has_audio"],
        "listening": listening,
        "reading": {
            "banked_cloze": {"passage": cloze_passage, "word_bank": word_bank, "answers": cloze_answers},
            "paragraph_matching": {"paragraphs": paragraphs, "questions": statements},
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


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sets = json.load(open(os.path.join(ROOT, "data", "meta", "sets.json"), encoding="utf-8"))
    for s in sets:
        pid = s["paper_id"]
        if s["merged"] or s["paper_text_chars"] >= 10000:
            continue
        p = parse_ocr_paper(os.path.join(RAW, pid + "_paper.txt"), pid, s["year"], s["month"], s["set"])
        rc = p["reading"]
        print(
            pid,
            "| lis", len(p["listening"]["questions"]),
            "badopt", [q["no"] for q in p["listening"]["questions"] if any(not o for o in q["options"])][:6],
            "| cloze", len(re.findall(r"___\d+___", rc["banked_cloze"]["passage"])),
            "bank", len([w for w in rc["banked_cloze"]["word_bank"] if w["word"]]),
            "| match", len(rc["paragraph_matching"]["paragraphs"]), len(rc["paragraph_matching"]["questions"]),
            "| careful", [(ps["id"], len(ps["text"]), len(ps["questions"])) for ps in rc["careful_reading"]["passages"]],
            "| tr", len(p["translation"]["source_zh"]), "wr", len(p["writing"]["prompt"]),
        )
