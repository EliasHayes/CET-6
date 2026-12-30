# -*- coding: utf-8 -*-
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pids = sorted(x[:-5] for x in os.listdir(os.path.join(ROOT, 'data', 'papers')) if x.endswith('.json'))
done = []
todo = []
for pid in pids:
    p = json.load(open(os.path.join(ROOT, 'data', 'papers', pid + '.json'), encoding='utf-8'))
    if p.get('kind') == 'writing_translation':
        continue
    r = os.path.exists(os.path.join(ROOT, 'data', 'analysis', pid + '_reading.json'))
    l = os.path.exists(os.path.join(ROOT, 'data', 'analysis', pid + '_listening.json'))
    e = os.path.exists(os.path.join(ROOT, 'data', 'extras', pid + '.json'))
    has_l = bool(p.get('listening', {}).get('questions'))
    ok = r and e and (l or not has_l)
    (done if ok else todo).append(pid)
print('total', len(done) + len(todo), 'done', len(done), 'todo', len(todo))
print('todo:', ' '.join(todo))
print('partial:', ' '.join(x for x in todo if os.path.exists(os.path.join(ROOT, 'data', 'analysis', x + '_reading.json'))))
