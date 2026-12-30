# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")

lis_path = "data/analysis/2019-06-1_listening.json"
rd_path = "data/analysis/2019-06-1_reading.json"
L = json.load(open(lis_path, encoding="utf-8"))
R = json.load(open(rd_path, encoding="utf-8"))

newL = {
    5: "男士说大学与高中最大的不同是必须为自己的行为承担更多个人责任，take more individual responsibility 对应 D 项 be more responsible for what they do，故选 D。A 项把\u201c仍需努力学习\u201d误作差异；B 项社团活动、C 项选定专业原文并未作为区别提出。",
}
newR = {
    26: "主语 Most forms of steel 与谓语 become 已齐全，空格只缺副词修饰 become。abruptly 意为\u201c突然地\u201d，钢在零下 25 度左右骤然变脆，与后文 unless 从句呼应，故填 A。ardently 多修饰情感，语义不合；besieged、comparable、hollow 是形容词，不能作状语。",
    27: "resist 后需名词作宾语，全文围绕 brittle、broke in half 讨论\u201c断裂\u201d。fractures 意为\u201c断裂\u201d，resist fractures 即\u201c抗断裂\u201d，与 at much lower temperatures 呼应，故填 J。cracked、strived 是过去式动词；additives、components 虽为名词但语义不合。",
    32: "形容词 physical 后需名词，try a ... approach 也是常见搭配；下文 developed a complex mechanical process 说明指\u201c物理方法\u201d，与上段加金属的化学思路相对，故填 C。components（零件）、additives（添加剂）、channel（渠道）都不表示\u201c方法\u201d，hollow 为形容词。",
    38: "B 段指出这些卫星让卫星科学比以往更易获得，但随着把自有卫星送入轨道的成本骤降，不负责任使用的风险也在上升；more accessible 与 the risks of irresponsible use grow 对应题干 greater accessibility 与 increases the risks，故选 B。H 段落点在威胁而非可及性；A 段只讲卫星走向大众。",
    41: "F 段提到 NASA 的纳米卫星教育发射计划为教育团体与科学任务提供免费发射，offers free 对应 free of charge，educational groups and science missions 对应 educational and research purposes，故选 F。E 段讲成本降低、J 段讲 AMSAT 历史，均未提免费发射。",
    53: "事实细节题。原文说迄今为止机器还很难模仿创造力，have a pretty hard time emulating creativity 对应 D 项 yet to be emulated by AI，故选 D。B 项\u201c可预测\u201d与 not to be predicted 相反；A 项\u201c是理性的\u201d文中未提；C 项\u201c人类独有\u201d属过度引申。",
}
for x in L:
    if x["no"] in newL:
        x["a"] = newL[x["no"]]
for x in R:
    if x["no"] in newR:
        x["a"] = newR[x["no"]]

open(lis_path, "w", encoding="utf-8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=2) + "\n")
open(rd_path, "w", encoding="utf-8", newline="\n").write(json.dumps(R, ensure_ascii=False, indent=2) + "\n")
print("listening a max", max(len(x["a"]) for x in L), "reading a max", max(len(x["a"]) for x in R))
