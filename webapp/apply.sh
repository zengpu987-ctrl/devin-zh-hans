#!/bin/bash
# 应用主界面中文补丁并重签（会失去官方公证；更新后需重跑）。
set -euo pipefail
APP="${1:-/Applications/Devin.app}"
HERE="$(cd "$(dirname "$0")" && pwd)"

pkill -f "Devin.app/Contents/MacOS/Devin" 2>/dev/null || true
sleep 3
echo "应用文案补丁"
python3 "$HERE/patch3.py" --app "$APP" | tail -1
python3 "$HERE/patch_single.py" --app "$APP" | tail -1
python3 "$HERE/patch2.py" --app "$APP" | tail -1
echo "重签"
"$HERE/sign.sh" "$APP"
echo "完成：用 Finder / Dock 启动（命令行 open 会被 Gatekeeper 静默拦）"
