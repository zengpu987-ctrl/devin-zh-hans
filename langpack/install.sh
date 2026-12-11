#!/bin/bash
# 安装 Devin 汉化包到当前用户的扩展目录（不改动 Devin.app 本体，签名不受影响）。
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
DATA="${DEVIN_DATA_DIR:-$HOME/.devin}"
NAME="devin-zh-hans-1.0.0"
DEST="$DATA/extensions/$NAME"

if [ ! -d "$HERE/dist/extension" ]; then
  echo "dist/extension 不存在，请先运行：python3 build.py" >&2
  exit 1
fi

mkdir -p "$DATA/extensions"
rm -rf "$DEST"
cp -R "$HERE/dist/extension" "$DEST"

# argv.json 允许 // 注释，这里用正则只改 locale 一行，其余原样保留
ARGV="$DATA/argv.json"
python3 - "$ARGV" <<'PY'
import re, sys, pathlib
path = pathlib.Path(sys.argv[1])
text = path.read_text(encoding='utf-8') if path.exists() else '{\n}\n'
if re.search(r'"locale"\s*:', text):
    text = re.sub(r'"locale"\s*:\s*"[^"]*"', '"locale": "zh-cn"', text, count=1)
else:
    text = re.sub(r'(\{)\s*\n?', r'\1\n\t"locale": "zh-cn",\n', text, count=1)
path.write_text(text, encoding='utf-8')
print(f'argv.json locale -> zh-cn: {path}')
PY

echo "已安装：$DEST"
echo "重启 Devin 后界面即为简体中文。卸载：./uninstall.sh"
