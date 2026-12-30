# GitHub 中文发现器 🧭

> 用中文，把开源软件挑明白
> 当前版本：**v1.55.0**（2026-12-30）

一个面向中文用户的 GitHub 开源项目发现网站：把优质项目的中文介绍、适用场景、上手步骤和国内镜像入口放在一起，让不熟悉英文或编程的人也能先看明白，再决定要不要装、去哪儿找。

**在线访问：** <https://p0w3rd1n8.github.io/github-cn-finder/>

**加载慢或打不开时走备用镜像：** <https://github-cn-finder.pages.dev/>（同一份内容、同一版本，国内直连通常更快；收藏、搜索、离线缓存都在浏览器本地，两边互不影响）

**镜像也打不开的话**：多半是你本地 DNS 解析被污染了。在浏览器里把「安全 DNS / DNS-over-HTTPS」打开、填 `https://doh.pub/dns-query`（或 `https://cloudflare-dns.com/dns-query`）即可恢复正常——我们实测在同一台电脑上，开启前时好时坏、开启后连开 10 次全部成功。

## 核心功能

- **232 个精选项目，14 个分类**：AI、开发工具、办公、文件、影音、手机、安全、游戏、学编程等。每个项目都有中文简介、人群标签和详情（应用场景 / 主要功能 / 适用平台 / 怎么用起来）。
- **AI 技能库**（`ai/`）：单独收录 109 个 AI skill、插件与 MCP，按适用平台和用途筛选，并设有 DSH 专区。
- **按问题找工具**（`scenes/`）：8 个由具体麻烦出发的场景，共 36 条人工挑选的推荐。每条写清角色、为什么先看、局限和下一步，不做大而全的榜单。
- **关于与数据口径**（`about.html`）：公开选品原则、人工文案与自动抓取的分工、镜像来源与纠错方式。
- **中文口语搜索**：支持“下载视频”“修图”“做PPT”“旧手机”“电脑太卡”等日常表达，兼顾中文简介、用途、仓库名与 GitHub 实时搜索。无结果时会给出可点的建议词和相关场景，不只留一句“没有找到”。
- **每日推荐、实时榜单与每周精选**：榜单包含今日 / 本周 / 本月 / 今年等维度；数据来自 GitHub API，并显示最近更新时间。
- **收藏、分享与离线访问**：支持浏览器本地收藏、收藏码迁移、分享文案和 PWA 安装。
- **国内镜像入口**：为适合的项目提供来源说明清楚的访问入口。

## 使用方式

直接打开 [网站](https://p0w3rd1n8.github.io/github-cn-finder/)。若半天打不开（跨境线路偶尔很慢），换 [备用镜像](https://github-cn-finder.pages.dev/)，内容一致。手机浏览器可通过“添加到主屏幕”安装为 PWA；所有核心页面都是静态文件，不需要自建服务器。

## 技术说明

- 纯前端：`index.html` 负责样式与交互，`data.js` 保存精选库，`repos.json` 提供定时刷新的 GitHub 数据。
- 静态生成：Python 脚本生成项目详情页、场景页、周刊、年度精选、RSS、订阅页、OG 图片与 sitemap。
- 数据质量：`validate-data.js` 校验字段、分类、重复项与仓库存在性；抓取流程设有成功率门槛和快照对比。
- PWA：`sw.js` 缓存静态资源，`repos.json` 等动态数据使用单独策略，断网时可阅读上次内容。
- 隐私：收藏保存在浏览器本地，不要求账号；访问统计仅记录匿名的页面浏览与来源信息。

## 项目结构

| 路径 | 说明 |
|---|---|
| `index.html` | 主站页面、样式与交互逻辑 |
| `data.js` / `repos.json` | 人工整理的精选库 / 定时抓取的仓库数据 |
| `scenes.json` / `build_scenes.py` | 问题场景文案与生成器；输出 `scenes/` 与 `about.html` |
| `build_pages.py` | 生成 `p/` 项目详情页、`list.html` 与 sitemap |
| `build_extra.py` | 生成周刊、合辑、RSS、订阅页等附加页面 |
| `build_timeline.py` / `timeline-notes.json` | 生成更新记录 |
| `build_annual.py` / `build_og.py` / `build_weekly_card.py` | 年度专题、分享图与周刊图 |
| `fetch-data.py` / `refresh_ai_stars.py` | 数据采集与星数更新 |
| `validate-data.js` / `verify_sync.py` / `verify_browser.py` | 数据与线上同步检查 |
| `manifest.json` / `sw.js` / 图标与封面 | PWA 与品牌资源 |
| `.github/workflows/` | 定时更新、数据校验与 Pages 构建 |
| `LICENSE` | MIT |

## 本地构建

```powershell
# 修改 data.js 后重建数据相关静态页
$env:PYTHONIOENCODING = "utf-8"
python build_og.py
python build_pages.py
python build_extra.py
python build_annual.py
python build_timeline.py
```

部分构建脚本（OG 图生成）依赖 Pillow 等库。发布到 GitHub Pages 后，定时工作流会刷新仓库数据并重新生成页面。

## 选品与局限

这里不是全量 GitHub 目录，也不是排行榜的镜像：每个项目由人工阅读公开资料后整理，数据与文案都可能滞后或有误。欢迎通过 GitHub Issues 反馈错误或推荐项目，具体口径见站内 [关于页](https://p0w3rd1n8.github.io/github-cn-finder/about.html)。

## 版本历史

- **v1.55.0（2026-12-30）**：精选库 217 → 232，新增 15 个近期热门与黑马项目：iDroid、WinRust、freefall、rattle、alma、DeskDive、bob、Horizon、Decepticon、LangBot、openui、Game-Anything、FreeHand、NOCA、reverse-api-engineer；AI 技能库 97 → 109，新增 awesome-design-md、claude-code-best-practice、marketingskills、agentic-awesome-skills、context-mode、cursor/plugins、MengTo/Skills、openai/plugins、100x-engineer-skill、linkedin-skills、gemini-skills、wondelai/skills；刷新仓库数据与详情页；Service Worker v77。
- **v1.54.1（2026-12-25）**：修复 Service Worker 升级后仍沿用旧首页的问题：升级时页面与数据先向网络取新版本，旧缓存只作回退；网络超过 3 秒未响应时先显示缓存页并在顶部提示「当前显示的是缓存页（网络较慢或离线）· 点此刷新」；超时后网络返回的新内容会后台写回缓存并通知页面刷新。Service Worker v76。
- **v1.54.0（2026-12-24）**：首页与导航新增“按问题找工具”入口；上线 8 个问题场景页（36 条有理由的推荐）与“关于与数据口径”页；搜索新增约 50 条口语/近义表达映射、精确短语匹配和无结果建议；修复 960–1199px 桌面留白；Service Worker v75。
- **v1.53.0（2026-12-23）**：精选库 205 → 217，新增 Agent Reach、Archify、HyperFrames、RTK、DBX、Unlimited-OCR、花叔 Design、Toonflow、PdfCraft、OpenLogi、PhoneBox、安全审计技能；Service Worker v74。
- **v1.52.0（2026-12-19）**：精选库 193 → 205，新增 12 个项目；刷新仓库数据与详情页；Service Worker v73。
- **v1.51.0（2026-12-10）**：AI 技能库 97 条复查；Service Worker v72。
- **v1.50.0（2026-12-10）**：中文口语别名搜索、搜索态布局优化与收藏跨设备恢复；Service Worker v70。

## 许可

本站代码采用 MIT 协议；被收录项目及图片、名称的版权归各自作者所有，以原仓库许可为准。本站不是 GitHub 官方产品，也与被收录项目作者无隶属或赞助关系。
