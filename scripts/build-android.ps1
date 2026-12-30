#requires -Version 5.1
<#
  一键同步网页资源并构建 Android 安装包。
  用法：
    powershell -ExecutionPolicy Bypass -File scripts\build-android.ps1
    powershell -ExecutionPolicy Bypass -File scripts\build-android.ps1 -DebugBuild

  默认构建已签名 Release APK，签名读取 signing\keystore.properties 或 CET6_* 环境变量。
  如果签名配置不存在，Gradle 会输出 app-release-unsigned.apk。
#>
param(
  [switch]$DebugBuild
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$toolchain = Join-Path $HOME '.cet6-toolchain'

if (-not $env:JAVA_HOME) {
  $candidate = Join-Path $toolchain 'jdk-21'
  if (Test-Path (Join-Path $candidate 'bin\java.exe')) { $env:JAVA_HOME = $candidate }
}
if (-not $env:ANDROID_HOME) {
  $candidate = Join-Path $toolchain 'android-sdk'
  if (Test-Path $candidate) { $env:ANDROID_HOME = $candidate; $env:ANDROID_SDK_ROOT = $candidate }
}
if (-not $env:GRADLE_USER_HOME) {
  $candidate = Join-Path $toolchain 'gradle-home'
  if (Test-Path $candidate) { $env:GRADLE_USER_HOME = $candidate }
}
if (-not $env:JAVA_HOME -or -not (Test-Path (Join-Path $env:JAVA_HOME 'bin\java.exe'))) {
  throw '未找到 JDK 21。请设置 JAVA_HOME，或安装到 %USERPROFILE%\.cet6-toolchain\jdk-21。'
}
if (-not $env:ANDROID_HOME -or -not (Test-Path (Join-Path $env:ANDROID_HOME 'platforms\android-36'))) {
  throw '未找到 Android SDK（需 platforms;android-36）。请设置 ANDROID_HOME 并用 sdkmanager 安装。'
}

Push-Location $root
try {
  if (Get-Command npx -ErrorAction SilentlyContinue) {
    $env:CI = '1'
    & npx cap sync android
    if ($LASTEXITCODE -ne 0) { throw 'npx cap sync android 失败' }
  } else {
    Write-Warning '未找到 npx，跳过 cap sync。请确认已把最新网页资源复制到 Android 工程。'
  }

  Push-Location (Join-Path $root 'android')
  try {
    $localGradle = Join-Path $toolchain 'gradle-8.14.3\bin\gradle.bat'
    $task = if ($DebugBuild) { 'assembleDebug' } else { 'assembleRelease' }
    if (Test-Path $localGradle) {
      & $localGradle $task --console=plain --no-daemon
    } else {
      & .\gradlew.bat $task --console=plain --no-daemon
    }
    if ($LASTEXITCODE -ne 0) { throw "Gradle $task 失败" }
  } finally {
    Pop-Location
  }

  $variant = if ($DebugBuild) { 'debug' } else { 'release' }
  $apkDir = Join-Path $root "android\app\build\outputs\apk\$variant"
  $apk = Get-ChildItem $apkDir -Filter '*.apk' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
  if ($apk) { Write-Host "APK: $($apk.FullName) ($([math]::Round($apk.Length / 1MB, 1)) MB)" }
} finally {
  Pop-Location
}
