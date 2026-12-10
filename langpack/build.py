#!/usr/bin/env python3
"""Build the Devin 汉化包: 官方简体中文语言包 + 本项目的增补翻译。

产出 dist/extension/，可直接放进 <dataFolder>/extensions/ 作为语言包扩展。
用法：python3 build.py [--app /Applications/Devin.app]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SUPPLEMENT = ROOT / "supplement"
VENDOR = ROOT / "vendor"
DIST = ROOT / "dist" / "extension"
VERSION = "1.0.0"
ENGINES = "^1.131.0"


def load_json(path: pathlib.Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", default="/Applications/Devin.app")
    args = ap.parse_args()

    app = pathlib.Path(args.app) / "Contents" / "Resources" / "app"
    keys_path = app / "out" / "nls.keys.json"
    messages_path = app / "out" / "nls.messages.json"
    if not keys_path.is_file() or not messages_path.is_file():
        print(f"找不到 nls 目录：{app}/out", file=sys.stderr)
        return 1

    keys = load_json(keys_path)
    messages = load_json(messages_path)
    official = load_json(VENDOR / "official-zh-hans-1.131.i18n.json")
    contents = dict(official.get("contents", official))

    # 1) 模块级增补（菜单、聊天工具动作）
    for path in sorted(SUPPLEMENT.glob("*.json")):
        if path.name == "common.json":
            continue
        payload = load_json(path)
        for module, entries in payload.items():
            contents.setdefault(module, {}).update(entries)

    # 2) 通用词典：按英文原文精确匹配，补到任何仍缺翻译的键上
    common = load_json(SUPPLEMENT / "common.json")
    index = 0
    filled_by_common = 0
    total = 0
    covered = 0
    for module, module_keys in keys:
        table = contents.setdefault(module, {})
        for key in module_keys:
            english = messages[index]
            index += 1
            total += 1
            if key in table:
                covered += 1
                continue
            replacement = common.get(english)
            if replacement is not None:
                table[key] = replacement
                covered += 1
                filled_by_common += 1

    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "translations").mkdir(exist_ok=True)
    with (DIST / "translations" / "main.i18n.json").open("w", encoding="utf-8") as fh:
        json.dump({"version": "1.0.0", "contents": contents}, fh, ensure_ascii=False)

    manifest = {
        "name": "devin-zh-hans",
        "displayName": "Devin 简体中文汉化包",
        "description": "Devin 界面简体中文：官方 VS Code 简体中文语言包 + 本项目对 Devin 专属界面的增补翻译。",
        "version": VERSION,
        "publisher": "local",
        "license": "SEE LICENSE IN LICENSE.md",
        "engines": {"vscode": ENGINES},
        "categories": ["Language Packs"],
        "contributes": {
            "localizations": [
                {
                    "languageId": "zh-cn",
                    "languageName": "Chinese Simplified",
                    "localizedLanguageName": "中文（简体）",
                    "translations": [{"id": "vscode", "path": "./translations/main.i18n.json"}],
                }
            ]
        },
    }
    (DIST / "package.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copyfile(VENDOR / "LICENSE-MS-localization-packs.md", DIST / "LICENSE.md")

    print(f"模块：{len(keys)}，字符串：{total}")
    print(f"已翻译：{covered} ({covered / total * 100:.1f}%)，其中通用词典补 {filled_by_common} 条")
    print(f"产物：{DIST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
