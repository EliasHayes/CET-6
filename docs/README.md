# CET-6 全题型学习 · 正式版（52 套真题）

## 目录
- `app/` —— 正式版网页应用（原生 JS，无构建）
  - `index.html`、`assets/app.js`、`assets/style.css`
  - `data/papers.js`（52 套题目+答案+译文范文）、`data/analysis.js`（逐题解析，含原文定位偏移）、`data/jingting.js`（30 套听力逐句时间轴）
  - `audio/`（30 套听力 mp3）
  - `server.js` —— 本地静态服务器（`node server.js` → http://localhost:8080，支持 mp3 Range）
- `demo/` —— 最初 2 套的 Demo（保留）
- `data/` —— 数据流水线中间与源数据
  - `raw/` 试卷/答案原文（PyMuPDF 文字层 + RapidOCR 扫描件 OCR）
  - `papers/` 52 套结构化题目（`data/work/<pid>/patch.json` 为子任务补丁，`merge_patch.py` 合并）
  - `analysis/` 逐题解析（`<pid>_listening.json` / `<pid>_reading.json`）
  - `extras/` 参考译文与范文（`<pid>.json`）
  - `jingting/` 30 套听力逐句原文+译文；`audio/` 30 套 mp3
  - `meta/sets.json` 52 套清单
- `tools/` 流水线脚本
  - `parse_papers.py`（raw→json）、`validate_paper.py`（结构校验）、`prep_work.py`（问题清单）、`merge_patch.py`（合并补丁）
  - `build_analysis.py`（解析定位 → app/data/analysis.js）、`build_app_data.py`（生成 app/data/*.js）
  - `smoke_app.js`（Node DOM 桩冒烟测试）
- `docs/` 规范与子任务指南（`paper_schema.md`、`subagent_task_paperfix.md`、`subagent_task_analysis.md`）

## 数据口径
- 52 套 = 2019-06 ~ 2026-06 每年 6 月/12 月（2020 年另含 7 月、9 月）各 3 套。
- 6 套「写作翻译卷」（2020-09-3、2022-06-3、2022-09-2、2022-09-3、2023-03-2、2023-03-3）只含写作+翻译，听力/阅读与同场第 1（或第 2）套相同，`kind: "writing_translation"` + `shared_with` + `shared_note` 说明。
- 15 套无听力题目（多为第 3 套）；30 套有听力音频与逐句精听；2020-07-1 有听力题目但无音频文件。
- `has_audio`（顶层）= 该套有听力题目；`listening.has_audio` = 有音频文件。

## 常用命令
```powershell
python tools\parse_papers.py          # 重新解析 raw → data/papers
python tools\prep_work.py             # 重新生成 data/work/<pid>/issues.txt
python tools\build_app_data.py        # 生成 app/data/papers.js / analysis.js / jingting.js
python tools\build_analysis.py        # 只重建解析定位
node tools\smoke_app.js               # 冒烟测试
cd app; node server.js                # 本地起服务
```

## 验收状态（正式版已交付）
- `python tools\validate_paper.py` → 52/52 papers valid
- `python tools\check_analysis.py <pid>` → 46 套非写作翻译卷全部 OK（6 套写作翻译卷无阅读题，按设计无解析）
- `python tools\check_analysis_ans.py` → mismatch items: 0
- `python tools\build_app_data.py` → papers 52 套 / jingting 30 套 5844 句 / analysis 46 套 2155 题，problems 0
- `node tools\smoke_app.js` → 全部通过（含年份筛选、解析、听力精听跳转、选项划词）
- 题库规模：听力 775 题 + 阅读 1380 题 = 2155 题；参考译文/范文/提纲 52 套全覆盖（含 6 套写作翻译卷）
- 答案校对：已按官方答案册修正 2022-12-3（37/40/44）、2023-06-2（听力 9 题 + 阅读 48）、2022-12-2（选词填空 26/27/28）

