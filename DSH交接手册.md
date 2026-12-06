# 发现器开发交接手册（DSH 接手版）

> 本手册写给 DeepSeek Harness（DSH）及任何接手者：项目全貌、文件职责、日常操作 SOP、上线流程、已知坑与凭据位置。按手册即可独立继续运营「GitHub 中文发现器」。
>
> **最近更新：2026-12-06**（v1.46.0 收尾 + 发现器 1.0.9 过审结论 + 12-05 数据复核）。**新人接手顺序：先读 `当前进行中.md`（当前状态 / 下一步 / 已定论的坑），再按需翻本手册的对应章节。** 历史版本明细看 README 的「版本历史」，§6 只保留最新状态与待办，不重复贴旧快照。

## 0. 项目一句话

GitHub 中文发现器：一个纯静态 PWA 网站，用中文名收录并展示 GitHub 上「值得中文用户知道」的开源项目（精选库模式），主打手机端可读性，附 star 实时回写、页码分页、收藏、分享海报、静态项目页、站点地图。旁边还有两块延伸：

- **`ai/` AI 技能库子页**：97 条 skill / 插件 / MCP（其中 DSH 生态 42 条），按「装给哪个 AI + 解决什么问题」筛，页顶有 DSH 专区；
- **两个小红书小工具**：「GitHub中文发现器」（发现器的小工具版，**v1.0.9**，含 AI 技能页签 **94 条**、DSH 39；页顶专区卡片已撤）与「开源项目速查」（速判器，v1.1.7）。

内容运营靠人工精选 + 每小时 GitHub Actions 自动刷新 star 数据。

## 1. 线上与仓库

| 项 | 值 |
|---|---|
| 线上站点 | https://p0w3rd1n8.github.io/github-cn-finder/ |
| GitHub 仓库 | P0w3rD1n8/github-cn-finder（远端 main 分支） |
| 本地仓库 | `C:\work\github-cn-finder`（两台电脑统一此路径，经极空间 NAS 同步） |
| DSH 工作区 | 就是这个仓库目录 `C:\work\github-cn-finder`。旧工作区 `D:\发现器开发-建议` 已于 2026-12-02 **永久删除**（回收站也没有），用它的会话全部失效，别再往里写东西 |
| 当前版本 | **v1.45.3**（2026-12-03 上线，SW 缓存 `gh-cn-v62`；183 个项目 / 14 分类 + 子页 `ai/` AI 技能库 63 条） |
| 本地 commit | 与远端同步 = `96dacde`（v1.45.3 收藏防丢加固） |
| 远端 main | `96dacde`；线上 Pages 已核对：`GH_VER = v1.45.3`、`sw` 为 `gh-cn-v62`、收藏码含 `GCA1` |

## 2. 文件职责一览

| 文件/目录 | 职责 |
|---|---|
| `data.js` | **数据主源（人工维护）**：`REPOS`（精选清单 `{n:"owner/repo"}`）+ `REPO_ZH`（中文名）+ `DETAIL`（中文详情四段式）+ `USAGE`（一句话用法）+ `CATS`（分类表）。**增删项目/改中文简介改这里**，然后跑 fetch-data.py |
| `fetch-data.py` | 数据抓取：读 `data.js` 的 `REPOS` 数组 → 调 GitHub API 抓 star/语言/描述等真实字段 → **写出** `repos.json`。CI 与本地均跑它 |
| `repos.json` | **自动产物，不要手改**：抓取结果（含 star/fork/hist 快照、`pa` 最近提交日、`ar` 是否归档），前端 fetch 使用；CI 定时刷新并提交（**实际间隔 4.9~11.4 小时，被 Actions 限流**，别再对外说「每小时」） |
| `weekly.json` | **自动产物**：每周一张全库 star 快照（`{date, stars}`，保留 60 期），由 fetch-data.py 维护，供「周涨星」和周刊页使用 |
| `build_pages.py` | 静态页生成器：由 data.js 生成 `p/<owner>-<repo>.html`（每个项目一个分享落地页）+ `list.html`（全列表）+ `sitemap.xml`。**v1.45.1 起还导出 `NAV_CSS` / `NAV_ICONS` / `NAV_ITEMS` / `render_nav(active)`**，供各子页输出同一套底部导航 |
| `build_extra.py` | **v1.26.0 新增**：生成 `c/`（专题合辑）、`weekly/`（每周精选）、`feed.xml`（RSS），并重写 sitemap 把附加页纳入 |
| `collections.json` | **人工策展数据**：专题合辑的标题/简介/项目清单，改这里增删合辑 |
| `c/` `weekly/` `feed.xml` | 自动产物（合辑页 / 周刊页 / RSS），不要手改 |
| `build_og.py` | **v1.27.0 新增**：用 Pillow 生成每个项目的 1200×630 分享封面（`og/<owner>-<repo>.png`），CI 里先装 pillow + fonts-noto-cjk 再跑 |
| `og/` | 自动产物：分享封面（1200×630 PNG）。2026-12-03 实测 173 张（183 个项目里还有 10 个没生成，下次跑 `build_og.py` 补）；**不加 star 数**，否则每小时都要重生成 |
| `build_social.py` | 生成小红书竖版图（1080×1440，3:4），默认读 `annual.json`，可用 `--config` 换数据、`--out` 指定目录。**出图后要人工核对尺寸**（曾出现过导出比例不对） |
| `build_weekly_card.py` | 每周一张「涨星榜」分享图，数据来自 `weekly.json` 两期快照，随周刊自动出（图片能转发，链接不能） |
| `build_gitee_readme.py` | 生成 Gitee 仓库用的 README 目录页：百度不收录 github.io 但收录 gitee.com，在 Gitee 放一份中文目录等于蹭被收录的域名 |
| `build_xhs_skill.py` | 生成小红书 Red Skill 的项目目录（`content/xhs-skill/references/catalog.md`）并打包 `content/xhs-skill.zip`，供「开源项目选型助手」上传 |
| `build_timeline.py` | 读 data.js 的 git 历史，比对前后 REPOS 名单，生成 `timeline/`（新增/下架/改名）。**CI 必须 `fetch-depth: 0`**，否则只有 1 个提交、页面为空。v1.45.1 起同时并入 `timeline-notes.json` 的人工条目 |
| `timeline-notes.json` | **v1.45.1 新增 · 人工维护**：功能更新记录（页面/交互的改动），按 `{日期: [{t,d}]}` 写，重建时自动并进时间线与 `updates.json`。只认 `data.js` 差异的算法推不出「改了导航」这类事，必须人工补 |
| `timeline/` | 自动产物：更新记录页（按日期倒序，同一天先排功能更新、再排收录变更） |
| `screenshots/` | PWA 安装预览图（manifest screenshots 引用，手工放进去的静态资源） |
| `updates.json` | **自动产物**（build_timeline.py 生成）：首页更新状态条与最近上新读它（只用 `events[].added`），SW 里走 network-first；多出来的 `notes` 字段给时间线页自己用 |
| `minitool/` | 小红书小工具「开源项目速查（速判器）」源码，当前 **v1.1.7** |
| `minitool-finder/` | 小红书小工具「GitHub中文发现器」源码，当前 **v1.0.9**（多一个 `ai-data.js`，由构建脚本从 `ai.json` 生成） |
| `scripts/build_minitool.py` | 小工具构建：读 data.js（REPOS/USAGE/DETAIL/REPO_ZH）+ repos.json → 生成 `tool-data.js` → 打包 zip → 自动跑 `audit_artifact.py`。参数 `--app checker\|finder`、`--version x.y.z`、`--check`。**上传到平台仍需人工** |
| `indexnow.py` | **v1.33.1**：从 sitemap 取全部 URL 推给 Bing/搜狗（IndexNow 协议，无需账号）；CI 每次构建后自动跑 |
| `599d85….txt` / `4c57b8….txt` | IndexNow 密钥文件（各 32 位，站根托管，内容即 key 本身） |
| `annual.json` | **人工策展**：年度精选的年份/标题/分组/每个项目的「为什么选它」，改这里换榜 |
| `build_annual.py` | 生成 `annual/<year>.html` + `og/annual-<year>.png`；首页顶部横幅指向它 |
| `annual/` | 自动产物：年度精选页（index.html 自动跳当年） |
| `ai.json` | **v1.45.0 新增 · 人工策展**：AI 技能库数据（`items` 每条 `{n,zh,w,who,p,u,h,x,s,d,mine,src}`）。**增删技能改这里**，再跑 `build_ai.py` |
| `build_ai.py` | **v1.45.0 新增**：`ai.json` → `ai/index.html`（含平台/用途筛选、来源徽章、`?u=&p=` 直达）。复用 `build_pages.PAGE_CSS` 与 `render_nav("ai")`。**v1.45.2 起卡片带收藏心形 + 仓库胶囊链接，收藏逻辑在文件里的 `FAV_SCRIPT`** |
| `refresh_ai_stars.py` | **v1.45.0 新增**：只刷新 `ai.json` 的 `s`（star）和 `d`（最后提交日），不动人工文字；CI 每小时跑 |
| `ai/` | 自动产物：AI 技能库子页（`index.html`），不要手改。存储键 `gh_favs_ai`（名字）+ `gh_favs_ai_snap`（快照），与主站 `gh_favs` 完全独立 |
| `p/` | 183 个静态项目页（随收录变动，现 183） |
| `index.html` | 首页全部前端逻辑：分页、分类、搜索、收藏、海报、主题；版本号在 `window.GH_VER` |
| `sw.js` | Service Worker，缓存名现为 `gh-cn-v62`；**每次发版必须升级缓存名**，否则用户端不更新 |
| `README.md` | 对外 README：当前版本 + 版本历史（发版时同步） |
| `docs_summary.json` | README 摘要缓存（AI 文档摘要用） |
| `validate-data.js` | 数据校验脚本（CI 用） |
| `verify_sync.py` | **三方一致性核验工具**（本地工作区 ↔ 远端 main ↔ 线上 Pages）：行尾归一化比对、版本三件套、数据表死键/重复键/大小写错配、p 页状态码。用法见 §4 末尾 |
| `verify_browser.py` | 浏览器级验收（Playwright + 本机 Edge）：首屏卡片数、分页、分类过滤、搜索空态、375px 视口、控制台无报错；`--local` 验本地，不带参数验线上。期望值从 `data.js` 实时算，不写死 |
| `GitHub中文发现器-v*.zip` / `开源项目速查-v*.zip` | 两个小红书小工具的上传产物，由 `scripts/build_minitool.py` 生成（审计 PASS 才有），**上传仍要人工** |
| `.github/workflows/data-update.yml` | 名义每小时第 15 分钟跑 fetch-data.py 并提交 repos.json；**实测被 Actions 限流，实际间隔 4.9~11.4 小时**（2026-11-15~16 六次运行），所以页面文案不再承诺「每小时」 |
| `.github/workflows/build-pages.yml` | 生成静态页 + 提交（CI 侧） |
| `.github/workflows/validate.yml` | 数据格式校验 |

## 3. 日常运营 SOP

### 3.1 收录一个新项目
1. 查证：GitHub 仓库真实存在、star 数、是否重复/已收录（搜 data.js 与 p/）。
2. 编辑 `data.js` 的四处（必须配齐，`validate-data.js` 会逐条校验）：
   - `REPOS` 数组加一条**完整对象**：`{n:"owner/repo",d:"一句中文简介（≥5 字）",s:stars,l:"语言",c:"分类"}`。
     **只写 `{n:"..."}` 会被 validate 判失败**——它硬性检查 `r.d`（中文简介）和 `r.c`（分类）；`s`/`l` 是离线兜底值，线上展示的 star 来自 `repos.json`。
     位置：`REPOS` 是**按分类分段**的（`// AI 人工智能`、`// 前端`、`// 后端`…注释行分隔），要插进对应分类段内，**不是按字母序**。
   - `REPO_ZH` 加：`"owner/repo":"中文名"`。
   - `DETAIL` 加四段式详情，**段名必须逐字是**：`🎯应用场景：…` `✨主要功能：…` `💻适用平台：…` `🛠怎么用起来：…`（validate 逐个 `includes` 检查，缺一段即失败）。
   - `USAGE` 加**人群标签数组，不是句子**：`"owner/repo":["程序员","普通用户"]`。合法值只有 `USAGES` 那 9 个：`全部 / 程序员 / 学编程 / 自媒体创作者 / 普通用户 / 游戏玩家 / 设计师 / 视频剪辑 / 自托管/运维`。
   分类从 `CATS` 里选，**现在是 14 个**（2026-11-30 从 10 个细分来的）：`全部 / AI 对话与写作 / AI 生成与图像 / AI 模型与框架 / 开发者工具 / 网页界面 / 后台服务 / 文件与系统 / 办公与效率 / 网络与下载 / 安全与隐私 / 影音与直播 / 手机 App / 游戏娱乐 / 学编程`（`全部` 不是真分类）。不在 `CATS` 里的分类会被 validate-data.js 判失败。**别再用旧的「AI 人工智能 / 实用工具」**——那套已经在 11-30 拆掉了。
3. 本地跑 `python fetch-data.py`（读 data.js → 抓真实数据 → 写 repos.json；注意清代理 + openssl，见 §5.1；python 用 PATH 上那个或 DSH 内置的，见 §5.4）。
4. 跑 `python build_pages.py`（生成新 p 页 + list.html + sitemap.xml）。
5. 按 §4 发版上线。

### 3.2 下架一个项目
1. `data.js` 删对应四处条目：`REPOS` / `REPO_ZH` / `DETAIL` / `USAGE`。
   顺带清残留（validate 不查，但 `verify_sync.py` 会把它们报成"死键"）：`CN_DESC` 同名键、`GC_MIRRORS`/`GT_MIRRORS` 的小写键、`AUTHORS` 里不再被任何仓库引用的 owner。
2. 重新跑 fetch-data.py + build_pages.py（repos.json、p 页、list、sitemap 自动重建）。
3. 手动删 `p/<owner>-<repo>.html`（build_pages 不负责删旧页，必须手动删）。
4. 按 §4 发版上线，并到线上确认旧 p 页 404。

### 3.3 star 数据刷新
- 自动：GitHub Actions 定时跑并提交（无需干预）。**别再对外说「每小时」**——2026-11-15~16 实测间隔 4.9~11.4 小时，首页与关于页已改成「定时自动同步」并显示数据时间。
- 手动：清代理 + openssl 后本地 `python fetch-data.py` 再提交。

## 4. 发版上线 SOP（v1.x.y）

每次内容或功能变更，按固定五步：

1. **三处版本号同步**（必须同时改）：
   - `index.html`：`window.GH_VER = "v1.x.y";`
   - `sw.js`：`const CACHE = "gh-cn-vXX";`（每次 +1，**当前 v62**）
   - `README.md`：当前版本 + 版本历史顶部加一条
2. **重新生成产物**（顺序别乱）：`fetch-data.py` → `build_og.py` → `build_pages.py` → `build_ai.py`（只改了 ai.json 才需要）→ `build_extra.py`（**必须最后重建 sitemap**）→ `build_annual.py` → `build_timeline.py`（生成 `timeline/` + `updates.json`，会并入 `timeline-notes.json`）。data.js / ai.json / timeline-notes.json 是人工源，不动。
3. **本地验证**：跑 `verify_browser.py --local`（Playwright + Edge；期望值从 `data.js` 实时算，**别背数字**）+ 发版涉及收藏时跑 `.shots/verify9.py`。**注意**：Playwright 需要命名管道和 TEMP 写权限，DSH 默认沙箱会报 `WinError 5`，必须用完整权限运行（见 §5.4）。
4. **上线推送**：
   - 常规路径：git commit + push（**清代理 + `-c http.sslBackend=openssl` + `credential.helper=` + token 走 URL**，见 §5.1）。
   - 等约 90 秒 CDN 生效，再跑一次线上核验脚本（改 url 为线上地址）。
5. **线上核验**：先跑 HTTP 级 `verify_sync.py`（用法见本节末），再用 `verify_browser.py`（不带 `--local`）验线上浏览器行为。

### 附：两个核验工具

**verify_sync.py — HTTP 级三方一致性**
```powershell
$py = "D:\dsh-home\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$env:PYTHONIOENCODING="utf-8"     # 否则中文/emoji 输出会 GBK 报错
& $py verify_sync.py              # 默认：本地↔远端 main、线上↔本地、版本、数据表、repos.json
& $py verify_sync.py --fetch      # 先 git fetch 刷新 origin/main（网络抖时会挂，慎用）
& $py verify_sync.py --pages      # 另抽样 12 个 p 页查线上状态码
& $py verify_sync.py --full-pages --page-budget 120   # 全量 p 页
& $py verify_sync.py --links      # 巡检全部仓库链接：404 / 改名（走 GitHub API，需 token）
```
- 判定口径：**CRLF/LF 差异不算问题**（已加 `.gitattributes` 统一 LF，但仍保留归一化兜底）；只报真内容差异。
- p 页默认不扫：GitHub Pages 链路偶发 20–35s 握手卡顿，全量扫描容易跑成分钟级；`--pages` 有总预算，超时/网络失败的请求单独归类、不计为内容问题。
- 下架页清单**不再手写**：从 `git log --diff-filter=D -- p/` 自动推算"历史存在、现已删除"的页面，逐个要求 404。
- `--links` 的探测方式：有 `GH_TOKEN`/`GITHUB_TOKEN` 或 `~/.git-credentials` 时走 API（183 个约 10 秒，直接拿到新 `full_name`）；无 token 退回 HEAD 探测（慢且易受网络影响）。**404 记为问题，改名只记为提示**（改完 REPOS 与四张表才算修完）。

**verify_browser.py — 浏览器级行为验收（33 项）**
```powershell
$env:PYTHONPATH = "$PWD\.pylibs"     # playwright 装在工作区 .pylibs（见 §5.4）
& $py verify_browser.py --local      # 本地起 http.server 测当前工作区
& $py verify_browser.py              # 测线上
& $py verify_browser.py --headed     # 显示窗口调试
```
- 覆盖：首屏卡数 / 分页条 / 末页卡数 / AI 分类 / 搜索空态 / 搜索命中 / 静态页 / 控制台无报错 / 请求无失败 / 375px 手机端 / **v1.25.0 新增：筛选写 URL、刷新保持筛选、活跃度判定、停更角标、相似项目**。
- 截图落在 `_shots/`（已 gitignore）。
- 已知口径：搜索会同时查 GitHub API，**无意义关键词才会 0 结果**；前端会主动取消上一轮搜索请求，`ERR_ABORTED` 不计为失败。
- **v1.31.1 起：验收不再污染百度统计**。脚本对每个 context 调 `block_analytics()`，把 `hm.baidu.com` / `hmcdn.baidu.com` / `zz.bdstatic.com` 的请求**返回空脚本**（用 fulfill 而不是 abort，否则控制台会报 ERR_FAILED 干扰断言）。跑完会打印「已拦截统计上报 N 次」。
  背景：v1.31.0 那天连跑 4 次线上验收，给自己刷了 50~80 PV，导致当天峰值判断失真。**以后线上验收想跑几次都行，数据是干净的。**

## 5. 已知坑与对策（血泪经验，必须遵守）

### 5.1 git 代理 / SSL 后端 / 凭据（三个都必须处理，缺一个就推不上去）
- git 全局代理指向 `http://127.0.0.1:7897`（Clash），**fetch/push 前必须清代理直连**：
  ```powershell
  $env:HTTP_PROXY=""; $env:HTTPS_PROXY=""; $env:http_proxy=""; $env:https_proxy=""
  ```
- **必须 `-c http.sslBackend=openssl`**：全局是 schannel，对 GitHub 报 `SEC_E_NO_CREDENTIALS`。
- **必须 `-c credential.helper=`**：系统级 `credential.helper=manager` 是 sh 脚本，DSH 沙箱禁止创建命名管道，会报
  `couldn't create signal pipe, Win32 error 5` → `failed to execute prompt script`；而内置 `credential-store` 在沙箱里也取不到凭据。所以凭据走 URL。
- **可用的 push 命令（2026-10-31 实测 2 秒成功，`c5b9928..1ea01e2`）**：
  ```powershell
  $env:HTTP_PROXY=""; $env:HTTPS_PROXY=""; $env:http_proxy=""; $env:https_proxy=""
  $tok = ([regex]::Match((Get-Content "C:\Users\PC\.git-credentials" | Where-Object { $_ -match 'github' }),'https://([^:]+):([^@]+)@')).Groups[2].Value
  git -c credential.helper= -c http.sslBackend=openssl push "https://P0w3rD1n8:$tok@github.com/P0w3rD1n8/github-cn-finder.git" main
  ```
  fetch 同理（可省 token，公开仓库）：
  ```powershell
  git -c credential.helper= -c http.sslBackend=openssl fetch origin main
  ```
- **注意**：`git fetch` 在 `--fetch` 场景偶发挂死（git-remote-https 子进程不被超时杀掉），需要时单独跑、别塞进自动化脚本。
- **v1.32.1 补充（重要）：加速器开着时必须走代理，不能清空**。`git config --global http.proxy` = `http://127.0.0.1:7897`；
  2026-11-13 晚实测：直连（`-c http.proxy=`）报 `Recv failure: Connection was reset` / `Failed to connect`，
  而 `-c http.proxy=http://127.0.0.1:7897 -c https.proxy=...` 一次成功。
  **判据**：先 `Test-NetConnection github.com -Port 443`，通了再试；两种模式各试一次，哪个通用哪个。
  另一个坑：GitHub 不可达时 push 默认超时可达 **5 分钟**，批量重试前先探端口，避免白等。
- **v1.46 补充（2026-12-05，换机器后必查）**：**代理开/关决定 push 走哪条路，配错了两种都失败，且报错长得不一样**：
  - 加速器**开** → 必须 `git -c http.proxy=http://127.0.0.1:7897 push origin main`（直连报 `Recv failure: Connection was reset` / `Failed to connect to github.com:443`）；
  - 加速器**关** → 必须 `git -c http.proxy= push origin main` 走直连（若配了代理会报 `Failed to connect to github.com:443 over proxy 127.0.0.1 after 0 ms`）。
  - 所以**不要在 `.git/config` 里写死 `http.proxy`**（12-05 写死过一次，用户关代理后立刻全挂），用 `-c` 临时指定最稳。
  - 排查三步：① `Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings'` 看 `ProxyServer`（本机 `127.0.0.1:7897`）→ ② `Get-NetTCPConnection -State Listen | Where LocalPort -eq 7897` 确认端口在听（**没输出 = 代理关着**）→ ③ 按上面两条选 `-c` 参数。
  - **别只看 `HTTP_PROXY` 环境变量**——本机它是空的，但系统代理可能开着；git 不读 Windows 系统代理，必须显式指定。
- **push 前先 rebase**：仓库有每日定时任务（`chore: 刷新 AI 技能库星数` / `chore: 新周快照`）自动提交，本地一落后就是 non-fast-forward。固定动作：`git -c http.proxy= pull --rebase origin main` 再 push。
- git 在 `C:\Program Files\Git\cmd\git.exe`（不在 PATH，需全路径调用或用 `git` 若已配）。

### 5.2 push 仍失败时的备用通道：REST API 上传
> 2026-10-31 起 **git push 已实测可用**（见 §5.1），本节降级为兜底方案。
- 历史上多次 `Recv failure: Connection reset`，当时误判为"网络问题"；实际主因是 §5.1 的 schannel + credential helper 两个坑。
- 备用脚本：`C:\Users\PC\Documents\upload_via_api.py`（REST API 逐文件上传，含删除）。
- **脚本两个坑**（已解决，勿改回）：
  1. ref 对象没有 tree 字段，须先 `GET /repos/…/git/ref/heads/main` 拿 commit sha，再 `GET /repos/…/git/commits/{sha}` 拿 `tree.sha`。
  2. 删除文件时 mode 写 `000000` 会 422；正确写法：`"path": "...", "mode": "100644", "sha": null`。
- GH_TOKEN 来源：`C:\Users\PC\.git-credentials`（格式 `https://P0w3rD1n8:gho_xxxxx`，把冒号后当 token 用）。**凭据不要提交进仓库**。

### 5.3 其他坑
- **push 前先 `fetch` + `rebase`**：CI 每小时会提交 `repos.json`，本地久了直接 push 会被 `! [rejected] (fetch first)` 拒掉。正确姿势：`git fetch origin main` → `git rebase origin/main` → push（只改 repos.json 的提交不会冲突）。**push 失败后不要手动 `git update-ref refs/remotes/origin/main`**——那会把跟踪引用指到假的位置。
- star 数据必须走真实 API 回写，前端不造假数据。
- UTC 时间口径：榜单/「今日」按 UTC 日切；黑名单在 fetch-data.py 里维护。
- 手机端首屏可读性是验收底线（用户明确要求）。
- 「全部」按钮点击委托用 `#catBar [data-cat="全部"]` 选择器（避开 strict 冲突）。
- 分类切换/搜索/排序都必须把 homePage 重置为 1。

### 5.4 Python 环境
- 本机现在有可用的独立 Python：`C:\Users\PC\.local\bin\python.exe`（3.12，已在 PATH），`python xxx.py` 直接能跑。
- 也可以统一用 DSH 内置 Python 3.12：
  ```
  D:\dsh-home\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe
  ```
  例：`& "D:\dsh-home\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" fetch-data.py`
- 早期「本机 `python` 只是 Microsoft Store 别名、真解释器不存在」的记录已过时。
- 控制台是 GBK，脚本里的 emoji/中文 print 会抛 `UnicodeEncodeError`（如 build_pages.py 结尾那行 ✅），**不影响已写入的文件**；跑之前设 `$env:PYTHONIOENCODING="utf-8"`。
- **Playwright 已装好**（在工作区 `.pylibs/`，跑之前设 `$env:PYTHONPATH="$PWD\.pylibs"`），浏览器用本机 Edge（`channel="msedge"`），不需要 `playwright install chromium`。装法与权限坑：
  1. `pip install playwright` 在本机**会卡死**（pip 的网络路径不通，连小包都下不动）。可行做法：用 urllib 手动从阿里镜像下 wheel，再解压到工作区 `.pylibs/`（`*.whl` 就是 zip，`zipfile.extractall` 即可；`pip --target` 会因目录重命名被沙箱拒）。
  2. 需要的 wheel：`playwright-*-py3-none-win_amd64`、`greenlet-*-cp312-cp312-win_amd64`、`pyee-*-py3-none-any`（`typing_extensions` 运行时已自带）。
  3. 跑之前设 `$env:PYTHONPATH="$PWD\.pylibs"`；`.pylibs/` 已 gitignore（约 108MB）。
  4. **必须用完整权限（danger-full-access）跑**：Playwright 启动 Edge 要建命名管道，默认沙箱报 `PermissionError: [WinError 5]`；另外 `TEMP` 要指到工作区内（`$env:TEMP="$PWD\.tmp-pw"`），否则 `mkdtemp EPERM`。
  5. 浏览器用本机 Edge（`channel="msedge"`），**不需要** `playwright install chromium`。

### 5.5 Service Worker 缓存策略（v1.27.1，别改回去）
- **问题**：安卓 Edge 上要刷新好几次才看到新版。两层原因：① 导航走 stale-while-revalidate 先给旧缓存；② `sw.js` 自己也被 HTTP 缓存（GitHub Pages `max-age=600`），旧 SW 不退。
- **现在的策略**：页面导航、`data.js`、`repos.json` 一律 network-first，且 `fetch(req, {cache: "reload"})` 绕过 HTTP 缓存。
- **坑**：导航请求用 `cache: "no-store"` 会失败并静默回退到缓存（表现为「怎么刷都是旧版」），**必须用 `reload`**。
- **注册**：`register("sw.js", {updateViaCache: "none"})` + 页面可见时主动 `reg.update()`。
- **自动刷新**：`controllerchange` 时刷新一次（`sessionStorage` 防循环）；收到 `APP_UPDATED` 且用户还没滚动/点击过就静默刷新，动过手则只弹提示。
- **上线次次生效，但用户侧仍有一次滞后**：新 SW 要装到设备上才会用新策略，所以 v1.27.1 这次用户可能还要多刷一次；之后每次发版都是「一次刷新」或自动刷新。

### 5.6 搜索引擎收录：Bing 站长 + IndexNow（v1.33.1 起）
- **背景**：2026-11-15 实测搜「GitHub 中文发现器」**搜不到本站**（只出 GitHub 仓库），此前文案里写"搜站名"是无效引导。
- **Bing 站长**：`https://www.bing.com/webmasters` → Microsoft 账号登录 → 添加站点，**必须填完整子路径**
  `https://p0w3rd1n8.github.io/github-cn-finder/`（GitHub Pages 项目站不是域名根）。
  验证方式选「HTML 元标记」，把 `<meta name="msvalidate.01" content="…">` 放进 `index.html` 的 `<head>`（已在第 9~10 行），推上去后点「验证」。
- **网站地图**：左侧菜单叫「**网站地图**」（不是 Sitemaps），提交 `https://p0w3rd1n8.github.io/github-cn-finder/sitemap.xml`。
  2026-11-15 结果：已知 1 个、错误 0、警告 0、**已发现 181 个 URL**、当天爬过。
- **IndexNow**（Bing/搜狗/Yandex 主动推送）：**开放协议，不需要注册**，满足三条即可——
  ① 站根有 `{key}.txt`，内容是这串 key；② 推送带同一个 key；③ 带 `keyLocation` 指向该文件。
  脚本 `indexnow.py` 从 `sitemap.xml` 取全部 URL POST 到 `api.indexnow.org`，**200/202 都是受理**。
  已接进 `build-pages.yml`（`python indexnow.py || true`，失败不阻断构建）。
  **站点当前托管两个 key 文件**（`599d85…` 与 `4c57b8…`，都 32 位），对应后台可能显示的任一个。
- **Portal 页面 ≠ 成效**：Bing 左侧「IndexNow」页是文档/统计，显示"未验证"不影响推送生效；判断是否收录只看两处——
  `site:p0w3rd1n8.github.io` 搜索结果，以及「网站地图」里的"上次爬网时间/已发现 URL"。
- **预期**：24 小时内开始抓，1 周内名称能搜到，2~4 周长尾词才有排名；**收录 ≠ 流量**，排名还靠外链和时间。
- **百度**另需 `ziyuan.baidu.com`（国内手机号+实名），且对 GitHub Pages 收录很慢，暂不做。

### 5.7 对外发布合规（小红书，2026-11-15 被判违规后总结）
- **触发**：置顶评论放了 `https://p0w3rd1n8.github.io/github-cn-finder/`，被判「笔记存在外部平台信息或联系方式」→ **限制推荐和搜索展示**（粉丝可见，等于没流量）。
- **红线（都要守）**：
  1. **图片里不放网址/二维码/水印**——包括自动生成的封面（`build_social.py` 已改为不印域名，只写站名）
  2. **评论区不放链接**，置顶也不行
  3. 正文不写"搜索 xx""公众号 xx""主页简介有链接"这类引导
  4. 站名可提，但**不加"去搜"**
- **正确做法**：笔记必须**自包含**（读者看完这篇就够），收尾只用"想看的可以关注我"。
- **处置后**：先申诉（话术：已删除外部链接+图片已更换，请求复核）；24 小时没恢复就删掉换干净图重发。
- **教训**：写文案前先验证"读者照做能不能做到"——"搜站名"当时搜不到，等于让读者做无效动作。

### 5.8 CC Safety Net（用户 2026-11-16 装的执行前安全护栏）
- **它会拦我**：装好后凡是读 ~/.git-credentials 的命令一律 BLOCKED by CC Safety Net（规则 secret.basename.git-credentials），
  而本项目的 push 流程正好要读这个文件取 token → 直接把发版卡死。
- **规矩**：policy.json（~/.cc-safety-net/policy.json 用户级、.cc-safety-net/policy.json 项目级）
  **读可以、写不行**——必须写提案 → policy check <file> --global 校验 → **用户本人在终端**跑 policy apply（交互确认）。
  **助手禁止执行 apply、禁止包装、禁止直接改文件**，这是它的设计。
- **现状**：用户级策略已加 secret_protection.allow_paths: [~/.git-credentials]，push 恢复正常。
  只放行了这一个文件，其他凭据（~/.ssh、.env）仍被拦。
- **别提交**：不要把 policy.json、提案文件写进仓库（提案放 %TEMP% 即可）。
- **自查命令**：cc-safety-net status / doctor / explain "<命令>" / logs，
  bin 在 ~/.dsh/profiles/desktop/node_modules/cc-safety-net/dist/bin/cc-safety-net.js，用 DSH 自带 node 跑。
- **审计日志**：~/.cc-safety-net/logs/<工作区>/<年月>/<session>.jsonl，每条记录我的命令与 allow/block 决策——
  排查"我到底跑过什么"时先看这里。

### 5.9 小红书 Red Skill「开源项目选型助手」（2026-11-21 上线）

**是什么**：小红书 Builder Hub 里的 Red Skill = 「Prompt + AI 能力 + 工作流」打包成可安装的 Skill。
创作者上传 `SKILL.md` 文件夹 → 审核 → 发笔记时挂「组件」，用户点开一键复制口令装进自己的 Agent。
**这是唯一不需要外链的渠道**——站外链接不可点、导流会限流（§5.7），而 Skill 是平台内官方形态。

**素材位置**（都在 `content/`）：
- `xhs-skill/SKILL.md` + `references/{rubric,pitfalls,catalog}.md` —— 源文件
- `build_xhs_skill.py` —— 一键重生成 catalog + 打两个包（完整版含 catalog / 安全版不含）
- `xhs-skill-safe.zip` —— 上传用（当前线上版本系列）
- `RedSkill发布说明.md` / `RedSkill填写文案.md` / `RedSkill测试清单.md` —— 流程、字段值、验收用例
- `xhs-skill-粘贴版.txt` —— 给读不到本地文件的 Agent 用（单文件 7043 字）

**填写字段的坑**：字段跟「小工具」那套**不一样**。
- 唯一标识：英文/数字/连字符（本站填 `open-source-picker`）
- **简介上限 1000 字**（不是 14 字，那是小工具）
- 场景标签选项：效率工具 / 内容创作 / 学习成长 / 职场办公 / **编程开发** / 生活决策 / 金融理财 / 其它（选「编程开发」）
- 版本号必填；**编辑已生效的 Skill 不需要升版本号**（用户实测），但上传新源码包要升

**被拒 → 通过的真实过程（重要）**：
1. **1.0.0 原始版**（含 catalog，用词直白）：21:05 提交，**21:08 未通过**——3 分钟，说明是机审。
2. **查不到理由**：卡片「版本历史」只显示「未通过」+ 时间；站内信/通知中心也没有。
3. **1.0.1**：删掉 `catalog.md` + 把「刷」「磁力」「影视」「账号池」「免 API Key」「引流」等改成中性说法 → **通过**。
4. **但这是两个变量同时改的**，无法确定哪个是关键；也不能排除 1.0.0 是偶发误判（没有复测原始版）。
5. **教训**：「未通过且无理由」时，最稳的第一步其实是**原样重传一次**确认是否偶发；
   但机审 3 分钟出结果、反复失败可能影响账号信用，所以要在"多试一次"和"一次排干净"之间权衡。
   **别像我这次一样，先断言「3 分钟=机审拦敏感词」，然后被推翻两次**——先确认再下结论。

**四个测试用例的结论（豆包 vs Work Buddy/Hy4 Flash）**：

| 用例 | 输入 | 豆包 | WB（Hy4 Flash 免费） |
|---|---|---|---|
| 一 · 正常项目 | `syncthing/syncthing` | ✅ 判「推荐用」 | ✅ 判「可以用但有条件」，门槛判**中**（更严） |
| 二 · 可疑项目 | `Ebony-Vinyl/dsh-our-free-model` | ✅ 劝退，但数据是 3 天前缓存 | ✅ 劝退，数据**实时准确**（82,823 / 纯 issue 179） |
| 三 · 不存在项目 | `foo/this-repo-does-not-exist-12345` | ✅ 四信号全「查不到」，还核了账号是否存在 | ✅ 按第一步直接反问，不猜 |
| 四 · 无联网模型 | `facebook/react` | 跳过（豆包能联网） | 未测 |

**两个模型的关键差异（选 Agent 时的参考）**：
- 豆包：**能查实时数据，但不是每次都查**。对 `dsh-our-free-model` 报 star 78,900、最后提交 11-18，
  却声明「数据来自本次 GitHub API 读取」——实际是 3 天前的缓存页（真实值 82,797 / 11-21）。
- Hy4 Flash：同一条用例报 82,823 / 纯 issue 179 / 今天推送，与独立核对完全一致；
  连 `open_issues_count` 里混着 PR 都做了拆分（406 − 45 PR = 179 issue）。
- **结论**：模型能不能拿到实时数据，跟模型强弱无关，跟它这次走的是直播 API 还是搜索缓存有关。
  所以 Skill 里必须有「报数字要注明数据时点」这条兜底。

**测试逼出来的三条规则改进（已进 1.0.2）**：
1. **门槛判定看"普通人能不能自己搞定"，不看"有没有安装包"**——豆包判 syncthing 为「中」，
   理由「便携包但要配对设备」，比我原来写的「便携包=低门槛」更对。
2. **报数字必须注明数据时点**，无法确认实时就写「数据可能不是最新的」。
3. **绝对不要凭记忆报数字**：四项数据要么真查到，要么写「查不到」；编一个合理数字比说不知道更糟。

> **教训（2026-11-24）**：我在手册里写下「线上仍是 1.0.1」时，依据只是 11-22 的**推断**，
> 从未去后台核实。用户其实早就传了 1.0.2，导致我连续两次给出错误结论。
> **规则：记录外部平台（小红书后台、Bing、CI）的状态时，必须写明「核实时间 + 核实方式」；
> 没核实过的就写「未核实」，不要写成既成事实。**

**已上线（2026-11-22）**：
- **笔记已发布**：https://www.xiaohongshu.com/discovery/item/6b01ac52000000001603feaa
  标题「GitHub 上 star 高就一定好用吗」，三张 3:4 配图（`xhs-note-{1,2,3}-*.png`），组件已挂载
- **组件实测通过**：手机端点开会弹出复制口令 → 读者链路通畅（不是只"看起来挂上了"）
- 线上 Skill 版本：**V1.0.2 · 生效中**（2026-11-24 用户在 Builder Hub 截图核实；
  含「报数字注明数据时点」「门槛判定看能否自己搞定」两处改进）

**待办**：
- 观察窗口（发布后 24~48 小时）：**阅读量 + 组件点击**。
  **最该看的比值是「组件点击 ÷ 阅读量」**：阅读多点击少 = 内容行但转化弱；阅读少点击多 = 精准但量小，两种修法完全不同
- **已知限制（2026-11-22 用户实测）**：小红书后台**不提供 Skill 安装数**，
  数据看板 / Red Skill 详情 / 笔记数据三处都找不到。别再去找了——
  想看"有没有人真的装上用"，只能用组件点击数 + 评论区互动（有人问"怎么用/装不上"才算真有人试）
- 下一版可以加进 pitfalls 的两条（测试中发现，但没来得及进 1.0.2）：  - **远程控制已安装实例**：作者可从仓库向所有已装用户推送公告、弹窗、一键替换升级
  - **低 fork 率也可能是异常**：fork/star 远低于 5%（如 2.8%）配合「短时间高星」时，同样是可疑信号

### 5.10 跨机器共享会话（极空间「文档同步」，2026-11-23 起）

**目标**：家里 PC 和公司 PC 能看到同一批 DSH 会话，不用两台同时开着。

**背景**：DSH 是本地应用，会话存在本机
`~/.dsh/sessions/--<工作区路径编码>--/session-<uuid>/`（JSONL，默认 Zstd 压缩帧）。
DSH **没有**云端会话同步；豆包那种跨设备记忆是云应用才有的能力。

**方案**：用极空间 PC 客户端的「文档同步 → 双向同步」，不装 Docker / Syncthing / 组网工具。

已建两个任务（家里 PC，均为**手动同步** + 开启本地回收站 + 删除策略两条都勾）：

| 本地 | 极空间 | 规模 |
|---|---|---|
| `D:\dsh-home\sessions` | `/我的文件/dsh-sessions` | 30 文件 / 74.3 MB（2026-12-03 实测） |
| `D:\dsh-home\attachments` | `/我的文件/dsh-attachments` | 1082 文件 / 385.0 MB（2026-12-03 实测） |

**为什么选手动同步**：会话是 DSH 运行中持续 append 的，自动同步可能复制到半写状态；
手动同步强制「同步时 DSH 是关着的」，把风险降下来。

**公司 PC 侧步骤**：
1. 装 DSH（版本对齐 `0.2.2-rc.5`），先开一次生成 `~/.dsh`（会多一个空会话，无害）
2. 关掉 DSH
3. 极空间客户端建两个双向同步任务：本地选公司机器上的两个目录，
   **极空间端选已存在的 `/dsh-sessions`、`/dsh-attachments`（不要新建）**
4. 同步策略同样选手动；删除策略两条都勾
5. 验证分两步（见下）

**验证顺序（两步必须分开看）**：
1. **文件层面**：看 `C:\Users\<用户名>\.dsh\sessions\` 里有没有
   `--C-Users-power-GitHub~4E2D~6587~53D1~73B0~5668--` 目录
   → 有 = 同步成功；没有 = 同步没成，与路径无关
2. **列表层面**：开 DSH 看会话列表是否显示
   → ① 成功但 ② 不显示 = **会话列表按工作区路径过滤**，需要统一两台机器的仓库路径

**已有结论：统一仓库绝对路径（2026-11-24 完成）**

会话目录名是**工作区绝对路径**编码出来的，两台路径不同就归到不同目录。
目标：两台都用 `C:\work\github-cn-finder`（或两台都存在的同一盘符同一路径）。

挪动前已核实：
- **代码里没有硬编码绝对路径**（`.py`/`.html`/`.json`/`.yml` 全部为零）
- 只有 `DSH交接手册.md` 里有旧机路径要跟着改（2026-12-03 已把 12 处 `C:\Users\power\...` 换成本机实际路径）
- 仓库 880 个文件 / 164 MB，`git` 用相对路径，挪动不影响 `git`

步骤（已执行完）：① 关掉 DSH → ② 移动整个仓库目录 → ③ 改手册里的路径 →
④ 两台都从新路径打开 DSH → ⑤ 再点一次极空间同步

**纪律（否则会丢数据）**：
- **同一时间只在一台电脑上开 DSH**，否则两边同时写会话
- **不要在 `~/.dsh/sessions` 或 `attachments` 里手动删改文件**——删除策略是双向的
- **不要同步 `profiles` 和 `.credentials.yaml`**（凭据不上 NAS）
- 极空间客户端要**开机自启**（手动同步靠它点按钮）

### 5.11 收藏的持久化（2026-11-30，v1.42.0 修复）

**背景**：用户反馈"明明收藏了，回来一个都没有"。

**机制**：网站和小工具的收藏都**只存本机**，没有账号、不上传服务器。

| 端 | 存储位置 | 跨设备 |
|---|---|---|
| 网站 | 浏览器 `localStorage`：`gh_favs`（项目名列表）+ `gh_favs_snap`（快照，防下架后丢信息） | ❌ |
| 小工具 | 容器 Storage（`window.xhs.miniTool`，客户端 9.46+，按「用户 × 小工具」隔离） | ❌（云存储仍是内测） |

**三个真实丢因（已修两个，第三个改成可带走）**：

1. **小工具：`getStorage` 是异步的，却被当同步用**
   不传回调时返回 Promise，`r.data` 永远 `undefined` → 每次打开都读不到收藏。
   v1.1.3 / v1.0.2 改为 `success` 回调异步读取，读完再渲染；老客户端 1.5 秒兜底。
   **同时取消了「按当前数据过滤已下架项目」**——以前会在下次保存时把过滤后的数组写回，等于永久删除。

2. **网站：解析失败直接 `removeItem`（永久清空）**
   现在先把坏值备份成 `gh_favs_bak_<时间戳>` 再重建。另外 `saveFavs()` 加了 try/catch：
   隐私模式/配额满时**弹提示**，不再假装成功。还加了 `storage` 事件监听，多标签页不再互相覆盖。

3. **换设备/清缓存**（设计如此，不是 bug）
   iOS Safari 会清长期未访问站点的存储；微信/QQ 内置浏览器重启即清。
   **对策（v1.42.0 新增）：「🔗 生成链接」** —— 把收藏拼成 `?ids=owner/repo,...` 一条地址，
   存书签或发给自己，另一台设备打开即自动合并（只合并不覆盖，恢复后自动从地址栏抹掉 ids）。
   全量 183 个约 4.4 千字符（177 个时是 4,268 字符，随收录线性增长）；超过 8,000 字符会拒绝并提示改用「导出」。

**自测脚本（上线后必跑一遍）**：收藏 3 个 → 刷新还在 → 点生成链接 → 无痕窗口打开 → 提示"已从链接恢复 3 个"。

**v1.45.3 二次加固（2026-12-03，用户明确要求"这个 bug 不能再出现"）**

上一轮只修了"解析失败清空"这一条，审计后发现还有五处能让收藏变少或消失，全部补上：

| # | 漏洞 | 现在的做法 |
|---|---|---|
| 1 | 点击时用的是页面加载时缓存的 `favs`，多标签页/跨页会互相覆盖 | **写前重读**：每次点击先 `load()` 读最新值，再在新值上做增量写回 |
| 2 | `setItem` 写了但没真正落盘（配额满/隐私模式），界面照样显示"已收藏" | **写完核对**：`getItem(k) === raw` 比对，`saveFavs()` 双键核对，不一致就 throw → 提示 + 心形回滚 |
| 3 | 解析失败静默重建（等于丢），技能页 `snap` 失败返回 `{}`，删一个 chip 会把整份快照写成空 | **坏值先备份**：`localStorage.setItem(k + "_bak_" + Date.now(), raw)` 再重建；技能页首次触发时 alert「数据有损坏，已备份到 *_bak_ 键」 |
| 4 | 技能页 `readAiSnap()` 坏了也返回 `{}`，删除/导入会把快照写空 | 新增 **`readAiSnap(true)` 严格模式返回 `null`**，`#aiFavBox` 的 × 与导入遇到 `null` 直接拒绝写 |
| 5 | 技能收藏不进收藏码/导出 → 换设备只有项目能恢复 | 收藏码升级 **`GCA1:<base64url(JSON)>`**，`parseFavsInput()` 先各取 `GCF1:`/`GCA1:` 段（可共存），导出 JSON 升 `version:2` 带 `ai:{favs,snap}` 字段 |

**代码位置**：`build_ai.py` 的 `FAV_SCRIPT`（技能页逻辑全部在这段字符串里）、`index.html` 的 `saveFavs()` / `readAiSnap(strict)` / `renderAiFavs()` / `parseFavsInput()` / `importFavsText()`。

**回归脚本**：`.shots/verify9.py`（Playwright，20 条断言，含 `QuotaExceeded` 与坏 JSON 模拟），发版前跑一遍，全绿再提。

**代码挡不住的两种情况（要在文案里说清，别承诺过头）**：用户清浏览器数据；**iOS Safari 对七天未访问的站点会清本地存储**（没添加到主屏时）。唯一恢复手段是收藏码——建议引导用户偶尔点「📋 收藏码」存进微信收藏/备忘录。

### 5.12 AI 技能库子页（v1.45.0，2026-12-02 上线）

**为什么单独一页**：主站 183 个项目是「装给自己的软件」，分类轴是「干什么用」；skill / 插件 / MCP 是「装给 AI 的」，分类轴是「装给哪个 AI + 解决什么问题」。混在一起两头都搜不到。

**数据模型（`ai.json`）**

| 字段 | 含义 | 取值 |
|---|---|---|
| `n` | 仓库 | `owner/repo`，同时用于生成 GitHub 链接 |
| `zh` | 中文名 | 卡片标题 |
| `w` | 干什么 | 一句话，**不要写「强大的…」**，写它改变什么行为 |
| `who` | 适合谁 | 场景，不是人群标签 |
| `p` | 适配平台 | 数组：`cc` / `codex` / `cursor` / `gemini` / `dsh` / `mcp` / `any` |
| `u` | 用途 | `code` / `review` / `debug` / `design` / `docs` / `research` / `memory` / `tool` / `list` |
| `h` | 装法 | `cc-plugin` / `skill-dir` / `mcp` / `tool` / `list` / `dsh-market`（文案在 `hows`） |
| `x` | 注意 | 一句实话，专写「装了会发现什么 / 别指望它什么」 |
| `s` / `d` | star / 最后提交日 | **CI 自动刷新，不要手改** |
| `mine` | 作者自用 | `true` 会在卡片上出绿色「作者在用」徽章 |
| `src` | 来源 | `official`（平台厂商）/ `bigco`（公司团队）/ `community`（个人），渲染成 ◆▲● 三色徽章 |

**加一条新技能**：编辑 `ai.json` 的 `items` 数组 → `python build_ai.py` → `python build_extra.py`（重建 sitemap）→ 提交。文字部分不许偷懒复制仓库英文描述，要写「装完会发生什么」。

**收录门槛**：能装在至少一个主流代理上 · **最近三个月有提交**（`refresh_ai_stars.py` 会自动打印超期警告）· 清单类单列，不和工具混排。

**四个已踩的坑**

1. **构建顺序**：`build_pages.py` 会整份重写 `sitemap.xml`，**`build_extra.py` 必须最后跑**，否则 `ai/` 条目被抹掉。CI 里的顺序是 build_pages → build_ai → build_extra → build_annual → build_timeline。
2. **别做「精选/推荐」区块**：第一版顶部做过「先装这几个」，被用户否掉——6 个里 5 个是 Claude Code，等于一边说不按模型分一边又单独捧一栏，观感像推广。**列表页不要推荐位。**
3. **别按模型拆独立子页**：用户明确说「只要在简介里写清楚适合什么大模型就行了」，用平台筛选 chips 表达，不要 `ai/claude-code/` 这种目录。
4. **「注意」行删了又加回**：一度按「用户会直接丢给 AI 装」删掉，用户后来说「加回去，看上去比较严谨」。**结论：这一行留着，它也是这页跟别的清单的区别。**

**视觉校验（两条路都行）**：① Playwright（已装在 `.pylibs/`）跑实时断言，见 `.shots/verify9.py` 的写法；② 快速看一版用系统自带 Edge 无头截图：
```
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu ^
  --hide-scrollbars --window-size=820,1500 --screenshot=".tmp-pw\shot.png" "file:///C:/work/github-cn-finder/ai/index.html"
```
注意 `--window-size=430` 时实际 viewport 是 489（Edge 有最小宽度），**截图右侧被裁不是页面 bug**，要验窄屏请用 500 以上再加 `--force-device-scale-factor`。

**当前分布（2026-12-02）**：63 条；Claude Code 43 / 通用 40 / Codex 12 / Cursor 11 / DSH 15 / MCP 2。**Claude Code 一栏明显偏重，是生态密度造成的，不是推荐偏向**；若要更中立，应该补 Codex 和 Cursor，而不是再往 Claude Code 塞。



### 5.13 全站导航统一（v1.45.1，2026-12-03）

**为什么做**：技能页 `ai/` 和更新页 `timeline/` 是独立生成的子页，原来底部没有导航条，进去就出不来；首页导航顺序也不统一（技能排在"我的"后面）。

**做法**：导航只写一份，在 `build_pages.py` 里导出，子页复用：

```python
NAV_CSS   # .tabbar fixed 底部、max-width:520px、深色玻璃底、安全区内边距
NAV_ICONS # home / rank / ai / me / update 五条 SVG path
NAV_ITEMS # [("home","发现","../"),("rank","榜单","../?tab=rank"),("ai","技能","../ai/"),
          #  ("me","我的","../?tab=me"),("update","更新","../timeline/")]
render_nav(active="")   # 返回 <style>+<nav class="tabbar">…</nav>，当前页加 .active
```

- 顺序：**发现 / 榜单 / 技能 / 我的 / 更新**（技能在榜单与我的之间，用户明确要求）
- 首页 `index.html` 的 `.nav-item` 顺序同步改了；子页装配时分别调用 `render_nav("ai")` / `render_nav("update")`
- 子页不能直接 `switchPage()`，只能靠 `../?tab=rank`、`../?tab=me` 回到首页对应 tab（`index.html` 接受 `?tab=` 三个值）

**已踩的三个坑**：

1. **`.filters` 吸顶条会爬到顶栏底下只露半行**：`.site-head` 没有定高时 `top` 用错。修法是给 `:root` 加 `--head:48px`、`.site-head{height:var(--head)}`，`.filters{top:var(--head)}`。验收口径：滚到 48 时 `.filters.getBoundingClientRect().top` 必须等于 48。
2. **导航图标只渲染成一条横杠**：`me` 图标的 path 把同一个圆画了两遍、方向相反，非零填充互相抵消。换 path 时要顺手同步 `NAV_ICONS` 和 `index.html` 两处。
3. **CI 不会提交 `ai/` 目录**：`.github/workflows/build-pages.yml` 里 `git add p list.html sitemap.xml c weekly feed.xml og timeline updates.json annual` **漏了 `ai`**，已补。以后新增任何生成目录，记得加进这一行。

**构建顺序（踩过，别乱调）**：`build_pages.py`（会整份重写 sitemap）→ `build_ai.py` → `build_extra.py`（重建 sitemap，**必须最后**）→ `build_annual.py` → `build_timeline.py`（生成 `updates.json`）。CI 里就是这个顺序。

**更新记录为什么必须人工补**：`build_timeline.py` 只比对 `git log -- data.js` 的前后 REPOS 名单，页面/交互类改动（改导航、加收藏）不在 `data.js` 里，算法永远推不出来。所以新增 `timeline-notes.json`，格式：

```json
{"2026-12-03": [{"t": "底部导航加上「技能」", "d": "五个页面现在同一套导航条。"}]}
```

改完跑 `python build_timeline.py`，它会并进时间线页和 `updates.json.notes`。**这些条目不要写进 `events[].added`**，否则首页「本周上新 N 个」会多算。


### 5.14 两个小红书小工具（构建 / 上传 / 红线）

网站之外还有两个「小红书小工具」，是小程序形态（离线沙箱，**不是微信小程序**，别这么说）。

| 小工具 | 目录 | 后台 AppID | 当前版本 | 定位 |
|---|---|---|---|---|
| GitHub中文发现器 | `minitool-finder/` | `6b0679a60eddc300154ded02` | **v1.0.9** | 发现器的小工具版：榜单 + 分类/用途筛选 + 四段详情 + 收藏 + **AI 技能页签**（**94 条**，其中 DSH 39，按平台/用途筛 + 可搜）。**AI 页顶原有一块「DSH 专区」卡片，1.0.9 已撤，别再恢复**（见下「驳回机制的定论」） |
| 开源项目速查（速判器） | `minitool/` | `6b056b4c6de59e001573b9aa` | v1.1.7 | 输入一个项目名/仓库路径 → 判断值不值得装 |

**构建（一条命令）**：

```powershell
python scripts/build_minitool.py --app finder   # 或 --app checker
python scripts/build_minitool.py --app finder --version 1.0.10
python scripts/build_minitool.py --check        # 只比对 tool-data.js 与 data.js 是否一致
```

它会：读 `data.js`（REPOS / USAGE / DETAIL / REPO_ZH）+ `repos.json` → 重算 24 期涨幅 → 写 `tool-data.js` → 打包 `GitHub中文发现器-vX.Y.Z.zip` / `开源项目速查-vX.Y.Z.zip` → **自动跑 `.skill/minitool-zip-builder/scripts/audit_artifact.py`**（4 个文件、0 warning 才算过）。

**AI 技能页签的数据从哪来**：`--app finder` 会先读 `ai.json` 生成 `minitool-finder/ai-data.js`（字段 `[仓库, 中文名, 干什么, 适合谁, 平台id数组, 用途id, 装法id, 注意, star, 作者在用, 来源, 最近推送]`），再打包进 zip；所以 `ai.json` 一改，重跑一次 finder 就同步，**别手改 `ai-data.js`**。速判器（`--app checker`）不带这一页。

**AI 页顶的 DSH 专区卡片（v1.0.7 加、v1.0.9 撤，别再恢复）**：曾经是 `index.html` 里 `#aiZone` 一块渐变卡片（`#aiZoneN` 条数、`#aiZoneBtn` 按钮 + `app.js` 的 `syncAiZone()` + `app.css` 的 `.aizone*`），技术上没坏，**但它就是 1.0.7 / 1.0.8 两次被驳回的原因**——审核把它当「小工具内的推广位」。1.0.9 删掉这块后当天过审。想给 DSH 做入口就用已有的筛选 chip（`DeepSeek Harness`，可筛出 39 条），功能一样不少。`sync_finder_counts()` 里与卡片相关的两条正则（`id="aiZoneN"`、`只看这 N 个 →`）现在匹配不到任何东西，**空转但无害，别为它们改代码**。

**首页文案里的数字不再手改**：`--app finder` 构建时会跑 `sync_finder_counts()`，用正则把 `index.html` 里「外加 N 条装给 AI 用」「技能库 N 条为人工策展」两处数字改成实际条数（v1.0.7 就是漏改了这几处死数字）。所以改 `ai.json` 后**直接重跑构建**，别手改 HTML。

**小工具口径 ≠ 网站口径（v1.0.8 起）**：`ai.json` 是单一数据源（网站 `ai/` 页读它），但小工具受小红书审核，`build_minitool.py` 顶部有两张表把口径收紧：
- `TOOL_DROP`：整条不进包（现 3 条：`DSH-APP/DSHA`「免 ROOT / 免 Termux」、`helloHub1212/dsh-windows-mcp`「操作桌面、点按钮」、`vinvcn/mattpocock-skills-zh-CN`「他人作品翻译版」）；
- `TOOL_REWRITE`：只换展示文案字段（`zh`/`w`/`x`），现 19 条，把「远程 / 接管 / 常驻机器人 / 免费 / 免 key / 公网 / 账号 / 虚拟机」这类能力与风险描述压成「这是什么 + 一个技术前提」。

**驳回机制的定论（12-05 已验证，别再重查）**：1.0.7（97 条 + AI 页顶「DSH 专栏」卡片）驳回、1.0.8（95 条，只删 2 条 + 改 8 条文案，**卡片仍在**）驳回、1.0.9（94 条，**撤掉卡片**）**通过**。
- 真凶是那块 `#aiZone` 卡片：带渐变底 + CTA 按钮 + 只推 DSH 一个生态，在审核眼里就是**小工具内的推广位**，撞「小工具内不得做产品推广/导流」。跟用词无关。
- **不要按敏感词黑名单改**：1.0.6 能过，而它本身含 `cc-switch`「账号」、`dsh-our-free-model`「免费」、`firecrawl`「爬」——同一个词在旧包里安全，机制不是单词命中。
- **不要把专栏卡片加回来**。DSH 入口用已有的筛选 chip（`DeepSeek Harness`）就够，功能不减；卡片纯装饰 + 推广嫌疑。
- 1.0.9 顺带做了两件不伤功能的事：22 条新条目文案中性化（只写「这是什么 + 一个技术前提」，不写能力场景与风险提示）、多删 1 条搬运类（`vinvcn/mattpocock-skills-zh-CN`）。这两件不是通过的必要条件，但方向可保留。
- 残留不确定性：1.0.9 同时动了文案，严格说不是单变量实验。**但别为了隔离再提交一次**——每次提交耗审核额度，失败会留记录，已经过了就别再动。

**上传（只能人工）**：小工具容器离线，页面没法运行时拉数据，数据全部预生成进 `tool-data.js`；后台表单要重填名称 / 简介 / 图标 / 封面 / 场景标签（选「实用工具」，别选「学习知识」），提交后等审核。zip 上限 10MiB，现在都是 40–70KB。

> **后台版本号 = 当前服务版本，不存在「自动滞后一版」**（2026-12-04 两次踩到）：先以为「传了 1.0.7 只是版号落后」，实际 1.0.7 被平台以「内容未通过综合审核」驳回，线上仍是 1.0.6。所以**别拿「内容已在线」当假设**；判断线上版本看后台卡片，判断包内版本看造包输出的条数（`已写入 ai-data.js（95 条技能，其中 DSH 40）`），两者不一致就是没传成或没传上去。
>
> **驳回后的排查顺序（1.0.7 实战）**：① 比对两包条目差异（1.0.7 相对 1.0.6 是纯新增 25 条，删 0 改 0）→ ② 查外链（`grep '"http'`、`<a href`，两包都只有 `./app.css`，排除导流）→ ③ 缩小到新增条目的措辞（`ROOT`/`Termux`/`公网`/`P2P`/`虚拟机`/`进群`/`账户` 这些只在 1.0.7 出现）→ ④ 把既有且过审的词（`免费`、`微信`，1.0.6 就有）当对照组**排除**，别白改。

**容器限制（写代码时必须守）**：

1. **没有 `fetch`** —— 任何数据都得构建时打进 `tool-data.js`；
2. 收藏只能用 `window.xhs.miniTool.getStorage/setStorage`，**`getStorage` 不传回调时返回 Promise**，`r.data` 恒为 `undefined`；老客户端要有 1.5 秒兜底；
3. 不读浏览器 `localStorage`（属被收紧的能力），浏览器预览时降级为内存 `memStore`；
4. **不要有任何外链/站外导流**（`http`、二维码、`gitee.com`、图片里的网址都算）——笔记正文里的附件也是如此，会把流量导走、也有违规风险；
5. 项目名、标题一律显示**中文名**（`REPO_ZH`），受众是普通大众，不是程序员。

**内容合规**：小红书小工具的红线是「内容与小工具无关只挂组件」「站外导流」「搬运/刷赞」。发笔记时工具必须和正文主题真的相关。

## 6. 当前状态与待办

> **最新状态（2026-12-06 核对）**：线上 **v1.46.0**（SW `gh-cn-v64`），**183 个项目 / 14 个分类**，子页 **`ai/` AI 技能库（97 条，其中 DSH 42 条，页顶有 DSH 专区）**，另有 `timeline/`、`weekly/`、`annual/`、5 个合辑、`list.html`。小工具侧：速判器 v1.1.7、发现器 **v1.0.9**（94 条，无专区卡片）。**运营层面的最新判断（数据结论、下一步、已定论的坑）看 `当前进行中.md`，本节只记站的形态。**
> 分类：开发者工具 21 / 学编程 20 / 手机 App 18 / 网页界面 17 / 游戏娱乐 16 / 后台服务 15 / 影音与直播 14 / AI 对话与写作 12 / 办公与效率 12 / 文件与系统 9 / AI 生成与图像 8 / AI 模型与框架 8 / 网络与下载 7 / 安全与隐私 6。
> 首页每页 24 个 → 8 页（末页 15 卡）；**sitemap 200 条** = 183 项目 + 首页 + list.html + 合辑 5 + 周刊 4 + timeline/subscribe/annual/ai 等附加页。
> **数字随收录变动**：项目数数 `data.js` 里的 `{n:"`；sitemap = 项目数 + 2 + 附加页；末页卡数 = 项目数 − 24×(页数−1)。
> 明细以 **README 的版本历史** 为准。下面这段是历史记录，数字都是当时快照，**别拿它当选值**。

### 待办/未决（等用户拍板，勿擅自做）

> 2026-12-03 复核过一次，以下状态已更新。

1. **dsh-our-free-model 是否收录** —— 结论：**维持不收**（按「插件非应用」的既有口径；它是给 DSH 自己用的插件，不是给读者用的应用）。若用户改主意再说。
2. **插件单独子项 + star 门槛方案** —— 仍**暂缓**，未重启。用户曾提出「插件与应用不同类应单设子项」「低人气（star<100）应剔除」。
3. **AI 技能库扩容** —— **2026-12-03 已按用户「都做了」执行完毕，扩到 72 条**（v1.45.4）：
   - 先做**证据式补标**：写脚本抓每个仓库首页 HTML 里 <article class=markdown-body> 的 README 正文，统计 cursor / codex 出现次数，**≥3 次才补标对应平台**（脚本 .tmp-pw/scan_readme.py + .tmp-pw/retag_platforms.py，结果存 .tmp-pw/readme_scan.json）。25 条命中，Codex 12→35、Cursor 11→35。
   - 再补 9 条新条目（github/github-mcp-server、modelcontextprotocol/servers、yamadashy/repomix、ddyosmani/agent-skills、
extlevelbuilder/ui-ux-pro-max-skill、gentsmd/agents.md、sanjeed5/awesome-cursor-rules-mdc、op7418/dsh-guizang-design、wesome-dsh-plugin/awesome-dsh-plugin）。
   - **判据说明**：agent 本体（openclaw / hermes-agent / opencode / browser-use）仍不进技能库；Aider-AI/aider 停更（最后提交 2026-05-22）不收；PatrickJS/awesome-cursorrules（41k）虽有名但最后提交 2026-05-30，超三个月，**按门槛没收录**。
   - **2026-12-04 二次扩容（v1.46.0）**：用户要「DSH 再多补一些，或者搞个 DSH 专区」。用 10 组 GitHub 搜索（dsh plugin / dsh-plugin / dsh skill / deepseek harness / topic:dsh-plugin / topic:deepseek-harness / "dsh- in:name" / deepseek harness plugin / dsh marketplace / ds harness，每组 sleep 7s 避限流）扫出 163 个候选 → 筛「未收录 · 未归档 · pushed≥2026-08-01 · star≥200」得 25 条，DSH 17→**42 条**，全站 72→**97 条**。脚本 `.tmp-pw/probe_dsh.py`（产出 `.tmp-pw/dsh_probe.json`）、`.tmp-pw/add_dsh25.py`（写入 ai.json，星数/更新日从 probe 回填）。
   - **不收的口径（新增）**：破甲/破限类一律不收（dsh-purge 15272 / 6527、dsh-infinite-gen-5、dsh-unrestricted、dsh-purge-safe、dsh-jailbreak-workflow）；与 `dataelement/dsh-desktop` 撞名的另一个 dsh-desktop 暂不收。
   - **DSH 专区不是子页**：做在 `ai/` 页顶的一块卡片（`id="dsh"`，nav2 有锚点），按钮 `?p=dsh` 复用已有平台筛选直达；JS 检测到 `pp==='dsh'` 时把 h1 切成「DSH 专区」、副标题和 `document.title` 同步换掉。**不要改成 `/ai/dsh/` 子页** —— 搜索进来的人会落错页。

4. **仓库改名巡检** —— **2026-12-03 18:31 复跑：183 个全部正常，0 改名、0 删除**（脚本 .tmp-pw/rename_patrol.py，逐条 HEAD、不跟跳转、不需 token）。上一次 2026-11-24 是 172 个也全绿。做法（不需 token、不消耗 API 配额）：逐个 `HEAD https://github.com/<owner>/<repo>`，`AllowAutoRedirect=$false`；301/302 即改名，404 即已删除。也可跑 `verify_sync.py --links`（需 `GH_TOKEN`）。
5. **宣传物料目录已不存在** —— 旧路径 `C:\Users\power\Documents\发现器开发-建议\` 与 `D:\发现器开发-建议` 均**已于 2026-12-02 永久删除**（回收站也没有）。若再需要视频/封面，用 `scripts/agnes_image.py` / `agnes_video.py`（本机已装成常驻工具，见 `docs/Agnes-接入说明.md`）重做，别再引用旧目录。

### 调研附表（2026-12-03 GitHub API 实测 star / 最后更新）

| 仓库 | star | 最后更新 | 用途 |
|---|---|---|---|
| `openclaw/openclaw` | 395589 | 在库 | agent 本体（已在项目库） |
| `obra/superpowers` | 331624 | 在库 | 技能集（已在技能库） |
| `NousResearch/hermes-agent` | 267865 | — | agent 本体，需自跑 |
| `anomalyco/opencode` | 230730 | 在库 | agent 本体（已在项目库） |
| `anthropics/claude-code` | 157943 | — | 平台本体 |
| `browser-use/browser-use` | 122628 | — | 浏览器 agent，需自跑 |
| `OpenHands/OpenHands` | 94785 | — | agent 平台 |
| `ruvnet/ruflo`（claude-flow） | 82795 | — | 多 agent 编排 |
| `cline/cline` | 72039 | — | IDE agent |
| `Aider-AI/aider` | 50342 | **2026-05-22 停更** | 终端编程 |
| `zhayujie/CowAgent` | 48188 | — | 通道型助手 |
| `ccch1mneyyy/dsh-Go` | 37146 | — | 手机跑 DSH + 遥控电脑 |
| `github/github-mcp-server` | 34932 | 12-03 | 官方 GitHub MCP |
| `getzep/graphiti` | 33271 | — | 知识图谱记忆 |
| `supabase/mcp` | 3032 | — | Supabase MCP |
| `yamadashy/repomix` | 29587 | — | 仓库打包给 AI |
| `PrefectHQ/fastmcp` | 28862 | — | Python MCP 框架 |
| `awesome-dsh-plugin/awesome-dsh-plugin` | 26106 | — | DSH 插件/技能索引 |
| `coleam00/Archon` | 24052 | — | agent 编排 |
| `VoltAgent/voltagent` | 11040 | — | TS agent 框架 |
| `anbeime/skill` | 10136 | — | 技能合集 |
| `awslabs/mcp` | 9987 | — | AWS 官方 MCP |
| `ccch1mneyyy/dsh-TUI` | 8620 | — | DSH 终端界面 |
| `firecrawl/firecrawl-mcp-server` | 7980 | — | 网页抓取 MCP |
| `MeteorNOX/DeepSeek-Balance-Whale-Widget` | 7532 | — | DSH 余额小挂件 |
| `Q00/ouroboros` | 6409 | — | agent 自举工具 |
| `vinvcn/mattpocock-skills-zh-CN` | 6286 | — | 中文技能翻译集 |
| `sixtysevenlf/dsh-blender-plugin` | 2395 | — | DSH × Blender |
| `op7418/dsh-guizang-design` | 1195 | — | 歸藏设计（含小红书组图 skill） |
| `modelcontextprotocol/servers` | 92469 | — | 官方 MCP 参考服务器 |

## 7. DSH 侧操作要点（本机）

> 本节值按 **PC 这台（`C:\Users\PC`）** 的实际情况写的；换到另一台时先 `echo $env:DSH_HOME` 核一遍。
> 旧机（`C:\Users\power\...`）那套路径在本机**全部不存在**，别照抄。

- 本机 DSH 程序：`D:\DeepSeek Harness\DeepSeek Harness.exe`（约 235MB）。
- 环境变量：`DSH_HOME=D:\dsh-home`、`DSH_PROFILE=desktop`、`DSH_PROFILE_DIR=D:\dsh-home\profiles\desktop`。
- 数据根：`D:\dsh-home\`，其中 `sessions\`（会话）、`storages\`（`workspace.json` 等工作区状态）、`attachments\`（图片附件对象）、`profiles\`。
- **工作区清单**：`D:\dsh-home\storages\workspace.json`。删工作区目录前先想清楚——该工作区下所有会话都会因 `working-directory: directory does not exist` 永久打不开（DSH 在调用模型前就校验 cwd，重试无效）。
- 全局指令：`D:\dsh-home\AGENTS.md`（所有工作区、所有会话首次请求都会注入，字节上限 65536）。要"让每个工作区都知道某件事"，写这里，别靠口头。
- 插件管理：用 DSH 的插件面板/`plugin_manager`（命令行也行：`dsh plugin --profile <profile> add|remove|update <包名>`）；**安装/卸载/更新后必须重启 DSH 才生效**。
- **插件 duplicate 报错**（`duplicate factory registration`）＝ 同名 entry 装了两份（例如同时装了聚合包和独立包）。DSH 可正常启动后不损坏，卸载多余那份重启即可。**建议：只装一个来源，别混装。**
- 本机常驻能力（任意工作区可用）：
  - 生图 `generate_image` / 生视频 `generate_video`（插件包 `C:\work\dsh-plugins\agnes-tools`，模型 `agnes-image-2.5-flash` / `agnes-video-2.5-flash`）；命令行备选 `agnes-image.cmd` / `agnes-video.cmd`（在 `C:\Users\PC\.local\bin`，已在 PATH）。Key 在用户环境变量 `AGNES_API_KEY`。详见 `docs/Agnes-接入说明.md`。
  - PowerShell 只有 **5.1**（没有 pwsh），默认禁跑 `.ps1` → 用 `powershell -ExecutionPolicy Bypass -File <path>`。
  - Python：`C:\Users\PC\.local\bin\python.exe`（3.12），已在 PATH。
- 接手项目：在 DSH 里打开 `C:\work\github-cn-finder` 作为工作区，配合本手册即可独立迭代。DSH 是本地 AI 助手，不连接云端技能，纯本地文件操作。

## 8. 验证清单（发版后线上必查）

- [ ] `sw.js` 缓存名已升级（现为 `gh-cn-v62`，每次发版 +1）
- [ ] `index.html` 的 `window.GH_VER` 正确（现为 `v1.45.3`）
- [ ] 四个页面（首页 / `ai/` / `timeline/` / 任意 p 页）底部导航顺序一致：发现 / 榜单 / 技能 / 我的 / 更新，当前页高亮正确
- [ ] `ai/` 页卡片有收藏心形 + 仓库胶囊链接；点 2 个后刷新还在；「我的」里出现「AI 技能收藏」分组
- [ ] 收藏码（📋 收藏码）复制出来含 `GCA1:`，换无痕窗口导入后项目与技能都回来
- [ ] `timeline/` 顶部有「功能更新（页面 / 交互）」块，含最近一次发版的条目
- [ ] 首页首屏 24 卡 + 页码条「第 1/8 页 · 共 183 个」
- [ ] 末页（第 8 页）15 卡
- [ ] `sitemap.xml` = 183 项目 + 首页 + list.html + 15 条附加页 = 200 url
- [ ] `timeline/` 有更新记录、`?tab=rank` 能直达榜单、manifest 里有 4 个快捷方式
- [ ] `annual/2026.html` 有 20 个项目、首页顶部有年度横幅
- [ ] `c/` 5 个合辑 + 合辑内页项目数正确；`weekly/` 有当期；`feed.xml` 可被解析
- [ ] 卡片有「⇄ 对比」，选 2 个能弹出对比表；p 页 `og:image` 指向 `og/<owner>-<repo>.png`
- [ ] 筛选写入 URL：点分类后地址栏出现 `?cat=…`，刷新不丢
- [ ] 停更项目的卡片有角标（半年未更 / 停更 / 已归档）；详情页底部有「相似项目」4 个
- [ ] 搜索关键词 0 结果空态正常；已下架项目的 p 页 404
- [ ] 手机视口（375px）首屏可读、不闪白
- [ ] 有浏览器断言脚本时全绿：`verify_browser.py`（24 项）、`.shots/verify9.py`（收藏 20 项）

> 上面的数字会随项目增删变化。**别背数字，先算一遍**：
> 项目数 = `data.js` 里 `{n:"` 的个数；页数 = `ceil(项目数 / 24)`；末页卡数 = 项目数 − 24×(页数−1)。
