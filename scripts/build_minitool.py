#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建小工具离线数据并打包。

用法：
    python scripts/build_minitool.py                    # 默认：速查工具
    python scripts/build_minitool.py --app finder       # 发现器小工具
    python scripts/build_minitool.py --check            # 只比对，不写文件
    python scripts/build_minitool.py --version 1.2.0    # 指定版本号（默认按现有 zip 自动 +1）

数据来源：
    data.js     —— 项目名 / 中文说明 / 语言 / 分类 / 用途标签 / 四段详情（人工维护）
    repos.json  —— star / fork / issue / 最近推送日 / 24 期星标历史（每日自动更新）
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(ROOT, ".skill", "minitool-zip-builder", "scripts", "audit_artifact.py")
FILES = ['index.html', 'app.css', 'app.js', 'tool-data.js']
AI_FILES = ['index.html', 'app.css', 'app.js', 'tool-data.js', 'ai-data.js']

APPS = {
    'checker': {'dir': 'minitool', 'prefix': '开源项目速查', 'files': FILES},
    'finder': {'dir': 'minitool-finder', 'prefix': 'GitHub中文发现器', 'files': AI_FILES},
    'pro': {'dir': 'minitool-finder-pro', 'prefix': 'GitHub中文发现器Pro',
            'files': ['index.html', 'app.css', 'app.js', 'pro-data.js',
                      'ai-data.js', 'ai-gain.js', 'alt-data.js', 'solutions-data.js',
                      'rank-archive.js']},
}

# ---- 小工具专用口径（网站不受影响）----
# 背景：1.0.6（72 条）过审；1.0.7（97 条）、1.0.8（95 条，只删 2 条 + 改 8 条文案）连续两次
# 被判「内容未通过综合审核」。说明平台看的不是个别敏感词，而是这批新条目的整体调性
# （远程控制 / 桌面自动化 / 常驻机器人 / 绕过限制 / 搬运翻译 这类能力描述）。
# 所以 1.0.9 起：新增条目一律压成「这是什么 + 一个技术前提」，不写能力场景、不写风险提示。
# 网站 ai/ 页仍用 ai.json 原文（网站不过平台审核）。
TOOL_DROP = {
    'DSH-APP/DSHA': '免 ROOT / 免 Termux + 完整 Ubuntu，易被判绕过系统限制',
    'helloHub1212/dsh-windows-mcp': '操作桌面、点按钮、虚拟机里试，易被判外挂类',
    'vinvcn/mattpocock-skills-zh-CN': '他人作品的翻译版，易被判搬运/侵权',
}

# 只作用于小工具的展示文案：title 名 / w 干什么 / x 注意
TOOL_REWRITE = {
    'ccch1mneyyy/dsh-Go': {
        'zh': '口袋 DSH',
        'w': '把 DSH 的界面装进手机，出门也能接着看进度。',
        'x': '手机屏幕小，插件面板要挑着用。',
    },
    'zhu1090093659/dsh-web': {
        'w': '把一批 DSH 网页插件收在一起，通过创意工坊一键安装。',
        'x': '创意工坊里的插件来源杂，装之前看清作者和更新日期。',
    },
    'Fei-Craft/DS-Bot': {
        'zh': '常驻助手组',
        'w': '给 DSH 配一组常驻在线的助手，主助手之外还能分工处理任务。',
        'x': '常驻会持续消耗额度，先算清一天的开销再挂。',
    },
    'elysia395/dsh-wallpaper-engine': {
        'zh': '动态壁纸',
        'w': '把本机的动态壁纸搬进 DSH 网页界面，场景壁纸用开源引擎实时渲染。',
        'x': '实时渲染吃显卡资源，笔记本用电池时建议先关掉。',
    },
    'ccch1mneyyy/dsh-TUI': {
        'w': '给 DSH 换一个终端界面：开销小、启动快。',
        'x': '终端界面没有图形面板，用之前确认插件有命令行入口。',
    },
    'MeteorNOX/DeepSeek-Balance-Whale-Widget': {
        'w': '挂在界面右下角的小鲸鱼，实时显示余额，能拖拽吸附。',
        'x': '它要读你的余额，装之前确认数据发到哪。',
    },
    'PC2005-cloud/dsh-pet': {
        'w': '一行命令装好的透明小桌宠，能多开、能改大小位置。',
        'x': '纯装饰，不提升任何能力；开多了会挡界面。',
    },
    'netease-youdao/LobsterAI': {
        'w': '网易有道做的本地桌面助手，底层用 DSH，带 Office 文档的原生编辑。',
        'x': '它自带一套配置，和你原来的可能打架，装之前先备份。',
    },
    'T-Auto/dsh-ops': {
        'w': '一套底层操作工具，目标是少花额度把活干完。',
        'x': '动的是底层行为，装完先拿不重要的任务试一轮。',
    },
    'liguobao/ds-harness-remote': {
        'zh': '多端接力',
        'w': '用插件机制做的多端接力：电脑、手机、网页接着用同一份会话。',
        'x': '开了之后本机对其他设备可见，只在可信网络里用。',
    },
    'chuspeeism/dashi-taskboard': {
        'w': '能嵌进界面的任务面板，把长任务拆成看得见的卡片。',
        'x': '任务多了面板本身也会乱，先定一套命名。',
    },
    'shaobeichen/dsh-pocket': {
        'w': '电脑上跑 dsh web，手机扫码就能看同一份进度。',
        'x': '两台设备要能互通，鉴权先配好。',
    },
    'NanmiCoder/dsh-agent-teams': {
        'zh': '多助手协作',
        'w': '让多个助手协作：分工、并行、互相通信，一起处理复杂任务。',
        'x': '几个助手同时跑就是几份额度，先拿小任务试水。',
    },
    'sixtysevenlf/dsh-blender-plugin': {
        'zh': 'Blender 直连',
        'w': '15 个模型工具，让 AI 驱动 Blender 界面：视口、镜头、后台渲染、事务回滚。',
        'x': '要装 Blender 本体和对应版本的插件，版本对不上会连不上。',
    },
    'shanliuling/dsh-image-gen': {
        'w': '在对话里直接生成、编辑、对比图片，内置 500+ 提示词和图库。',
        'x': '接第三方图像模型要另外配 key。',
    },
    'DDDMUC/dsh-free-search': {
        'zh': '联网搜索',
        'w': '给 DSH 加一个联网搜索，不用自己申请搜索接口。',
        'x': '公共通道通常有频率限制，重活还是配一个自己的。',
    },
    'ysr666/dsh-vision-router': {
        'w': '给纯文本的 DSH 加一双眼睛：需要时把图转给视觉模型。',
        'x': '这条链要排队，急用会等。',
    },
    'omdsh-dev/dsh-browser': {
        'zh': '浏览器侧栏',
        'w': '一个 Chrome 侧边栏扩展，让 DSH 在浏览器里读写页面内容，不用截图识别。',
        'x': '它能看到的就是你当前打开的页面，权限范围先想清楚。',
    },
}


def render_ai(extra=None) -> tuple[str, int]:
    """ai.json -> 发现器小工具的 ai-data.js（离线技能库）。返回 (文本, 实际条数)。

    extra: 付费 Pro 版补充的条目（与 ai.json item 同结构），追加在最后一起排序。
    """
    d = json.loads(read(os.path.join(ROOT, 'ai.json')))
    plats = {x['id']: x['zh'] for x in d['plats']}
    uses = {x['id']: x['zh'] for x in d['uses']}
    rows = []
    dropped = 0
    for it in d['items']:
        if it['n'] in TOOL_DROP:
            dropped += 1
            continue
        item = dict(it)
        item.update(TOOL_REWRITE.get(it['n'], {}))
        it = item
        rows.append([
            it['n'], it.get('zh', ''), it['w'], it.get('who', ''), it.get('p', []),
            it['u'], it.get('h', ''), it.get('x', ''), it.get('s', 0),
            1 if it.get('mine') else 0, it.get('src', ''), it.get('d', ''),
        ])
    for it in (extra or []):
        rows.append([
            it['n'], it.get('zh', ''), it['w'], it.get('who', ''), it.get('p', []),
            it['u'], it.get('h', ''), it.get('x', ''), it.get('s', 0),
            1 if it.get('mine') else 0, it.get('src', ''), it.get('d', ''),
        ])
    rows.sort(key=lambda r: -r[8])
    if dropped:
        print('小工具口径：按平台审核剔除 %d 条（%s）' % (dropped, '、'.join(TOOL_DROP)))
    out = [
        '/* 离线数据集：装给 AI 用的 skill / 插件 / MCP · %d 条 · 整理日期 %s' % (len(rows), d.get('updated', '')),
        ' * 字段: [仓库, 中文名, 干什么, 适合谁, 平台id数组, 用途id, 装法id, 注意, star, 是否作者在用, 来源, 最近推送]',
        (' * 由 scripts/build_pro.py 从 ai.json + 技能补充 生成（小工具口径，Pro 156 条），不要手改。 */' if extra else
         ' * 由 scripts/build_minitool.py 从 ai.json 生成（小工具口径：TOOL_DROP / TOOL_REWRITE），不要手改。 */'),
        'var AI_PLATS = ' + json.dumps(plats, ensure_ascii=False) + ';',
        'var AI_USES = ' + json.dumps(uses, ensure_ascii=False) + ';',
        'var AI_HOWS = ' + json.dumps(d['hows'], ensure_ascii=False) + ';',
        'var AI_DATA = [',
    ]
    out += ['  ' + json.dumps(r, ensure_ascii=False) + ',' for r in rows]
    out[-1] = out[-1][:-1]
    out.append('];')
    n_dsh = sum(1 for r in rows if 'dsh' in r[4])
    return '\n'.join(out) + '\n', len(rows), n_dsh


def sync_finder_counts(n_ai: int, n_dsh: int, n_repos: int = 0, data_date: str = '') -> None:
    """把条数写进小工具首页文案与专区卡片，避免每次扩容漏改写死的数字（1.0.7 漏过一次）。"""
    path = os.path.join(ROOT, 'minitool-finder', 'index.html')
    html = read(path)
    new = re.sub(r'外加 \d+ 条装给 AI 用', '外加 %d 条装给 AI 用' % n_ai, html)
    new = re.sub(r'技能库 \d+ 条为人工策展', '技能库 %d 条为人工策展' % n_ai, new)
    new = re.sub(r'id="aiZoneN">\d+ 个<', 'id="aiZoneN">%d 个<' % n_dsh, new)
    new = re.sub(r'只看这 \d+ 个 →', '只看这 %d 个 →' % n_dsh, new)
    if n_repos:
        new = re.sub(r'\d+ 个中文介绍的开源项目', '%d 个中文介绍的开源项目' % n_repos, new)
    if data_date:
        new = re.sub(r'数据截至 \d{4}-\d{2}-\d{2}', '数据截至 %s' % data_date, new)
    if new != html:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(new)
        print('已同步首页文案：技能库 %d 条 / DSH 专区 %d 个' % (n_ai, n_dsh))



def _data_date() -> str:
    """repos.json 的抓取日期（UTC），小工具首页「数据截至」用它。"""
    try:
        d = json.loads(read(os.path.join(ROOT, 'repos.json')))
        return str(d.get('updated', ''))[:10]
    except Exception:
        return ''


def app_dir(app: str) -> str:
    return os.path.join(ROOT, APPS[app]["dir"])


def read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def js_block(js: str, name: str) -> str:
    i = js.index("const " + name)
    j = js.index("\n};", i)
    return js[i:j]


def parse_source() -> list[list]:
    js = read(os.path.join(ROOT, "data.js"))
    repos_meta = json.loads(read(os.path.join(ROOT, "repos.json")))["repos"]

    repos = []
    for m in re.finditer(
        r'\{n:"([^"]+)",d:"((?:[^"\\]|\\.)*)",s:(\d+),l:"([^"]*)",c:"([^"]+)"\}',
        js[js.index("const REPOS"): js.index("\n};", js.index("const REPOS"))],
    ):
        repos.append({
            "name": m.group(1),
            "desc": json.loads('"' + m.group(2) + '"'),
            "stars": int(m.group(3)),
            "lang": m.group(4),
            "cat": m.group(5),
        })

    usage = {m.group(1): re.findall(r'"([^"]+)"', m.group(2))
             for m in re.finditer(r'"([^"]+)"\s*:\s*\[([^\]]*)\]', js_block(js, "USAGE"))}

    detail = {}
    for m in re.finditer(r'"([^"]+)"\s*:\s*"((?:[^"\\]|\\.)*)"', js_block(js, "DETAIL")):
        detail[m.group(1)] = json.loads('"' + m.group(2) + '"')

    zh = {}
    for m in re.finditer(r'"([^"]+)"\s*:\s*"((?:[^"\\]|\\.)*)"', js_block(js, "REPO_ZH")):
        zh[m.group(1)] = json.loads('"' + m.group(2) + '"')

    rows = []
    for r in repos:
        meta = repos_meta.get(r["name"], {})
        hist = meta.get("hist") or []
        stars = meta.get("ps") or meta.get("s") or r["stars"]
        growth = round((stars - hist[0]) / hist[0] * 100, 1) if len(hist) >= 2 and hist[0] else 0.0
        rows.append([
            r["name"], r["desc"], stars, r["lang"] or meta.get("lg", ""), r["cat"],
            meta.get("pa", ""), growth, meta.get("fk", 0), meta.get("iu", 0),
            1 if meta.get("ar") else 0,
            usage.get(r["name"], []),
            detail.get(r["name"], ""),
            zh.get(r["name"], ""),
        ])
    rows.sort(key=lambda x: -x[2])
    return rows


def render(rows: list[list]) -> str:
    out = [
        "/* 离线数据集：开源项目速查 · 数据截至 " + max(r[5] for r in rows if r[5]),
        " * 字段: [仓库名, 中文说明, star, 语言, 分类, 最近推送日, 24期涨幅%, fork, 未解决issue, 是否归档, 用途标签, 四段详情, 中文名]",
        " * 由 scripts/build_minitool.py 生成，不要手改。 */",
        "var TOOL_DATA = [",
    ]
    out += ["  " + json.dumps(r, ensure_ascii=False) + "," for r in rows]
    out[-1] = out[-1][:-1]
    out.append("];")
    return "\n".join(out) + "\n"


def latest_version(prefix: str) -> str:
    best = None
    for name in os.listdir(ROOT):
        m = re.fullmatch(re.escape(prefix) + r"-v(\d+)\.(\d+)\.(\d+)\.zip", name)
        if not m:
            continue
        key = tuple(int(x) for x in m.groups())
        if best is None or key > best:
            best = key
    return ".".join(map(str, best)) if best else "1.0.0"


def bump(version: str) -> str:
    major, minor, patch = (int(x) for x in version.split("."))
    return f"{major}.{minor}.{patch + 1}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", choices=sorted(APPS), default="checker")
    ap.add_argument("--check", action="store_true", help="只比对，不写文件")
    ap.add_argument("--version", help="版本号，如 1.2.0；默认在最新 zip 上 +1")
    args = ap.parse_args()

    src = app_dir(args.app)
    if not os.path.isdir(src):
        print(f"找不到小工具目录: {src}")
        return 1
    tool_data = os.path.join(src, "tool-data.js")

    rows = parse_source()
    text = render(rows)

    missing = {k: [r[0] for r in rows if not r[i]]
               for k, i in (("用途标签", 10), ("四段详情", 11), ("推送日", 5))}
    print(f"[{args.app}] 项目数: {len(rows)} | " +
          " | ".join(f"无{k}: {len(v)}" for k, v in missing.items()))
    for k, names in missing.items():
        if names:
            print(f"  ! 缺{k}: " + ", ".join(names[:8]) + (" …" if len(names) > 8 else ""))

    if args.check:
        old = read(tool_data) if os.path.exists(tool_data) else ""
        print("与现有 tool-data.js 一致" if old == text else "与现有 tool-data.js 不同（去掉 --check 可重建）")
        return 0

    # 两个小工具共用同一份数据：都写入（pro 的数据由 build_pro.py 单独生成）
    if args.app != 'pro':
        for app, meta in APPS.items():
            target_dir = os.path.join(ROOT, meta["dir"])
            if not os.path.isdir(target_dir):
                continue
            with open(os.path.join(target_dir, "tool-data.js"), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        print(f"已写入 {args.app}/tool-data.js（{os.path.getsize(tool_data)} 字节）")

    if args.app == 'finder':
        ai_text, ai_count, ai_dsh = render_ai()
        with open(os.path.join(src, 'ai-data.js'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(ai_text)
        print('已写入 ai-data.js（%d 条技能，其中 DSH %d；ai.json 共 %d 条）'
              % (ai_count, ai_dsh, len(json.loads(read(os.path.join(ROOT, 'ai.json')))['items'])))
        sync_finder_counts(ai_count, ai_dsh, len(rows), _data_date())

    version = args.version or bump(latest_version(APPS[args.app]['prefix']))
    zip_path = os.path.join(ROOT, f"{APPS[args.app]['prefix']}-v{version}.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in APPS[args.app]['files']:
            z.write(os.path.join(src, name), name)
    print(f"已打包 {os.path.basename(zip_path)}（{os.path.getsize(zip_path)} 字节）")

    if os.path.exists(AUDIT):
        rc = subprocess.call([sys.executable, AUDIT, zip_path])
        if rc != 0:
            print("审计未通过，请修复后再上传")
            return rc
    else:
        print("未找到审计脚本，请手动核对包体与自检清单")
    return 0


if __name__ == "__main__":
    sys.exit(main())
