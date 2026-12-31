# 六级学习 v2.3.2

v2.3.2 是听力精听单句循环的修复版本：修复「循环某句时点击另一句切不过去」的问题，同时让单句循环两遍之间有了约 **0.5 秒**的短暂停顿。

## 本次修复

- **单句循环切换失效**：根因是精听数据里相邻字幕的时间轴首尾重叠（上一句 `e` 晚于下一句 `s`）。点击新句时当前位置同时落在上一句尾部，旧逻辑 `segAt()` 取第一个命中句，把当前句判成上一句，循环随即又把音频拉回旧句。现在：
  - `segAt()` 在重叠区间取**开始时间最晚**的那一句，点击哪句就以哪句为准；
  - 单句循环开启后**锁定当前句**，即使下一句时间轴提前开始，也不会在跨过句末前偷换循环目标；
  - `jumpSeg()` 先更新当前句高亮与索引再 seek，seek 未完成期间不参与循环/切句判断。
- **循环间隔**：单句循环两遍之间先暂停约 **0.5 秒**（`JT_LOOP_GAP = 500`）再重播，不再无缝紧接；停顿期间点击其他句会立即切换，按播放则立刻重播当前句，关闭单句循环会取消等待。
- **完整包含 v2.3.1 / v2.3.0**：生词本单词后直接显示音标与发音按钮、「释义」只展开词性释义、按套题/按题型分类默认收纳折叠与全部展开/收起、离线查词词典、生词本导出 TXT、后台下载更新与云同步。

## 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `CET6-Study-2.3.2-windows-x64-setup.exe` | NSIS 安装包，约 230 MB |
| Android 7.0+ | `CET6-Study-2.3.2-android.apk` | 已签名 Release APK，约 143 MB，侧载安装 |
| Android（Google Play） | `CET6-Study-2.3.2-android.aab` | 已签名 App Bundle，约 121 MB |
| PWA / 网页 / Mac / iPhone | `CET6-Web-PWA.zip` | 约 116 MB；解压部署到 HTTPS 静态站点 |
| 应用内更新清单 | `update.json`（必须随 Release 上传） | 包含各安装包地址、备用镜像、大小与 SHA-256 |

- [Windows 安装包（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.2/CET6-Study-2.3.2-windows-x64-setup.exe)
- [Android APK（GitHub）](https://github.com/EliasHayes/CET-6/releases/download/v2.3.2/CET6-Study-2.3.2-android.apk)
- [Windows 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.2/CET6-Study-2.3.2-windows-x64-setup.exe)
- [Android 备用镜像](https://gh-proxy.com/https://github.com/EliasHayes/CET-6/releases/download/v2.3.2/CET6-Study-2.3.2-android.apk)

## 验证

- `npm run smoke`：**273 项全部通过**，新增重叠句点击切换、重叠句循环回跳、循环回跳前 0.5 秒停顿、下一句提前开始时不偷换循环目标等回归用例。
- `npm run test:ui`：**248 项全部通过**，真实 Chrome 覆盖点击重叠句后循环目标切换、循环间隔实测约 0.5 秒、循环中点击另一句立即切换。
- Electron 实测（真实 mp3）：12 组「循环 A 句 → 切换 B 句」全部稳定循环在 B 句，停顿实测约 0.51 秒；停顿期间点击其他句立即切换并播放。
- Windows：`npm run verify:packaged` 通过；未运行真实安装器。
- Android：APK v2 签名验证通过，`versionCode 12` / `versionName 2.3.2`；AAB 由同一发布密钥构建。
- PWA：缓存版本 `cet6-pwa-v12`，压缩包内含 2.3.2 的 `update.json`。

## SHA-256

```text
c5c46d017a8b7d585a8bb84dfa224918ad40db2bc1ebe3f53b9ecda6b4ed0769  CET6-Study-2.3.2-windows-x64-setup.exe
2bc6793c5de88058c95cb6b4391f6982ab7d3f1f5a258b0219f0cbf1f076d900  CET6-Study-2.3.2-android.apk
7dc8aea5006ce7d46c40b359c911856f22acca44df0b27a9852aaae02e81fd10  CET6-Study-2.3.2-android.aab
727616f34684230f7891c0aec930dd3ed5ac98f883be5fe44a43134fc6a81cb1  CET6-Web-PWA.zip
```

`update.json` 中 Windows / Android / PWA 的地址、备用镜像、大小与 SHA-256 与上述成品一致。
