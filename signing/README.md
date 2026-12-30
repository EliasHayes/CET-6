# Android 发布签名

本目录只在本机保存发布签名材料，已被 `.gitignore` 排除，**不要提交或发给别人**：

- `cet6-study-release.keystore`：Android 发布签名密钥。
- `keystore.properties`：Gradle 读取的密钥路径与密码。

`npm run build:android`（或 `scripts\build-android.ps1`）会自动读取 `keystore.properties` 并生成已签名的 `app-release.apk`。如果这两个文件不存在，Gradle 仍可构建，但产物是 `app-release-unsigned.apk`，不能直接安装。

## 必须备份

以后发布升级包必须使用**同一把密钥签名**，否则手机无法覆盖安装（只能卸载重装，本地学习记录也会丢失）。请立即把这两个文件备份到自己的密码管理器或加密网盘。

## 在另一台电脑/CI 签名

可用环境变量代替 `keystore.properties`：

- `CET6_KEYSTORE_PATH`：密钥文件的绝对路径（或相对 `android/` 的路径）
- `CET6_KEYSTORE_PASSWORD`
- `CET6_KEY_ALIAS`（当前为 `cet6`）
- `CET6_KEY_PASSWORD`

GitHub Actions 默认只构建未签名的 Debug APK；需要发布签名时，在仓库 Secrets 中保存密钥并把上述变量传入 Android 构建步骤。
