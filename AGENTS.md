# 本项目须知（每个新会话先看这几条）

这个工作区是「GitHub 中文发现器」网站 + 两个小红书小工具。**新会话开场不要直接动手，按顺序读两份文档**：

1. `当前进行中.md` —— 当前状态、下一步、已经定论别再重查的坑（**先读这份**）
2. `DSH交接手册.md` —— 文件职责、收录 SOP、发版流程、历史血泪坑（按需查节）

数据明细在 `content/小红书数据记录.md`、`content/网站数据记录.md`；版本历史在 `README.md` 的「版本历史」。

## 硬约束（手册里有详述，这里只列最容易踩的）

- **git 走直连，仓库里不写 `http.proxy`**：加速器开 → `git -c http.proxy=http://127.0.0.1:7897 push origin main`；关 → `git -c http.proxy= push origin main`。push 前先 `git -c http.proxy= pull --rebase origin main`（仓库有每日定时提交，本地会落后）。
- **Python 命令前加 `$env:PYTHONIOENCODING="utf-8"`**，否则中文输出乱码 / 报错。
- **小工具与网站口径故意不同**：网站 `ai/` 97 条带 DSH 专区卡片；小红书小工具 94 条、**不带卡片**（带了会被平台驳回，已实测两次）。改 `ai.json` 后两边分别重跑：`python build_ai.py`（根目录，重建 `ai/` 页）+ `python scripts/build_minitool.py --app finder`（在 `scripts/`，出 zip）。
- **小工具上传只能人工**，构建脚本只出 zip。
- 临时文件丢 `.tmp-pw/`（已 gitignore），用完清理，别新建散目录。
