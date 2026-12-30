# 六级学习 v2.2.2

v2.2.2 重点解决应用内更新「下载太慢、下载超时」的问题，并保留 v2.2.1 的选词填空划词、Android 云同步与坚果云 409 修复。

## 更新下载改进

- **多连接分块下载**：Windows 最多 8 条连接、Android 最多 6 条连接，通过 HTTP Range 并行下载安装包。
- **自动选源**：下载前同时探测 GitHub 直连与清单中的备用镜像，按实测速度选择最快可用源；某个源失败会自动切换到其他源。
- **断点续传**：已下载的分块保存在临时 `.parts` 目录，重新点「重试」或重启应用后会复用；不支持分块的源回退到单连接并保留 `.part` 文件。
- **更长超时与重试**：下载连接长时间无数据的超时从 30 秒延长到 120 秒；分块或单连接失败会自动重试。
- **更透明的进度**：更新进度显示百分比、下载速度与并发连接数；确认框说明支持多源与断点续传。
- **完整性不变**：安装包仍必须通过更新清单中的 SHA-256 校验，镜像只承担传输。

> 实测速度受所在网络到 GitHub / 镜像的链路影响，无法保证固定速度；多连接通常比单连接更快，且网络抖动时不再轻易丢失已下载进度。

## 老版本如何升级

v2.2.1 及更早版本的更新器不支持多连接和续传。如果应用内更新仍超时，请手动下载并安装一次 v2.2.2；之后即可使用新的更新器。

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.2.2/CET6-Study-2.2.2-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.2.2/CET6-Study-2.2.2-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.2.2/CET6-Study-2.2.2-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.2.2/CET6-Study-2.2.2-android.apk)

下载后请以 Release 中的 SHA-256 校验；安装包未使用商业代码签名证书。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.2.2-windows-x64-setup.exe` | NSIS 安装包，约 229 MB |
| Android 7.0+ | `CET6-Study-2.2.2-android.apk` | 已签名 Release APK，约 142 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.2.2-android.aab` | 已签名 App Bundle，约 120 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 115 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

## 验证

- `npm run smoke`：全部通过。
- `npm run test:ui`：**207 项全部通过**，新增多连接并发数 / 下载速度显示、HTTP Range 分块下载与原有 SHA-256 拦截测试。
- 独立下载器测试：验证主源、备用镜像、主源损坏、忽略 Range 回退单连接、分块临时失败重试。
- Android 15 模拟器：使用本地支持 Range 的备用镜像与缺失主源，6 连接分块下载 150 MB APK（2.4 秒）、上报进度与速度、校验 SHA-256 后打开系统安装界面。
- Windows：仅用 `win-unpacked` 验证，不运行真实安装/卸载器。

## SHA-256

```text
2b8b066fff2236b52ed23ebc1ebe255fa10b59aa56f4c5638d5e6c7b3499e48b  CET6-Study-2.2.2-windows-x64-setup.exe
5c1d1ca0cc093fe9ff33a7e7d0a72f69c316f4f1dde8716bd0f3659e8aec68b9  CET6-Study-2.2.2-android.apk
2c89a16262580e669ab637999f1f14cd5584ecce08be803aa5d5cd5074bea784  CET6-Study-2.2.2-android.aab
e7a4efe507e61d9e5dcf102b01a070ca7901e33bfaa7b93385b52b3e314a5d63  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、备用镜像、大小与 SHA-256 与上述成品一致。
