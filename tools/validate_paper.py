# -*- coding: utf-8 -*-
"""校验 data/papers/<pid>.json 的结构完整性。

用法:
  python tools/validate_paper.py            # 校验全部
  python tools/validate_paper.py 2024-06-1  # 校验指定套
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, "data", "papers")

LETTERS = "ABCD"


def _opts_ok(opts, n=4):
    return isinstance(opts, list) and len(opts) == n and all(isinstance(o, str) and o.strip() for o in opts)


def validate(paper: dict):
    """返回问题列表（空列表表示通过）。"""
    issues = []
    pid = paper.get("paper_id", "?")

    for f in ("paper_id", "year", "month", "set", "title"):
        if not paper.get(f):
            issues.append(f"missing meta field: {f}")

    keys = paper.get("keys") or {}
    has_audio = bool(paper.get("has_audio"))

    # ---- 写作翻译卷（听力与阅读与另一套完全共享，不再重复收录）----
    if paper.get("kind") == "writing_translation":
        if not (paper.get("shared_note") or "").strip():
            issues.append("wt: missing shared_note")
        tr = (paper.get("translation") or {}).get("source_zh") or ""
        if len(tr) < 80 or not re.search(r"[\u4e00-\u9fff]", tr):
            issues.append(f"translation: source_zh too short ({len(tr)})")
        wr = paper.get("writing") or {}
        if len(wr.get("prompt") or "") < 60:
            issues.append(f"writing: prompt too short ({len(wr.get('prompt') or '')})")
        if paper.get("has_audio"):
            issues.append("wt: has_audio must be False")
        return issues

    # ---- listening ----
    lis = paper.get("listening") or {}
    qs = lis.get("questions") or []
    if has_audio:
        if len(qs) != 25:
            issues.append(f"listening: expected 25 questions, got {len(qs)}")
        seen_no = set()
        for q in qs:
            no = q.get("no")
            seen_no.add(no)
            if not _opts_ok(q.get("options")):
                issues.append(f"listening Q{no}: options incomplete")
            if q.get("answer") not in list(LETTERS):
                issues.append(f"listening Q{no}: bad answer {q.get('answer')!r}")
            opts = q.get("options") or []
            if len(set(o.strip().lower() for o in opts if o)) != len([o for o in opts if o]):
                issues.append(f"listening Q{no}: duplicate options")
        miss = sorted(set(range(1, 26)) - seen_no)
        if miss:
            issues.append(f"listening: missing question nos {miss}")
        for n in range(1, 26):
            if keys.get(str(n)) not in list(LETTERS):
                issues.append(f"keys: missing/bad {n}")
    else:
        if qs:
            issues.append(f"listening: has_audio=False but {len(qs)} questions present")

    # ---- reading: banked cloze ----
    rc = paper.get("reading") or {}
    bc = rc.get("banked_cloze") or {}
    passage = bc.get("passage") or ""
    blanks = re.findall(r"___(\d+)___", passage)
    ok_mark = (
        sorted(blanks, key=int) == [str(i) for i in range(1, 11)]
        or sorted(blanks, key=int) == [str(i) for i in range(26, 36)]
    )
    if not ok_mark:
        issues.append(f"cloze: blanks markers = {blanks}")
    if len(passage) < 900:
        issues.append(f"cloze: passage too short ({len(passage)})")
    bank = bc.get("word_bank") or []
    if len(bank) != 15 or not all(w.get("word") for w in bank):
        issues.append(f"cloze: word_bank incomplete ({len(bank)})")
    else:
        words = [w["word"].strip().lower() for w in bank]
        if len(set(words)) != 15:
            issues.append("cloze: duplicate words in bank")
    ans = bc.get("answers") or {}
    vals = [ans.get(str(n)) for n in range(26, 36)]
    if any(v not in list("ABCDEFGHIJKLMNO") for v in vals):
        issues.append(f"cloze: answers = {vals}")
    elif len(set(vals)) != 10:
        issues.append(f"cloze: answers not distinct = {vals}")

    # ---- reading: paragraph matching ----
    pm = rc.get("paragraph_matching") or {}
    paras = pm.get("paragraphs") or []
    stmts = pm.get("questions") or []
    labels = [p.get("label") for p in paras]
    if len(paras) < 8:
        issues.append(f"matching: only {len(paras)} paragraphs ({labels})")
    for p in paras:
        if len((p.get("text") or "").strip()) < 60:
            issues.append(f"matching: paragraph {p.get('label')} too short ({len(p.get('text') or '')})")
    if len(stmts) != 10:
        issues.append(f"matching: expected 10 statements, got {len(stmts)}")
    for s in stmts:
        if len((s.get("statement") or "").strip()) < 15:
            issues.append(f"matching Q{s.get('no')}: statement too short")
        if s.get("answer") not in labels:
            issues.append(f"matching Q{s.get('no')}: answer {s.get('answer')!r} not in paragraph labels")

    # ---- reading: careful reading ----
    cr = rc.get("careful_reading") or {}
    passages = cr.get("passages") or []
    if len(passages) != 2:
        issues.append(f"careful: expected 2 passages, got {len(passages)}")
    for idx, ps in enumerate(passages):
        if len((ps.get("text") or "").strip()) < 1200:
            issues.append(f"careful p{ps.get('id', idx + 1)}: text too short ({len(ps.get('text') or '')})")
        pq = ps.get("questions") or []
        if len(pq) != 5:
            issues.append(f"careful p{ps.get('id', idx + 1)}: expected 5 questions, got {len(pq)}")
        for q in pq:
            if len((q.get("stem") or "").strip()) < 10:
                issues.append(f"careful Q{q.get('no')}: stem too short")
            if not _opts_ok(q.get("options")):
                issues.append(f"careful Q{q.get('no')}: options incomplete")
            if q.get("answer") not in list(LETTERS):
                issues.append(f"careful Q{q.get('no')}: bad answer {q.get('answer')!r}")

    # ---- translation / writing ----
    tr = (paper.get("translation") or {}).get("source_zh") or ""
    if len(tr) < 80 or not re.search(r"[\u4e00-\u9fff]", tr):
        issues.append(f"translation: source_zh too short ({len(tr)})")
    wr = paper.get("writing") or {}
    if len(wr.get("prompt") or "") < 60:
        issues.append(f"writing: prompt too short ({len(wr.get('prompt') or '')})")

    # ---- keys ----
    need = list(range(1, 56)) if has_audio else list(range(26, 56))
    for n in need:
        if str(n) not in keys:
            issues.append(f"keys: missing {n}")

    return issues


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    files = sorted(f for f in os.listdir(PAPERS) if f.endswith(".json"))
    if args:
        files = [a if a.endswith(".json") else a + ".json" for a in args]
    bad = 0
    for fn in files:
        p = json.load(open(os.path.join(PAPERS, fn), encoding="utf-8"))
        iss = validate(p)
        if iss:
            bad += 1
            print(f"✗ {fn}  ({len(iss)} issues)")
            for i in iss[:40]:
                print("    -", i)
        else:
            print(f"✓ {fn}")
    print(f"\n{len(files) - bad}/{len(files)} papers valid")


if __name__ == "__main__":
    main()
