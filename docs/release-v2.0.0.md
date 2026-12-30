# 六级学习 v2.0.0

从 v1.0.5 的「六级精听台」升级为覆盖 **听力、精听、阅读、翻译、写作、整卷模拟** 的完整六级学习应用。同一份题库同时服务 Windows、Android、macOS、iOS 与 PWA。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.0.0-windows-x64-setup.exe` | NSIS 安装包，约 229 MB；可选安装目录，创建桌面 / 开始菜单快捷方式 |
| Android 7.0+ | `CET6-Study-2.0.0-android.apk` | 已签名 Release APK，约 142 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.0.0-android.aab` | 已签名 App Bundle，约 119 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 115 MB；解压后部署到任意 HTTPS 静态站点，可安装到桌面或手机主屏幕 |

## 本版更新

- **完整题库**：52 套真题（2019–2026），30 套听力音频、5844 句逐句时间轴与中英对照，46 套阅读，翻译、写作、710 分制整卷模拟与估分。
- **学习闭环**：自动判分、错题本、生词本、成绩曲线、逐题解析、原文定位、阅读划线与荧光笔。
- **手机端体验**：底部标签栏 + “更多”抽屉、安全区适配、触屏选区标注、触控区域优化。
- **Windows 桌面版**：Electron 45 安装包，离线音频与题库内置于 `app.asar`，不依赖本地服务器。
- **Android 原生工程**：Capacitor 8，内置全部题库和音频，支持 Android 15/16 边到边显示。
- **PWA**：Manifest、192 / 512 / maskable 图标、Service Worker；断网可打开应用，音频首次播放后缓存并支持离线进度拖动。
- **仓库结构切换**：`main` 分支从 v1 的听力专项结构迁移到 v2 全题型结构；旧版保留在 Git 历史与 [v1.0.5 Release](https://github.com/EliasHayes/CET-6/releases/tag/v1.0.5)。

## 安装提示

- Windows 安装包未使用商业代码签名证书；SmartScreen 首次提示时选择「更多信息 → 仍要运行」。
- Android APK 使用本项目 Release 密钥签名，不是 Google Play 版本；后续升级包必须使用同一密钥。
- 本版本**不提供预打包的 macOS DMG 或 iOS IPA**。Mac 可使用 PWA，或在 Mac 上执行 `npm run build:mac`；iOS 可在 Mac + Xcode 中选择个人 Team 后构建安装。
- 首次打开 PWA 后应用壳与题库会离线缓存；**音频需要首次播放一次**后才会完整缓存。
- 各设备学习记录保存在各自本地，当前不自动同步。

## 校验值（SHA-256）

```text
bfe15685591bc5f4546a4fc47abb44f8080a32527037586a3846acda69420ef6  CET6-Study-2.0.0-windows-x64-setup.exe
248c27fdf2673dfc37ccf60e336dff7a2b6794accd096e5537bedc3dee15b895  CET6-Study-2.0.0-android.apk
1a1067419b198a1b7eb715286fcbf9e97b545d0d5926554d251ae03a4f3ba76f  CET6-Study-2.0.0-android.aab
d4191288d7fadee905b4a20c6361cc2ef8ad1803a23daf9c0dcaba0ee584f2ff  CET6-Web-PWA.zip
```

完整构建说明见 [README](../README.md) 与 [跨平台构建与发布](跨平台构建与发布.md)。
