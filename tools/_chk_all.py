# -*- coding: utf-8 -*-
import os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pids = sorted(x[: -len('_reading.json')] for x in os.listdir(os.path.join(ROOT, 'data', 'analysis'))
              if x.endswith('_reading.json'))
bad = []
for pid in pids:
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'check_analysis.py'), pid],
                       capture_output=True)
    out = r.stdout.decode('utf-8', 'replace').strip()
    if out != 'OK':
        bad.append((pid, out))
for pid, out in bad:
    print('=====', pid)
    print(out)
print('papers', len(pids), 'bad', len(bad))
