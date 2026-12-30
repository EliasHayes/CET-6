# 任务指南：修复一套 CET-6 套题数据（paper-fix）

工作目录：`D:\allproject\trae\CET-6`（Windows / PowerShell）。全部命令在该目录执行。

## 输入文件
- `data/work/<pid>/issues.txt` —— 校验器报出的问题清单（`OK` 表示无需修）
- `data/papers/<pid>.json` —— 当前数据
- `data/raw/<pid>_paper.txt` —— 试卷原文（文字层抽取或 OCR；分页标记为 `===== PAGE n =====` 或 `<<<PAGE n>>>`）
- `data/raw/<pid>_ans.txt` —— 答案册原文（可能不存在，如 `2020-07-1`）
- `docs/paper_schema.md` —— 字段规范与校验规则（必读）

## 输出
- `data/work/<pid>/patch.json` —— 只含需要修改的顶层字段（`listening` / `reading` / `translation` / `writing` / `keys` 的任意子集，按整段替换）
- 然后运行 `python tools/merge_patch.py <pid>` 合并并校验

## 流程
1. 读 `docs/paper_schema.md` 和 `data/work/<pid>/issues.txt`。
2. 用 python 打印 `data/papers/<pid>.json` 的问题段落（Windows 控制台必须 `sys.stdout.reconfigure(encoding='utf-8')`），确认到底缺什么。
3. 到 raw 原文里定位对应内容（OCR 文本有噪声：`A)` 可能被识别成 `A.`/`A、`/`A）`，题号 `1.` 可能变成 `I.`/`l.`，双栏混排，KEYS 表可能只剩题号没字母）。
4. 写 `data/work/<pid>/patch.json`（UTF-8，`ensure_ascii=False`）。
5. `python tools/merge_patch.py <pid>` → 打印 `merged, OK` 才算完成。若还有 issues 就继续改 patch 再 merge（可重复，patch 是幂等的整段替换）。
6. 最终回复：修了什么、还剩什么（如果有）。

## 规则（硬性）
- **答案只能来自 raw 答案册/参考答案，禁止凭语感或常识猜。** 答案册里找不到就留空，并在回复里列出题号。
- patch 里的字段是**整段替换**：例如 patch 里给了 `listening.questions`，就要给全 25 题（含 no/section/options/answer），不能只给修的那几题。
- 选项文本**不带**字母前缀（写 `"In a kitchen."`，不写 `"A. In a kitchen."`）。
- 段落匹配 `paragraphs[].text` 不带 `A)` 前缀，`label` 从 A 起连续；`questions[].answer` 必须是某个段落 label。
- 选词填空 `passage` 里空位必须写成 `___26___` ~ `___35___`（各出现一次）；`word_bank` 15 个 `{key,word}`，key 为 A~O，word 互不重复；`answers` 26~35 十个字母互不相同。
- 仔细阅读 `passages[].text` 是文章正文，不含题号/选项；`questions[].options` 是 4 个选项文本（不带字母）。
- `has_audio=false` 的套：`listening.questions` 必须为空数组，`keys` 只写 26~55。
- 不要改 `paper_id` / `year` / `month` / `set` / `listening.audio` / `title`。
- OCR 里确实辨不清的内容，保留现有文本，不要编造；在回复里说明。

## 省 token 技巧
- 用 `read_file` 的 `offset` / `limit` 分片读大文件，或写个临时 python 脚本按关键词打印上下文（例：`re.finditer(r'KEYS|答案', t)` 前后 800 字）。
- raw 的 `_ans.txt` 常有 60~90KB，先搜 `KEYS`、`参考答案`、`1-5`、`26` 等锚点再局部读。
