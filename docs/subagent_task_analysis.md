# 任务指南：为一套 CET-6 套题写「逐题精析 + 译文范文」

工作目录：`D:\allproject\trae\CET-6`（Windows / PowerShell）。全部命令在该目录执行。

## 输入
- `data/papers/<pid>.json` —— 已校验通过的套题数据（**题目/选项/答案以它为准**）
- `data/raw/<pid>_ans.txt` —— 官方答案解析（含参考译文、范文、逐题精析；可能不存在或 OCR 噪声大）
- `data/raw/<pid>_paper.txt` —— 试卷原文（备用）
- `data/jingting/<pid>.json` —— 听力原文（`segments[].en` / `segments[].zh`），**没有这个文件的套就没有听力原文**
- `data/analysis/2024-06-1_listening.json`、`data/analysis/2024-06-1_reading.json` —— 已完成的样例，**照它的字段和风格写**
- `data/extras/` —— 译文/范文产出目录（样例见 `data/demo_extras.json` 的 `2024-06-1`）

## 输出（三个文件，都用 write_file 写，UTF-8）
1. `data/analysis/<pid>_listening.json` —— 数组，`no` 1~25（**仅当 `data/papers/<pid>.json` 的 `listening.questions` 非空才写**）
2. `data/analysis/<pid>_reading.json` —— 数组，`no` 26~55（选词填空 26-35、段落匹配 36-45、仔细阅读 46-55）
3. `data/extras/<pid>.json` —— `{"translation": {"reference_en": "..."}, "writing": {"sample_essay": "...", "outline_points": ["...", "...", "..."]}}`

每个解析条目的字段（**只有这 4 个**）：
```json
{"no": 26, "t": "词义辨析", "ev": "If you're looking to ___26___ stress, you might want to give classical music a try.", "a": "原文说……故填 alleviate。hurt 相反；recover 须接 from；inhibiting 形式不符。"}
```
- `t`：题型标签，4~6 字。听力常用：细节辨认 / 同义转述 / 推理判断 / 因果关系 / 数字计算 / 地点场景 / 身份关系 / 主旨大意 / 观点态度。阅读常用：词义辨析 / 固定搭配 / 逻辑关系 / 细节辨认 / 同义转述 / 推理判断 / 词义猜测 / 主旨大意 / 段落主旨 / 观点态度。
- `ev`：**逐字摘自原文的依据句**，40~160 字符，只取 1~2 句；不改写、不翻译、不补词。
  - 听力：必须取自 `data/jingting/<pid>.json` 某个 segment 的 `en`（直接复制其中连续的一句，不要跨段拼接）。
  - 选词填空（26-35）：取自 `banked_cloze.passage`，**保留原文里的 `___26___` 空位标记**。
  - 段落匹配（36-45）：取自正确答案所在段落的 `text`。
  - 仔细阅读（46-55）：取自对应篇章的 `text`。
  - 没有 jingting 文件（无听力原文）的套：`ev` 填 `""`，`a` 照常写（依据答案册解析）。
- `a`：中文精析，80~180 字。要写清：①原文说了什么（可带英文关键词）；②正确答案为什么对（同义转述/对应关系）；③干扰项错在哪（逐项点出 A/B/C/D 的偏差）。**必须与答案册解析一致**，不要凭空发挥。

## 内容规则
- 答案以 `data/papers/<pid>.json` 的 `answer` 为准；若答案册与它冲突，**以 json 为准**，并在最终回复里列出冲突题号。
- `ev` 必须真的出现在对应文本里（不要凭记忆写原文）。写完可自检：
  `python tools/check_analysis.py <pid>`（若该脚本存在，会报未定位的题）。
- 选词填空的 `a` 要说明该空的词性/搭配判断，并点出干扰词为什么不行。
- 段落匹配的 `a` 要指出该信息在答案段的哪一处（用中文概述），并说明易混段落为什么不对。
- 仔细阅读的 `a` 要定位到原文句，并解释其他三个选项的设错手法（偷换概念/无中生有/反向/绝对化等）。

## 译文与范文
- `translation.reference_en`：官方参考译文（`_ans.txt` 里的「参考译文」）。OCR 残缺时补全为通顺、准确、完整的英文（120~200 词），不要留中文。
- `writing.sample_essay`：官方范文（`_ans.txt` 的 Suggested Version / 参考范文），150~200 词，3 段，段落之间用 `\n\n` 分隔。OCR 残缺时补写成完整范文，第一句必须是题目要求的那句（若题目要求以给定句开头）。
- `writing.outline_points`：3 条中文提纲（开头/主体/结尾各一条，每条 15~30 字）。
- 若 `_ans.txt` 里没有译文/范文，**自行撰写高质量版本**（译文忠实、范文 150~200 词且结构清晰）。

## 省 token 技巧
- `_ans.txt` 常有 60~90KB：用 python 按题号/关键词切段打印，不要整篇读进上下文。
  ```powershell
  python -c "import re,sys; sys.stdout.reconfigure(encoding='utf-8'); t=open('data/raw/2024-06-1_ans.txt',encoding='utf-8').read(); i=t.find('参考译文'); print(t[i:i+2500])"
  ```
- 写完三个文件后，回复：题数、是否全部定位成功、答案冲突（若有）、缺译文/范文的套说明。
