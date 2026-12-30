# -*- coding: utf-8 -*-
"""扫描 data/analysis/*.json 的 a 字段中提到的答案字母，与 papers json 的 answer 对比。
用法: python tools/check_analysis_ans.py [pid ...]
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = re.compile(r'(?:故答案(?:为|是)?|答案(?:为|是|应选|应为)|故选|应选|正确选项(?:为|是)?|为正确答案)\s*[（(]?\s*([A-O])(?![A-Za-z])')


def paper_answers(pid):
    p = json.load(open(os.path.join(ROOT, 'data', 'papers', pid + '.json'), encoding='utf-8'))
    ans = {}
    for q in (p.get('listening', {}).get('questions') or []):
        ans[int(q['no'])] = q.get('answer', '')
    bc = p['reading']['banked_cloze']
    for k, v in bc.get('answers', {}).items():
        ans[int(k)] = v
    for q in p['reading']['paragraph_matching']['questions']:
        ans[int(q['no'])] = q.get('answer', '')
    for ps in p['reading']['careful_reading']['passages']:
        for q in ps['questions']:
            ans[int(q['no'])] = q.get('answer', '')
    return ans


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pids = sys.argv[1:]
    if not pids:
        pids = sorted(x[: -len('_reading.json')] for x in os.listdir(os.path.join(ROOT, 'data', 'analysis'))
                      if x.endswith('_reading.json'))
    total_bad = 0
    for pid in pids:
        ans = paper_answers(pid)
        bad = []
        for part in ('listening', 'reading'):
            fp = os.path.join(ROOT, 'data', 'analysis', '%s_%s.json' % (pid, part))
            if not os.path.exists(fp):
                continue
            items = json.load(open(fp, encoding='utf-8'))
            for it in items:
                no = int(it['no'])
                a = it.get('a', '')
                hits = set(PAT.findall(a))
                if not hits:
                    continue
                if ans.get(no) and ans[no] not in hits:
                    bad.append((no, ans.get(no), sorted(hits)))
        if bad:
            total_bad += len(bad)
            print(pid, 'MISMATCH', bad)
    print('done, mismatch items:', total_bad)


if __name__ == '__main__':
    main()
