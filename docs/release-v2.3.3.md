# 六级学习 v2.3.3

v2.3.3 修复听力精听里「遮罩原文」与「中文对照」互相干扰的问题：遮罩只模糊英文、中文由中文开关独立控制；重新打开遮罩会重置已揭开的句子。

## 本次修复

- **遮罩不再隐藏中文**：此前遮罩模式会连带隐藏未揭开句子的中文对照；现在「遮罩原文」只模糊英文，中文是否显示完全由「中文对照」开关决定。
- **遮罩模式下中文对照开关生效**：关闭中文后所有句子（包括点击揭开过的句子）都隐藏中文，重新打开立即恢复。
- **重新打开遮罩重置揭开状态**：关闭「遮罩原文」再打开时，之前点开过的句子会重新被遮住，点哪句再单独揭开哪句。
- **完整包含 v2.3.2**：精听单句循环点击另一句正确切换（相邻字幕时间轴重叠修复）、循环两遍之间约 0.5 秒短暂停顿；以及 v2.3.1 的生词本音标与发音前置、分类默认收纳，v2.3.0 的离线查词与生词本导出 TXT。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.3.3-windows-x64-setup.exe` | NSIS 安装包，约 230 MB |
| Android 7.0+ | `CET6-Study-2.3.3-android.apk` | 已签名 Release APK，约 143 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.3.3-android.aab` | 已签名 App Bundle，约 121 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 116 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.3/CET6-Study-2.3.3-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.3/CET6-Study-2.3.3-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.3/CET6-Study-2.3.3-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.3/CET6-Study-2.3.3-android.apk)

## 验证

- `npm run smoke`：**274 项全部通过**（新增重新打开遮罩重置已揭开句子的回归用例）。
- `npm run test:ui`：**255 项全部通过**，真实 Chrome 覆盖遮罩只模糊英文且保留中文、揭开句子保留中文、遮罩下关闭/打开中文对照、遮罩关闭再打开后重新遮住。
- Windows：`npm run verify:packaged` 通过；未运行真实安装器。
- Android：APK v2 签名验证通过，`versionCode 13` / `versionName 2.3.3`；AAB 由同一发布密钥构建。
- PWA：缓存版本 `cet6-pwa-v13`，压缩包内含 2.3.3 的 `update.json`。

## SHA-256

```text
945756c1256368cc63ffe48f43731f3eebd5a19765f3419aad32d2377e9f1530  CET6-Study-2.3.3-windows-x64-setup.exe
0017d96d99fc8a3a9e0569d9639acf4381eef4d28f1d12d3b7e05ca6b050debe  CET6-Study-2.3.3-android.apk
723ca515fbcb217d93bc13a6e35e1efaca87f8edeeb4a3fb6ff434c41acfec4e  CET6-Study-2.3.3-android.aab
9b3be5080035e0e697f497044ab55968bf91fd9b7b4ba0d7526cb8079be2a325  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、备用镜像、大小与 SHA-256 与上述成品一致。
