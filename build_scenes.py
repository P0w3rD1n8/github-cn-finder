#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_scenes.py — 问题场景页 + 关于/数据口径页

读取：scenes.json（人工策展）、data.js、repos.json
输出：scenes/index.html、scenes/<slug>.html、about.html
由 build_extra.py 调用，生成的页面会被加入 sitemap.xml。
"""
import datetime
import html as html_mod
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_pages as bp  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENES_FILE = os.path.join(ROOT, "scenes.json")
REPOS_FILE = os.path.join(ROOT, "repos.json")
SCENES_DIR = os.path.join(ROOT, "scenes")
ABOUT_FILE = os.path.join(ROOT, "about.html")
SITE = "GitHub 中文发现器"
BASE = bp.BASE_URL
GITHUB_REPO = "https://github.com/P0w3rD1n8/github-cn-finder"
EMAIL = "11589839@qq.com"

SCENES_CSS = r"""
/* 问题场景 / 关于：延续首页「纸上目录」的暖纸、宋体、细线与砖红 */
.container{max-width:900px;padding:36px 22px 70px}
.eyebrow,.scene-kicker{font-family:var(--mono);font-size:10.5px;letter-spacing:.07em;color:var(--text2);line-height:1.5}
.scene-kicker .accent{color:var(--accent)}
.scene-kicker .sep{margin:0 6px;opacity:.55}
.scene-hero{padding:8px 0 30px;border-bottom:1px solid var(--border)}
.scene-hero h1{font-family:var(--serif);font-size:clamp(31px,5.2vw,50px);line-height:1.22;font-weight:600;
  letter-spacing:-.012em;margin:15px 0 8px;text-wrap:balance}
.scene-subtitle{font-family:var(--serif);font-size:clamp(17px,2.2vw,21px);line-height:1.55;
  color:var(--text2);font-weight:400;margin:0 0 20px;text-wrap:balance}
.scene-deck{font-size:15.5px;line-height:1.92;max-width:45em;color:var(--text)}
.scene-meta{display:flex;flex-wrap:wrap;gap:6px 20px;margin-top:22px;font-family:var(--mono);font-size:10.5px;color:var(--text2)}
.scene-meta b{color:var(--text);font-weight:500}
.scene-fit{display:grid;grid-template-columns:1.08fr .92fr;gap:34px;padding:25px 0 27px;border-bottom:1px solid var(--border)}
.scene-fit .eyebrow{margin-bottom:11px;color:var(--accent)}
.scene-fit ul{list-style:none;margin:0;padding:0}
.scene-fit li{position:relative;padding-left:17px;margin:7px 0;font-size:13.5px;line-height:1.8;color:var(--text)}
.scene-fit li:before{content:"";position:absolute;left:0;top:.72em;width:7px;height:1px;background:var(--accent)}
.scene-fit .fit-skip p{font-size:13px;line-height:1.82;color:var(--text2)}
.scene-section{padding:33px 0 2px}
.section-head{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:17px}
.section-head h2,.scene-section>h2{font-family:var(--serif);font-size:23px;line-height:1.4;font-weight:600;margin:0}
.section-head .count{font-family:var(--mono);font-size:10.5px;color:var(--text2);white-space:nowrap}
.pick-list{border-top:1px solid var(--text)}
.pick-card{display:grid;grid-template-columns:48px 1fr;gap:12px;padding:25px 0 26px;border-bottom:1px solid var(--border)}
.pick-index{font-family:var(--mono);font-size:11px;color:var(--accent);padding-top:7px;letter-spacing:.02em}
.pick-head{display:flex;align-items:baseline;flex-wrap:wrap;gap:8px 13px}
.pick-head h3{font-family:var(--serif);font-size:22px;line-height:1.38;font-weight:600;margin:0}
.pick-head h3 a{color:var(--text);text-decoration:none}
.pick-head h3 a:hover{color:var(--accent);text-decoration:none}
.pick-role{display:inline-block;font-family:var(--mono);font-size:10px;letter-spacing:.02em;line-height:1.5;
  color:var(--text2);border:1px solid var(--border);border-radius:999px;padding:2px 9px;white-space:nowrap}
.pick-meta{display:flex;flex-wrap:wrap;gap:4px 14px;font-family:var(--mono);font-size:10px;color:var(--text2);margin-top:7px}
.pick-meta .pick-repo{color:var(--text2)}
.pick-why{font-size:14.5px;line-height:1.9;margin:12px 0 0}
.pick-limit{font-size:12.5px;line-height:1.8;color:var(--text2);margin:10px 0 0;padding-left:12px;border-left:2px solid var(--accent);max-width:48em}
.pick-limit b{color:var(--accent);font-weight:600}
.pick-links{display:flex;flex-wrap:wrap;gap:6px 20px;margin-top:11px;font-size:12px}
.pick-links a{color:var(--accent);text-decoration:none}
.pick-links a:hover{text-decoration:underline;text-underline-offset:3px}
.decision-list{border-top:1px solid var(--border)}
.decision{display:grid;grid-template-columns:minmax(0,1fr) 24px minmax(130px,auto);align-items:baseline;gap:8px;
  padding:13px 2px;border-bottom:1px solid var(--border);color:var(--text);text-decoration:none;font-size:13.5px;line-height:1.7}
.decision:hover{color:var(--accent);text-decoration:none}
.decision-arrow{color:var(--text2);font-family:var(--mono);font-size:11px;text-align:center}
.decision-pick{color:var(--accent);font-size:12.5px;text-align:right}
.scene-steps{list-style:none;counter-reset:scene-step;margin:5px 0 0;padding:0;border-top:1px solid var(--border)}
.scene-steps li{counter-increment:scene-step;display:grid;grid-template-columns:34px 1fr;gap:12px;
  padding:15px 0;border-bottom:1px solid var(--border);font-size:14px;line-height:1.85}
.scene-steps li:before{content:counter(scene-step,decimal-leading-zero);font-family:var(--mono);font-size:10.5px;
  color:var(--accent);padding-top:4px;letter-spacing:.03em}
.scene-caution{margin:28px 0 0;padding:17px 19px;background:var(--card);border-left:2px solid var(--accent)}
.scene-caution>b{display:block;font-family:var(--serif);font-size:16px;font-weight:600;margin-bottom:6px}
.scene-caution ul{margin:0;padding-left:18px}
.scene-caution li{font-size:12.5px;line-height:1.85;color:var(--text2);margin:4px 0}
.scene-foot{display:flex;align-items:flex-start;justify-content:space-between;gap:24px;flex-wrap:wrap;
  margin-top:40px;padding-top:18px;border-top:1px solid var(--text);font-size:12.5px}
.scene-foot-nav{display:flex;flex-wrap:wrap;gap:6px 22px;align-items:baseline}
.scene-foot-nav a{color:var(--text2);text-decoration:none}
.scene-foot-nav a:hover{color:var(--accent)}
.scene-next{display:flex;flex-direction:column;gap:4px;max-width:430px}
.scene-next a{color:var(--text);font-family:var(--serif);font-size:15px;text-decoration:none;line-height:1.55}
.scene-next a:hover{color:var(--accent)}
.scene-index-hero{padding:10px 0 29px;border-bottom:1px solid var(--border)}
.scene-index-hero h1{font-family:var(--serif);font-size:clamp(34px,5.6vw,56px);line-height:1.2;letter-spacing:-.014em;margin:15px 0 17px;font-weight:600}
.scene-index-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:40px;margin:8px 0 0}
.scene-card{display:flex;flex-direction:column;min-height:235px;padding:21px 0 20px;border-top:1px solid var(--border);
  color:var(--text);text-decoration:none}
.scene-card:nth-child(-n+2){border-top:1px solid var(--text)}
.scene-card:hover{color:var(--text);text-decoration:none}
.scene-card-top{display:flex;justify-content:space-between;gap:10px;font-family:var(--mono);font-size:10px;color:var(--text2);letter-spacing:.04em}
.scene-card-top .num{color:var(--accent)}
.scene-card h2{font-family:var(--serif);font-size:22px;line-height:1.42;font-weight:600;margin:16px 0 5px;text-wrap:balance}
.scene-card-title{font-family:var(--serif);font-size:14.5px;line-height:1.65;color:var(--text2);margin-bottom:13px}
.scene-card-promise{font-size:12.5px;line-height:1.75;color:var(--text);margin:0 0 18px}
.scene-card:hover h2{color:var(--accent)}
.scene-card-foot{display:flex;justify-content:space-between;align-items:baseline;margin-top:auto;padding-top:10px;
  border-top:1px dashed var(--border);font-family:var(--mono);font-size:10.5px;color:var(--text2)}
.scene-card-foot .arrow{color:var(--accent);font-size:15px}
.scene-index-note{margin-top:26px;padding:18px 0 0;border-top:1px solid var(--border);font-size:13px;line-height:1.85;color:var(--text2)}
.scene-index-note b{color:var(--text);font-weight:500}
.about-facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;border-bottom:1px solid var(--border);padding:26px 0 24px}
.about-fact{padding:0 20px;border-left:1px solid var(--border)}
.about-fact:first-child{padding-left:0;border-left:0}
.about-fact span{display:block;font-family:var(--mono);font-size:10px;letter-spacing:.05em;color:var(--text2);margin-bottom:5px}
.about-fact b{display:block;font-family:var(--serif);font-size:29px;line-height:1.25;font-weight:600;font-variant-numeric:tabular-nums}
.about-fact b.small{font-size:17px;line-height:1.9;white-space:nowrap}
.about-toc{display:flex;flex-wrap:wrap;gap:6px 19px;padding:18px 0 0;font-family:var(--mono);font-size:10.5px}
.about-toc a{color:var(--text2);text-decoration:none}
.about-toc a:hover{color:var(--accent)}
.prose{font-size:14px;line-height:1.92}
.prose p{margin:0 0 12px}
.prose p:last-child{margin-bottom:0}
.prose strong{font-weight:600;color:var(--text)}
.prose ul,.prose ol{margin:5px 0 0;padding-left:21px}
.prose li{margin:8px 0;padding-left:2px}
.prose li::marker{color:var(--accent);font-family:var(--mono);font-size:11px}
.prose .muted{color:var(--text2);font-size:13px}
.prose code{font-family:var(--mono);font-size:11.5px;color:var(--text);border-bottom:1px solid var(--border);padding:0 2px}
.about-callout{margin:8px 0 0;padding:15px 17px;background:var(--card);border-left:2px solid var(--accent);font-size:13px;line-height:1.85;color:var(--text2)}
.about-callout b{color:var(--text);font-weight:600}
.about-actions{display:flex;flex-wrap:wrap;gap:10px;margin:4px 0 16px}
.about-actions .btn{padding:10px 17px;font-size:13px}
.about-small-links{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12.5px;margin:0 0 16px}
.about-small-links a{color:var(--text2);text-decoration:none;border-bottom:1px solid var(--border);padding-bottom:2px}
.about-small-links a:hover{color:var(--accent);border-color:var(--accent)}
@media(max-width:680px){
  .container{padding:26px 17px 56px}
  .scene-fit{grid-template-columns:1fr;gap:20px;padding:21px 0}
  .scene-index-grid{grid-template-columns:1fr}
  .scene-card{min-height:0;padding:19px 0 18px}
  .scene-card:nth-child(2){border-top:1px solid var(--border)}
  .about-facts{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 0}
  .about-fact:nth-child(3){padding-left:0;border-left:0}
  .about-fact b{font-size:26px}
  .about-fact b.small{font-size:16px}
  .pick-card{grid-template-columns:30px 1fr;gap:8px}
  .pick-head h3{font-size:20px}
  .pick-index{padding-top:5px}
  .decision{grid-template-columns:1fr auto;gap:2px 10px}
  .decision-arrow{display:none}
  .decision-pick{grid-column:1/-1;text-align:left;font-size:12px}
  .scene-foot{gap:18px}
}
@media(max-width:400px){
  .pick-head h3{font-size:18.5px}
  .pick-role{font-size:9.5px}
}
"""


def esc(s):
    return html_mod.escape(str(s), quote=True)


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _page(title, desc, body, canonical):
    # 延迟导入：build_extra 的 main() 会在运行时导入本模块
    import build_extra as be
    return be.page(title, desc, body, canonical, extra_css=SCENES_CSS)


def _date_ok(s):
    try:
        datetime.date.fromisoformat(str(s))
        return True
    except Exception:
        return False


def load_scenes():
    payload = load_json(SCENES_FILE, {"scenes": []})
    scenes = payload.get("scenes") or []
    if not scenes:
        raise ValueError("scenes.json 没有场景")
    if not _date_ok(payload.get("updated", "")):
        raise ValueError("scenes.json updated 日期格式应为 YYYY-MM-DD")
    seen_slugs = set()
    seen_repos = set()
    required = ("slug", "nav", "kicker", "question", "title", "promise", "deck", "fit", "skip", "picks", "choose", "steps", "cautions")
    for i, sc in enumerate(scenes, 1):
        for k in required:
            if not sc.get(k):
                raise ValueError(f"场景 #{i} 缺少 {k}")
        slug = sc["slug"]
        if not re_slug(slug):
            raise ValueError(f"场景 slug 不合法：{slug}")
        if slug in seen_slugs:
            raise ValueError(f"场景 slug 重复：{slug}")
        seen_slugs.add(slug)
        if not (3 <= len(sc["picks"]) <= 5):
            raise ValueError(f"场景 {slug} 推荐数量应在 3–5 个")
        pick_repos = set()
        for p in sc["picks"]:
            for k in ("repo", "role", "why", "limit"):
                if not p.get(k):
                    raise ValueError(f"场景 {slug} 推荐缺少 {k}")
            repo = p["repo"]
            if repo.count("/") != 1:
                raise ValueError(f"场景 {slug} 仓库名不合法：{repo}")
            if repo in pick_repos:
                raise ValueError(f"场景 {slug} 重复推荐：{repo}")
            pick_repos.add(repo)
            if repo in seen_repos:
                raise ValueError(f"推荐项目跨场景重复：{repo}")
            seen_repos.add(repo)
        for c in sc["choose"]:
            if not c.get("need") or c.get("repo") not in pick_repos:
                raise ValueError(f"场景 {slug} 的 choose 引用了不在推荐里的项目：{c.get('repo')}")
    return payload


def re_slug(slug):
    return bool(slug) and all(ch.islower() or ch.isdigit() or ch == "-" for ch in slug) and not slug.startswith("-") and not slug.endswith("-")


def _repo_parts(n):
    owner, repo = n.split("/", 1)
    return owner, repo


def project_href(n):
    owner, repo = _repo_parts(n)
    return f"{BASE}/p/{owner}-{repo}.html"


def github_href(n):
    return "https://github.com/" + n


def _snapshot(repo_meta):
    updated = str(repo_meta.get("updated") or "")
    return updated[:10] if updated else ""


def _snapshot_long(repo_meta):
    updated = str(repo_meta.get("updated") or "")
    if len(updated) >= 16 and "T" in updated:
        return updated[:10] + " " + updated[11:16] + " UTC"
    return updated[:10] or "未知"


def _validate_against_catalog(scenes, data):
    by_name = {r["n"]: r for r in data["repos"]}
    for sc in scenes:
        for p in sc["picks"]:
            if p["repo"] not in by_name:
                raise ValueError(f"场景 {sc['slug']} 推荐了不在精选库里的项目：{p['repo']}")
                # 不自动收录，避免场景页绕开站点收录与校验流程


def _pick_html(idx, pick, data, repo_meta, by_name):
    n = pick["repo"]
    r = by_name[n]
    m = repo_meta.get(n, {})
    zh = data["repo_zh"].get(n) or _repo_parts(n)[1]
    stars = int(m.get("s", r.get("s") or 0) or 0)
    lang = m.get("lg") or r.get("l") or ""
    cat = r.get("c") or ""
    meta_bits = [f'<span class="pick-repo">{esc(n)}</span>', f"<span>★ {stars:,}</span>"]
    if lang:
        meta_bits.append(f"<span>{esc(lang)}</span>")
    if cat:
        meta_bits.append(f"<span>{esc(cat)}</span>")
    return (
        f'<article class="pick-card" id="pick-{idx}">'
        f'<div class="pick-index">{idx:02d}</div>'
        '<div class="pick-main">'
        f'<div class="pick-head"><h3><a href="{esc(project_href(n))}">{esc(zh)}</a></h3>'
        f'<span class="pick-role">{esc(pick["role"])}</span></div>'
        f'<div class="pick-meta">{"".join(meta_bits)}</div>'
        f'<p class="pick-why">{esc(pick["why"])}</p>'
        f'<p class="pick-limit"><b>别忽略：</b>{esc(pick["limit"])}</p>'
        f'<div class="pick-links"><a href="{esc(project_href(n))}">看中文详情 →</a>'
        f'<a href="{esc(github_href(n))}" target="_blank" rel="noopener">GitHub 原仓库 ↗</a></div>'
        '</div></article>'
    )


def _scene_page(sc, idx, total, scenes, data, repo_meta, by_name, updated, snapshot):
    picks = sc["picks"]
    slug = sc["slug"]
    zh_by_repo = {p["repo"]: data["repo_zh"].get(p["repo"]) or p["repo"] for p in picks}
    pick_html = "".join(_pick_html(i, p, data, repo_meta, by_name) for i, p in enumerate(picks, 1))
    anchor_by_repo = {p["repo"]: i for i, p in enumerate(picks, 1)}

    fit = "".join(f"<li>{esc(x)}</li>" for x in sc["fit"])
    choices = "".join(
        f'<a class="decision" href="#pick-{anchor_by_repo[c["repo"]]}">'
        f'<span class="decision-need">{esc(c["need"])}</span>'
        f'<span class="decision-arrow">→</span>'
        f'<span class="decision-pick">{esc(zh_by_repo[c["repo"]])}</span></a>'
        for c in sc["choose"]
    )
    steps = "".join(f"<li>{esc(x)}</li>" for x in sc["steps"])
    cautions = "".join(f"<li>{esc(x)}</li>" for x in sc["cautions"])
    nxt = scenes[(idx - 1 + 1) % total]
    next_html = (
        '<div class="scene-next"><span class="eyebrow">下一题</span>'
        f'<a href="{BASE}/scenes/{esc(nxt["slug"])}.html">{esc(nxt["question"])} →</a></div>'
    )
    body = f"""
<article class="scene" data-scene="{esc(slug)}">
  <header class="scene-hero">
    <div class="scene-kicker"><span class="accent">{esc(sc["kicker"])}</span><span class="sep">/</span>问题 {idx:02d} · 共 {total:02d}</div>
    <h1>{esc(sc["question"])}</h1>
    <p class="scene-subtitle">{esc(sc["title"])}</p>
    <p class="scene-deck">{esc(sc["deck"])}</p>
    <div class="scene-meta"><span>人工核对 <b>{esc(updated)}</b></span><span>星标与仓库数据 <b>{esc(snapshot)}</b></span><span><b>{len(picks)}</b> 个方案</span></div>
  </header>

  <section class="scene-fit" aria-label="适用与不适用">
    <div class="fit-good"><div class="eyebrow">适合你，如果</div><ul>{fit}</ul></div>
    <div class="fit-skip"><div class="eyebrow">先别急着上</div><p>{esc(sc["skip"])}</p></div>
  </section>

  <section class="scene-section" id="picks" aria-label="推荐方案">
    <div class="section-head"><h2>先看这 {len(picks)} 个</h2><span class="count">按上手顺序排 · 不是付费排名</span></div>
    <div class="pick-list">{pick_html}</div>
  </section>

  <section class="scene-section" id="choose" aria-label="快速选择">
    <div class="section-head"><h2>如果只想快速决定</h2><span class="count">点一行，跳到上面的方案</span></div>
    <div class="decision-list">{choices}</div>
  </section>

  <section class="scene-section" id="start" aria-label="上手步骤">
    <div class="section-head"><h2>第一次上手，就按这几步</h2></div>
    <ol class="scene-steps">{steps}</ol>
  </section>

  <div class="scene-caution"><b>别忽略这几件事</b><ul>{cautions}</ul></div>

  <footer class="scene-foot">
    <div class="scene-foot-nav">
      <a href="{BASE}/scenes/">← 全部问题场景</a>
      <a href="{BASE}/about.html">怎么选、数据口径与纠错</a>
      <a href="{BASE}/">回首页</a>
    </div>
    {next_html}
  </footer>
</article>
"""
    title = f"{sc['question']}｜{sc['kicker']} - {SITE}"
    desc = f"{sc['title']} {sc['promise']}。{sc['deck']}"
    canonical = f"{BASE}/scenes/{slug}.html"
    return _page(title, desc, body, canonical)


def _index_page(payload, data, repo_meta):
    scenes = payload["scenes"]
    updated = payload["updated"]
    snap_date = _snapshot(repo_meta)
    picks_total = sum(len(s["picks"]) for s in scenes)
    cards = []
    for i, sc in enumerate(scenes, 1):
        cards.append(
            f'<a class="scene-card" href="{BASE}/scenes/{esc(sc["slug"])}.html">'
            f'<div class="scene-card-top"><span><span class="num">{i:02d}</span> / {len(scenes):02d} · {esc(sc["kicker"])}</span><span>按问题找</span></div>'
            f'<h2>{esc(sc["question"])}</h2>'
            f'<div class="scene-card-title">{esc(sc["title"])}</div>'
            f'<p class="scene-card-promise">{esc(sc["promise"])}</p>'
            f'<div class="scene-card-foot"><span>{len(sc["picks"])} 个方案</span><span class="arrow">→</span></div>'
            '</a>'
        )
    body = f"""
<header class="scene-index-hero">
  <div class="scene-kicker"><span class="accent">按问题找</span><span class="sep">/</span>问题场景 · 最近核对 {esc(updated)}</div>
  <h1>先说你的麻烦，<br>再挑开源工具。</h1>
  <p class="scene-deck">不是按分类翻目录。这里从一个具体麻烦开始：哪个先试、适合谁、什么情况下别用，一次讲清。每个方案都来自站内现有的 {len(data["repos"])} 个精选项目，理由和局限都可核对。</p>
  <div class="scene-meta"><span><b>{len(scenes)}</b> 个问题</span><span><b>{picks_total}</b> 个方案</span><span>全部人工挑选，不按付费排序</span><span>数据快照 <b>{esc(snap_date)}</b></span></div>
</header>

<div class="scene-index-grid">{''.join(cards)}</div>

<div class="scene-index-note">
  <p><b>每个场景不是简单列清单。</b>你会看到：先别急着上的情况、每个方案的优点和局限、按需求快速选一行的对照，以及第一次上手的三步。项目功能更新很快，页面顶部标了人工核对日期；动手前仍请以官方仓库为准。</p>
  <p style="margin-top:8px"><b>没有你的问题？</b> <a href="{BASE}/about.html#feedback">告诉我还缺什么 →</a>　<b>想先看全部项目？</b> <a href="{BASE}/list.html">全部精选 →</a>　<a href="{BASE}/about.html">我们怎么选 →</a></p>
</div>

<footer class="scene-foot">
  <div class="scene-foot-nav"><a href="{BASE}/">← 回首页</a><a href="{BASE}/about.html">关于与数据口径</a><a href="{BASE}/c/">按场景分类的合辑</a></div>
</footer>
"""
    desc = f"按问题找开源工具：旧安卓再利用、AI 编程助手装备、本地 AI、PDF 办公、保存视频、密码管理、清爽上网、画图做 PPT。{len(scenes)} 个真实场景，{picks_total} 个方案。"
    return _page(f"按问题找 · 问题场景 - {SITE}", desc, body, f"{BASE}/scenes/")


def _issue_url(title, body_text):
    q = urllib.parse.urlencode({"title": title, "body": body_text})
    return f"{GITHUB_REPO}/issues/new?{q}"


def _about_page(payload, data, repo_meta):
    scenes = payload["scenes"]
    updated = payload["updated"]
    repo_count = len(data["repos"])
    names = {r["n"] for r in data["repos"]}
    # 镜像表键名在 data.js 中全部小写（首页用 mkey = r.n.toLowerCase() 查），这里沿用同一口径
    mirror_keys = {str(k).lower() for k in (set(data.get("gc", {})) | set(data.get("gt", {})))}
    mirror_count = len({n.lower() for n in names} & mirror_keys)
    scene_picks = len({p["repo"] for sc in scenes for p in sc["picks"]})
    snap_long = _snapshot_long(repo_meta)
    snap_date = _snapshot(repo_meta)
    rec_url = _issue_url(
        "[推荐] 一个值得收录的项目",
        "项目地址（GitHub）：\n\n它能解决什么具体问题：\n\n最适合谁用：\n\n你实际用过吗？在什么系统上：\n",
    )
    fix_url = _issue_url(
        "[纠错] 页面/介绍/数据有问题",
        "页面链接：\n\n哪里不对：\n\n依据（官方文档/截图/当前页面）：\n",
    )
    mailto = "mailto:" + EMAIL + "?subject=" + urllib.parse.quote("GitHub 中文发现器反馈")
    body = f"""
<header class="scene-hero">
  <div class="scene-kicker"><span class="accent">关于本站</span><span class="sep">/</span>独立维护 · 不是 GitHub 官方 · 精选而非全量</div>
  <h1>这些项目，<br>是怎么被挑出来的？</h1>
  <p class="scene-subtitle">不敢说收全了，至少把“为什么收、信息从哪来、哪里可能错”讲清楚。</p>
  <p class="scene-deck">GitHub 中文发现器是一个个人维护的中文开源导航，想帮不懂英文、也不是程序员的普通人少走一点弯路：先看懂它解决什么问题，再决定要不要装、去哪里找。它不追求收全，更在意每条介绍是否说人话、场景是否真实。</p>
</header>

<div class="about-facts">
  <div class="about-fact"><span>收录精选项目</span><b>{repo_count}</b></div>
  <div class="about-fact"><span>有国内镜像直达</span><b>{mirror_count}</b></div>
  <div class="about-fact"><span>问题场景</span><b>{len(scenes)}</b></div>
  <div class="about-fact"><span>最近人工核对</span><b class="small">{esc(updated)}</b></div>
</div>

<nav class="about-toc" aria-label="本页目录">
  <a href="#who">谁在维护</a><a href="#how">怎么选进来</a><a href="#data">数据口径</a><a href="#mirrors">国内镜像</a><a href="#feedback">纠错与推荐</a>
</nav>

<section class="scene-section" id="who">
  <div class="section-head"><h2>谁在维护，不是什么</h2><span class="count">ABOUT / 01</span></div>
  <div class="prose">
    <p>这是一个个人兴趣项目，和 GitHub 官方没有关系，也不是 GitHub 中文版或被收录项目的代理。你可以把这里当作一份持续更新的中文选品笔记；发现错误、想推荐好项目，欢迎直接反馈。</p>
    <p class="muted">站内有本地小工具版本，也有可离线阅读的网页。本站不是任何被收录项目的作者或赞助方，页面上的 GitHub 版权与许可以原仓库为准。</p>
  </div>
</section>

<section class="scene-section" id="how">
  <div class="section-head"><h2>一条项目怎么进来</h2><span class="count">ABOUT / 02</span></div>
  <div class="prose">
    <ol>
      <li><strong>先看具体用处，不只看星标。</strong> 它能不能解决一类人的真实问题？同领域已经有好几个选择时，它有什么不同、适合什么阶段用？只有热度而说不清用途的，不优先收。</li>
      <li><strong>读官方说明，再用中文重写。</strong> 介绍里的功能和限制主要来自项目 README/官方文档；写成“应用场景 / 主要功能 / 适合平台 / 怎么开始”。不确定或没实测的地方，不写成保证。</li>
      <li><strong>分开人工整理与程序数据。</strong> 中文简介、场景推荐、上手步骤是人工整理的；星标、fork、issue、语言、最近提交等由程序抓取。两者互相补充，但都可能变旧或有偏差。</li>
      <li><strong>校验后再上线，周更留痕。</strong> 收录时检查仓库存在、分类/详情/人群标签齐全，之后持续记录星标快照和变更历史。站点是<strong>精选库</strong>，不是开源项目大全或权威排行榜。</li>
    </ol>
    <div class="about-callout"><b>关于“人工挑选”的诚实说明：</b> 选品有明显主观取舍，也会漏掉好项目；某个项目没被收录，不代表它不好。场景页里标“人工核对 {esc(updated)}”，指推荐文案与注意事项在该日整理，不表示每个项目都在当天逐项实测，也不保证其长期稳定、安全或适合你的具体情况。</div>
  </div>
</section>

<section class="scene-section" id="data">
  <div class="section-head"><h2>数据从哪来、什么时候更新</h2><span class="count">ABOUT / 03</span></div>
  <div class="prose">
    <ul>
      <li><strong>仓库数据：</strong>由 GitHub Actions 从 GitHub 公共 API 抓取，写入 <code>repos.json</code>。当前快照时间：<strong>{esc(snap_long)}</strong>（UTC）。页面上的星标等数字来自这份快照，与 GitHub 实时页面可能有延迟。</li>
      <li><strong>变量说明：</strong>★ 是星标数，反映热度和关注度，不等于质量；“未解决 issue”包含问题与部分待处理项，数量多可能是装机量大、维护者忙，也可能只是标签没清，不能单独判定项目好坏；最近提交日期只说明仓库何时有动静。</li>
      <li><strong>星标快照：</strong>每周记录全库星标，生成每周精选和涨星榜；历史涨星不代表未来表现。榜单没有任何付费排名。</li>
      <li><strong>人工文案：</strong>最近一批新项目与问题场景在 <strong>{esc(updated)}</strong> 整理；较早条目保留整理当时的信息。项目功能、价格、平台、许可证和安装方式都可能更新，动手前请以原仓库当前文档为准。</li>
    </ul>
  </div>
</section>

<section class="scene-section" id="mirrors">
  <div class="section-head"><h2>“国内镜像直达”是什么意思</h2><span class="count">ABOUT / 04</span></div>
  <div class="prose">
    <p>对部分项目，我们额外指向 <strong>GitCode / Gitee</strong> 等第三方平台上的同步仓库，方便网络条件受限的读者先打开看看。目前 {repo_count} 个收录项目中有 {mirror_count} 个带这种直达链接。</p>
    <p>这些镜像<strong>不是本站自建，也不是 GitHub 官方服务</strong>，由对应平台或维护者同步。它们可能比原仓库旧、缺少 Release/文档，甚至随时失效；第三方页面的下载或推广内容也不由本站控制。真正准备下载、部署或商用时，请回到原 GitHub 仓库核对 LICENSE、版本和发布包，并自行评估风险。</p>
  </div>
</section>

<section class="scene-section" id="feedback">
  <div class="section-head"><h2>发现错误，或想推荐一个项目</h2><span class="count">ABOUT / 05</span></div>
  <div class="prose" style="margin-bottom:17px">
    <p>反馈不用写得很正式：给出链接、说清哪里不对或它解决什么问题就够了。我每一条都会看，但不能保证都及时回复或一定收录。</p>
  </div>
  <div class="about-actions">
    <a class="btn" href="{esc(rec_url)}" target="_blank" rel="noopener">推荐一个项目 ↗</a>
    <a class="btn ghost" href="{esc(fix_url)}" target="_blank" rel="noopener">报告介绍或数据错误 ↗</a>
  </div>
  <div class="about-small-links">
    <a href="mailto:{EMAIL}">或发邮件：{EMAIL}（点开邮件客户端）</a>
    <a href="{GITHUB_REPO}/issues" target="_blank" rel="noopener">查看已有反馈</a>
    <a href="{GITHUB_REPO}" target="_blank" rel="noopener">站点的 GitHub 仓库</a>
  </div>
  <div class="about-callout"><b>隐私提醒：</b>不要在公开 issue 里贴密码、密钥、身份证号或未公开的客户资料；截图请先打码。本站使用百度统计记录匿名访问数据（页面浏览、来源渠道），用于了解内容受欢迎程度，不读取你的收藏和搜索内容；收藏只保存在你自己的浏览器本地。</div>
</section>

<div class="scene-caution"><b>最后的免责声明</b><ul>
  <li>本站为个人兴趣项目，内容仅供学习与选品参考，不构成推荐、担保、法律或安全审计意见。使用任何开源项目前，请阅读其官方文档和许可证，自行评估风险（尤其涉及安装运行、自托管、支付或隐私数据）。</li>
  <li>如果你通过镜像或第三方下载站获得安装包，请先核对原始仓库的发布记录与校验值；不要运行来历不明的“加速版”“破解版”。</li>
</ul></div>

<footer class="scene-foot">
  <div class="scene-foot-nav"><a href="{BASE}/">← 回首页</a><a href="{BASE}/scenes/">按问题找 →</a><a href="{BASE}/weekly/">每周精选</a><a href="{BASE}/timeline/">更新记录</a></div>
</footer>
"""
    desc = f"GitHub 中文发现器的选品与数据口径：谁在维护、项目怎么收录、数据从哪来、国内镜像是什么、如何纠错与推荐。当前收录 {repo_count} 个精选项目，人工核对 {updated}。"
    return _page(f"关于本站 · 怎么选与数据口径 - {SITE}", desc, body, f"{BASE}/about.html")


def build_all(data):
    payload = load_scenes()
    scenes = payload["scenes"]
    _validate_against_catalog(scenes, data)
    repo_meta = load_json(REPOS_FILE, {"repos": {}})
    meta_by_name = repo_meta.get("repos") or {}
    by_name = {r["n"]: r for r in data["repos"]}
    # 场景用到的仓库必须真的有有效数据；宁可构建失败，也不上线一个空推荐
    for sc in scenes:
        for p in sc["picks"]:
            if p["repo"] not in meta_by_name:
                raise ValueError(f"repos.json 没有场景推荐数据：{p['repo']}")
    os.makedirs(SCENES_DIR, exist_ok=True)
    updated = payload["updated"]
    snap_date = _snapshot(repo_meta)
    for i, sc in enumerate(scenes, 1):
        html_text = _scene_page(sc, i, len(scenes), scenes, data, meta_by_name, by_name, updated, snap_date)
        with open(os.path.join(SCENES_DIR, sc["slug"] + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(html_text)
    with open(os.path.join(SCENES_DIR, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(_index_page(payload, data, repo_meta))
    with open(ABOUT_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(_about_page(payload, data, repo_meta))
    slugs = [sc["slug"] for sc in scenes]
    extra = [("scenes/", "weekly", "0.9"), ("about.html", "monthly", "0.6")]
    extra += [(f"scenes/{slug}.html", "monthly", "0.8") for slug in slugs]
    return slugs, extra, sum(len(sc["picks"]) for sc in scenes)


def main():
    data = bp.load_data()
    slugs, extra, n = build_all(data)
    print(f"✅ 问题场景 {len(slugs)} 个 / 推荐引用 {n} 条 / 关于页 1 个（sitemap 将增加 {len(extra)} 条）")


if __name__ == "__main__":
    main()
