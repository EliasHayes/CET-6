# 六级真题通 v2.3.6

v2.3.6 聚焦两件事：**更新在国内网络下不再报错或长时间等待，并在启动后主动推送新版本**；**手机端精听控制栏瘦身并可折叠，同时新增 Section / 篇目下拉，滚动时也能直接跳到指定篇目**。

## 本次更新

### 1. 检查更新：多源并发，国内网络也能用
- 更新清单不再只请求 GitHub 一个地址：**GitHub 主源 + `gh-proxy.com` / `ghproxy.net` 镜像并发竞速，全部失败时回退 jsDelivr**；单源约 6 秒超时，任一路径成功即返回。
- Windows（Electron 主进程）与 Android（原生 `AppUpdater` 插件）都已改为多源竞速，不再出现「转圈很久最后报错」；全部不可用时给出明确原因（无法连接更新服务器）。
- PWA / 网页：同源 `update.json` 优先，同源不可用时自动回退 jsDelivr / gh-proxy 镜像清单。

### 2. 主动推送更新
- 启动约 **2.5 秒**后自动静默检查；发现新版本**自动弹出更新确认框**（展示更新说明、包大小与「后台下载更新 / 稍后」），不需要再手动点「检查更新」。
- 之后每 3 小时、切回前台（距上次检查超过 30 分钟）、恢复联网时自动复查。
- 点「稍后」会记住这个版本，自动检查不再反复弹窗；侧栏 / 手机「更多」里的更新入口保持 **「⬆ 新版本 vX」** 提示，手动点击仍可打开确认框。
- 后台检查失败保持安静（不弹错误提示），15 分钟后自动重试；手动点击「检查更新」失败时才提示具体原因。

### 3. 手机端精听控制栏：紧凑、可折叠、可跳篇目
- 默认收起为约 **80px** 的吸顶迷你条：篇目下拉 + 展开按钮 / 上一句、播放、下一句、时间；不再占据半个屏幕，也不大面积遮挡句子。
- 点「展开」显示完整控制（约 180px）：标题、Section 选择、进度条、倍速、单句循环、句末暂停、遮罩原文、中文对照、跟随当前句；功能键为单行横向滑动，点「收起」随时还原。
- 新增 **Section / 篇目下拉**（按 Section 分组，如「Section C · 讲座/讲话 → 讲座 2」）：滚动到句子列表任意位置时，直接选择篇目即可跳到该篇开头，不用再划回页面顶部。
- 桌面端布局与快捷键保持不变。

### 4. 完整包含此前版本
- v2.3.5：在线真人单词发音 + 离线回退（Android 原生 TTS）、2800+ 缺失音标补全（覆盖率 98%）、手机端选词工具条底部固定、隐藏快捷键提醒。
- v2.3.4 / v2.3.3 / v2.3.2：新品牌「六级真题通」与新图标、逐句「看原文 / 遮原文」、遮罩与中文对照独立、单句循环切换修复与约 0.5 秒循环停顿。
- v2.3.1 / v2.3.0：生词本音标发音前置与分类默认收纳、离线查词释义、生词本分类与导出 TXT、后台下载更新与云同步。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.3.6-windows-x64-setup.exe` | NSIS 安装包（六级真题通），约 230 MB |
| Android 7.0+ | `CET6-Study-2.3.6-android.apk` | 已签名 Release APK，约 143 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.3.6-android.aab` | 已签名 App Bundle，约 121 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 116 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.6/CET6-Study-2.3.6-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.6/CET6-Study-2.3.6-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.6/CET6-Study-2.3.6-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.6/CET6-Study-2.3.6-android.apk)

## 验证

- `npm run smoke`：**279 项全部通过**。
- `npm run test:ui`：**288 项全部通过**（新增：启动自动检查并主动弹窗、稍后记版本不重复弹、后台失败静默 / 手动失败提示原因、同源清单损坏回退国内镜像；手机端迷你控制条高度 ≤100px、展开 ≤200px、篇目下拉跳转）。
- 多源清单可用性实测：GitHub 直连、`gh-proxy.com`、`ghproxy.net`、jsDelivr（cdn / fastly / gcore）、raw.githubusercontent 均返回 v2.3.6 清单。
- Windows：`npm run verify:packaged` 通过；未运行真实安装器。
- Android：APK v2 签名验证通过，`application-label=六级真题通`，`versionCode 16` / `versionName 2.3.6`；AAB 由同一发布密钥构建；`AppUpdater` 多源清单逻辑已编入 APK。
- PWA：缓存版本 `cet6-pwa-v16`，压缩包内含 2.3.6 的 `update.json`。

## SHA-256

```text
6f7fb9c960b67ee09ca0b8ad7b49ce8c43756b7bd976c1fa8f7f8230f22a2e57  CET6-Study-2.3.6-windows-x64-setup.exe
338042be2f5f80ad559f2e76b792e3b965b042063abaf06df6e7a08fb4a1e7c6  CET6-Study-2.3.6-android.apk
93358b23baeed565a03d9e19856babe9148de002de786ed6802c4dec50ad9716  CET6-Study-2.3.6-android.aab
da5ca42d54703c1a0765ec163f9db3da443422d56f9933597ab629884e2a06b9  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、备用镜像、大小与 SHA-256 与上述成品一致。
