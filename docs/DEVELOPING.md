# 开发与重建指南

本文件记录从零重建数据、选项 / 答案 / 译文、以及打包 APK 与桌面版的流程。
只使用成品可以直接看根目录 [README](../README.md)。

## 环境

- Python 3.10+（已在 3.13 验证）
- `pip install -r tools/requirements.txt`，核心为 `faster-whisper` + `"av<16"`（`av>=16` 与当前 faster-whisper 的音频解码接口不兼容，必须锁 15.x）
- `onnxruntime`（VAD 与 OCR 用）、`pypdf`（读 PDF 文本与页面图片）、`rapidocr_onnxruntime` + `pillow`（扫描页 OCR）
- `argostranslate`（离线英译中，仅 `translate_zh.py` 需要；首次安装后按脚本头部注释装一次 en→zh 模型）
- `edge-tts` 仅 `make_demo.py` 需要，可选
- 打包 Android 需 Android SDK（build-tools 34.0.0 + platforms/android-34）与 JDK 17
- 打包桌面版需 `pip install pywebview pyinstaller`

## 音频与数据约定

音频按 `年份-月份-套数` 命名放入 `audio/`（如 `2025-06-1.mp3`、`2025-12-2.m4a`），
对应试卷 PDF 放 `papers/<id>.pdf`、答案解析 PDF 放 `papers/<id>-ans.pdf`；
可选的原文文稿按同名放 `transcripts/<id>.txt`。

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

- `s` / `e`：句子起止秒数，按 `s` 升序，允许句间留空隙。
- `e` 必须是真实语音尾音的结束点：Whisper 词级时间戳通常比实际收尾早 0.2–0.6 秒，
  直接使用会在单句循环 / 句末暂停时切掉最后一个词。转写或替换音频后运行
  `python tools/fix_ends.py`（按音频 RMS 包络把 `e` 推到第一个真正的停顿处，幂等，可只跑 `--id` 单套或 `--dry` 预览）。
- `en` 必填（遮罩 / 精听用），`zh` 可留空，`spk` 为可选说话人徽标（`W` / `M` / `Man` …）。
- 改完 JSON 或换了音频后运行 `python tools/build.py` 即可，无需重新转写。
- 删除某套：删掉 `data/<id>.json` 与对应音频，再 `build.py`。

## 转写 / 原文对齐

单套：

```bash
# 方式 A：纯本地 AI 转写（英文原文由 Whisper 生成）
python tools/transcribe.py audio/2025-06-1.mp3 --id 2025-06-1 --title "2025年6月 六级听力 第1套"

# 方式 B：用自己的原文文稿对齐（更准、标点规范，还可带中文）
python tools/transcribe.py audio/2025-06-1.mp3 --id 2025-06-1 --title "2025年6月 六级听力 第1套" \
       --text transcripts/2025-06-1.txt
```

- 文稿格式：一行一句；行首可用 `[W]` / `[M]` / `[Man]` 标说话人（也兼容 `W:` / `M:`），
  该标记只提取为界面徽标，不进入英文正文；中文译文放在英文后面，用 `TAB` 或 ` || ` 分隔。
- 对齐原理：Whisper 给出词级起止时间；difflib 把原文 token 与识别 token 做序列比对，
  对识别错 / 漏的词按相邻锚点插值，因此原文措辞可以比 ASR 更准确而不破坏时间轴。

常用参数：

| 参数 | 说明 |
|---|---|
| `--model base.en` | 默认。`small.en` 更准（每套多花约 1–2 分钟），`medium.en` 更慢；纯 CPU 建议 `base.en` / `small.en` |
| `--device cpu\|cuda` | 有 NVIDIA 显卡可加 `--device cuda`（自动选 `int8_float16`） |
| `--no-vad` | 关闭静音检测（默认开启，减少空白段幻觉） |
| `--max-gap / --max-dur / --max-words` | 仅方式 A：断句阈值，默认 1.8 秒 / 35 秒 / 70 词（仅在 Whisper 没给标点时兜底） |

首次运行会下载模型到 `models/`（`base.en` 约 145 MB）。国内网络可先设镜像：

```bash
set HF_ENDPOINT=https://hf-mirror.com      # PowerShell: $env:HF_ENDPOINT="https://hf-mirror.com"
```

批量处理：

```bash
python tools/batch.py                      # 处理 audio/ 中尚未转写的音频，最后自动 build
python tools/batch.py --jobs 3 --threads 4 # 3 路并行，每路 4 线程（12 核参考）
```

按文件名自动生成标题（`2025-06-1` → `2025年6月 六级听力 第1套`），有同名原文则走对齐，否则走 ASR；
已完成的套题跳过，`--force` 重做；每套详细日志写入 `logs/<id>.log`。
单套 26 分钟音频（`base.en` + 4 线程）约 4–6 分钟，6 套 3 路并行约 10–12 分钟。

## 题目与答案

```bash
python tools/parse_paper.py                 # 解析 papers/<id>.pdf 的听力题目（需文本层）
python tools/ocr_paper.py --jobs 2          # 扫描版试卷：OCR 解析 1–25 题（无文本层时用）
python tools/ocr_answers.py --jobs 3        # 对 papers/<id>-ans.pdf 扫描页 OCR 抽取答案
python tools/build.py                       # 重新打包
```

- 听力题干只在音频里朗读，试卷上只有选项，所以 `questions[].stem` 通常为空。
- 扫描件 OCR 的常见噪声（`11` 读成 `1l`、`A.` 读成 `A,`、双栏交错等）已在 `ocr_paper.py` 里做规范化；
  无法识别的题目标记在 `bad` 数组里，页面会提示以 PDF 为准。
- OCR 缓存写入 `logs/ocr/` 与 `logs/ocr_paper/`，重跑不必重新 OCR。

## 中文译文

- 译文源文件是 `data/_zh_out/<id>.txt`（每行 `index|中文`），由大模型逐句审校，**不是** Argos 机翻；
  `tools/translate_zh.py` 只是最早期的兜底，不推荐使用。
- 回填流程（先校验再写回）：

```bash
python tools/check_zh.py --id 2025-06-1      # 题号锚点与相邻重复校验
python tools/apply_zh.py --id 2025-06-1      # 逐句对齐写回 data/<id>.json
python tools/build.py
```

- `apply_zh.py` 只检查索引是否覆盖完整，**行数相同但整体错位**也能通过，所以务必先跑 `check_zh.py`。

## 章节篇目导航（outline）

`tools/outline.py` 从逐句时间轴推导每套的结构：Section A（Q1–4、Q5–8 两段长对话）、Section B（Q9–11、Q12–15 两篇短文）、Section C（Q16–18、Q19–21、Q22–25 三篇讲座/讲话）。

- 题号块按 `Question(s)` 开头的连续 cue 切分（间隔 ≤3 句合并，兼容题号拼写/缺失），每块按题量（4/4/3/4/3/3/4）结束；
- 篇首取上一题块之后第一个 Conversation/Passage/Recording 标记，没有标记则取 Section 指令之后的第一句；
- `tools/build.py` 把结果写进 `bundle.js` 的 `outline` 字段，播放器据此渲染导航条（`renderSecNav`）。

改动时间轴后重新 `python tools/build.py` 即可；`python tools/outline.py` 可单独检查 30 套是否都能解析。

## 打包

```bash
python tools/build.py     # 校验音频 / 句数 / 时长并生成 data/bundle.js
```

`index.html` 直接读取 `data/bundle.js`（用 `<script>` 注入，绕开 `file://` 的 fetch 限制），因此离线可用。

## Android APK

`android/` 是一个零依赖 WebView 壳（`MainActivity` + 自定义 `AssetProvider`），用原生工具直接打包，不需要 Gradle：

```bash
export ANDROID_SDK_ROOT=/path/to/sdk   # 需含 build-tools/34.0.0 与 platforms/android-34
export JAVA_HOME=/path/to/jdk-17
python android/build_apk.py            # 产物：android/out/CET6-Listening.apk
```

- 版本号在 `android/build_apk.py`（aapt2 参数）与 `android/app/AndroidManifest.xml` 两处同步修改。
- 播放器、音频、试卷 PDF 全部打进 `assets/`，安装后完全离线。
- 点试卷 / 解析链接时，WebView 把 URL 交给 `shouldOverrideUrlLoading`，`openPdfFromAssets()` 先剥掉
  `file:///android_asset/` 带来的 `android_asset/` 前缀，再把 PDF 复制到缓存目录，用 `content://` 交给系统阅读器。
- 使用自动生成的 debug 密钥签名（`android/debug.keystore`，口令 `android`），仅供自行安装；
  上架应用商店请换自有签名。
- 最低 Android 5.0（API 21），目标 API 34。

## Windows 桌面版

`desktop/` 是原生窗口壳（pywebview + WebView2 + PyInstaller），把同一份 `index.html` 装进独立窗口：

```bash
python -m venv .win-venv && .win-venv/Scripts/pip install pywebview pyinstaller
.win-venv/Scripts/pyinstaller --noconfirm --clean --onedir --windowed \
  --name CET6-Listening --icon desktop/icon.ico --collect-all webview desktop/app.py
```

- 打包后把 `CET6-Listening.exe`、`_internal/` 与 `index.html`、`data/`、`audio/`、`papers/` 放在同一目录，
  双击 exe 即启动；`desktop/icon.ico` 为多尺寸应用图标。
- 资源全部走本地 `file://`，不启动本地服务器、不联网。
- 运行环境需要 Edge WebView2 Runtime（Windows 11 默认已装；Windows 10 一般随 Edge 安装）。
- 发布包 `CET6-Listening-Windows.zip` 解压即用，不需要安装 Python。

## 已知边界

- ASR 文本会有少量同音词 / 大小写 / 标点错误；有干净文稿时用 `--text` 对齐可替换。
- 解析册里的听力原文 OCR 后存在丢空格 / 错字，未用于替换转写原文，只用于抽取答案。
- 句子级时间戳来自词级对齐，句首尾通常有 ±0.2–0.4 秒偏差；`align.py` 已做单调性与插值处理，
  句尾再由 `tools/fix_ends.py` 按音频能量校正到真实收尾（相邻无停顿的短句保守不延长，避免吞掉下一句）。
- 纯 `file://` 下 `localStorage` 在个别浏览器可能被禁，届时仅失去「记住进度 / 偏好」。
