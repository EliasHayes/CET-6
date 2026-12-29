#!/bin/bash
# 六级精听台 macOS 启动脚本：优先用 Chrome / Edge 的 --app 模式开无地址栏窗口，
# 没有就退回默认浏览器打开 index.html。
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
APP_ROOT="$(cd "$HERE/../.." && pwd)"
WWW="$APP_ROOT/Contents/Resources/www"
IDX="$WWW/index.html"

if [ ! -f "$IDX" ]; then
  osascript -e 'display alert "找不到 index.html，应用包可能不完整，请重新解压。" as critical' >/dev/null 2>&1 || true
  exit 1
fi

URL="file://$IDX"
URL="${URL// /%20}"
PROFILE="$HOME/Library/Application Support/CET6-Listening"

open_app_mode() {
  local app="$1"
  if [ -d "$app" ]; then
    open -na "$app" --args --app="$URL" --user-data-dir="$PROFILE/chrome" >/dev/null 2>&1
    return 0
  fi
  return 1
}

if open_app_mode "/Applications/Google Chrome.app"; then exit 0; fi
if open_app_mode "/Applications/Microsoft Edge.app"; then exit 0; fi
if [ -d "$HOME/Applications/Google Chrome.app" ]; then
  open -na "$HOME/Applications/Google Chrome.app" --args --app="$URL" --user-data-dir="$PROFILE/chrome" >/dev/null 2>&1
  exit 0
fi

# 没装 Chrome / Edge：用系统默认浏览器打开（窗口会带浏览器界面，但功能一致）
open "$IDX"
