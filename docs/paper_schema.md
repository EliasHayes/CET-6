# CET-6 套题 JSON 结构规范（data/papers/<paper_id>.json）

一套真题一个文件，UTF-8、JSON 对象。字段如下（顺序无关，缺失字段视为错误）。

```jsonc
{
  "paper_id": "2024-06-1",      // 年-月-套号
  "year": 2024, "month": 6, "set": 1,
  "title": "2024年6月 第1套",
  "has_audio": true,             // 本套是否有听力（第三套常无听力，为 false）
  "listening": {
    "has_audio": true,
    "audio": "",                 // 音频文件名，由后续脚本回填，不要改
    "questions": [               // has_audio=true 时 1..25 共 25 题；否则空数组
      { "no": 1, "section": "A", "options": ["选项1原文", "选项2原文", "选项3原文", "选项4原文"], "answer": "B" }
    ]
  },
  "reading": {
    "banked_cloze": {
      "passage": "…… ___26___ …… ___27___ ……",   // 原文，10 个空必须写成 ___26___ ~ ___35___
      "word_bank": [ { "key": "A", "word": "alleviate" }, ... 15 个，A~O ],
      "answers": { "26": "A", ..., "35": "N" }       // 10 个字母必须互不相同
    },
    "paragraph_matching": {
      "paragraphs": [ { "label": "A", "text": "段落原文" }, ... 通常 10~15 段，A 起连续编号 ],
      "questions": [ { "no": 36, "statement": "题干原文", "answer": "C" }, ... 36~45 共 10 题 ]
    },
    "careful_reading": {
      "passages": [
        { "id": 1, "text": "Passage One 全文（不含题号与选项）",
          "questions": [ { "no": 46, "stem": "题干", "options": ["A","B","C","D"], "answer": "B" }, ... 46~50 ] },
        { "id": 2, "text": "Passage Two 全文",
          "questions": [ ... 51~55 ] }
      ]
    }
  },
  "translation": { "source_zh": "待翻译的中文段落原文" },
  "writing": {
    "prompt": "Directions 原文（含写作要求）",
    "opening_sentence": "题目要求以此句开头的句子（没有则空字符串）",
    "min_words": 150, "max_words": 200
  },
  "keys": { "1": "B", ..., "55": "A" }   // 答案总表；无听力的套不写 1~25
}
```

## 硬性校验规则（tools/validate_paper.py）

1. `has_audio=true`：听力 1~25 各 4 个非空选项、answer ∈ A/B/C/D、选项不重复。
2. 选词填空：passage 里 `___26___`~`___35___` 齐全且各出现一次；word_bank 15 个 key 为 A~O 且 word 非空、互不重复；answers 26~35 为 A~O 且 10 个字母互不相同。
3. 段落匹配：paragraphs ≥ 8 段，每段 text ≥ 60 字符；questions 恰好 36~45 共 10 题；answer 必须是某个段落 label。
4. 仔细阅读：2 篇，每篇 text ≥ 1200 字符、恰好 5 题，每题 stem ≥ 10 字符、4 个选项、answer ∈ A~D。
5. translation.source_zh ≥ 80 字符且含中文；writing.prompt ≥ 60 字符。
6. keys 覆盖 1~55（无听力套 26~55）。

## 修改约定（子 Agent 只写补丁文件）

不要直接改 `data/papers/<pid>.json`。把要修正的顶层字段写进 `data/work/<pid>/patch.json`，只写需要改的字段（可含 `listening` / `reading` / `translation` / `writing` / `keys` 任意子集，整段替换），由 `tools/merge_patch.py` 合并并校验。

- 只改有问题的地方；没问题的段落/题目原样保留，不要润色原文。
- 选项文本去掉字母前缀（写 `"He is a doctor."`，不写 `"A) He is a doctor."`）。
- 段落匹配的 paragraph text 不要带 `A)` 前缀；careful passage 的 text 不要带题号。
- 答案必须来自答案册/参考答案，禁止凭语感猜。
