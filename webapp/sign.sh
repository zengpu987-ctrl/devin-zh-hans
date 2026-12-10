#!/bin/bash
set -euo pipefail
APP="${1:-/Applications/Devin.app}"
ENT="$(cd "$(dirname "$0")" && pwd)/entitlements.plist"
find "$APP" -type f -print0 2>/dev/null | while IFS= read -r -d '' f; do
  file -b "$f" 2>/dev/null | grep -q "Mach-O" && codesign --force --sign - --entitlements "$ENT" "$f" >/dev/null 2>&1 || true
done
find "$APP/Contents" \( -name "*.framework" -o -name "*.app" -o -name "*.xpc" -o -name "*.appex" \) -print0 2>/dev/null | while IFS= read -r -d '' b; do
  codesign --force --sign - --entitlements "$ENT" "$b" >/dev/null 2>&1 || true
done
codesign --force --sign - --entitlements "$ENT" "$APP" 2>&1 | tail -1
codesign --verify --deep "$APP" >/dev/null 2>&1 && echo "签名 OK" || echo "签名失败"
xattr -cr "$APP" 2>/dev/null || true
