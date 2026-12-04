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
}

# ---- 小工具专用口径（网站不受影响）----
# 1.0.7 被平台「综合审核」驳回（2026-12-04），与 1.0.6 的差异只有 25 条新条目，
# 所以把措辞最容易被判违规的几条按平台口径收一收：能删的删，能改的改成中性描述。
# 网站 ai/ 页仍用 ai.json 原文（网站不过平台审核）。
TOOL_DROP = {
    'DSH-APP/DSHA': '「免 ROOT / 免 Termux + 完整 Ubuntu」易被判为绕过系统限制',
    'helloHub1212/dsh-windows-mcp': '「操作桌面、点按钮、虚拟机里试」易被判为外挂类',
}

TOOL_REWRITE = {
    'liguobao/ds-harness-remote': {
        'w': '用 DSH 插件机制做的远程方案：电脑、手机、网页都能连回本机。',
        'x': '等于把本机开放给外部访问，只在可信网络里开，访问口令先设好。',
    },
    'Fei-Craft/DS-Bot': {
        'w': '给 DSH 配一组长期在线的机器人：主 bot 之外，还能让它们分工处理任务。',
        'x': '长期在线的 bot 会持续吃 token，先算清一天的开销再挂。',
    },
    'omdsh-dev/dsh-browser': {
        'w': '一个 Chrome 侧边栏扩展，让 DSH 直接操作浏览器页面，不靠截图识别。',
        'x': '它能动的页面就是你当前开着的那些，权限范围先想清楚。',
    },
    'DDDMUC/dsh-free-search': {
        'w': '给 DSH 加一个不需要额外申请搜索接口的联网搜索。',
        'x': '公共通道通常有频率限制，重活还是配一个自己的。',
    },
    'ysr666/dsh-vision-router': {
        'w': '给纯文本的 DSH 加一双眼睛：内置一条视觉链，需要时把图转给视觉模型。',
        'x': '这条链要排队，急用会等。',
    },
    'elysia395/dsh-wallpaper-engine': {
        'w': '把本机的动态壁纸搬进 DSH 网页界面，场景壁纸用内置开源引擎实时渲染。',
    },
    'MeteorNOX/DeepSeek-Balance-Whale-Widget': {
        'w': '挂在界面右下角的小鲸鱼，实时显示余额，能拖拽吸附。',
        'x': '要读你的余额信息，装之前确认它把数据发到哪。',
    },
    'shaobeichen/dsh-pocket': {
        'w': '电脑上跑 dsh web，手机扫码就能同步看进度。',
        'x': '别把它开放给不可信的网络，鉴权先配好。',
    },
}


def render_ai() -> tuple[str, int]:
    """ai.json -> 发现器小工具的 ai-data.js（离线技能库）。返回 (文本, 实际条数)。"""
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
    rows.sort(key=lambda r: -r[8])
    if dropped:
        print('小工具口径：按平台审核剔除 %d 条（%s）' % (dropped, '、'.join(TOOL_DROP)))
    out = [
        '/* 离线数据集：装给 AI 用的 skill / 插件 / MCP · %d 条 · 整理日期 %s' % (len(rows), d.get('updated', '')),
        ' * 字段: [仓库, 中文名, 干什么, 适合谁, 平台id数组, 用途id, 装法id, 注意, star, 是否作者在用, 来源, 最近推送]',
        ' * 由 scripts/build_minitool.py 从 ai.json 生成（小工具口径：TOOL_DROP / TOOL_REWRITE），不要手改。 */',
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


def sync_finder_counts(n_ai: int, n_dsh: int) -> None:
    """把条数写进小工具首页文案与专区卡片，避免每次扩容漏改写死的数字（1.0.7 漏过一次）。"""
    path = os.path.join(ROOT, 'minitool-finder', 'index.html')
    html = read(path)
    new = re.sub(r'外加 \d+ 条装给 AI 用', '外加 %d 条装给 AI 用' % n_ai, html)
    new = re.sub(r'技能库 \d+ 条为人工策展', '技能库 %d 条为人工策展' % n_ai, new)
    new = re.sub(r'id="aiZoneN">\d+ 个<', 'id="aiZoneN">%d 个<' % n_dsh, new)
    new = re.sub(r'只看这 \d+ 个 →', '只看这 %d 个 →' % n_dsh, new)
    if new != html:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(new)
        print('已同步首页文案：技能库 %d 条 / DSH 专区 %d 个' % (n_ai, n_dsh))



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

    # 两个小工具共用同一份数据：都写入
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
        sync_finder_counts(ai_count, ai_dsh)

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
