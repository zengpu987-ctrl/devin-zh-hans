#!/usr/bin/env python3
"""按「键 + 英文原文」精确替换 Devin 内置 Web 应用的界面文案。

比老版 patch.py 更安全：只改 `"<i18n key>":"<英文原文>"` 这种成对出现的地方，
不会误伤 type/id/枚举。需要先由 build_pairs.py 生成 pairs.json。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
BACKUP = HERE / "backup-pairs"
ASSETS = "Contents/Resources/app/out/vs/workbench/devin-webapp-host/assets"

PAIR = re.compile(r'(["\'])([A-Za-z][A-Za-z0-9_]{2,40})\1\s*:\s*(["\'])([^"\'\\]{0,300})\3')


def sanitize(zh: str) -> str:
    return (zh.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "")
              .replace('"', "”").replace("'", "’").replace("`", "`"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", default="/Applications/Devin.app")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--restore", action="store_true")
    args = ap.parse_args()

    assets = pathlib.Path(args.app) / ASSETS
    if not assets.is_dir():
        print(f"找不到 {assets}", file=sys.stderr)
        return 1

    if args.restore:
        if not BACKUP.is_dir():
            print("没有备份")
            return 0
        n = 0
        for src in BACKUP.rglob("*.js"):
            rel = src.relative_to(BACKUP)
            dst = assets / rel
            shutil.copyfile(src, dst)
            n += 1
        shutil.rmtree(BACKUP)
        print(f"已还原 {n} 个文件")
        return 0

    pairs_path = HERE / "pairs.json"
    if not pairs_path.exists():
        print("没有 pairs.json，跳过（由 build_pairs.py 生成）")
        return 0
    pairs = json.loads(pairs_path.read_text(encoding="utf-8"))
    mapping: dict[tuple[str, str], str] = {(k, en): sanitize(zh) for k, en, zh in pairs}

    total = 0
    files = 0
    for path in sorted(assets.glob("*.js")):
        text = path.read_text(encoding="utf-8", errors="surrogateescape")
        hits = 0

        def repl(m: re.Match) -> str:
            nonlocal hits
            key, value = m.group(2), m.group(4)
            zh = mapping.get((key, value))
            if zh is None:
                return m.group(0)
            hits += 1
            return f"{m.group(1)}{key}{m.group(1)}:{m.group(3)}{zh}{m.group(3)}"

        new = PAIR.sub(repl, text)
        if hits:
            files += 1
            total += hits
            if not args.dry_run:
                rel = path.relative_to(assets)
                dest = BACKUP / rel
                if not dest.exists():
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, dest)
                with path.open("w", encoding="utf-8", errors="surrogateescape") as fh:
                    fh.write(new)
            print(f"  {path.name}: {hits}")

    print(f"\n{'将' if args.dry_run else '已'}替换 {total} 处 / {files} 个文件")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
