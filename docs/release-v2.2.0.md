# 六级学习 v2.2.0

v2.2.0 新增 **坚果云 / WebDAV 自动同步**：Windows 与 Android 各自配置一次坚果云邮箱、应用密码和云端文件路径后，学习记录会在启动时与保存后自动合并，不再需要手动导出/导入。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.2.0-windows-x64-setup.exe` | NSIS 安装包，约 229 MB |
| Android 7.0+ | `CET6-Study-2.2.0-android.apk` | 已签名 Release APK，约 142 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.2.0-android.aab` | 已签名 App Bundle，约 119 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 115 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新/云同步清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、大小与 SHA-256 |

> 从 v2.1.0 起已支持应用内「检查更新」，v2.2.0 起再新增「云同步」。仍在用 v2.0.x 的旧版需手动安装一次新版才能使用这些功能。

## 坚果云同步怎么用

1. 登录坚果云网页端，进入 **账户信息 → 安全选项 → 第三方应用管理 → 添加应用密码**，生成并复制应用密码（不是登录密码）。
2. Windows 左侧栏底部点「☁ 云同步」；Android 底部「更多 → 云同步」。
3. 填写相同配置：
   - WebDAV 地址：`https://dav.jianguoyun.com/dav/`（默认已填）
   - 账号：坚果云注册邮箱
   - 应用密码：第 1 步生成的应用密码
   - 云端同步文件：`CET6-Study/sync.json`（默认；两台设备保持一致）
4. 点「测试连接」→「立即同步」。之后两端会在启动时与保存记录后自动同步；也可以在对话框中点「立即同步」。

### 合并规则

- 练习记录、模考报告：按记录 ID 去重；
- 错题：按「试卷 + 模块 + 题号」保留较新一条；
- 生词本：按单词去重，任一设备已掌握则保留已掌握；
- 划线与荧光笔：按标注 ID 合并；
- 精听进度：取较大值；
- 自评：本机已有的保留，缺失的从云端补全；
- 正在进行的整卷模拟（`exam.active`）只保留本机进度，不参与同步。

注意：坚果云账号与应用密码只保存在本机（`cet6.sync.v1`），不会写入同步文件；PWA 浏览器可能受跨域限制，建议在 Windows / Android 客户端使用云同步。

## 其他更新

- 保留 v2.1.0 的应用内「检查更新」（Windows 静默安装并重启、Android 交给系统安装器、PWA 刷新缓存）以及 v2.0.2 的精听本套导航修复、v2.0.1 的交互 / 标注修复。
- 版本升级：Android `versionCode 6` / `versionName 2.2.0`；iOS `CURRENT_PROJECT_VERSION 6` / `MARKETING_VERSION 2.2.0`；PWA 缓存 `cet6-pwa-v6`。

## 验证结果

- `npm run smoke`：全部通过。
- `npm run test:ui`：**180 项全部通过**，包括：
  - 桌面 / 手机 / 320px 布局、套卷确认框、翻译与精听划词、应用内更新、确认框与进度；
  - WebDAV 云同步：默认坚果云配置、错误密码提示、测试连接、首次上传、跨设备记录合并（练习 / 错题 / 自评 / 生词 / 标注 / 精听进度 / 模考报告）、合并写回云端、保存后防抖自动上传；
  - Electron 主进程通过本地模拟 WebDAV 实测 PUT / GET / 401；拒绝非本机 HTTP 地址；打包版与安装版均暴露 `CET6_SYNC` API。
- v2.2.0 Windows 安装包静默安装、安装后验证、静默卸载全部通过；Android APK 已签名（versionCode 6 / versionName 2.2.0）。

## 已知限制

- macOS 仍不提供预打包 DMG / iOS 不提供签名 IPA；Mac 可用 PWA 或 `npm run build:mac`，iOS 可用 PWA 或在 Mac + Xcode 构建。
- Windows 安装包未做商业代码签名；Android 为侧载签名，未上架 Google Play。
- 应用内更新与云同步需要设备能访问 GitHub / 坚果云；网络不可用时不影响离线学习，但不会同步。

## 校验值（SHA-256）

```text
7452f04c57b65fb06365523716e9ca49fb616c34d4ab24bb5ff1e25108826c81  CET6-Study-2.2.0-windows-x64-setup.exe
61654e9ac95410d696ee297eedb6bffa11dae6d89c864144ef1f6b2357c8fd44  CET6-Study-2.2.0-android.apk
51fe70a246dc8f6addebdd66477d444b2aa4c271697f81aab8d0e2ff51603b15  CET6-Study-2.2.0-android.aab
846941eb87dbc06c3dbbe7113d1d024341e5b27e3ed4e0c0d3dba2a19135387e  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、大小、SHA-256 应与上述成品一致。完整构建说明见 [README](../README.md) 与 [跨平台构建与发布](跨平台构建与发布.md)。
