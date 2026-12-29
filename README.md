# 六级精听台 · 本地离线逐句精听工作流

把「真题音频 + 逐句原文/时间轴」做成一个双击即可打开的离线精听页面：点句子跳播、
单句循环、句末自动停顿、遮罩原文听写、变速、断点续听，全部在本机运行，不联网、不上传。

- 仓库：<https://github.com/EliasHayes/CET-6>
- 下载：[Release v1.0.0](https://github.com/EliasHayes/CET-6/releases/tag/v1.0.2)
  - `CET6-Listening-Windows.zip` —— **Windows 桌面软件**：解压后双击 `CET6-Listening.exe`（独立窗口，自带图标，无需浏览器）
  - `CET6-Listening.apk` —— **Android 安装包**：安装后是独立 App，离线可用
  - `CET6-Listening.zip` —— 纯网页离线包：解压后双击 `index.html` 用浏览器打开即可

```
CET6-Listening/
├─ index.html              离线播放器（单文件，无外部依赖，file:// 直接打开）
├─ data/
│  ├─ 2019-06-1.json       每套一份：标题 + 音频路径 + [{s, e, en, zh}] 句子时间轴
│  ├─ papers/<id>.json     听力 1–25 题选项与答案（parse_paper.py / ocr_paper.py / ocr_answers.py 生成）
│  ├─ _zh_out/<id>.txt     逐句审校译文源（"index|中文"，apply_zh.py 校验后写回）
│  └─ bundle.js            由 tools/build.py 生成，播放器通过 <script> 读取（绕过 file:// 的 fetch 限制）
├─ audio/                  真题音频（mp3 / m4a / wav）
├─ papers/                 试卷 PDF、答案解析 PDF（含听力原文，原件照搬）
├─ logs/                   每套转写日志 logs/<id>.log；解析册 OCR 缓存 logs/ocr/<id>.txt
├─ models/                 Whisper 模型缓存（首次转写自动下载）
└─ tools/
   ├─ transcribe.py        ASR 转写 / 原文对齐 -> data/<id>.json
   ├─ align.py             原文与 ASR 词级时间戳的对齐算法（difflib + 插值）
   ├─ batch.py             批量处理 audio/ 下所有新音频并自动 build
   ├─ parse_paper.py       从试卷 PDF 解析听力 1–25 题（选项 A–D）-> data/papers/<id>.json
   ├─ ocr_answers.py       对扫描版解析册 OCR，抽取 1–25 题答案 -> 合并进 data/papers/<id>.json
   ├─ ocr_paper.py         扫描版试卷 OCR 解析听力 1–25 题（无文本层的 PDF 用）
   ├─ translate_zh.py      离线英译中兜底（argos-translate，小模型质量一般，不推荐）
   ├─ apply_zh.py          把 data/_zh_out/<id>.txt 的审校译文写回 data/<id>.json（校验逐句对齐）
   ├─ check_zh.py          回填前校验译文与源句对齐（题号锚点 + 相邻重复检测）
   ├─ build.py             校验并打包 data/bundle.js
   └─ make_demo.py         生成 18 秒双人对话合成示例（流程验证用，已从播放列表移除）
```

## 题目与答案（papers/）

- 标题下的 **试卷 PDF ↗** / **答案与解析 ↗** 直接在新标签页打开原件，离线可用。
- 列表区的 **听力题目** 标签页展示解析出的 25 题选项（Section A 8 题 / B 7 题 / C 10 题），
  **显示答案** 会高亮正确项；答案来自解析册扫描页 OCR（`ocr_answers.py`），个别题目可能显示
  「答案未识别」，以解析 PDF 为准。

```bash
python tools/parse_paper.py          # 解析 papers/<id>.pdf 的听力题目（文本层）
python tools/ocr_answers.py --jobs 3 # 对 papers/<id>-ans.pdf 扫描页 OCR 并抽取答案（约 2–8 分钟/套）
python tools/build.py                # 重新打包
```

> 解析册里确实带 **听力原文**，但除 2025-06-1 前两页外均为扫描图片；OCR 出的英文存在
> 丢空格 / 错字（如 `trying tobooksomethingin`），直接替换 AI 转写会降低精听体验，因此暂只用于抽取答案。
> 若能拿到带文本层的解析册或电子原文，按 `transcripts/<id>.txt` 格式放入后走 `--text` 对齐即可得到权威原文。

## 批量处理（推荐）

音频按 `年份-月份-套数` 命名放入 `audio/`（如 `2025-06-1.mp3`、`2025-12-2.m4a`），
对应的原文（可选）按同名放入 `transcripts/`（如 `transcripts/2025-06-1.txt`），然后一条命令：

```bash
python tools/batch.py
```

脚本会：遍历 `audio/` 中尚未转写的音频 → 按文件名自动生成标题（`2025-06-1` → `2025年6月 六级听力 第1套`）→
有同名原文则走原文对齐、否则走 AI 转写 → 最后自动执行 `build.py`。已完成的套题会跳过，加 `--force` 重做；
`--model small.en` 可换更准的模型。

多套并行（CPU 核心多时明显更快；每套的详细日志写入 `logs/<id>.log`）：

```bash
python tools/batch.py --jobs 3 --threads 4     # 3 路并行，每路 4 线程（12 核机器参考值）
```

单套 26 分钟的音频，`base.en` + 4 线程约 4–6 分钟；6 套用 3 路并行约 10–12 分钟。


## 上手三步

### 1. 放入音频

把真题听力音频（每年 6 月 / 12 月各 1–2 套，每套约 25–30 分钟）复制到 `audio/`，
按 `年份-月份-套数` 命名，例如 `audio/2025-06-1.mp3`。

> 音频需要你自备（真题书配套音频、学校资源、已购课程等），本项目不抓取任何受版权保护的录音。

### 2. 生成时间轴（每套执行一次）

**方式 A：纯本地 AI 转写**（只要音频，英文原文由 Whisper 生成）

```bash
python tools/transcribe.py audio/2025-06-1.mp3 --id 2025-06-1 --title "2025年6月 六级听力 第1套"
```

**方式 B：用自己的原文文稿对齐**（文字更准、标点规范，还可带中文翻译）

```bash
python tools/transcribe.py audio/2025-06-1.mp3 --id 2025-06-1 --title "2025年6月 六级听力 第1套" \
       --text transcripts/2025-06-1.txt
```

- 文稿格式：**一行一句**；行首可用 `[W]` / `[M]` / `[Man]` 标说话人（也兼容 `W:` / `M:`），
  该标记只提取为界面徽标，**不进入英文正文、不会被朗读**；中文译文放在英文后面，用 `TAB` 或 ` || ` 分隔。
- 对齐原理：Whisper 给出每个英文单词的起止时间；difflib 把你的原文 token 与识别 token 做序列比对，
  对识别错/漏掉的词按相邻锚点插值，因此原文措辞可以比 ASR 更准确而不破坏时间轴。

常用参数：

| 参数 | 说明 |
|---|---|
| `--model base.en` | 默认。`small.en` 更准（每套多花约 1–2 分钟），`medium.en` 更准但更慢；纯 CPU 建议 `base.en` / `small.en` |
| `--device cpu\|cuda` | 有 NVIDIA 显卡可加 `--device cuda`（自动选 `int8_float16`） |
| `--no-vad` | 关闭静音检测（默认开启，能减少空白段幻觉） |
| `--max-gap / --max-dur / --max-words` | 仅方式 A：断句阈值，默认 1.8 秒 / 35 秒 / 70 词（仅在 Whisper 没给标点时兜底；正常按句末标点断句，一句一张卡） |

首次运行会下载模型到 `models/`（`base.en` 约 145 MB）。国内网络若卡在下载，可先设置镜像：

```bash
set HF_ENDPOINT=https://hf-mirror.com      # PowerShell: $env:HF_ENDPOINT="https://hf-mirror.com"
```

### 3. 打包并打开

```bash
python tools/build.py
```

然后双击 `index.html`（或把整个文件夹拷到 U 盘 / 另一台电脑，离线可用）。
`build.py` 会校验每套音频是否存在、统计句数与时长，并生成 `data/bundle.js`。

## 播放器功能

- **悬浮控制条**：页面向下滚动、播放器卡片移出视野后，顶部自动出现固定控制条，包含
  上一句 / -5s / 播放暂停 / +5s / 下一句 / 语速 / 当前句 / 时间 / 单句循环 / 句末暂停 /
  遮罩原文 / 中文 / 重播本句 / 从头开始 / ↑ 回到顶部，以及底部可拖动进度条；不用再滚回顶部。
  点悬浮条上的当前句可立刻滚回正在播放的那一句，点「回到顶部」一键回页首。
- **自动跟随**：朗读推进时当前句自动滚动到可视区中部；手动滚动后约 2.5 秒内不抢滚动，随后恢复跟随。
- **逐句定位**：点击任意句子从该句开头播放；左侧序号/时间显示每句起点。
- **听力题目 / 答案**：列表区可切到「听力题目」标签页看 25 题选项并一键显示答案（数据来自试卷与解析册）。
- **Directions 整段一张卡**：Section A/B/C 的长指令自动合并为一张卡，不再按标点拆成多句；
  「Question 1. What is …?」这类播报语也合并为一张卡。
- **单句循环**（`L`）：一句反复播，适合磨耳朵。
- **句末暂停**（`A`）：每句播完自动停，按空格继续下一句，适合听写/跟读。
- **遮罩原文**（`M`）：原文模糊、中文隐藏；点击模糊文字逐句揭示，点击行内其他位置播放。
- **中文对照**（`Z`）：6 套真题均已带逐句中文译文（大模型逐句审校，源文件 `data/_zh_out/<id>.txt`），可随时开关。
- **变速**（`↑/↓` 或下拉框，0.6×–1.5×，方向键以 0.05 步进）。
- **断点续听**：自动记住每套的播放位置、语速、模式开关（localStorage）。
- **明暗主题**（`T`）、窄屏抽屉式套题列表、完整键盘操作。

| 快捷键 | 作用 | 快捷键 | 作用 |
|---|---|---|---|
| `空格` | 播放 / 暂停 | `←` / `→` | 上一句 / 下一句 |
| `J` / `K` | 后退 / 前进 5 秒 | `R` | 重播当前句 |
| `L` | 单句循环 | `A` | 句末暂停 |
| `M` | 遮罩原文 | `Z` | 中文对照 |
| `↑` / `↓` | 语速 ±0.05 | `0` / `Home` | 从头开始 |
| `T` | 切换主题 | `H` | 开关套题列表（窄屏） |

## 数据结构（想自己改/批量生成时参考）

`data/<id>.json`：

```json
{
  "id": "2025-06-1",
  "title": "2025年6月 六级听力 第1套",
  "audio": "audio/2025-06-1.mp3",
  "duration": 1782.4,
  "source": "aligned",
  "segments": [
    { "s": 0.0, "e": 2.5, "en": "Good morning, Professor Smith.", "zh": "早上好，史密斯教授。", "spk": "W" }
  ]
}
```

- `s` / `e`：句子起止秒数（浮点），按 `s` 升序即可，允许句子间有间隙。
- `en` 必填（遮罩/朗读用），`zh` 可留空字符串，`spk` 为可选说话人标签（`W` / `M` / `Man` …，无则空字符串），仅作徽标显示。
- 改完 JSON 或换了音频后重新运行 `python tools/build.py`，无需重新转写。
- 删除某套：删掉 `data/<id>.json` 与对应音频，再 `build.py`。

## 环境

- Python 3.10+（已在 3.13 验证）
- `pip install -r tools/requirements.txt`，核心为 `faster-whisper` + `"av<16"`（`av>=16` 与当前 faster-whisper 的音频解码接口不兼容，必须锁 15.x）
- `onnxruntime`（VAD 与 OCR 用）、`pypdf`（读 PDF 文本与页面图片）、`rapidocr_onnxruntime` + `pillow`（解析册扫描页 OCR）
- `argostranslate`（离线英译中，仅 `translate_zh.py` 需要；首次 `pip install argostranslate` 后按脚本头部注释装一次 en→zh 模型）
- `edge-tts` 仅 `make_demo.py` 需要，可选

## 已知边界

- 方式 A 的 ASR 文本会有少量同音词/大小写/标点错误，考究请用方式 B 的原文对齐。
- 中文译文由大模型逐句审校（非 Argos 机翻）；如发现个别句子不理想，直接改 `data/_zh_out/<id>.txt` 对应行，再 `python tools/check_zh.py --id <id> && python tools/apply_zh.py --id <id> && python tools/build.py` 即可，无需重跑其他步骤。
- 解析册为扫描件，OCR 抽答案约 11–25 / 25 题可识别，未识别的题在页面显示「答案未识别（见解析 PDF）」，请以 PDF 原件为准。
- 2019–2023 的试卷多为扫描件，题目由 `ocr_paper.py` 解析；个别题目因双栏排版交错导致选项缺失（共约 2%），页面会显示「答案未识别（见解析 PDF）」，请以试卷 PDF 原件为准。
- 解析册里的听力原文 OCR 后存在丢空格/错字，未用于替换 AI 转写原文；有干净文稿时用 `--text` 对齐即可替换。
- 句子级时间戳来自词级对齐，句首尾通常有 ±0.2–0.4 秒偏差；`align.py` 已做单调性与插值处理。
- 纯浏览器 `file://` 下 `localStorage` 在个别浏览器可能被禁，届时仅失去「记住进度/偏好」，其余功能不受影响。

## Android APK

`android/` 是一个零依赖的 WebView 壳（`MainActivity` + 自定义 `AssetProvider`），
用原生 Android 构建工具直接打包，不需要 Gradle：

```bash
export ANDROID_SDK_ROOT=/path/to/sdk   # 需含 build-tools/34.0.0 与 platforms/android-34
export JAVA_HOME=/path/to/jdk-17
python android/build_apk.py            # 产物：android/out/CET6-Listening.apk
```

- 播放器、音频、试卷 PDF 全部打进 `assets/`，安装后**完全离线**。
- 试卷 / 解析 PDF 会复制到应用缓存目录，再交给系统 PDF 阅读器打开（需自装一个 PDF 应用）。
- 使用自动生成的 debug 密钥签名（`android/debug.keystore`，口令 `android`），仅供自行安装；
  如需上架应用商店，请改用自有签名密钥。
- 最低 Android 5.0（API 21），目标 API 34。

## Windows 桌面版

`desktop/` 是一个原生窗口壳（pywebview + WebView2 + PyInstaller），把同一份
`index.html` 装进独立窗口：自带图标与任务栏条目，无地址栏、无标签页，离线可用。

```bash
python -m venv .win-venv && .win-venv/Scripts/pip install pywebview pyinstaller
.win-venv/Scripts/pyinstaller --noconfirm --clean --onedir --windowed \
  --name CET6-Listening --icon desktop/icon.ico --collect-all webview desktop/app.py
```

- 打包后把 `CET6-Listening.exe`、`_internal/` 与 `index.html`、`data/`、`audio/`、`papers/` 放在同一目录，
  双击 exe 即可启动；`desktop/icon.ico` 为应用图标（16–256 px 多尺寸）。
- 资源全部走本地 `file://`，不启动本地服务器、不联网。
- 运行环境需要系统自带 Edge WebView2 Runtime（Windows 11 默认已装；Windows 10 一般随 Edge 安装）。
- 发布包 `CET6-Listening-Windows.zip` 解压即用，不需要安装 Python。
