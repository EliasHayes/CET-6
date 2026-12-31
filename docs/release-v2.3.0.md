# 六级学习 v2.3.0

v2.3.0 为离线学习体验补上**查词释义**与**生词本分类导出**：在文章里选中不懂的单词，点悬浮条「🔍 释义」就能看到音标、词性中文释义并朗读，还能一键收进生词本；生词本默认不剧透释义，点「释义」才展开，并支持按套题 / 按题型分类与导出 TXT。

## 本次新增

- **划词即译**：阅读、听力、翻译参考译文与精听句子中选中单个单词，悬浮条新增「🔍 释义」；弹出释义卡显示单词、音标、按词性分行的中文释义，支持系统朗读（TTS）与直接「加入生词本」。桌面端跟随选区定位，手机端为底部弹层，点外部、按 Esc 或滚动自动收起。
- **生词本点开才看释义**：条目默认只显示单词、来源与例句，点「🔍 释义」展开、点「收起释义」折叠；生词的数据结构与云同步合并逻辑保持不变，旧生词直接可用。
- **内置离线词典**：`tools/build_dict.py` 从 ECDICT（MIT）筛选生成 `app/data/dict.js`，含 31,289 个词条与 29,801 条词形索引（2.93 MB）；支持 `took → take`、`employees → employee` 等屈折还原、连字符词与所有格处理，全程不联网。
- **生词本分类视图**：新增「全部生词 / 按套题分类 / 按题型分类」三种视图，可与「全部 / 未掌握 / 已掌握」筛选组合使用。
- **导出 TXT**：一键导出当前筛选与分类下的单词、音标、释义、来源和例句；Windows 与 PWA 通过浏览器/系统下载保存，Android 通过原生插件 `TextExport` 直接写入系统「下载」文件夹（Android 10+ 无需存储权限）。
- **修复**：生词 ID 增加随机后缀，避免连续极速添加时 ID 冲突。
- **全部保留**：后台下载更新与延后安装（v2.2.3）、多连接分块、断点续传、自动选源与备用镜像、划词标注、坚果云 / WebDAV 云同步。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.3.0-windows-x64-setup.exe` | NSIS 安装包，约 230 MB |
| Android 7.0+ | `CET6-Study-2.3.0-android.apk` | 已签名 Release APK，约 143 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.3.0-android.aab` | 已签名 App Bundle，约 121 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 116 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.0/CET6-Study-2.3.0-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.0/CET6-Study-2.3.0-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.0/CET6-Study-2.3.0-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.0/CET6-Study-2.3.0-android.apk)

## 验证

- `npm run smoke`：**258 项全部通过**，新增划词释义、弹层内容、系统朗读、屈折词形还原、生词本默认隐藏释义与展开/收起、按题型/按套题分组、导出 TXT 文件名与内容、Android 原生插件调用等用例。
- `npm run test:ui`：**238 项全部通过**，包含真实 Chrome 下划词释义弹层、发音按钮、加入生词本、生词本展开/收起、分类视图切换与 TXT 下载校验。
- Windows：`npm run verify:packaged` 通过（packaged 模式启动、app.asar 含离线词典与题库、离线音频与精听数据可用）；未运行真实安装器。
- Android：APK v2 签名验证通过，`versionCode 10` / `versionName 2.3.0`；AAB 由同一发布密钥构建。安卓端「导出到下载目录」与系统朗读需在真机/模拟器上确认实际效果。
- PWA：压缩包内含 `data/dict.js`、`app/update.json`（2.3.0）与 `cet6-pwa-v10` 缓存版本。

## SHA-256

```text
0d81b004ec2e1a4fb15c45930be2a1466371538a39a465f97d19ca826fcb77dd  CET6-Study-2.3.0-windows-x64-setup.exe
f2febad786de07df4083d55369d5c120a34592723e27a2e7a1cbffdf262aade0  CET6-Study-2.3.0-android.apk
999afb037621566deb57bfaf0312e2320615ae445bd34c17c125546cc4765c6d  CET6-Study-2.3.0-android.aab
ca03721011672db1760c2b782eb798d6f8210f962c3ccdf33ad438ee9ae9c42f  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、备用镜像、大小与 SHA-256 与上述成品一致。
