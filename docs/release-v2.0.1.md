# 六级学习 v2.0.1

v2.0.1 是 v2.0.0 的练习体验修复版：点击套卷卡片会先弹出确认框，确认后直接进入练习；同时修复精听单句循环失效，并补齐翻译参考译文 / 精听句子的划词标注。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.0.1-windows-x64-setup.exe` | NSIS 安装包，约 229 MB；可选安装目录，创建桌面 / 开始菜单快捷方式 |
| Android 7.0+ | `CET6-Study-2.0.1-android.apk` | 已签名 Release APK，约 142 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.0.1-android.aab` | 已签名 App Bundle，约 119 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 115 MB；解压后部署到任意 HTTPS 静态站点，可安装到桌面或手机主屏幕 |

## 本版更新

### 练习入口

- 点击套卷卡片不再只是选中：会弹出确认框，显示要进入的模块、套卷和题量；点「取消」留在目录页，点「确认进入 / 确认开始」才进入做题页。
- 移除听力、阅读、翻译、写作、精听、整卷模拟设置页底部的“开始”主按钮，不再需要滚动到底部；阅读页保留独立的「随机抽一组」。
- 确认框适配手机安全区、320px 窄屏，支持 Escape 取消和点击遮罩取消。

### 精听与翻译修复

- **修复精听单句循环失效**：`timeupdate` 跨过句尾后，先按当前句判断循环边界，再切换句索引；播放到句尾会回到当前句开头。
- **修复句末暂停边界**：跨句后仍能按当前句暂停；拖动播放进度条会先同步当前句，避免误触发循环。
- **翻译参考译文支持划词**：原文和参考译文均可使用直线 / 波浪线 / 虚线、荧光笔与「标记生词」。
- **精听句子支持划词**：英文原句和中文译文均可标注；英文单词可加入生词本，来源显示为「精听第 N 句」。
- 精听标注只局部更新当前句，不会重渲染播放器；选中文字后点击句子不会误触播放。

### 其他

- Android `versionCode 3`、`versionName 2.0.1`；iOS `CURRENT_PROJECT_VERSION 3`、`MARKETING_VERSION 2.0.1`；PWA 缓存版本 `cet6-pwa-v3`。
- 自动化测试补充：确认框的取消 / 确认路径、翻译与精听选词标注、手机端精听选词、跨句时单句循环与句末暂停。

## 安装提示

- Windows 安装包未使用商业代码签名证书；SmartScreen 首次提示时选择「更多信息 → 仍要运行」。
- Android APK 使用同一把 Release 密钥签名；从 v2.0.0 升级时可直接覆盖安装（需同一签名）。
- 本次仍**不提供预打包的 macOS DMG 或 iOS IPA**；Mac 可使用 PWA 或 `npm run build:mac`，iOS 可用 PWA 或在 Mac + Xcode 中构建。
- 各设备学习记录保存在各自本地，当前不自动同步。

## 校验值（SHA-256）

```text
12e487839bcf81912d1d815966417b7a1c8956de09f044713fe9054b71c658a4  CET6-Study-2.0.1-windows-x64-setup.exe
abdda740ce0bd3c9279decc9175d0db2354e00c9c2dafa7b1dadf26edecb4639  CET6-Study-2.0.1-android.apk
f5a77639d6ee6f1b91ec889f1cafb3f94de37ad47845bb0e6fbe3601e9cbb32c  CET6-Study-2.0.1-android.aab
047c1116d7b45541e745d6ab24127dd0b29863364aabd291e7f19b6b9898a635  CET6-Web-PWA.zip
```

完整构建说明见 [README](../README.md) 与 [跨平台构建与发布](跨平台构建与发布.md)。
