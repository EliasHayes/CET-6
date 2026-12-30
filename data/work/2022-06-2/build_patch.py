# -*- coding: utf-8 -*-
"""生成 data/work/2022-06-2/patch.json（答案全部来自 data/raw/2022-06-2_ans.txt 答案与详解）"""
import json, os, re, sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = r"D:\allproject\trae\CET-6"
paper = json.load(open(os.path.join(ROOT, "data", "papers", "2022-06-2.json"), encoding="utf-8"))

# ---------- 1. banked cloze ----------
bc = paper["reading"]["banked_cloze"]
p = bc["passage"]
i = p.index("Thinking kind thoughts")
j = p.index("A. adversely")
p = p[i:j].strip()
p = p.replace("the _26 between", "the ___26___ between")
blanks = re.findall(r"___(\d+)___", p)
assert sorted(blanks, key=int) == [str(n) for n in range(26, 36)], blanks
assert len(blanks) == 10, blanks
assert p.endswith("transformative for many people."), p[-60:]

word_bank = [
    {"key": "A", "word": "adversely"},
    {"key": "B", "word": "amiably"},
    {"key": "C", "word": "boost"},
    {"key": "D", "word": "cognitive"},
    {"key": "E", "word": "compassion"},
    {"key": "F", "word": "connected"},
    {"key": "G", "word": "correlation"},
    {"key": "H", "word": "fascinated"},
    {"key": "I", "word": "indignantly"},
    {"key": "J", "word": "insulation"},
    {"key": "K", "word": "lavish"},
    {"key": "L", "word": "prone"},
    {"key": "M", "word": "recurrent"},
    {"key": "N", "word": "signify"},
    {"key": "O", "word": "surpass"},
]
cloze_ans = {"26": "G", "27": "B", "28": "F", "29": "A", "30": "N",
             "31": "C", "32": "M", "33": "D", "34": "L", "35": "E"}
assert len(set(cloze_ans.values())) == 10

new_cloze = {"passage": p, "word_bank": word_bank, "answers": cloze_ans}

# ---------- 2. paragraph matching ----------
old_pm = paper["reading"]["paragraph_matching"]
old_stmts = {q["no"]: q["statement"].strip() for q in old_pm["questions"]}
# 清理被粘连进 Q39 的 40、41 题干
s39 = old_stmts[39]
assert "4o." in s39 or "40." in s39, s39
cut = re.split(r"\s*4[o0]\.\s*", s39)[0].strip()
stmts = {
    36: old_stmts[36],
    37: old_stmts[37],
    38: old_stmts[38],
    39: cut,
    40: "Things cannot change overnight, but reducing the consumption of natural resources will help solve the ecological crisis.",
    41: "Human perception of forests has undergone a tremendous change in the past years.",
    42: old_stmts[42],
    43: old_stmts[43],
    44: old_stmts[44],
    45: old_stmts[45],
}
match_ans = {36: "F", 37: "B", 38: "H", 39: "D", 40: "K", 41: "C", 42: "G", 43: "A", 44: "J", 45: "E"}
labels = [x["label"] for x in old_pm["paragraphs"]]
assert all(v in labels for v in match_ans.values())
new_pm = {
    "paragraphs": old_pm["paragraphs"],
    "questions": [{"no": n, "statement": stmts[n], "answer": match_ans[n]} for n in range(36, 46)],
}

# ---------- 3. careful reading ----------
old_cr = paper["reading"]["careful_reading"]
careful_ans = {"48": "A", "51": "B", "52": "C", "54": "C", "55": "D"}
new_passages = []
for ps in old_cr["passages"]:
    qs = []
    for q in ps["questions"]:
        q2 = {"no": q["no"], "stem": q["stem"], "options": list(q["options"]), "answer": q["answer"]}
        if str(q2["no"]) in careful_ans:
            q2["answer"] = careful_ans[str(q2["no"])]
        if q2["no"] == 54:
            q2["stem"] = "What does the example of the biologist who shared an intricate analogy show?"
            q2["options"] = [
                "It is helpful to use illustrations in explaining scientific phenomena.",
                "It is imperative to have appropriate titles to explain scientific issues.",
                "A learned scholar is not necessarily a qualified science communicator.",
                "A nonscientific audience cannot duly understand principles of science.",
            ]
            q2["answer"] = "C"
        if q2["no"] == 55:
            q2["options"][2] = "Take courses in public speaking."
            q2["options"][3] = "Develop communication skills."
            q2["answer"] = "D"
        qs.append(q2)
    new_passages.append({"id": ps["id"], "text": ps["text"], "questions": qs})
new_cr = {"passages": new_passages}

# ---------- 4. keys ----------
keys = {}
for n in range(26, 36):
    keys[str(n)] = cloze_ans[str(n)]
for n in range(36, 46):
    keys[str(n)] = match_ans[n]
for ps in new_passages:
    for q in ps["questions"]:
        keys[str(q["no"])] = q["answer"]
assert sorted(int(k) for k in keys) == list(range(26, 56)), sorted(int(k) for k in keys)

patch = {
    "reading": {"banked_cloze": new_cloze, "paragraph_matching": new_pm, "careful_reading": new_cr},
    "keys": keys,
}

out = os.path.join(ROOT, "data", "work", "2022-06-2", "patch.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print("written", out)
print("cloze passage len", len(p), "| matching qs", len(new_pm["questions"]))
print("keys", json.dumps(keys, ensure_ascii=False))
