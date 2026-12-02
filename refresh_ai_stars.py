#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""refresh_ai_stars.py — 刷新 AI 技能库的星数与更新时间（v1.45.0）

只改 ai.json 里的 s（星数）和 d（最后提交日期），不动人工策展的文字。
CI 里每几小时跑一次；本地跑也可以（无 token 时走匿名额度，56 个请求够用）。
用法：python refresh_ai_stars.py
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
AI_FILE = os.path.join(ROOT, "ai.json")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

HEADERS = {"User-Agent": "gh-cn-finder-ai-refresh", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEADERS["Authorization"] = "Bearer " + TOKEN


def fetch(full_name):
    url = "https://api.github.com/repos/" + full_name
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    d = json.load(open(AI_FILE, encoding="utf-8"))
    changed, failed, stale = 0, [], []
    for it in d["items"]:
        try:
            repo = fetch(it["n"])
        except urllib.error.HTTPError as e:
            failed.append(f'{it["n"]}({e.code})')
            # 404 / 451 = 仓库没了或私有化，标记但不删（人工再决定）
            continue
        except Exception as e:  # noqa: BLE001
            failed.append(f'{it["n"]}({type(e).__name__})')
            continue
        s, p = repo.get("stargazers_count", 0), (repo.get("pushed_at") or "")[:10]
        if it.get("s") != s or it.get("d") != p:
            it["s"], it["d"] = s, p
            changed += 1
        if p and p < "2026-09-01":
            stale.append(f'{it["n"]}({p})')
        time.sleep(0.35)

    if changed:
        d["updated"] = time.strftime("%Y-%m-%d")
        json.dump(d, open(AI_FILE, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print(f"刷新完成：{len(d['items'])} 个，变动 {changed} 个")
    if failed:
        print("取不到：" + "、".join(failed))
    if stale:
        print("⚠️ 超过三个月没更新（考虑下架）：" + "、".join(stale))
    return 0


if __name__ == "__main__":
    sys.exit(main())
