#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Agnes 生视频接入（OpenAI Videos 兼容）。

流程：
    1) POST /v1/videos 创建任务（mode=text，size=720P）
    2) 队列满时每 20 秒重试一次（可配 --retry-interval / --max-retries）
    3) 轮询 GET /agnesapi?video_id=...&model_name=... 直到 completed
    4) 下载 mp4

用法：
    python scripts/agnes_video.py --prompt "雨夜街道，镜头缓慢推进" --out content/生视频/雨夜街道.mp4
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("AGNES_BASE_URL", "https://api.agnes-ai.cn/v1")
API_ROOT = BASE[:-3] if BASE.endswith("/v1") else BASE
MODEL = os.environ.get("AGNES_VIDEO_MODEL", "agnes-video-2.5-flash")
DEFAULT_KEY_FILE = os.path.join(os.path.expanduser("~"), "Desktop", "Anges-key.txt")

QUEUE_HINTS = ("队列", "排队", "繁忙", "busy", "queue", "full", "concurrent", "rate limit")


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


def post_json(url: str, payload: dict, key: str, timeout: int = 60) -> tuple[int, dict]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"raw": raw}


def get_json(url: str, key: str, timeout: int = 60) -> tuple[int, dict]:
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"raw": raw}


def is_queue_full(status: int, body: dict) -> bool:
    if status == 429:
        return True
    text = json.dumps(body, ensure_ascii=False).lower()
    return any(h in text for h in QUEUE_HINTS)


def create_task(prompt: str, key: str, seconds: str, size: str, aspect: str,
                retry_interval: int, max_retries: int) -> tuple[str, dict]:
    payload = {"model": MODEL, "prompt": prompt, "seconds": seconds,
               "mode": "text", "size": size, "aspect_ratio": aspect, "n": 1}
    for attempt in range(1, max_retries + 1):
        status, body = post_json(f"{BASE}/videos", payload, key)
        if status == 200 and (body.get("video_id") or body.get("id")):
            return (body.get("video_id") or body.get("id")), body
        if is_queue_full(status, body):
            print(f"[{attempt}/{max_retries}] 队列繁忙（HTTP {status}），{retry_interval}s 后重试…", flush=True)
            time.sleep(retry_interval)
            continue
        sys.exit(f"创建失败 HTTP {status}: {json.dumps(body, ensure_ascii=False)[:400]}")
    sys.exit(f"重试 {max_retries} 次仍是队列繁忙，稍后再试")


def poll(video_id: str, key: str, interval: float, timeout: int) -> dict:
    q = urllib.parse.urlencode({"video_id": video_id, "model_name": MODEL})
    url = f"{API_ROOT}/agnesapi?{q}"
    t0 = time.time()
    last = ""
    warned = False
    while time.time() - t0 < timeout:
        status, body = get_json(url, key)
        if status == 429:
            # 查询被限流：退避到至少 6 秒，只提示一次，避免刷屏
            if not warned:
                print("  查询被限流，改为每 6 秒查一次", flush=True)
                warned = True
            time.sleep(max(interval, 6.0))
            continue
        warned = False
        if status != 200:
            print(f"查询失败 HTTP {status}: {json.dumps(body, ensure_ascii=False)[:200]}", flush=True)
        else:
            st = body.get("status", "?")
            prog = body.get("progress", 0)
            msg = f"status={st} progress={prog}"
            if msg != last:
                print("  " + msg, flush=True)
                last = msg
            if st == "completed":
                return body
            if st == "failed":
                sys.exit("任务失败：" + json.dumps(body.get("error") or body, ensure_ascii=False)[:400])
        time.sleep(interval)
    sys.exit(f"超时（{timeout}s）仍未完成，video_id={video_id}")


def download(url: str, dest: str) -> None:
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as r, open(dest, "wb") as f:
        f.write(r.read())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", required=True, help="mp4 保存路径")
    ap.add_argument("--seconds", default="5", choices=[str(i) for i in range(4, 13)])
    ap.add_argument("--aspect", default="16:9",
                    choices=["21:9", "16:9", "4:3", "1:1", "3:4", "9:16"])
    ap.add_argument("--retry-interval", type=int, default=20)
    ap.add_argument("--max-retries", type=int, default=30)
    ap.add_argument("--poll-interval", type=float, default=2.0)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--key-file", default=DEFAULT_KEY_FILE)
    args = ap.parse_args()

    key = load_key(args.key_file)
    print(f"创建任务：model={MODEL} seconds={args.seconds}s size=720P aspect={args.aspect}", flush=True)
    video_id, created = create_task(args.prompt, key, args.seconds, "720P", args.aspect,
                                    args.retry_interval, args.max_retries)
    print(f"video_id={video_id}", flush=True)

    done = poll(video_id, key, args.poll_interval, args.timeout)
    url = done.get("url") or ""
    if not url:
        sys.exit("任务完成但没有 url：" + json.dumps(done, ensure_ascii=False)[:400])
    print(f"视频地址：{url}", flush=True)
    download(url, args.out)
    print(f"已保存 {args.out}（{os.path.getsize(args.out)} 字节）", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
