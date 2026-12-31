# 六级真题通 · 大学英语六级全题型

> 品牌标识：**六级真题通**——蓝白配色与界面 `#3d5af1` 一致。图标是一本立体翻开的书：左页 **CE**、右页 **T6**（蓝色字随书页倾斜），中间留书脊分割线，页顶小蓝条代表题库内容，页底渐变阴影与页厚叠层做出翻页立体感。图标源文件与生成脚本见 `build/icon.svg`、`scripts/generate-icons.mjs`（`npm run icons` 一键同步 Windows、macOS、PWA、Android 与 iOS）。

[![Version](https://img.shields.io/badge/version-v2.3.6-3d5af1)](https://github.com/EliasHayes/CET-6/releases/tag/v2.3.6)
[![Release](https://img.shields.io/github/v/release/EliasHayes/CET-6)](https://github.com/EliasHayes/CET-6/releases/latest)
[![Platforms](https://img.shields.io/badge/platforms-Windows%20%7C%20Android%20%7C%20macOS%20%7C%20iOS%20%7C%20PWA-1f9d63)](#平台与产物)

**v2.0.0 把原来的「六级精听」升级为覆盖听力、精听、阅读、翻译、写作和整卷模拟的完整大学英语六级学习应用；当前 v2.3.6 让更新更省心：检查更新改为多源并发（GitHub 主源 + 国内镜像 + jsDelivr 兜底）不再因网络报错，并在启动后自动检查、发现新版本主动弹窗推送；手机端精听控制栏改为紧凑可折叠迷你条并加入 Section / 篇目下拉，滚动时也能直接跳到某一篇；同时包含 v2.3.5 的真人单词发音、音标补全、手机端选词工具条底部固定，v2.3.4 的品牌「六级真题通」与新图标、逐句看原文，以及单句循环修复、生词本分类导出与离线查词等能力。** 手机、平板和桌面共用 `app/` 里的同一份离线题库与交互代码；Windows、Android 已提供现成安装包，macOS / iOS 可使用 PWA，或从源码在 Mac 上构建原生应用。

<p align="center">
  <img src="docs/screenshots/desktop-home.png" width="720" alt="Windows 桌面版首页">
  <img src="docs/screenshots/mobile-home.png" width="220" alt="手机端首页">
</p>

## v2.0.0 与旧版的关系

- 本仓库 **v1.0.5 及以前** 是“六级精听台”：只有逐句精听、听力题目和 PDF 资料。
- **v2.0.0 是同一题库上的完整版重写**：保留 30 套听力音频、5844 句时间轴与听力题，同时加入 52 套真题的阅读、翻译、写作、整卷模拟、解析、错题本和生词本。
- 仓库的 `main` 分支已切换为 v2 的目录结构；旧版仍可通过 [v1.0.5 标签](https://github.com/EliasHayes/CET-6/releases/tag/v1.0.5) 或 Git 历史查看和下载。旧版根目录下的 `index.html`、`audio/`、`papers/`、`macos/`、`logs/` 不再保留在 `main`。

## 平台与产物

| 平台 | 下载 / 使用方式 | 当前状态 |
|---|---|---|
| Windows 10/11 x64 | [Releases](https://github.com/EliasHayes/CET-6/releases/tag/v2.3.6) 中的 `CET6-Study-2.3.6-windows-x64-setup.exe`（NSIS，约 230 MB） | ✅ 已构建；`win-unpacked` 启动、离线音频验证通过（未用真实安装器测试） |
| Android 7.0+ | Releases 中的 `CET6-Study-2.3.6-android.apk`（Release，已签名，约 143 MB） | ✅ 已构建；Releases 同时提供上架用 `CET6-Study-2.3.6-android.aab` |
| PWA / 网页 | Releases 中的 `CET6-Web-PWA.zip`（约 116 MB） | ✅ 已构建；可安装到 Windows、macOS、Android、iPhone/iPad |
| macOS 13+ 原生 | 源码中提供 Electron 配置；`npm run build:mac` 产出 Intel x64 / Apple Silicon arm64 的 `.dmg` 与 `.zip` | ⚠️ 本仓库尚未发布原生 DMG（在 Windows 上无法打包）；Mac 上可用 PWA 或本地构建 |
| iPhone / iPad 原生 | 源码保留 Capacitor iOS 工程与 Actions 构建模板；需在 Mac + Xcode 用 Apple ID 签名 | ⚠️ 当前不发布 iOS 原生安装包；可直接把 PWA 添加到主屏幕 |

> **为什么没有现成的 macOS / iOS 原生包？** Electron 的 DMG 和 Xcode 工具链只能在 macOS 上运行，Windows 构建机无法可靠产出。仓库保留了完整源码、构建脚本和一份可选的 Actions 模板，后续可在 Mac 或 GitHub Actions 的 macOS runner 上产出原生包。当前不想安装原生应用时，PWA 已经覆盖 Mac、iPhone、Windows 与 Android。

## 功能

- **52 套真题**（2019–2026）：30 套听力音频、46 套阅读、翻译与写作、710 分制整卷模拟
- **听力精听**：5844 句时间轴、逐句中英对照、单句循环（两遍之间约 0.5 秒停顿，循环中点击其他句立即切换）、句末暂停、遮罩原文（只模糊英文；点句子只回听不揭原文，点每句右侧「看原文 / 遮原文」单独揭开或遮住；中文由「中文对照」独立开关）、倍速、断点续听；手机端控制栏是约 80px 的吸顶迷你条（默认收起，点「展开」看全部开关），内置 Section / 篇目下拉可直接跳到某一篇；快捷键提示仅在桌面/键盘环境显示
- **完整题型**：听力、选词填空、段落匹配、仔细阅读、翻译、写作、整卷模拟
- **学习闭环**：自动判分、错题本、生词本、成绩曲线、逐题解析、原文定位
- **划词标注**：阅读、听力、翻译参考译文和精听句子可选词划线 / 荧光笔 / 标记生词；桌面、触屏均可使用
- **离线查词释义**：选词后点悬浮条「🔍 释义」即可查看音标、词性中文释义，并可直接加入生词本；生词本每条单词后直接显示音标与发音按钮，点「释义」只展开词性释义。内置约 3.1 万词条的 ECDICT 精简词典（含 3 万条词形索引，支持 `took → take` 这类屈折形式还原），查询全程离线、无需联网。
- **单词发音**：点击 🔊 优先播放**在线真人词典发音**（有道 dictvoice 美音），电脑与手机都能听；无网络时自动回退：Android 走原生系统 TTS（`WordSpeech` 插件），桌面走浏览器语音合成。
- **生词本分类与导出**：支持「全部生词 / 按套题分类 / 按题型分类」三种视图；分类视图默认收纳折叠，分组标题显示数量与关键词预览，点标题展开或收起，也可「全部展开 / 全部收起」。点「⬇ 导出 TXT」会把当前筛选与分类下的单词、音标、释义、来源和例句导出为 UTF-8 文本（Windows 保存到浏览器/系统下载目录，Android 通过原生插件写入系统「下载」文件夹）。
- **手机端布局**：顶部品牌栏、固定底部标签栏、“更多”抽屉、安全区适配、44px 级别触控区域
- **快速进入练习**：点击套卷卡片弹出确认框，显示模块与套卷信息；取消留在原地，确认后直接进入做题页，无需滚到底部找按钮
- **应用内更新**：桌面左侧栏 / 手机「更多」面板中的「检查更新」会读取 GitHub 最新 Release 的 `update.json`，显示版本与更新说明；确认后由应用下载更新包、校验 SHA-256 并启动安装（Windows 自动静默安装并重启；Android 交给系统安装器）。PWA 通过 Service Worker / `update.json` 刷新缓存
- **坚果云 / WebDAV 自动同步**：桌面左侧栏「☁ 云同步」/ 手机「更多 → 云同步」中填写坚果云账号、应用密码与云端文件路径；启动时、保存记录后自动同步，也可手动立即同步。合并练习记录、错题、自评、模考报告、标注、生词与精听进度，不经过自建服务器
- **离线**：所有安装包内置题库和 30 套音频；PWA 首次打开缓存应用壳与题库，音频首次播放后整文件缓存并支持离线拖动
- **零账号、零联网**：Electron 关闭 Node 集成并启用沙箱；应用运行时不请求任何后端

## 下载与使用

最新版本下载页：[Releases v2.3.6](https://github.com/EliasHayes/CET-6/releases/tag/v2.3.6)

### Windows

下载并双击 `CET6-Study-2.3.6-windows-x64-setup.exe`。可以选择安装目录并创建桌面 / 开始菜单快捷方式。安装包未使用商业代码签名证书，SmartScreen 首次提示“未知发布者”时选择“更多信息 → 仍要运行”。安装后，后续版本可在应用内点击「检查更新」后台下载，下载完成后再点「安装并重启」。

### Android

下载 `CET6-Study-2.3.6-android.apk`，发送到手机安装；首次需允许文件管理器 / 浏览器“安装未知应用”。安装后，后续版本可在「更多 → 检查更新」中后台下载，下载完成后再点「安装并重启」交给系统安装器；首次自动安装需允许「六级真题通」安装未知应用。

- APK 使用本项目 Release 密钥签名，未上传到 Google Play。
- 需要上架时可使用 Releases 中的 `CET6-Study-2.3.6-android.aab`。
- 后续升级包必须使用同一把签名密钥，否则无法覆盖安装。

### macOS

**方式一（无需构建）：PWA**

把 `CET6-Web-PWA.zip` 解压后部署到任意 HTTPS 静态站点，用 Mac 的 Chrome / Edge 打开，点击地址栏右侧的“安装应用”即可得到独立窗口。

**方式二：在 Mac 上构建原生包**

```bash
npm ci
npm run build:mac
```

生成 `dist/desktop/CET6-Study-2.2.3-macos-{x64,arm64}.dmg` 和 `.zip`。当前配置为 ad-hoc 签名，首次打开需右键 App →“打开”，或：

```bash
xattr -dr com.apple.quarantine "/Applications/六级真题通.app"
```

正式对外分发时请改成 Developer ID 证书并公证，步骤见 [跨平台构建与发布](docs/跨平台构建与发布.md#4-macos)。

### iPhone / iPad

- **PWA**：把 PWA 包部署到 HTTPS 后，用 Safari 打开 → 分享 →“添加到主屏幕”。
- **原生工程**：源码保留 `ios/`（Capacitor 8 + Swift Package Manager）。在 Mac 上用 Xcode 打开 `ios/App/App.xcodeproj`，选择自己的 Team 后连接 iPhone 运行即可；免费 Apple ID 的个人签名 7 天需重签一次。当前版本不提供预签名的 iOS 包。

### PWA / 网页版

解压 `CET6-Web-PWA.zip`，把全部文件上传到任意 HTTPS 静态站点（Cloudflare Pages、Netlify、Vercel、对象存储静态站点等），**不要只上传 `index.html`**。`assets/`、`data/`、`audio/`、`icons/`、`sw.js`、`manifest.webmanifest` 必须保持原有相对路径。

本地调试：

```bash
npm run web
# http://127.0.0.1:8080
```

> 直接双击 `index.html`（`file://`）不能安装 PWA；PWA 首次联网打开后会缓存题库，音频在首次播放后才会缓存。发布新版时请更新 `app/sw.js` 的 `VERSION`（当前为 `cet6-pwa-v16`）。

## 学习记录

学习记录默认保存在本机 `localStorage`；不配置云同步时各设备互不相通。卸载应用或清除站点数据会丢失该设备的记录。

### 坚果云 / WebDAV 同步（v2.2.0+）

Windows 与 Android 客户端均支持把学习记录同步到自己的坚果云（或任何标准 WebDAV 服务），只需配置一次：

1. 获取应用密码（**不是坚果云登录密码**）：① 下载并安装坚果云客户端；② 登录后前往「设置」→「第三方应用管理」进行关联，生成应用密码。网页端也可在「账户信息 → 安全选项 → 第三方应用管理 → 添加应用密码」中生成。
2. **Windows**：左侧栏底部点「☁ 云同步」；**Android**：底部「更多 → 云同步」。
3. 填写：
   - WebDAV 地址：`https://dav.jianguoyun.com/dav/`（默认已填）
   - 账号：坚果云注册邮箱
   - 应用密码：上一步生成的应用密码
   - 云端同步文件：`CET6-Study/sync.json`（两端保持相同即可；首次同步自动创建目录和文件）
4. 点「测试连接」确认账号可用（云端目录或文件尚未创建时会提示首次同步自动创建，这是正常状态），再点「立即同步」。两台设备都这样配置后，应用会在**启动时**和**保存记录后（约 2.5 秒防抖）**自动同步。

合并规则：练习记录与模考报告按记录 ID 去重，错题按「试卷 + 题型 + 题号」保留较新一条，生词按单词去重（任一设备已掌握则保留已掌握），标注按 ID 合并，精听进度取较大值；正在进行的整卷模拟只保留本机进度。坚果云账号与应用密码只保存在本机配置中（`cet6.sync.v1`），不会上传到其他地方。PWA 版浏览器可能受跨域限制，建议在 Windows / Android 客户端使用云同步。

## 开发与构建

环境要求：**Node.js 22.12+**（推荐 22 LTS）、npm 10+。桌面端使用 Electron 45，手机端使用 Capacitor 8。

```bash
npm install                  # 安装依赖
npm run web                  # 本地网页调试：http://127.0.0.1:8080
npm start                    # 直接运行 Electron 桌面版
npm run smoke                # Node DOM 冒烟测试（原有功能回归）
npm run test:ui              # 真实 Chrome + Electron 的布局、触屏、PWA、离线测试
python tools/build_dict.py   # 可选：从 .runtime/dict/ecdict.csv 重新生成离线词典 app/data/dict.js
npm run icons                # 重新生成 build/、app/icons/、assets/ 图标与启动图
npm run build:win            # Windows NSIS 安装包 → dist/desktop/
npm run build:web            # PWA 压缩包 → dist/web/CET6-Web-PWA.zip
npm run build:android        # 同步资源 + 已签名 Release APK（Windows 一键脚本）
npm run build:android:debug  # Debug APK
npm run verify:packaged      # 验证 dist/desktop/win-unpacked 中的打包程序
```

Android 构建需要 JDK 21、Android SDK Platform 36、Build-Tools 36.0.0。Windows 上的一键脚本会优先使用 `%USERPROFILE%\.cet6-toolchain\{jdk-21,android-sdk,gradle-home}`，也可以用 `JAVA_HOME`、`ANDROID_HOME` 指定。本机签名材料放在 `signing/` 并已被 `.gitignore` 排除；没有签名文件时会降级产出未签名 APK。

iOS 需额外执行：

```bash
npm ci
npx cap sync ios
# 用 Xcode 打开 ios/App/App.xcodeproj，或在 macOS 上运行
xcodebuild -project ios/App/App.xcodeproj -scheme App \
  -configuration Debug -sdk iphonesimulator \
  -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
```

### 持续集成（可选）

当前 `main` **没有启用** `.github/workflows`，因此推送标签或提交不会自动触发云端构建。仓库在 [`docs/github-actions-build.yml`](docs/github-actions-build.yml) 提供了一份四端构建模板；如果以后希望用 GitHub Actions 的 macOS runner 打包，把它复制为 `.github/workflows/build.yml` 并提交即可（需要令牌具备 `workflow` 权限）。模板包含：

- Windows：NSIS 安装包
- macOS：Intel x64 / Apple Silicon arm64 的 DMG 与 ZIP（ad-hoc 签名）
- Android：Debug APK
- iOS：模拟器 App 与未签名 IPA（真机使用需要重签名或 Xcode 个人 Team）

## 目录结构

```text
app/                     共享 Web 应用（原生 JS，无构建步骤）
  index.html             SPA 入口、PWA 资源引用、手机顶栏 / 底部栏 / 更多面板
  assets/                app.js、style.css
  data/                  papers.js、jingting.js、analysis.js、dict.js（前三个由数据脚本生成；dict.js 由 tools/build_dict.py 从 ECDICT 生成）
  audio/                 30 套听力 mp3（约 136 MB）
  icons/                 PWA 图标
  manifest.webmanifest   PWA 清单
  sw.js                  PWA Service Worker（离线 + 音频 Range 缓存）
  server.js              本地调试 / 自托管静态服务器
desktop/main.js          Electron 主进程（Windows / macOS / Linux 共用）
desktop/preload.js       只向页面暴露更新能力（contextBridge），不暴露 Node
electron-builder.yml     Windows NSIS、macOS DMG/ZIP 等打包配置
capacitor.config.json    Android / iOS 外壳配置
android/                 Capacitor Android 工程（Gradle wrapper、原生资源）
  app/src/main/java/com/cet6/study/AppUpdaterPlugin.java  应用内下载 + SHA-256 校验 + 系统安装
ios/                     Capacitor iOS 工程（Xcode 工程 + Swift Package Manager）
assets/                  Capacitor 图标 / 启动图源文件
build/                   Electron 图标（ico / icns / png）与源 SVG
scripts/                 图标生成、PWA 打包、Android 构建、UI / 打包验证脚本
update.json / update-notes.json  应用内更新清单与最近一次更新说明
tools/                   原有数据抽取、合并、校验与冒烟测试脚本
data/                    原始试卷文本、答案、听力时间轴、结构化题库和音频副本
demo/                    最初 2 套题目的 Demo 与本地服务
docs/                    构建文档、数据规范、界面截图、Actions 模板与发布说明
signing/                 Android 发布签名说明（密钥文件不入库）
```

构建产物（`dist/`）、`node_modules/`、Android / iOS 中由 Capacitor 同步生成的网页副本，以及 Android 签名密钥均被 `.gitignore` 排除。

## 测试

- `npm run smoke`：Node DOM 桩回归，覆盖首页、阅读三题型、划线 / 荧光笔 / 生词本、听力、精听、翻译、写作、整卷模拟、记录、主题、解析、年份筛选等。
- `npm run test:ui`：真实 Chrome（桌面 1440、手机 390 / 320、触屏选词标注、PWA 离线与音频 Range）、Electron 源码运行、本地 MP3 元数据读取，以及应用内更新流程（按钮 / 确认框 / 进度 UI、并发连接数与速度显示、Range 多连接分块下载、SHA-256 校验、哈希不一致时拦截安装）。
- `npm run verify:packaged`：启动打包后的 Electron 程序，检查 asar 内页面、题库、本地音频、精听数据与 preload 更新 API。
- `npm run update:manifest`：校验 `app.js` 的 `APP_VERSION` 与 `package.json` 一致，生成含各安装包 SHA-256 的 `dist/update.json` 并同步 `app/update.json` / 根目录 `update.json`。

## 数据与版权

`data/` 与题库音频来自公开收集的六级真题资料，版权归原权利人所有，仅用于个人学习与交流；如权利人提出异议，请通过 Issue 联系删除。仓库代码目前未附加单独的开源许可证，默认保留所有权利。

## 版本记录

更完整的发布说明见 [v2.2.3 发布说明](docs/release-v2.2.3.md)。

### v2.3.6（当前）

- 检查更新改为多源并发：GitHub 主源 + `gh-proxy.com` / `ghproxy.net` 镜像 + jsDelivr 兜底，单源约 6 秒超时，国内网络不再长时间等待或直接报错；Windows（Electron）、Android（原生 `AppUpdater`）与 PWA/网页三端同步生效。
- 主动推送更新：启动约 2.5 秒后自动检查，发现新版本自动弹出更新确认框；每 3 小时、切回前台、恢复联网时自动复查（失败静默重试，不弹错误提示）。
- 点「稍后」记住该版本，不再反复弹窗；侧栏 / 手机「更多」入口保持「⬆ 新版本 vX」提示，手动点击仍可打开确认框。
- 手机端精听控制栏紧凑可折叠：默认收起为约 80px 迷你条（上一句 / 播放 / 下一句 / 时间 / 展开），展开约 180px，不再占据半个屏幕；收起与展开不影响播放与正在进行的单词选择。
- 手机端精听新增 Section / 篇目下拉（如「Section C · 讲座/讲话 → 讲座 2」），滚动到任意句时直接跳到指定篇目。
- PWA 缓存 `cet6-pwa-v16`；版本升级到 2.3.6：Android `versionCode 16` / `versionName 2.3.6`、iOS `CURRENT_PROJECT_VERSION 16` / `MARKETING_VERSION 2.3.6`。
- 自动化测试：`npm run smoke` 279 项、`npm run test:ui` 288 项全部通过。

### v2.3.5（历史版本）

- 单词发音升级：优先在线真人词典发音（有道 dictvoice 美音），覆盖电脑与手机端；离线自动回退 Android 原生 TTS（`WordSpeechPlugin`）或浏览器语音合成，发音按钮在手机端始终显示。
- 补齐缺失音标：词典构建时用 CMUdict（公开注音词典）与词形规则为 2800 多个单词补全音标（如 choices / identified / employees / air-conditioned），词条音标覆盖率由 89% 提升到 98%。
- 手机端长按选词：标注工具条改为底部固定面板停靠在标签栏上方，避开系统「复制 / 分享 / 全选 / 朗读」浮条与选区手柄。
- 手机端精听：控制栏（播放 / 切句 / 循环 / 遮罩 / 中文对照）吸顶跟随滚动；隐藏快捷键提醒（桌面保留）。
- PWA 缓存 `cet6-pwa-v15`；版本升级到 2.3.5：Android `versionCode 15` / `versionName 2.3.5`、iOS `CURRENT_PROJECT_VERSION 15` / `MARKETING_VERSION 2.3.5`。
- 自动化测试：`npm run smoke` 279 项、`npm run test:ui` 269 项全部通过。

### v2.3.4（历史版本）

- 品牌焕新：应用更名为「六级真题通」，图标改为圆角蓝底 + 立体翻开的书（左页 CE / 右页 T6）；Windows 快捷方式/安装项、Android 应用名/图标/启动图、iOS 主屏名/图标、PWA 清单与网页标题/侧栏品牌标同步更新（`npm run icons` 一次生成全平台图标）。
- 精听遮罩模式：点击句子只从该句回听、保持遮罩，不再自动揭开原文；遮罩时每句右侧显示「看原文 / 遮原文」按钮，点按钮单独揭开或重新遮住该句。
- PWA 缓存 `cet6-pwa-v14`；版本升级到 2.3.4：Android `versionCode 14` / `versionName 2.3.4`、iOS `CURRENT_PROJECT_VERSION 14` / `MARKETING_VERSION 2.3.4`。
- 自动化测试：`npm run smoke` 277 项、`npm run test:ui` 260 项全部通过。

### v2.3.3（历史版本）

- 修复「遮罩原文」开启后中文对照被一起隐藏：遮罩只模糊英文，中文改由「中文对照」开关独立控制；遮罩模式下关闭中文后，已揭开的句子也会隐藏中文，重新打开恢复。
- 修复关闭再打开「遮罩原文」时之前揭开的句子仍未遮住：重新开启遮罩会重置揭开状态，点哪句再单独揭开哪句。
- PWA 缓存 `cet6-pwa-v13`；版本升级到 2.3.3：Android `versionCode 13` / `versionName 2.3.3`、iOS `CURRENT_PROJECT_VERSION 13` / `MARKETING_VERSION 2.3.3`。
- 自动化测试：`npm run smoke` 274 项、`npm run test:ui` 255 项全部通过。

### v2.3.2（历史版本）

- 修复听力精听单句循环无法切换：循环某句时点击另一句，循环目标正确切到新句（根因是相邻字幕时间轴首尾重叠时 `segAt` 命中了上一句，循环又被拉回旧句）；循环开启后锁定当前句，不再被重叠的下一句提前接管。
- 单句循环两遍之间新增约 0.5 秒短暂停顿（`JT_LOOP_GAP = 500ms`）；停顿期间点击其他句立即切换，按播放则立刻重播当前句。
- PWA 缓存 `cet6-pwa-v12`；版本升级到 2.3.2：Android `versionCode 12` / `versionName 2.3.2`、iOS `CURRENT_PROJECT_VERSION 12` / `MARKETING_VERSION 2.3.2`。
- 自动化测试：`npm run smoke` 273 项、`npm run test:ui` 248 项全部通过。

### v2.3.1（历史版本）

- 生词本每条单词后直接显示音标与发音按钮（无需展开「释义」）；「释义」展开后只显示词形说明与词性释义，不再重复音标与发音。
- 「按套题分类 / 按题型分类」默认收纳折叠：分组标题显示箭头、标题、数量与关键词预览，点击标题展开或收起；新增「全部展开 / 全部收起」。
- PWA 缓存 `cet6-pwa-v11`；版本升级到 2.3.1：Android `versionCode 11` / `versionName 2.3.1`、iOS `CURRENT_PROJECT_VERSION 11` / `MARKETING_VERSION 2.3.1`。
- 自动化测试：`npm run smoke` 265 项、`npm run test:ui` 243 项全部通过。

### v2.3.0（历史版本）

- 新增离线查词释义：选词后点悬浮条「🔍 释义」弹出释义卡（单词、音标、词性中文释义、系统朗读、加入生词本）；生词本条目默认不显示释义，点「🔍 释义」展开、点「收起释义」折叠。
- 内置 `app/data/dict.js`：由 `tools/build_dict.py` 从 ECDICT（MIT）生成，含 31,289 个词条与 29,801 条词形索引（2.93 MB），支持 `took → take`、`employees → employee` 等屈折形式还原与连字符/所有格处理。
- 生词本新增「全部生词 / 按套题分类 / 按题型分类」视图与「导出 TXT」；Android 新增原生插件 `TextExportPlugin` 将文本写入系统「下载」文件夹，Windows / PWA 走浏览器下载。
- 修复生词 ID 连续极速添加时可能冲突的问题；PWA 缓存 `cet6-pwa-v10`。
- 版本升级到 2.3.0：Android `versionCode 10` / `versionName 2.3.0`、iOS `CURRENT_PROJECT_VERSION 10` / `MARKETING_VERSION 2.3.0`。
- 自动化测试：`npm run smoke` 258 项、`npm run test:ui` 238 项全部通过。

### v2.2.3（历史版本）

- 更新改为后台下载：点击「后台下载更新」后自动收起弹窗，可继续做题；侧边栏更新入口和手机「更多 → 检查更新」持续显示下载百分比。
- 下载过程中可以随时重新打开弹窗查看速度、连接数与进度，也可以关闭弹窗让下载在后台继续。
- 下载完成并通过 SHA-256 校验后不会自动退出或强制安装，而是提示「更新已下载完成」；入口变为「安装更新」，由你点击「安装并重启」后再启动安装器。
- Android 使用原生延后安装接口 `installDownloaded`，Windows 使用主进程暂存安装接口 `cet6-update:install-ready`；旧版本仍保留原来的立即安装接口以保持兼容。
- 包含 v2.2.2 的多连接分块、断点续传、自动选源、120 秒超时及全部历史修复。
- 版本升级到 2.2.3：Android `versionCode 9`、iOS `CURRENT_PROJECT_VERSION 9`、PWA 缓存 `cet6-pwa-v9`。

### v2.2.2（历史版本）

- 应用内更新新增多连接分块下载：Windows 最多 8 条连接，Android 最多 6 条连接；实测多连接比单连接明显更快，并可根据当前网络自动选择 GitHub 或备用镜像。
- 支持断点续传：下载中断、超时或重新打开应用后，已完成的分块会被复用；单连接下载保留 `.part` 文件，点击「重试」继续下载。
- 下载无数据超时从 30 秒延长到 120 秒；下载失败会自动重试，并可在多个下载源之间回退；安装包仍强制校验清单中的 SHA-256。
- 更新进度显示下载速度与并发连接数；更新确认框说明多源、断点续传。Android 使用 OkHttp 分块下载并保留分块，Windows 由 `desktop/update-downloader.js` 实现。
- 包含 v2.2.1 全部修复：选词填空划词标注、Android WebDAV MKCOL、坚果云 409 与应用密码提示。
- 版本升级到 2.2.2：Android `versionCode 8`、iOS `CURRENT_PROJECT_VERSION 8`、PWA 缓存 `cet6-pwa-v8`。

### v2.2.1（历史版本）

- 修复阅读选词填空无法划词标注：原文与词库选项补齐可标注块，练习页与整卷模拟都不再跳过原文选区绑定；跨越原文空位时按 `___26___` 原文偏移换算，划线、荧光笔和生词标记位置准确；词库选项改为按钮语义的 `div`，并保留点击填空与键盘操作，Android 15 模拟器长按选词与标注条实测通过。
- 修复 Android 端点「立即同步」报错 `Expected one of [...] but was MKCOL`：`WebDavPlugin` 从 `HttpURLConnection` 改用 OkHttp 直接发送 `MKCOL`、`PUT`、`GET` 等 WebDAV 方法，Android 15 模拟器已实测创建目录、上传与回读成功。
- 修复坚果云同步「测试连接」在云端目录尚未创建时误报 `HTTP 409` 的问题：坚果云对不存在的父目录下的文件读取返回 409，现按“连接成功、首次同步自动创建目录”处理；首次同步仍会逐级 `MKCOL` 后上传。
- 应用密码输入框下方补充获取步骤：① 下载并安装坚果云客户端；② 登录后前往「设置」→「第三方应用管理」进行关联；同时保留网页端生成入口。
- 自动化测试增至 **203 项**，新增选词填空原文/词库/整卷模拟划词标注、手机端选词、HTTP 409 测试连接场景与帮助文案校验；测试连接保持只读，不在测试阶段创建云端目录。
- 版本升级到 2.2.1：Android `versionCode 7`、iOS `CURRENT_PROJECT_VERSION 7`、PWA 缓存 `cet6-pwa-v7`。

### v2.2.0（历史版本）

- 新增坚果云 / WebDAV 自动同步：Windows 通过 Electron 主进程、Android 通过原生 `WebDavSync` 插件发起 GET / PUT / MKCOL 请求；默认地址 `https://dav.jianguoyun.com/dav/`，默认云端文件 `CET6-Study/sync.json`。
- 配置一次后，应用在启动时与保存记录后自动合并同步；合并范围包括练习记录、错题、自评、模考报告、划线/荧光笔标注、生词本、精听进度；保留本机正在进行的模考进度。
- 支持「测试连接」「立即同步」，错误的应用密码会被识别；WebDAV 地址仅允许 HTTPS（本机测试地址除外）。
- 自动化测试增至 **180 项**：覆盖同步配置、连接测试、首次上传、跨设备合并、写回云端与防抖自动同步；Electron 主进程通过本地模拟 WebDAV 实测 PUT/GET/401/拒绝不安全 HTTP。
- 版本升级到 2.2.0：Android `versionCode 6`、iOS `CURRENT_PROJECT_VERSION 6`、PWA 缓存 `cet6-pwa-v6`。

### v2.1.0（历史版本）

- 应用内新增「检查更新」：桌面左侧栏和手机「更多」面板均可触发；从 GitHub 最新 Release 的 `update.json` 读取版本、更新说明、安装包地址与 SHA-256。
- Windows 自动下载 `CET6-Study-<version>-windows-x64-setup.exe`，校验后使用 `/S --updated --force-run` 静默升级并自动重启；Android 由原生插件下载 APK、校验后交给系统安装器（首次需允许安装未知应用）。
- PWA 检查同目录 `update.json` 与 Service Worker 等待状态，确认后清理旧缓存并刷新；`sw.js` 不缓存 `update.json`，缓存版本 `cet6-pwa-v5`。
- 每次发布需把 `update.json` 作为 Release 资产上传（见构建文档）；应用版本号同时写入 `package.json`、`app/assets/app.js` 的 `APP_VERSION`、Android、iOS 与 `app/sw.js`。

### v2.0.2（历史版本）

- 修复精听“本套导航”缺失目录项：部分套卷的转写文本没有“Conversation 2”标记，旧逻辑只对短文 / 讲座做兜底，导致 10 套缺少「对话 2」；现在用“跳过 Conversation 1 的 Q1–4 题目朗读”定位第二篇对话正文。
- 修复部分套卷 Section B 标题无法识别（如 2019-06-1 的“hear are two passages”），补全 30 套的 Section A/B/C、对话 1/2、短文 1/2、讲座 1/2/3 共 10 项目录。
- 目录锚点落在“two.”“conversation”等纯标签残句时，自动前进到正文第一句；30 套共 210 个条目锚点已全部校验指向正文。
- 自动化测试补齐全量目录完整性校验，以及 2024-06-2 点击「对话 2」后高亮第 42 句并跳到 228.1s 的端到端验证。
- 补齐 Android `versionCode 4` / iOS `CURRENT_PROJECT_VERSION 4`，PWA 缓存版本更新为 `cet6-pwa-v4`。
- 清理仓库中误提交的 Python 字节码缓存（`tools/__pycache__`），加入 `.gitignore`。

### v2.0.1（历史版本）

- 点击套卷卡片改为弹出确认框：显示所选套卷与模块；点「取消」留在目录页，点「确认进入 / 确认开始」直接进入做题页。
- 移除听力、阅读、翻译、写作、精听与整卷模拟设置页底部的“开始”主按钮，阅读页保留独立的「随机抽一组」。
- 新增确认框的键盘 / 焦点处理和手机安全区适配；自动化测试补充桌面、手机、320px 窄屏及各模块的取消与确认路径。
- 修复精听“单句循环”在 `timeupdate` 跨过句尾后失效的问题；句末暂停同样按当前句锚定边界，拖动进度条会先同步当前句。
- 翻译原文 / 参考译文与精听英文句子支持划词标注和生词标记，精听标注时不会重渲染播放器；生词本显示“翻译参考译文 / 精听第 N 句”来源。
- 补齐 Android `versionCode 3` / iOS `CURRENT_PROJECT_VERSION 3`，PWA 缓存版本更新为 `cet6-pwa-v3`。

### v2.0.0（历史版本）

- 从单一听力精听升级为 52 套全题型学习应用：听力、精听、阅读、翻译、写作、整卷模拟、记录、错题、生词、解析。
- 新增 Electron 45 Windows 安装包与 macOS 构建配置；新增 Capacitor 8 Android 工程、Release APK / AAB 和 iOS 工程。
- 新增 PWA：Manifest、192 / 512 / maskable 图标、Service Worker 离线缓存与音频 Range 响应。
- 新增手机端底部导航 / 更多抽屉 / 安全区适配 / 触屏标注，并补齐四端自动化测试与构建脚本。
- 仓库从 v1.0.5 的听力专项结构切换为 v2 结构；旧版保留在 Git 历史与 Release 中。

### v1.0.5（历史版本）

- 30 套真题离线精听、逐句时间轴与中英对照、听力题、PDF 资料；仍可在 Releases 中下载。
