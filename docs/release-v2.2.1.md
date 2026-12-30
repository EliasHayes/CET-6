# 六级学习 v2.2.1

v2.2.1 集中修复三处使用问题，并补充坚果云应用密码获取步骤。

## 本次修复

- **阅读选词填空可划词标注**：原文、15 个词库选项都可以选词或划线、加荧光笔、标记生词；跨过原文空格划线时按原文偏移定位，不会错位。练习页和整卷模拟都已支持。
- **Android 云同步报 MKCOL 错误**：原生 WebDAV 请求改用 OkHttp，支持 `MKCOL` 创建云端目录；Android 15 模拟器已实测目录创建、上传、回读成功。
- **坚果云「测试连接」误报 HTTP 409**：云端目录尚未创建时，测试连接仍判定为连接成功，并提示首次同步会自动创建目录。
- **应用密码说明**：同步弹窗在应用密码下方补充「下载并安装坚果云客户端 → 登录后前往设置 → 第三方应用管理关联生成」，同时保留网页端生成入口。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.2.1-windows-x64-setup.exe` | NSIS 安装包，约 229 MB |
| Android 7.0+ | `CET6-Study-2.2.1-android.apk` | 已签名 Release APK，约 142 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.2.1-android.aab` | 已签名 App Bundle，约 120 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 115 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、大小与 SHA-256 |

> 已在 v2.2.0 的用户可以直接在应用内点「检查更新」升级到 v2.2.1；v2.0.x 用户需要手动安装一次 v2.2.x。

## 云同步时机

- 应用启动约 1.8 秒后自动同步一次；
- 每次保存学习记录后约 2.5 秒防抖自动同步；
- 可在「云同步」对话框随时点「立即同步」；
- 关闭「自动同步」开关后，仅保留手动同步。

## 验证

- `npm run smoke`：全部通过。
- `npm run test:ui`：**203 项全部通过**，新增选词填空原文、词库、整卷模拟及手机端划词标注测试。
- Android 15 模拟器实测：OkHttp 原生 WebDAV 创建目录并同步成功；阅读选词填空长按选词可弹出标注条。
- Windows 安装包仅做 `win-unpacked` 验证，不运行真实安装/卸载器。

## SHA-256

```text
a7a050f2b6de202181a05d67c27fd1e00af3357ab4df866ca5fcf39c81d2cc85  CET6-Study-2.2.1-windows-x64-setup.exe
b7866ad5aec5ea47edd08d6324c5d88611f6b50cf3eff336b8f8489cf0a3caf5  CET6-Study-2.2.1-android.apk
1a57cdf71c03c9a7c84417272ba6c920de66350e8eabaea21841582b810c11f5  CET6-Study-2.2.1-android.aab
f601e538fb74def9784418c9aa5e662bc0377a6ee99077bcf06d970ab42df4ec  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、大小、SHA-256 与上述成品一致。
