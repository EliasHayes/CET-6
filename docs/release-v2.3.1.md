# 六级学习 v2.3.1

v2.3.1 根据 v2.3.0 的使用反馈调整生词本排版：**音标与发音按钮直接跟在单词后面**，不用展开「释义」就能看发音；**「按套题分类 / 按题型分类」默认收纳折叠**，避免分组后和没分组看起来一样。

## 本次改进

- **音标与发音前置**：生词本每条单词后直接显示 `/音标/` 与 🔊 发音按钮（`单词 /fræntɪk/ 🔊 来源`）；设备不支持系统 TTS 时自动隐藏发音按钮。
- **「释义」只显示词性释义**：展开面板不再重复单词、音标与发音，只保留词形说明（如 `took 是 take 的过去式`）与按词性分行的中文释义，一屏能看到的单词更多。
- **分类默认收纳**：进入「按套题分类」或「按题型分类」时，所有分组默认折叠；分组标题显示 ▸ / ▾ 箭头、标题、数量与关键词预览（如 `abandon · resilient · …`），点标题即可展开或收起。
- **全部展开 / 全部收起**：分类工具栏新增一键展开或收起所有分组。
- **完全兼容**：生词本数据结构、WebDAV 云同步合并、TXT 导出口径均未变化，旧生词与之前导出的文件继续可用。
- **完整包含 v2.3.0**：离线词典、划词释义、「全部生词 / 按套题 / 按题型」视图、导出 TXT（Android 写入系统「下载」目录）、后台下载更新与延后安装、坚果云 / WebDAV 云同步。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.3.1-windows-x64-setup.exe` | NSIS 安装包，约 230 MB |
| Android 7.0+ | `CET6-Study-2.3.1-android.apk` | 已签名 Release APK，约 143 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.3.1-android.aab` | 已签名 App Bundle，约 121 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 116 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.1/CET6-Study-2.3.1-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.1/CET6-Study-2.3.1-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.1/CET6-Study-2.3.1-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.1/CET6-Study-2.3.1-android.apk)

## 验证

- `npm run smoke`：**265 项全部通过**（新增：默认即显示音标与发音、展开不重复音标、分类默认折叠、点标题展开/收起、全部展开/全部收起）。
- `npm run test:ui`：**243 项全部通过**（真实 Chrome 覆盖生词本人头音标与发音、释义仅词性、分组折叠/展开与 TXT 下载）。
- Windows：`npm run verify:packaged` 通过（packaged 模式启动、app.asar 含 2.3.1 前端与离线词典、离线音频与题库正常）；未运行真实安装器。
- Android：APK v2 签名验证通过，`versionCode 11` / `versionName 2.3.1`；AAB 由同一发布密钥构建；系统朗读与写入「下载」目录建议真机确认。
- PWA：缓存版本 `cet6-pwa-v11`，压缩包内含 `data/dict.js` 与 2.3.1 的 `update.json`。

## SHA-256

```text
19184eaabf8519481867ddc9244fd3b3f8f9274e6660a710c359a263ea04798e  CET6-Study-2.3.1-windows-x64-setup.exe
84bf67833cf4f96eea4a201e56be04f9a42535be53312f78d85fd3ad57c1d78e  CET6-Study-2.3.1-android.apk
93f4497c6b28004ab0d438ffb56dd98a0fbbc612fe05b198fc1e9cdd9c133cf5  CET6-Study-2.3.1-android.aab
16a5b29200be71e331e93a7cc2e67e3f84f9f9ad3930140e02b0bae6ab14bcf1  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、备用镜像、大小与 SHA-256 与上述成品一致。
