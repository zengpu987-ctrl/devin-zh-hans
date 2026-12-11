#!/usr/bin/env python3
"""只在「词典类 chunk」里替换单字标签，避免误伤 type:"Action" 这类枚举。"""
import json, pathlib, re, shutil, sys, argparse
HERE = pathlib.Path(__file__).resolve().parent
BACKUP = HERE / "backup-single"
ASSETS = "Contents/Resources/app/out/vs/workbench/devin-webapp-host/assets"
PAIRISH = re.compile(r'[A-Za-z_$][\w$]*\s*:\s*[`"\x27][^`"\x27\\]{2,200}[`"\x27]')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--app", default="/Applications/Devin.app")
    ap.add_argument("--restore", action="store_true"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    assets = pathlib.Path(a.app) / ASSETS
    if a.restore:
        n=0
        if BACKUP.is_dir():
            for src in BACKUP.rglob("*.js"):
                shutil.copyfile(src, assets/src.relative_to(BACKUP)); n+=1
            shutil.rmtree(BACKUP)
        print("还原", n); return 0
    sw = HERE/"single_words.json"
    words = json.loads(sw.read_text()) if sw.exists() else {}
    V = re.compile(r'(?<=:)(["\'`])([A-Za-z][A-Za-z0-9_…\-]{1,40})\1')
    total=files=0
    for path in sorted(assets.glob("*.js")):
        t = path.read_text(encoding="utf-8", errors="surrogateescape")
        if len(PAIRISH.findall(t)) < 80:      # 词典类 chunk 才有这么高的键值密度
            continue
        hits=0
        def repl(m):
            nonlocal hits
            zh = words.get(m.group(2))
            if not zh: return m.group(0)
            hits+=1; return m.group(1)+zh+m.group(1)
        new = V.sub(repl, t)
        if hits:
            files+=1; total+=hits
            if not a.dry_run:
                dest = BACKUP/path.relative_to(assets)
                if not dest.exists():
                    dest.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(path, dest)
                path.write_text(new, encoding="utf-8", errors="surrogateescape")
            print(f"  {path.name}: {hits}")
    print(f"{'将' if a.dry_run else '已'}替换 {total} 处 / {files} 个文件")
    return 0
sys.exit(main())
