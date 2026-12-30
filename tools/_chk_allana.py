import sys, glob, os, subprocess, io
sys.stdout.reconfigure(encoding='utf-8')
bad = []
pids = sorted(os.path.basename(p)[:-5] for p in glob.glob('data/papers/*.json'))
for pid in pids:
    r = subprocess.run([sys.executable, 'tools/check_analysis.py', pid], capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (r.stdout or '') + (r.stderr or '')
    if 'OK' not in out:
        bad.append((pid, out.strip()[:300]))
print('papers', len(pids), 'bad', len(bad))
for pid, o in bad:
    print('---', pid)
    print(o)
