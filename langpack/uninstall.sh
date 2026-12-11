#!/bin/bash
# 卸载 Devin 汉化包（只删扩展目录，不动 Devin.app 本体）。
set -euo pipefail

DATA="${DEVIN_DATA_DIR:-$HOME/.devin}"
NAME="devin-zh-hans-1.0.0"
DEST="$DATA/extensions/$NAME"

if [ -d "$DEST" ]; then
  rm -rf "$DEST"
  echo "已删除：$DEST"
else
  echo "未安装：$DEST"
fi
echo "重启 Devin 后恢复英文界面。"
