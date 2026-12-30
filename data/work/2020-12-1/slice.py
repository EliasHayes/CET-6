import sys
sys.stdout.reconfigure(encoding='utf-8')
path = sys.argv[1]
start = int(sys.argv[2]); end = int(sys.argv[3])
t = open(path, encoding='utf-8', errors='replace').read()
print(t[start:end])
