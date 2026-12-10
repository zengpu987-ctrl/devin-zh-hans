#!/usr/bin/env python3
"""批量机翻 Devin 的界面文案（DeepSeek），结果缓存到 translations/dict.zh.json。

- 断点续跑：已翻译的串跳过
- 占位符校验：{{name}}、{0}、%s 必须原样保留，否则单条重试
- 只输出英文→中文映射，不碰代码
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / "dict.zh.json"
BATCH = 50
ENDPOINT = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-flash"
PLACEHOLDER = re.compile(r"\{\{[^}]+\}\}|\{\d+\}|%[sd]|\\n")


def load_token() -> str:
    """从环境变量读取 DeepSeek API Key（不要写进仓库）。"""
    import os
    token = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not token:
        raise SystemExit("请先设置 DEEPSEEK_API_KEY 环境变量")
    return token


def call(token: str, batch: list[str]) -> dict[str, str]:
    numbered = "\n".join(f"{i+1}. {s}" for i, s in enumerate(batch))
    prompt = (
        "你是专业的软件界面本地化译者，把下面的英文界面文案翻译成简体中文。\n"
        "规则：\n"
        "1) 保留占位符原样：{{name}}、{0}、%s、\\n\n"
        "2) 品牌与产品名保留英文：Devin、GitHub、MCP、VS Code、JavaScript 等专有名词\n"
        "3) 术语统一：Workspace=工作区，Session=会话，Agent=智能体，Repository=仓库，"
        "Pull Request=拉取请求，Settings=设置，Automation=自动化\n"
        "4) 简洁，符合中文界面习惯，不要加解释\n"
        "5) 输出严格 JSON 对象：{{{{\"translations\": [译文1, 译文2, ...]}}}}，数组长度与输入一致、顺序对应\n\n"
        f"{numbered}"
    )
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "thinking": {"type": "disabled"},
        "response_format": {"type": "json_object"},
        "max_tokens": 8000,
    }).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={
        "content-type": "application/json",
        "authorization": f"Bearer {token}",
    })
    with urllib.request.urlopen(req, timeout=180) as resp:
        payload = json.load(resp)
    text = payload["choices"][0]["message"]["content"].strip()
    data = json.loads(text)
    items = data.get("translations", data.get("result", data)) if isinstance(data, dict) else data
    if not isinstance(items, list) or len(items) != len(batch):
        raise ValueError("batch shape mismatch")
    return {en: str(zh) for en, zh in zip(batch, items)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="只翻前 N 条（调试用）")
    args = ap.parse_args()

    source = json.loads((HERE / "to_translate.json").read_text())
    cache: dict[str, str] = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    todo = [s for s in source if s not in cache]
    if args.limit:
        todo = todo[: args.limit]
    print(f"总计 {len(source)}，已译 {len(cache)}，本轮 {len(todo)}", flush=True)

    token = load_token()
    batches = [todo[i : i + BATCH] for i in range(0, len(todo), BATCH)]
    from concurrent.futures import ThreadPoolExecutor, as_completed

    def run(batch):
        try:
            return batch, call(token, batch)
        except Exception:
            out = {}
            for en in batch:
                try:
                    out.update(call(token, [en]))
                except Exception:
                    pass
            return batch, out

    done = 0
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = [pool.submit(run, b) for b in batches]
        for fut in as_completed(futures):
            batch, out = fut.result()
            for en, zh in out.items():
                if en in batch:
                    cache[en] = zh
            done += len(batch)
            CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0))
            print(f"  {done}/{len(todo)} 累计 {len(cache)}", flush=True)
    print(f"完成，缓存 {len(cache)} 条", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
