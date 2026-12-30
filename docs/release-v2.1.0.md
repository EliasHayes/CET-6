# 六级学习 v2.1.0

v2.1.0 新增**应用内「检查更新」**：从 v2.1.0 开始，后续版本不需要再手动到 GitHub Releases 下载安装包——在应用里点「检查更新」，确认后由应用自动下载、校验并安装。本版还包含 v2.0.2 的精听导航修复以及 v2.0.1 的交互 / 标注修复。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.1.0-windows-x64-setup.exe` | NSIS 安装包，约 229 MB；安装后后续版本可应用内自动更新 |
| Android 7.0+ | `CET6-Study-2.1.0-android.apk` | 已签名 Release APK，约 142 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.1.0-android.aab` | 已签名 App Bundle，约 119 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 115 MB；解压后部署到任意 HTTPS 静态站点 |
| 更新清单 | `update.json`（应用内更新读取，**必须随 Release 上传**） | 包含各安装包地址、大小与 SHA-256 |

> 只有 **v2.1.0 及以上** 才有应用内更新按钮；已安装的 v2.0.x 仍需最后手动安装一次 v2.1.0。

## 应用内更新

- **入口**：Windows 桌面版左侧栏底部「⟳ 检查更新」；手机端底部「更多」→「检查更新」。点击后显示新版本号、当前版本、更新包大小与更新说明。
- **Windows**：应用从 GitHub 最新 Release 的 `update.json` 获取安装包地址，下载到临时目录并校验 SHA-256；校验通过后静默安装（`/S --updated --force-run`）并自动重新打开新版本。校验失败会拒绝安装并提示。
- **Android**：原生插件 `AppUpdater` 下载 APK、校验 SHA-256，然后交给系统安装器。首次需要允许「六级学习」安装未知应用；插件会跳转系统设置页，授权后返回再次点检查更新即可。
- **PWA**：检查同目录 `update.json` 与 Service Worker 等待状态，确认后清理旧缓存并刷新；`sw.js` 不缓存 `update.json`，缓存版本 `cet6-pwa-v5`。
- **网络说明**：更新包仍托管在 GitHub Releases，需要设备能访问 GitHub；无法访问时会提示检查更新失败，不影响离线学习。

## 还包含的修复

### 精听「本套导航」缺失目录（v2.0.2）

- 修复 10 套缺少「对话 2」（2019-12-2、2020-12-1、2021-06-1、2022-12-2、2023-03-1、2024-06-2、2025-06-2、2025-12-1、2026-06-1、2026-06-2）：部分转写文本没有 “Conversation 2” 标记，现在通过跳过 Conversation 1 的题目朗读定位第二篇正文。
- 修复 2019-06-1 缺少「Section B」（标题转写为 “hear are two passages”）。
- 锚点落在 “two.”“conversation” 等标签残句时自动前进到正文第一句；30 套共 210 个条目锚点全部指向正文。
- 新增 30 套目录完整性测试；2024-06-2 点击「对话 2」高亮第 42 句并跳到 228.1s。

### 交互与标注（v2.0.1）

- 点击套卷卡片先弹出确认框，确认后直接进入做题页；取消留在当前页；移除各设置页底部“开始”主按钮。
- 修复精听单句循环 / 句末暂停跨句后失效的问题；拖动进度条时同步当前句。
- 翻译原文 / 参考译文与精听英文、中文句子支持划线、荧光笔、生词标记；生词本显示「翻译参考译文 / 精听第 N 句」来源。
- 确认框适配手机安全区与 320px 窄屏。

## 验证结果

- `npm run smoke`：全部通过，新增 30 套目录完整性、2024-06-2 对话 2 定位断言。
- `npm run test:ui`：**158 项全部通过**，包括：桌面 / 手机 / 320px 布局、确认框、翻译与精听划词、PWA 离线、更新按钮与进度 UI、Electron preload API、**真实 Electron 主进程从本地测试源检查更新、下载 1 MB 更新包并校验 SHA-256（dry-run）**、哈希不一致时拒绝安装。
- Android 原生更新插件编译通过；在 Android 15 模拟器中实测：原生插件检查到测试新版本 → 下载 150 MB APK 并上报 57 次进度 → 校验 SHA-256 → 打开系统 `PackageInstallerActivity`；APK v2 签名通过，versionCode 5 / versionName 2.1.0，已声明 `REQUEST_INSTALL_PACKAGES`。
- v2.1.0 Windows 安装包静默安装、安装后 `verify:packaged` 验证、静默卸载全部通过；打包版确认暴露更新 API。

## 已知限制

- macOS 仍不提供预打包 DMG / iOS 不提供签名 IPA；Mac 可用 PWA 或 `npm run build:mac`，iOS 可用 PWA 或在 Mac + Xcode 构建。
- Windows 安装包未做商业代码签名（SmartScreen 首次提示）；Android 为侧载签名，未上架 Google Play。
- 应用内更新依赖 GitHub 可达；不自动检查，只有点击按钮才请求。
- 各设备学习记录仍只保存在本机，不自动同步。

## 校验值（SHA-256）

```text
146d9dd7d2f91a999164db81464f702e1f19409e622bef60f82238da96364183  CET6-Study-2.1.0-windows-x64-setup.exe
88e78f45a49ce7e5b54ec37d03464b202499220fc1b9a3ad1169b870989292ec  CET6-Study-2.1.0-android.apk
9e6a6c85eca2852658f4a8f9a689292908ec98bf1826f5e0f1389aa74bceb7ae  CET6-Study-2.1.0-android.aab
156d1c7590bbd30930c233d172333da2da4e6c3238447abb76af2f0b4f933ce9  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android 的地址、大小、SHA-256 已与上述成品一致。完整构建说明见 [README](../README.md) 与 [跨平台构建与发布](跨平台构建与发布.md)。
