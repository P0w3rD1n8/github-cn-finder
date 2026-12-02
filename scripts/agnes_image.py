#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Agnes 生图接入（OpenAI 兼容的 /v1/images/generations）。

用法：
    python scripts/agnes_image.py --prompt "一只橘猫坐在窗台上" --out content/生图/橘猫.png
    python scripts/agnes_image.py --prompt "..." --size 1024x1024 --n 2

Key 读取顺序：
    1) 环境变量 AGNES_API_KEY
    2) 桌面上的 Anges-key.txt（默认位置，可用 --key-file 指定）
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import urllib.request

BASE = os.environ.get("AGNES_BASE_URL", "https://api.agnes-ai.cn/v1")
MODEL = os.environ.get("AGNES_IMAGE_MODEL", "agnes-image-2.5-flash")
DEFAULT_KEY_FILE = os.path.join(os.path.expanduser("~"), "Desktop", "Anges-key.txt")


def load_key(path: str) -> str:
    env = os.environ.get("AGNES_API_KEY", "").strip()
    if env:
        return env
    p = pathlib.Path(path)
    if not p.is_file():
        sys.exit(f"找不到 Key 文件：{path}（也可以设环境变量 AGNES_API_KEY）")
    key = p.read_text(encoding="utf-8").strip().splitlines()[0].strip()
    if not key:
        sys.exit(f"Key 文件是空的：{path}")
    return key


def generate(prompt: str, key: str, size: str, n: int, timeout: int) -> dict:
    body = json.dumps({"model": MODEL, "prompt": prompt, "n": n, "size": size}).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE}/images/generations",
        data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def download(url: str, dest: str) -> None:
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", help="图片保存路径；不给就只打印 URL")
    ap.add_argument("--size", default="1024x1024")
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--key-file", default=DEFAULT_KEY_FILE)
    ap.add_argument("--timeout", type=int, default=180)
    args = ap.parse_args()

    key = load_key(args.key_file)
    try:
        data = generate(args.prompt, key, args.size, args.n, args.timeout)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")
    except Exception as e:
        sys.exit(f"请求失败：{e}")

    items = data.get("data") or []
    if not items:
        sys.exit("返回里没有 data：" + json.dumps(data, ensure_ascii=False)[:400])

    print(f"task_id={data.get('task_id', '-')}  模型={MODEL}  尺寸={args.size}  张数={len(items)}")
    for i, it in enumerate(items):
        url = it.get("url") or ""
        print(f"[{i}] {url}")
        if args.out:
            dest = args.out if len(items) == 1 else reindex(args.out, i)
            if url:
                download(url, dest)
                print(f"    已保存 {dest}（{os.path.getsize(dest)} 字节）")
            elif it.get("b64_json"):
                import base64
                os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
                open(dest, "wb").write(base64.b64decode(it["b64_json"]))
                print(f"    已保存（base64）{dest}")
    return 0


def reindex(path: str, i: int) -> str:
    stem, ext = os.path.splitext(path)
    return f"{stem}-{i + 1}{ext}"


if __name__ == "__main__":
    sys.exit(main())
