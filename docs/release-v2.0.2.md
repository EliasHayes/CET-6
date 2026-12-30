# 六级学习 v2.0.2

v2.0.2 修复了听力精听「本套导航」缺失目录项的问题：部分套卷缺少「对话 2」，部分套卷缺少「Section B · 短文」，目录锚点也可能落在“two.”“conversation”等标签残句上。现在 30 套精听的目录均完整，点击后直接从正文开始。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.0.2-windows-x64-setup.exe` | NSIS 安装包，约 229 MB；可选安装目录，创建桌面 / 开始菜单快捷方式 |
| Android 7.0+ | `CET6-Study-2.0.2-android.apk` | 已签名 Release APK，约 142 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.0.2-android.aab` | 已签名 App Bundle，约 119 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 115 MB；解压后部署到任意 HTTPS 静态站点，可安装到桌面或手机主屏幕 |

## 本版修复

### 精听本套导航缺失目录

- **缺「对话 2」**：10 套（2019-12-2、2020-12-1、2021-06-1、2022-12-2、2023-03-1、2024-06-2、2025-06-2、2025-12-1、2026-06-1、2026-06-2）的转写文本没有“Conversation 2”字样。旧逻辑只对短文和讲座做了“跳过题目找正文”的兜底，对话没有，所以第二篇对话被漏掉。
- **修复方式**：利用六级听力固定题号（Conversation 1 = Q1–4）定位「Questions 1–4」之后的题目朗读，跳过连续题目句，落到第二篇对话正文；若 ASR 把“Conversation two”拆成残句，则以该残句为锚点。
- **缺「Section B」**：2019-06-1 的标题转写为“hear are two passages”，旧正则只匹配“hear two passages”；放宽为“two passages”后 30 套 Section B 全部识别。
- **锚点落到残句**：锚点若落在“two.”“conversation”“recordings too.”等纯标签残句上，自动前进到正文第一句，避免点击导航后高亮/播放一句无意义的标签。

### 校验结果

- 30 套精听均有完整 10 项目录：Section A、对话 1、对话 2、Section B、短文 1、短文 2、Section C、讲座 1、讲座 2、讲座 3；共 210 个条目锚点，全部指向正文，不再以题目或纯标签残句开头。
- 2024-06-2 实测：点击「对话 2」后高亮第 42 句（“Today we have a very interesting guest, Mr. Thomas Benjamin Grimm…”），音频跳到 228.1s。
- `npm run smoke` 全部通过；`npm run test:ui` 136 项全部通过；打包后的 Electron 验证通过。
- 重新生成了 `app/data/jingting.js` 与 `demo/data/jingting.js`；`papers.js` / `analysis.js` 未受影响。
- 清理了误提交到仓库的 `tools/__pycache__` 字节码文件，并加入 `.gitignore`。

### 其他

- Android `versionCode 4` / `versionName 2.0.2`；iOS `CURRENT_PROJECT_VERSION 4` / `MARKETING_VERSION 2.0.2`；PWA 缓存版本 `cet6-pwa-v4`。

## 安装提示

- Windows 安装包未使用商业代码签名证书；SmartScreen 首次提示时选择「更多信息 → 仍要运行」。
- Android APK 使用同一把 Release 密钥签名，可直接覆盖 v2.0.1 安装。
- 本次仍**不提供预打包的 macOS DMG 或 iOS IPA**；Mac 可使用 PWA 或 `npm run build:mac`，iOS 可用 PWA 或在 Mac + Xcode 中构建。
- 各设备学习记录保存在各自本地，当前不自动同步。

## 校验值（SHA-256）

```text
640b5119066c442a4116160520a795e3c54f1fe2cef7ceabbc3dc1ccbaa5d0d5  CET6-Study-2.0.2-windows-x64-setup.exe
0975af21f065fb7354d464093402e30c70d5e9a4e337db9cfd5ae01f6420d7b5  CET6-Study-2.0.2-android.apk
29c14c63bfd8799509000d67665719feec8ab435272696b4066c88602a14e42c  CET6-Study-2.0.2-android.aab
2c5d5fbabc643f74af7afb2f8dd2a311c46b0ab2591675d7c4dc8d03508e0d66  CET6-Web-PWA.zip
```

完整构建说明见 [README](../README.md) 与 [跨平台构建与发布](跨平台构建与发布.md)。
