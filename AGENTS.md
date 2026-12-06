# 本项目须知

这个工作区是「GitHub 中文发现器」网站 + 两个小红书小工具。**新会话开场先读交接文档，再动手。**

交接文档和**整个 `content/` 目录**都不在仓库里（仓库就是站点根目录，GitHub Pages 会把它原样发布出去，任何被跟踪的文件都能被直接下载）。它们只是工作区里的本地文件，靠极空间 NAS 在两台机器之间同步：

1. `当前进行中.md` —— 当前状态、下一步、已定论别再重查的坑（**先读这份**）
2. `DSH交接手册.md` —— 文件职责、收录 SOP、发版流程、历史坑（按需查节）
3. `content/` —— 运营工作目录：笔记文案、封面图、Skill 源文件、数据记录、发布说明、生图生视频产物

`.gitignore` 里 `/content/` 是**目录级排除**，往里丢什么都不会被 git 收进来。**以后写私人文稿一律放 `content/`，不要放仓库根目录**（根目录只留站点要发布的文件 + `AGENTS.md`）。

**如果这些文件不存在**（典型情况：另一台机器 `git pull` 时被当成已删除文件清掉了），从历史里恢复。它们最后一次入库是提交 `ea945d4`：

```powershell
$src = 'ea945d4'
git show "${src}:当前进行中.md"  > 当前进行中.md
git show "${src}:DSH交接手册.md" > DSH交接手册.md
# content/ 整个目录：
git archive $src content | tar -x -C .
```

（恢复出来是未跟踪文件，不会再被 pull 删掉。）

版本历史在 `README.md` 的「版本历史」。

## 硬约束（手册里有详述，这里只列最容易踩的）

- **git 走直连，仓库里不写 `http.proxy`**：加速器开 → `git -c http.proxy=http://127.0.0.1:7897 push origin main`；关 → `git -c http.proxy= push origin main`。push 前先 `git -c http.proxy= pull --rebase origin main`（仓库有每日定时提交，本地会落后）。
- **Python 命令前加 `$env:PYTHONIOENCODING="utf-8"`**，否则中文输出乱码 / 报错。
- **小工具与网站口径故意不同**：网站 `ai/` 97 条带 DSH 专区卡片；小红书小工具 94 条、**不带卡片**（带了会被平台驳回，已实测两次）。改 `ai.json` 后两边分别重跑：`python build_ai.py`（根目录，重建 `ai/` 页）+ `python scripts/build_minitool.py --app finder`（在 `scripts/`，出 zip）。
- **小工具上传只能人工**，构建脚本只出 zip。
- 临时文件丢 `.tmp-pw/`（已 gitignore），用完清理，别新建散目录。
