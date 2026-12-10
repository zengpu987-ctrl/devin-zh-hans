#!/bin/bash
# Devin 中文稳定性看门狗：更新/回滚后自动重打补丁并重签。
# 由 LaunchAgent com.local.devin-zh.stabilize 定期触发；也可手动运行。
set -uo pipefail

APP="${DEVIN_APP:-/Applications/Devin.app}"
PROJ="${DEVIN_ZH_PROJECT:-$(cd "$(dirname "$0")/.." && pwd)}"
LOG="$HOME/Library/Logs/devin-zh-stabilize.log"
PATCH="$PROJ/webapp"
LOCK="/tmp/devin-zh-stabilize.lock"

log() { printf '%s %s\n' "$(date '+%F %T')" "$*" >> "$LOG"; }

# 单实例锁，避免并发
if ! mkdir "$LOCK" 2>/dev/null; then
  exit 0
fi
trap 'rmdir "$LOCK" 2>/dev/null' EXIT

[ -d "$APP" ] || { log "App 不存在，跳过"; exit 0; }

VERSION=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$APP/Contents/Info.plist" 2>/dev/null || echo "?")
HASH_FILE="$PROJ/.patched-version"
LAST=$(cat "$HASH_FILE" 2>/dev/null || echo "")

# 1) 语言包缺失就补装（扩展是用户级，更新不会删，但可能被手动移除）
if [ ! -d "$HOME/.devin/extensions/devin-zh-hans-1.0.0" ]; then
  log "语言包缺失，重装"
  (cd "$PROJ/langpack" && ./install.sh >>"$LOG" 2>&1) || log "语言包安装失败"
fi

# 2) 判断是否需要重打：签名是否为我们改过的 ad-hoc，以及版本是否变化
SIG=$(codesign -dv --verbose=2 "$APP" 2>&1 | grep -E "Signature=" | head -1 || true)
NEED=0
case "$SIG" in
  *adhoc*) : ;;
  *) NEED=1 ;;
esac
if [ "$LAST" != "$VERSION" ]; then
  NEED=1
fi
if [ "$NEED" = "0" ]; then
  # 版本与签名都对，再抽查一条文案是否仍是中文
  if ! grep -q '会话' "$APP/Contents/Resources/app/out/vs/workbench/devin-webapp-host/assets/chunk-entry-host-standalone"*.js 2>/dev/null; then
    NEED=1
  fi
fi

if [ "$NEED" = "0" ]; then
  log "版本 ${VERSION} 已是最新中文状态，无需处理"
  exit 0
fi

log "检测到需要重打：版本 ${VERSION}，签名 ${SIG:-unknown}"

# 3) 打补丁（值替换，不依赖具体 chunk 名，更新后仍可用）
if [ -x "$PATCH/patch3.py" ]; then
  (cd "$PATCH" && python3 patch3.py --app "$APP" >>"$LOG" 2>&1) || log "patch3 失败"
fi

# 4) 重签（改过包体后必须，否则 App 起不来）
if [ -x "$PATCH/sign.sh" ]; then
  (cd "$PATCH" && ./sign.sh "$APP" >>"$LOG" 2>&1) || log "重签失败"
fi

echo "$VERSION" > "$HASH_FILE"
log "重打完成：版本 ${VERSION}（如 App 正在运行，重启后生效）"
