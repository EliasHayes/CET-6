# -*- coding: utf-8 -*-
"""把 data/work/<pid>/patch.json 合并进 data/papers/<pid>.json 并校验。

用法：
  python tools/merge_patch.py <pid> [<pid> ...]
  python tools/merge_patch.py --all
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, "data", "papers")
WORK = os.path.join(ROOT, "data", "work")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import validate_paper as vp

ALLOWED = {"listening", "reading", "translation", "writing", "keys", "title", "has_audio"}


def merge_one(pid):
    pp = os.path.join(PAPERS, pid + ".json")
    pk = os.path.join(WORK, pid, "patch.json")
    if not os.path.exists(pk):
        print("[%s] no patch" % pid)
        return False
    with open(pp, encoding="utf-8") as f:
        paper = json.load(f)
    with open(pk, encoding="utf-8") as f:
        patch = json.load(f)
    if not isinstance(patch, dict):
        print("[%s] patch.json 必须是对象" % pid)
        return False
    bad = [k for k in patch if k not in ALLOWED]
    if bad:
        print("[%s] 非法字段: %s" % (pid, bad))
        return False
    for k, v in patch.items():
        if k in ("title", "has_audio"):
            paper[k] = v
        elif isinstance(v, dict) and isinstance(paper.get(k), dict):
            for kk, vv in v.items():
                paper[k][kk] = vv
        else:
            paper[k] = v
    if "has_audio" in paper and isinstance(paper.get("listening"), dict):
        paper["listening"]["has_audio"] = paper["has_audio"]
    issues = vp.validate(paper)
    with open(pp, "w", encoding="utf-8") as f:
        json.dump(paper, f, ensure_ascii=False, indent=1)
    if issues:
        print("[%s] merged, %d issues left:" % (pid, len(issues)))
        for it in issues[:40]:
            print("   -", it)
    else:
        print("[%s] merged, OK" % pid)
    return not issues


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    if args[0] == "--all":
        pids = sorted(x[:-5] for x in os.listdir(PAPERS) if x.endswith(".json"))
    else:
        pids = args
    ok = 0
    for pid in pids:
        if merge_one(pid):
            ok += 1
    print("OK %d/%d" % (ok, len(pids)))


if __name__ == "__main__":
    main()
