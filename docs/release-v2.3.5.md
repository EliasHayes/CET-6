# 六级真题通 v2.3.5

v2.3.5 集中优化手机端体验与单词发音、音标：**手机长按选词不再被系统浮条挡住**、**精听控制栏吸顶跟随滚动**、**单词发音升级为真人词典发音**，并**补齐 2800 多个单词缺失的音标**（覆盖率 89% → 98%）。

## 本次更新

### 1. 单词发音：真人发音 + 离线回退
- 点击 🔊 优先播放**在线真人词典发音**（有道 dictvoice 美音），电脑与手机端都能听，替代此前机械的系统合成音。
- 无网络时自动回退：Android 走新增的原生系统 TTS 插件 `WordSpeechPlugin`（`TextToSpeech`，en-US），桌面走浏览器 `speechSynthesis`；发音按钮在手机端始终显示。
- 连点不同单词会打断上一个发音；在线加载超过 3 秒自动回退，避免卡住无反馈。

### 2. 补齐缺失音标（98% 覆盖）
- 词典构建脚本 `tools/build_dict.py` 新增音标补全：用 CMUdict（BSD-2-Clause 公开注音词典）把 ARPAbet 转成美式 IPA，再结合词形索引 / 词尾规则 / 连字符组合补齐。
- 3397 条原缺音标中补齐 **2869 条**（CMUdict 2660、词形原形 30、词尾规则 56、连字符组合 123），仅剩 528 条为缩写 / 生僻专有名词。例：`choices` `/tʃˈɔɪsəz/`、`identified` `/aɪdˈɛntəfˌaɪd/`、`employees` `/ɛmplˈɔɪiz/`、`air-conditioned` `/ˈɛr-kəndˈɪʃənd/`。
- 顺带清洗 ECDICT 里误入的西里尔/希腊字母与全角括号（`є/ε → ɛ`），词典 2.96 MB。

### 3. 手机端体验
- **长按选词**：标注工具条（划线 / 荧光笔 / 释义 / 标记生词）在手机端改为**底部固定面板**，停靠在底部标签栏上方，避开系统「复制 / 分享 / 全选 / 朗读」浮条与选区手柄；窄屏自动换行。
- **听力精听控制栏吸顶**：手机端播放/切句/循环/遮罩/中文对照/语速控制栏固定在顶部栏下方跟随滚动，滚动句子时随时可操作，无需再拉回最上面。
- **快捷键提醒**：手机与触屏设备隐藏「L 循环 / M 遮罩…」提示，桌面/键盘环境保留。

### 4. 包含此前版本
- v2.3.4：品牌「六级真题通」与新图标、精听遮罩点句子只回听 + 逐句「看原文 / 遮原文」按钮。
- v2.3.3 / v2.3.2：遮罩与中文对照独立、单句循环切换修复与约 0.5 秒循环停顿；v2.3.1：生词本音标发音前置与分类默认收纳；v2.3.0：离线查词与生词本导出 TXT。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.3.5-windows-x64-setup.exe` | NSIS 安装包（六级真题通），约 230 MB |
| Android 7.0+ | `CET6-Study-2.3.5-android.apk` | 已签名 Release APK，约 143 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.3.5-android.aab` | 已签名 App Bundle，约 121 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 116 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.5/CET6-Study-2.3.5-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.5/CET6-Study-2.3.5-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.5/CET6-Study-2.3.5-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.5/CET6-Study-2.3.5-android.apk)

## 验证

- `npm run smoke`：**279 项全部通过**（新增在线发音优先请求 dictvoice、无系统 TTS 也显示发音按钮等用例）。
- `npm run test:ui`：**269 项全部通过**（含手机端底部标注条位置、精听控制栏吸顶与滚动后可操作、隐藏快捷键提醒、手机端真人发音请求等）。
- 词典统计：31,289 词条中 30,761 条带音标（98.3%），词形索引 29,801 条。
- Windows：`npm run verify:packaged` 通过；未运行真实安装器。
- Android：APK v2 签名验证通过，`application-label=六级真题通`，`versionCode 15` / `versionName 2.3.5`；新增 `WordSpeechPlugin` 与 TTS `<queries>` 声明。
- PWA：缓存版本 `cet6-pwa-v15`，压缩包内含 2.3.5 的 `update.json`。

## SHA-256

```text
1092d731500e3aed48169470c6812f759522f995a655e785019fc0e4c1955367  CET6-Study-2.3.5-windows-x64-setup.exe
ecf5ac0ef67a3d392a49c7f75fbef6d8bdf5c2121c68b053c065ff7f823745da  CET6-Study-2.3.5-android.apk
4d98ef782adbee228b0ef69994958b8c0ca34835a645d217d515a6f0f669043c  CET6-Study-2.3.5-android.aab
63f5e084b9e7dff629901ef8e778381631de432d423d56896e01273f6a58b29d  CET6-Web-PWA.zip
```
