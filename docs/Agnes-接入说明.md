# Agnes 生图 / 生视频接入说明

> 交接文档 · 2026-12-02
> 目的：任何工作区、任何机器，照着这份就能用；不用回看聊天记录。

## 一句话

两个脚本，零第三方依赖（只用 Python 标准库），Key 走环境变量或桌面 txt：

| 能力 | 模型 | 脚本 |
|---|---|---|
| 生图 | `agnes-image-2.5-flash` | `scripts/agnes_image.py` |
| 生视频 | `agnes-video-2.5-flash`（720P） | `scripts/agnes_video.py` |

## 能不能在其他工作区用

**能。** 原因：

- 模型和额度绑定的是 **Agnes 账号（API Key）**，跟 DSH 工作区、机器无关
- 脚本不读当前目录、不依赖仓库里的任何文件，**复制到哪都能跑**
- 换成新机器时，只需要把 Key 放好（见下）

### 新工作区/新机器的最短路径

```bash
# 1) 设 Key（推荐，长期有效）
export AGNES_API_KEY=sk-xxxx        # Windows PowerShell: $env:AGNES_API_KEY="sk-xxxx"

# 2) 把两个脚本拷过去，直接跑
python agnes_image.py --prompt "一只橘猫坐在窗台上" --out cat.png
python agnes_video.py --prompt "雨夜街道，镜头缓慢推进" --out rain.mp4
```

> 不设环境变量也行：脚本会回退读 `~/Desktop/Anges-key.txt`（文件里只有一行 Key）。

## 接口速查

- Base URL：`https://api.agnes-ai.cn/v1`（可用环境变量 `AGNES_BASE_URL` 覆盖）
- 认证：`Authorization: Bearer <API_KEY>`
- 协议：OpenAI 兼容；图走 `/images/generations`，视频走 OpenAI Videos 兼容接口

### 生图

```http
POST /v1/images/generations
{"model":"agnes-image-2.5-flash","prompt":"...","n":1,"size":"1024x1024"}
```

返回 `data[0].url`。已验证尺寸：`1024x1024`、`1024x1536`（竖版）。

### 生视频

创建（异步任务）：

```http
POST /v1/videos
{"model":"agnes-video-2.5-flash","prompt":"...","seconds":"5",
 "mode":"text","size":"720P","aspect_ratio":"16:9"}
```

返回 `video_id`。查询：

```http
GET /agnesapi?video_id=<ID>&model_name=agnes-video-2.5-flash
```

`status` 为 `completed` 时取顶层 `url` 下载。

**视频参数限制**（Flash）

| 参数 | 规则 |
|---|---|
| `mode` | `text` / `keyframe` / `reference` |
| `seconds` | 字符串 `"4"`–`"12"`，默认 `"5"` |
| `size` | **只能是 `"720P"`**，其他值 HTTP 400 |
| `aspect_ratio` | `21:9` `16:9` `4:3` `1:1` `3:4` `9:16` |
| `n` | 固定 `1` |

**画幅对应像素**：21:9→1680×720 / 16:9→1280×704 / 4:3→960×720 / 1:1→720×720 / 3:4→720×960 / 9:16→720×1280

## 已经踩过的坑（脚本里已处理）

1. **队列满**：创建时可能返回 `HTTP 503`（并发排队满）。脚本按 **20 秒**间隔重试，默认最多 30 次。
2. **查询限流**：文档建议 1–2 秒轮询，但实际会返回 `429 查询过于频繁`。脚本遇到 429 自动退避到 6 秒一次，且只提示一次。
3. **参数报错集中**：`mode` 必填且只能 `text/keyframe/reference`；`size` 非 720P 直接 400。
4. **不要在前端/日志/仓库里放 Key**——脚本只从环境变量或本地文件读。

## 计费

- 生视频：刊例价 ¥0.15/秒（720P）；**天使用户体验价 ¥0/秒**，当前限时免费
- 生图：按平台计价，未单独核实

## 已验证产物

| 文件 | 说明 |
|---|---|
| `content/生图/橘猫-窗台.png` | 1024×1024 |
| `content/生图/橘猫-窗台-竖版.png` | 1024×1536 |
| `content/生视频/雨夜街道-慢推.mp4` | 720P / 16:9 / 5 秒，1.9 MB |

对应任务 ID：`task_CjNoqFxLZdeRVHT7U1SmuYcfj8fYacTa`（图）、`task_i74QYmozAF5wPrUThYTkCQrVkHybpdsa`（图竖版）、`task_2h3otR2ojX8pNkz2foSlWhLQzAPZ1k6l`（视频）。

## 脚本参数一览

### agnes_image.py

| 参数 | 默认 | 说明 |
|---|---|---|
| `--prompt` | 必填 | 画面描述 |
| `--out` | — | 保存路径；不给只打印 URL |
| `--size` | `1024x1024` | 支持 `1024x1024` / `1024x1536` |
| `--n` | 1 | 张数 |
| `--key-file` | `~/Desktop/Anges-key.txt` | Key 文件 |

### agnes_video.py

| 参数 | 默认 | 说明 |
|---|---|---|
| `--prompt` | 必填 | 画面描述 |
| `--out` | 必填 | mp4 保存路径 |
| `--seconds` | `5` | 4–12 |
| `--aspect` | `16:9` | 见画幅表 |
| `--retry-interval` | 20 | 队列满重试间隔（秒） |
| `--max-retries` | 30 | 队列满最大重试次数 |
| `--poll-interval` | 2.0 | 轮询间隔（遇 429 自动退避到 6s） |
| `--timeout` | 900 | 整体超时 |

## 官方文档

- 视频 2.5 Flash：https://wiki.agnes-ai.cn/zh-Hans/docs/agnes-video-25-flash.md
- 视频 2.5：https://wiki.agnes-ai.cn/zh-Hans/docs/agnes-video-25.md
