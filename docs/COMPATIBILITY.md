# 版本适配说明

## 已验证矩阵

| Devin | 内核 | 语言包 | 主界面补丁 | 备注 |
|---|---|---|---|---|
| 3.17.16 | 1.141.2 | ✅ 99.3% | ✅ 30,000+ 处 | 当前基线 |
| 3.14.30825 | 1.141.x | ✅ | 未验证 | 仅语言包层实测 |

## 判断一个版本能不能用

```sh
# 1) 内核版本
python3 -c "import json;print(json.load(open('/Applications/Devin.app/Contents/Resources/app/product.json'))['version'])"

# 2) 语言包是否被接受（看是否有「添加语言包」日志）
grep -rh "language pack" "$HOME/Library/Application Support/Devin/logs" 2>/dev/null | tail -3

# 3) 主界面补丁是否命中（试运行，不改文件）
cd webapp && python3 patch3.py --dry-run | tail -1
```

- 内核 ≥ 1.131：语言包可用（`engines` 为 `^1.131.0`）。
- `patch3.py --dry-run` 能报出上千处替换：说明词典与结构匹配，可以打。
- 若替换数骤降到个位数，说明该版本换了 i18n 结构，需要按下面流程重建词典。

## 新版本重建词典

```sh
export DEEPSEEK_API_KEY=sk-...
# 1) 找出新版本的语言 chunk（de/es/pt 与英文词典）
ls /Applications/Devin.app/Contents/Resources/app/out/vs/workbench/devin-webapp-host/assets | grep -E '^chunk-(de|es|pt)-'
# 2) 更新 translations/webapp_en.json（从英文词典里取共有的键）
# 3) 翻译：cd translations && python3 translate.py
# 4) 重建语言包并重打补丁
```

## 已知不稳定点

- Devin 自动更新会覆盖补丁；`tools/install-agent.sh` 可自动恢复。
- 重签后 `spctl` 判 rejected，首次启动可能需要在「系统设置 → 隐私与安全性」放行。
- 服务端下发的公告/推广文案不在客户端，无法汉化。
