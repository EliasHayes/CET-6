# -*- coding: utf-8 -*-
import json, io

p = r"D:\allproject\trae\CET-6\data\analysis\2020-12-2_reading.json"
d = json.load(open(p, encoding="utf-8"))
patch = {
    28: '空格位于定冠词 the 与名词 future 之间，需填形容词。for the foreseeable future 是固定搭配，意为"在可预见的将来"，与"要求员工居家办公"的语境一致，故填 foreseeable。C) cumulative"累积的"、E) federal"联邦的"、K) subtle"微妙的"均不能与 future 搭配表此意。',
    38: 'C段首句说"今天我们再也无法忽视自己在追求温暖与舒适时释放出的生态诅咒"，no longer ignore 对应题干 urgent attention should be paid，in our search for warmth and comfort 对应 our pursuit of a comfortable life。B段讲技术的代价，F段批驳技术救世，均无此意。',
    51: '原文说习惯性抱怨者不停抱怨（moan about it ceaselessly），却总能找借口"否决别人提出的任何方案（dismiss any solution that\'s proposed）"，并可"免除任何做出改变的义务"。C项的 dismiss others\' proposals 与 taking no responsibility 即此转述。',
}
for it in d:
    if it["no"] in patch:
        it["a"] = patch[it["no"]]
io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
bad = [(it["no"], len(it["ev"]), len(it["a"])) for it in d if not (40 <= len(it["ev"]) <= 165) or not (80 <= len(it["a"]) <= 180)]
print("outliers", bad)
