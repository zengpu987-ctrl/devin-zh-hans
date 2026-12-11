#!/usr/bin/env python3
"""全局中文补丁：按英文原文替换所有 chunk 里的界面值。

安全阀：
- 只替换「值位置」`:"English"`（排除 `"English":` 键位置）
- 只放行像文案的串：含空格，或属于单行 UI 词白名单
- 跳过含反斜杠/占位转义的串，避免破坏字面量
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
BACKUP = HERE / "backup-global"
ASSETS = "Contents/Resources/app/out/vs/workbench/devin-webapp-host/assets"

SINGLE = {
    "Sessions", "Settings", "Agents", "Automations", "Knowledge", "Recent", "Workspace",
    "Workspaces", "Projects", "Files", "Terminal", "Browser", "Changes", "Diff", "Commits",
    "Branches", "Repositories", "Account", "Billing", "Usage", "Members", "Invite", "Upgrade",
    "Plan", "Details", "Overview", "Activity", "Search", "Filter", "Filters", "New", "Create",
    "Cancel", "Save", "Delete", "Rename", "Share", "Copy", "Open", "Close", "Back", "Next",
    "Done", "Loading", "Error", "Retry", "Archived", "Archive", "Unarchive", "All", "Team",
    "Connected", "Connect", "Disconnect", "Enabled", "Disabled", "On", "Off", "Yes", "No",
    "Apply", "Discard", "Reset", "Refresh", "Reload", "Notifications", "Status", "Name",
    "Description", "Documentation", "Support", "Learn", "more", "Cloud", "Local", "Normal",
    "Agent", "Models", "Model", "Sign", "in", "out", "Log", "Continue", "Stop", "Start",
}


def sanitize(zh: str) -> str:
    return (zh.replace("\\", "\\\\").replace("\n", "\\n").replace("\r", "")
              .replace('"', "”").replace("'", "’"))


KEEP_ENGLISH = {
    # 品牌 / 产品
    "Devin", "Windsurf", "Codeium", "Cognition", "Anthropic", "Claude", "OpenAI",
    "GitHub", "Git", "GitLab", "Slack", "Jira", "Linear", "Notion", "Sentry",
    "Microsoft Teams", "Google", "AWS", "Azure", "GCP", "Docker", "Kubernetes",
    # 技术名词 / 缩写
    "ACU", "ACUs", "MCP", "URL", "URI", "API", "SDK", "CLI", "IDE", "JSON", "YAML",
    "HTTP", "HTTPS", "SSE", "SQL", "SSH", "PR", "CI", "CD", "npm", "pnpm", "Node",
    "React", "Webhook", "Webhooks", "OAuth", "SSO", "SAML", "RBAC", "CPU", "GPU",
    "VS Code", "Copilot", "Linux", "macOS", "Windows", "Ubuntu", "Dockerfile",
    "Code", "Home", "Local", "Cloud", "SWE",
}


def usable(en: str, zh: str) -> bool:
    if not zh or not en:
        return False
    if "\\" in en or "\\" in zh:
        return False
    if len(en) > 200:
        return False
    if en.startswith("{{"):
        return False
    if en in KEEP_ENGLISH:
        return False
    if " " in en:
        return True
    # 全大写缩写、版本号样式保持英文
    import re as _re
    if _re.fullmatch(r"[A-Z0-9_.\-]{1,10}", en):
        return False
    return en in SINGLE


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
            shutil.copyfile(src, assets / src.relative_to(BACKUP))
            n += 1
        shutil.rmtree(BACKUP)
        print(f"已还原 {n} 个文件")
        return 0

    cache_path = ROOT / "translations" / "dict.zh.json"
    if not cache_path.exists():
        print("本机还没有词典：先运行 translations/translate.py 生成（需 DEEPSEEK_API_KEY）", file=sys.stderr)
        return 1
    cache = json.loads(cache_path.read_text())
    pairs = [(en, sanitize(zh)) for en, zh in cache.items() if usable(en, zh)]
    # 长的先替换，避免短串先命中把长串切开
    pairs.sort(key=lambda p: -len(p[0]))

    cache_map = dict(pairs)
    VALUE = re.compile(r'(?<=:)(["\'`])([^"\'`\\]{1,200})\1')

    total = files = 0
    for path in sorted(assets.glob("*.js")):
        text = path.read_text(encoding="utf-8", errors="surrogateescape")
        hits = 0

        def repl(m: re.Match) -> str:
            nonlocal hits
            zh = cache_map.get(m.group(2))
            if zh is None:
                return m.group(0)
            hits += 1
            return m.group(1) + zh + m.group(1)

        new_text = VALUE.sub(repl, text)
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
                    fh.write(new_text)
            print(f"  {path.name}: {hits}")
    print(f"\n{'将' if args.dry_run else '已'}替换 {total} 处 / {files} 个文件")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
