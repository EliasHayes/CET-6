# 六级学习 v2.2.3

v2.2.3 把应用内更新改为**后台下载、延后安装**：下载时不再占据整个界面，你可以继续做题；下载完成并通过校验后，由你决定何时点击「安装并重启」。

## 本次改进

- **后台下载**：点击「后台下载更新」后自动收起更新弹窗，下载在后台继续；侧边栏更新按钮（手机为「更多 → 检查更新」）会显示「下载中 xx%」。
- **随时查看进度**：下载中再次点击更新入口，可以查看百分比、下载速度、连接数；也可以点「后台下载」关闭弹窗继续使用。
- **完成后不强制重启**：下载完成并通过 SHA-256 校验后，只提示「更新已下载完成」，更新入口变为「安装更新」，弹窗按钮变为「安装并重启」。只有你点击后才会启动安装器。
- **安装权限提示**：Android 首次安装若未授予「安装未知应用」权限，会提示去系统设置授权；授权后可回到应用再次点击「安装并重启」。
- **全部保留**：多连接分块、断点续传、自动测源（GitHub + 备用镜像）、120 秒无数据超时和失败重试。

## 老版本如何升级

v2.2.2 及更早版本的更新器仍然是“下载后立即安装”，没有后台下载和延后安装。请手动安装一次 v2.2.3；装好后，后续更新就会在后台进行。

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.2.3/CET6-Study-2.2.3-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.2.3/CET6-Study-2.2.3-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.2.3/CET6-Study-2.2.3-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.2.3/CET6-Study-2.2.3-android.apk)

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.2.3-windows-x64-setup.exe` | NSIS 安装包，约 229 MB |
| Android 7.0+ | `CET6-Study-2.2.3-android.apk` | 已签名 Release APK，约 142 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.2.3-android.aab` | 已签名 App Bundle，约 120 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 115 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

## 验证

- `npm run smoke`：全部通过。
- `npm run test:ui`：**220 项全部通过**，覆盖后台下载自动收起弹窗、侧边栏进度、下载中重新打开弹窗、下载完成提示、延后安装和 installReady 接口。
- Android 15 模拟器：`downloadAndInstall({deferInstall:true})` 完成 6 连接分块下载后返回 `installReady`，界面仍停留在应用主界面；随后调用 `installDownloaded` 才打开系统安装界面。
- Windows：仅用 `win-unpacked` 验证，不运行真实安装/卸载器。

## SHA-256

```text
963410f1e3c60b0a3761519d5ff127e5629f0eb2bb7dfc0981617b11c13c46f2  CET6-Study-2.2.3-windows-x64-setup.exe
4c13957185e401ae1fe38cd2ec40c018d32f0053f59abfcbb3e2920e26e09ffa  CET6-Study-2.2.3-android.apk
fe485c2f506adf0c42f5f00a276cbc81d31cdb7a7e0df2a39e8f7289f6c22112  CET6-Study-2.2.3-android.aab
012fb031131ab34298691b580578c9b00c092b2299d48d91ab8c44cc534c0251  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、备用镜像、大小与 SHA-256 与上述成品一致。
