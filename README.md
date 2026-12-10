# Devin 中文汉化包

把 macOS 版 Devin（Cognition 出品，VS Code 内核的桌面应用）界面变成简体中文。

两层实现，可分别安装：

| 层 | 作用 | 安全性 |
|---|---|---|
| **语言包**（`langpack/`） | VS Code 外壳：菜单、设置、命令面板、快捷键页 | 安全，装在用户扩展目录，不改 App，卸载即还原 |
| **主界面补丁**（`webapp/`） | Devin 自己的会话界面（内置 Web 应用） | 需改包体并重签，会失去官方公证；更新后要重打 |

## 适配版本

| Devin 版本 | 内置内核 | 状态 | 验证内容 |
|---|---|---|---|
| **3.17.16** | VS Code 1.141.2 | ✅ 完整验证 | 语言包覆盖 99.3%（27,423 / 27,628 条）；主界面 30,000+ 处替换，实测导航/提示/空态均为中文 |
| 3.14.30825 | VS Code 1.141.x | ⚠️ 部分验证 | 仅验证语言包层（菜单中文）；主界面补丁未在该版本实测 |
| 其他 1.13x–1.14x | VS Code ≥1.131 | ❓ 未验证 | 语言包 `engines: ^1.131.0` 理论兼容；主界面补丁按值替换、不依赖文件名，通常可用但请自行验证 |

语言包基于微软官方 VS Code 简体中文语言包 **1.131**（MIT），并为 Devin 专有模块补译。

> 版本更新后语言包通常继续有效；主界面若出现未翻译的新文案，按「更新词典」一节重跑即可。

## 快速开始

### 1) 语言包（安全，建议先装）

```sh
cd langpack
python3 build.py        # 合并官方包 + 增补翻译，产出 dist/extension
./install.sh            # 装入 ~/.devin/extensions 并设置 locale=zh-cn
# 重启 Devin
```

卸载：`./uninstall.sh`

### 2) 主界面补丁（会失去公证）

> 前提：已确认自己接受「App 签名被替换、首次启动可能需在系统设置里放行」的代价。

```sh
cd webapp
./apply.sh              # 默认 /Applications/Devin.app，可传路径
```

完成后用 Finder / Dock 启动（**不要**从命令行 `open`，会被 Gatekeeper 静默拦）。

还原：`python3 patch3.py --restore`，然后重签一次（`./sign.sh`）。

### 3) 稳定性看门狗（可选）

```sh
./tools/install-agent.sh
```

每 10 分钟检查一次：签名是否仍是改过的状态、版本是否变化、抽查文案是否仍为中文；
需要时自动重打补丁并重签，语言包缺失也会自动重装。日志在
`~/Library/Logs/devin-zh-stabilize.log`。

建议同时把自动更新关掉（设置里 `"update.mode": "none"`），避免更新覆盖补丁。

## 覆盖范围

**已中文**：侧边栏（会话 / 新会话 / 最近）、智能体、设置页、命令面板、快捷键页、
各类提示与空态、按钮与菜单。

**保留英文**（刻意）：

- 品牌与产品名：Devin、Code、SWE 2.x、Ubuntu
- 技术缩写：MCP、API、URL、Slack、Jira
- 服务端下发的公告/推广卡片：这些文案来自 API，不在客户端包体里，改客户端无效

## 目录结构

```
langpack/        语言包构建与安装
  build.py       合并官方包 + supplement/ 增补
  supplement/    菜单、工具动作、通用词、机翻补充
webapp/          主界面补丁
  patch3.py      按英文原文替换（主）
  patch2.py      按「键+值」补漏（单字标签）
  pairs.json     patch2 的键值对数据
  apply.sh       一键打补丁 + 重签
  sign.sh        只重签
translations/    机翻数据与管线
  dict.zh.json   23,681 条英文→中文缓存
  translate.py   批量翻译（需 DEEPSEEK_API_KEY）
tools/           稳定性看门狗
docs/            版本适配与原理说明
```

## 更新词典（版本升级后补新文案）

```sh
export DEEPSEEK_API_KEY=sk-...
cd translations
python3 translate.py     # 只翻新增/未译的串，带缓存与断点续跑
cd ../langpack && python3 build.py && ./install.sh
cd ../webapp && ./apply.sh
```

## 原理

1. 语言包走 VS Code 的 i18n：`contributes.localizations` + 每模块键值表，
   通过 `~/.devin/argv.json` 的 `locale` 生效。
2. 主界面是 Devin 内置的 Web 应用（React），其文案是编译进包体的 i18n 词典；
   补丁只替换「值位置」，再对整包重签。修改包体会使 Apple 公证封印失效，
   因此必须重签且 App 会变为未公证状态。

## 免责声明

- 本项目只包含**翻译数据与脚本**，不包含 Devin 本体，也不绕过任何授权/账号逻辑。
- 修改包体、重签会让 App 脱离 Apple 公证，存在启动被拦、自动更新失败等风险，请自行评估。
- 本项目与 Cognition 无关，使用需遵守 Devin 的许可协议。

## 许可

本项目代码与翻译数据：MIT（见 `LICENSE`）。
`langpack/vendor/` 下的官方简体中文语言包来自 Microsoft，遵循其 MIT 许可
（见 `langpack/vendor/LICENSE-MS-localization-packs.md`）。

## 覆盖边界（细化版结论）

实测过的界面：侧边栏、设置全部子栏目（个人资料/外观/通知/连接/分析等）、
主界面导航与空态、命令面板、快捷键页、emoji 分类、表单校验提示。

仍为英文的只有三类：

1. **品牌/产品名**：Devin、Code、SWE 2.x、Ubuntu、Slack、Jira、MCP 等
2. **用户数据**：用户名、邮箱、用户 ID、仓库名
3. **服务端下发内容**：公告/推广卡片（来自 API，不在包体里）

> 踩坑记录：把「所有单字」无差别替换会让内置 Web 应用加载失败（窗口空白）。
> 因此单字只走 `webapp/single_words.json` 的白名单（35 个明确 UI 标签），
> 词典替换只处理「多词」与白名单词。改这条规则前请先 `--dry-run` 并实测。
