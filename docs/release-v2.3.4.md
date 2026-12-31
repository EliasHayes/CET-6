# 六级真题通 v2.3.4

> 品牌焕新：应用正式更名为 **「六级真题通」**，启用全新图标——圆角蓝底 + 立体翻开的书（左页 **CE**、右页 **T6**，与蓝白界面 `#3d5af1` 配色一致）。

v2.3.4 包含两部分改动：**全新软件名称与图标**（Windows / Android / iOS / PWA / 网页同步更新），以及**精听遮罩模式优化**（点击句子只回听，每句右侧「看原文 / 遮原文」单独揭开或重新遮住）。

## 品牌焕新

- 应用名称由「六级学习」改为 **「六级真题通」**：网页标题、侧栏/手机顶栏品牌标、PWA 清单、Windows 安装器/快捷方式/卸载项/窗口标题、Android 应用名、iOS 主屏名称全部同步。
- 新图标：圆角蓝底 + 立体翻开的书，左页 CE / 右页 T6（蓝色渐变字随书页倾斜）、书脊留缝、页顶小蓝条、页底叠层与渐变阴影；`scripts/generate-icons.mjs`（`npm run icons`）一次同步 Windows ico/icns/png、PWA 图标、Android 自适应图标与各尺寸启动图、iOS AppIcon 与启动图。
- 图标源文件：`build/icon.svg` / `build/icon-maskable.svg` / `build/icon-full.svg`；`app/index.html` 内联 SVG 品牌标与图标同款。
- 应用 ID（`com.cet6.study`）与 Windows 可执行文件名（`CET6 Study.exe`）保持不变，确保 Android 覆盖安装与 Windows 应用内更新兼容。

## 精听遮罩优化

- **点句子只回听**：遮罩开启时单击任意句子，只从该句开始播放，不再顺手揭开原文，方便反复盲听。
- **逐句「看原文 / 遮原文」按钮**：遮罩模式下每句右侧显示小按钮；点「看原文」只揭开这一句的英文，按钮变为「遮原文」；再点恢复模糊。遮罩关闭时按钮隐藏。
- **中文对照独立**：仍由「中文对照」开关控制；遮罩下关闭后包含已揭开句子在内都隐藏中文，重新打开恢复；重新打开遮罩会重置所有揭开状态。
- **完整包含 v2.3.3 / v2.3.2 / v2.3.1 / v2.3.0**：遮罩与中文独立、单句循环切换修复与约 0.5 秒循环停顿、生词本音标发音前置与分类默认收纳、离线查词词典与生词本导出 TXT、后台下载更新与云同步。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.3.4-windows-x64-setup.exe` | NSIS 安装包（显示名称：六级真题通），约 230 MB |
| Android 7.0+ | `CET6-Study-2.3.4-android.apk` | 已签名 Release APK，约 143 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.3.4-android.aab` | 已签名 App Bundle，约 121 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 116 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.4/CET6-Study-2.3.4-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.4/CET6-Study-2.3.4-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.4/CET6-Study-2.3.4-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.4/CET6-Study-2.3.4-android.apk)

## 验证

- `npm run smoke`：**277 项全部通过**。
- `npm run test:ui`：**260 项全部通过**（真实 Chrome + Electron，含新品牌标题/图标断言、遮罩逐句按钮、单句循环切换与 0.5 秒停顿）。
- Windows：`npm run verify:packaged` 通过（窗口标题「六级真题通」、app.asar 内含新品牌与 2.3.4 前端）；未运行真实安装器。
- Android：APK v2 签名验证通过，`application-label` 为「六级真题通」，`versionCode 14` / `versionName 2.3.4`；AAB 由同一发布密钥构建。
- PWA：缓存版本 `cet6-pwa-v14`，压缩包内含新品牌清单/图标与 2.3.4 的 `update.json`。

## SHA-256

```text
ee3d587bd17e428ed524884808814229c5da8c2c60d192fadd4f7f9d24ac905f  CET6-Study-2.3.4-windows-x64-setup.exe
aade4b0d9dd8af9c31165ee489b84d0e28d6aafc36e5c48bbe5841f0d1afbe2b  CET6-Study-2.3.4-android.apk
2faf4a55e6f54297e612e5c58a8b0d147db1b46242644df71cac2f4343d6cb7b  CET6-Study-2.3.4-android.aab
b607d83d5f416ca056eee752ba8d5e0ef641222c1f36d24c6a1230e627f43c80  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、备用镜像、大小与 SHA-256 与上述成品一致。
