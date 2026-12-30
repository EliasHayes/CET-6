# -*- coding: utf-8 -*-
"""临时：把 2023-06-2 解析中过长的 ev 精简到 160 字符以内。"""
import json, sys, os
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = {
    ("listening", 12): "technology firms often purposely design devices that will not last long and cannot be repaired, so that consumers will have to spend their money on a new one.",
    ("listening", 20): "This was largely because Morton founded the Nebraska City News, the state's first newspaper, in which he frequently wrote editorials",
    ("listening", 24): "monkeys in Africa have a set of teeth that has hardly changed over the course of millions of years, indicating that they found a place that has worked for them.",
    ("reading", 34): "report ____34___ hunger halfway through an eating session, but, by the end of the meal, they feel the same or higher levels of hunger",
    ("reading", 40): "the experts told me, they haven't adequately prepared them for the inevitability of failure.",
    ("reading", 50): "those who argue that would be a breach of freedom of speech and infringe the rights of corporations to brainwash little children into demanding their products.",
}
for (part, no), ev in NEW.items():
    print(part, no, len(ev))
    assert len(ev) <= 160, (part, no, len(ev))
for part in ("listening", "reading"):
    p = os.path.join(ROOT, "data", "analysis", "2023-06-2_%s.json" % part)
    d = json.load(open(p, encoding="utf-8"))
    for it in d:
        key = (part, it["no"])
        if key in NEW:
            it["ev"] = NEW[key]
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
print("patched")
