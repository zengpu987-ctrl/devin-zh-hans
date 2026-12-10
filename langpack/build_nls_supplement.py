#!/usr/bin/env python3
"""把机翻结果补进 VS Code 语言包：只填官方包没覆盖的 nls 键。"""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
app = pathlib.Path("/Applications/Devin.app/Contents/Resources/app")
keys = json.load(open(app / "out/nls.keys.json"))
msgs = json.load(open(app / "out/nls.messages.json"))
official = json.load(open(HERE / "vendor" / "official-zh-hans-1.131.i18n.json"))
contents = official.get("contents", official)
cache = json.load(open(ROOT / "translations" / "dict.zh.json"))

out, i, filled, missing = {}, 0, 0, 0
for mod, ks in keys:
    tr = contents.get(mod, {})
    for k in ks:
        en = msgs[i]; i += 1
        if k in tr:
            continue
        zh = cache.get(en)
        if not zh:
            missing += 1
            continue
        out.setdefault(mod, {})[k] = zh
        filled += 1
(HERE / "supplement" / "machine.zh.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
print(f"补 {filled} 条，缺 {missing} 条，覆盖 {len(out)} 个模块")
