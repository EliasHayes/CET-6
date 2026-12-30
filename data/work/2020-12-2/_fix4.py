# -*- coding: utf-8 -*-
import json, io

p = r"D:\allproject\trae\CET-6\data\analysis\2020-12-2_reading.json"
d = json.load(open(p, encoding="utf-8"))
NEW = 'C段首句说"今天我们再也无法忽视自己在追求温暖与舒适时释放出的生态诅咒"，no longer ignore 对应题干 urgent attention should be paid，in our search for warmth and comfort 对应 our pursuit of a comfortable life。B、F两段均无此意。'
for it in d:
    if it["no"] == 38:
        it["a"] = NEW
io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
bad = [(it["no"], len(it["ev"]), len(it["a"])) for it in d if not (40 <= len(it["ev"]) <= 165) or not (80 <= len(it["a"]) <= 180)]
print("outliers", bad)
