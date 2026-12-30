# -*- coding: utf-8 -*-
import json
import io

p = 'data/analysis/2026-06-1_reading.json'
d = json.load(open(p, encoding='utf-8'))
m = {it['no']: it for it in d}
m[39]['a'] = "K 段末尾说，游民相信这种生活方式提升了他们能提供的价值（elevates what they're able to offer），因它带来更广视角并拓宽世界观。题干 broaden their vision、do a better job 对应 broader perspective 与 elevates...offer。L 段讲灵感，M 段讲公民身份，均非此意。"
with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
    f.write('\n')
print(39, len(m[39]['a']))
