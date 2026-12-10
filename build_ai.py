#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_ai.py — AI 技能库子页生成器（v1.45.0）

读取：ai.json（人工策展：仓库 / 中文名 / 干什么 / 谁需要 / 适配平台 / 用途 / 装法 / 是否自用）
输出：ai/index.html
用法：python build_ai.py
纯标准库；幂等。
"""
import html as html_mod
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_pages as bp  # noqa: E402  复用 PAGE_CSS / esc / BASE_URL

ROOT = os.path.dirname(os.path.abspath(__file__))
AI_FILE = os.path.join(ROOT, "ai.json")
OUT_DIR = os.path.join(ROOT, "ai")
BASE = bp.BASE_URL
SITE = "GitHub 中文发现器"

SRC = {
    "official": ("◆", "官方", "s-off"),
    "bigco": ("▲", "大厂", "s-big"),
    "community": ("●", "社区", "s-com"),
}

AI_CSS = """
/* v1.45.1：顶栏定高 48px —— 吸顶的筛选条要正好贴在这条线下面，
   否则 top:0 会让筛选条钻到顶栏底下，只露出半行（用户反馈「贴边线」）。 */
:root{--head:48px}
.site-head{height:var(--head);padding:0 16px;box-sizing:border-box}
.wrap{max-width:760px;margin:0 auto;padding:0 16px 24px}
.nav2{display:flex;gap:16px;font-size:13px;padding:14px 0 0}
.nav2 a{color:var(--accent);text-decoration:none}
h1{font-size:23px;margin:18px 0 6px;line-height:1.35}
.sub{color:var(--text2);font-size:13px;line-height:1.7;margin:0 0 14px}
.lead{background:var(--card);border:1px solid var(--border);border-left:3px solid var(--accent);
  border-radius:8px;padding:12px 14px;font-size:13px;line-height:1.75;margin:14px 0}
.lead b{color:var(--text)}
/* v1.46.0：DSH 专区。单独一块，不做成子页 —— 子页会把 42 条拆到另一个入口，
   新人从搜索进来还是落在这页，专区只是给老用户一个直达按钮。 */
.zone{background:linear-gradient(180deg,rgba(127,127,127,.10),rgba(127,127,127,.02));
  border:1px solid var(--border);border-left:3px solid var(--accent);
  border-radius:9px;padding:13px 15px;margin:18px 0 2px}
.zone .zh-h{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
.zone .zt{font-size:15px;font-weight:600;color:var(--text)}
.zone .zn{font-size:12px;color:var(--accent);border:1px solid var(--border);
  border-radius:10px;padding:1px 8px;line-height:1.6}
.zone p{margin:8px 0 11px;font-size:13px;line-height:1.75;color:var(--text2)}
.zone p b{color:var(--text)}
.zone .zb{display:inline-block;font-size:13px;padding:6px 14px;border-radius:7px;
  background:var(--accent);color:#fff;text-decoration:none;line-height:1.6}
.zone .zb:hover{filter:brightness(1.1)}
.zone .zm{font-size:12px;color:var(--text2);margin-left:12px;text-decoration:none;
  border-bottom:1px dashed var(--border)}
h2.sec{font-size:15px;margin:26px 0 10px;display:flex;align-items:baseline;gap:8px}
h2.sec .m{font-size:12px;color:var(--text2);font-weight:400}
.filters{position:sticky;top:var(--head);z-index:5;background:var(--bg);
  padding:12px 0 14px;box-shadow:0 8px 12px -8px rgba(0,0,0,.65);margin-bottom:2px}
.frow{display:flex;gap:6px;flex-wrap:wrap;margin:5px 0}
.frow .lab{font-size:12px;color:var(--text2);line-height:26px;width:34px;flex:none}
.chip{font-size:12px;padding:4px 11px;border-radius:14px;border:1px solid var(--border);
  background:var(--card);color:var(--text2);cursor:pointer;user-select:none;line-height:1.5}
.chip:hover{border-color:var(--accent);color:var(--text)}
.chip.on{background:var(--accent);border-color:var(--accent);color:#fff}
.count{font-size:12px;color:var(--text2);margin:10px 0 2px}
.cards{display:grid;gap:10px;margin:8px 0 0}
.card{position:relative;background:var(--card);border:1px solid var(--border);border-radius:10px;padding:13px 15px}
.card:hover{border-color:var(--accent)}
.card .top{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding-right:26px}
/* 星数和心形绑成一组，一起靠右；分开放会被 margin-left:auto 挤到下一行 */
.card .right{margin-left:auto;display:flex;align-items:center;gap:4px;flex:0 0 auto}
.card .zh{font-size:15px;font-weight:600}
/* v1.45.2：仓库地址原来只是 11.5px 灰字，看不出能点 —— 做成带 ↗ 的胶囊 */
.card .rn{display:inline-flex;align-items:center;gap:3px;font-size:11.5px;color:var(--accent);
  text-decoration:none;border:1px solid var(--border);border-radius:999px;padding:1px 8px 1px 7px;
  background:var(--bg);white-space:nowrap;line-height:1.7}
.card .rn:hover{border-color:var(--accent)}
.card .rn .ext{font-size:10px;opacity:.75}
.card .fav.on{filter:none;opacity:1}
.card .fav:active{transform:scale(.9)}
.card .st{margin-left:0;font-size:11.5px;color:var(--star)}
.card .fav{position:absolute;top:12px;right:12px;background:none;border:none;padding:0;cursor:pointer;
  font-size:15px;line-height:1;filter:grayscale(1);opacity:.55;transition:opacity .15s}
.card .w{font-size:13.5px;line-height:1.65;margin:7px 0 0;color:var(--text)}
.card .who{font-size:12.5px;color:var(--text2);line-height:1.6;margin:5px 0 0}
.card .tags{display:flex;gap:5px;flex-wrap:wrap;margin:9px 0 0}
.tag{font-size:11px;padding:2px 8px;border-radius:5px;background:rgba(88,166,255,.12);color:var(--accent)}
.tag.u{background:rgba(240,180,41,.12);color:var(--star);margin-left:auto}
.tag.m{background:rgba(63,185,80,.14);color:#3fb950}
.card .tags .fit{font-size:11px;color:var(--text2);margin-right:2px;line-height:1.9}
.src{font-size:10.5px;padding:1px 7px;border-radius:4px;line-height:1.6;white-space:nowrap;vertical-align:2px}
.s-off{background:rgba(88,166,255,.16);color:#58a6ff}
.s-big{background:rgba(163,113,247,.16);color:#a371f7}
.s-com{background:rgba(139,148,158,.14);color:var(--text2)}
.card .w{font-size:13.5px;line-height:1.65;margin:7px 0 0;color:var(--text)}
.card .x{font-size:12px;color:#d29922;line-height:1.6;margin:6px 0 0}
.legend{font-size:11.5px;color:var(--text2);margin:6px 0 0;display:flex;gap:12px;flex-wrap:wrap}
.card .how{font-size:12px;color:var(--text2);margin:8px 0 0;padding-top:8px;border-top:1px dashed var(--border);line-height:1.6}
.card .how b{color:var(--text);font-weight:500}
.card .x{font-size:12px;color:#d29922;line-height:1.6;margin:5px 0 0}
.empty{color:var(--text2);font-size:13px;padding:20px 0}
.guide{font-size:13px;line-height:1.9;color:var(--text2);margin:8px 0 0}
.guide code{background:var(--card);border:1px solid var(--border);border-radius:4px;padding:1px 5px;font-size:12px;color:var(--text)}
.guide b{color:var(--text)}
.rule{background:var(--card);border:1px solid var(--border);border-radius:9px;padding:12px 15px;
  font-size:12.5px;line-height:1.8;color:var(--text2);margin:14px 0 0}
.rule b{color:var(--text)}
footer{margin-top:26px;font-size:12px;color:var(--text2);line-height:1.9}
footer a{color:var(--accent);text-decoration:none}
@media(min-width:640px){h1{font-size:27px}.guide{columns:2;column-gap:26px}}
/* ===== v1.49.0 纸上目录：与主站 index.html 同一套 token 与版式 ===== */
:root{--serif:"Songti SC","STSong","Noto Serif SC","Source Han Serif SC",Georgia,serif;
  --mono:ui-monospace,SFMono-Regular,"Cascadia Code",Menlo,Consolas,monospace}
html[data-theme="light"]{--bg:#f7f4ee;--card:#fffdf8;--text:#1f1b16;--text2:#6f6558;
  --border:#ddd6c9;--accent:#b23a26;--star:#96501f;--nav:rgba(247,244,238,.94)}
html[data-theme="dark"]{--bg:#131211;--card:#191817;--text:#e8e4dc;--text2:#9a958c;
  --border:#2c2a27;--accent:#e2603c;--star:#c98a4b;--nav:rgba(19,18,17,.94)}
.wrap{max-width:1120px}
h1{font-family:var(--serif);font-size:38px;font-weight:600;margin:34px 0 8px;letter-spacing:.005em}
.sub{font-size:13px;line-height:1.75}
.nav2{padding:18px 0 0;gap:22px;font-size:12px}
.nav2 a{color:var(--text2)}
.nav2 a:hover{color:var(--accent);text-decoration:none}
.lead{background:none;border:0;border-top:1px solid var(--border);border-bottom:1px solid var(--border);
  border-left:0;border-radius:0;padding:14px 0;margin:20px 0;color:var(--text2);font-size:12.5px}
.zone{background:none;border:0;border-top:1px solid var(--border);border-bottom:1px solid var(--border);
  border-radius:0;padding:14px 0;margin:20px 0 2px}
.zone .zt{font-family:var(--serif);font-size:17px}
.zone .zn{border:0;border-radius:0;padding:0;color:var(--text2);font-size:10.5px;font-family:var(--mono)}
.zone p{color:var(--text2);font-size:12.5px}
.zone .zb{background:none;border:0;border-bottom:1px solid var(--accent);border-radius:0;
  padding:0 0 2px;color:var(--accent);font-weight:500;font-size:13px}
.zone .zb:hover{filter:none}
.zone .zm{border:0;color:var(--text2);font-size:11.5px}
h2.sec{font-family:var(--serif);font-size:18px;margin:36px 0 10px;
  border-bottom:1px solid var(--text);padding-bottom:10px}
.filters{box-shadow:none;border-bottom:1px solid var(--border);padding:14px 0 16px;margin-bottom:0}
.frow{gap:18px;margin:8px 0;align-items:center}
.frow .lab{width:auto;line-height:1.6;font-size:10.5px;font-family:var(--mono);
  letter-spacing:.04em;align-self:center}
.chip{background:none;border:0;border-radius:0;padding:0 0 2px;font-size:12.5px;
  color:var(--text2);border-bottom:1px solid transparent}
.chip:hover{color:var(--text)}
.chip.on{background:none;border:0;border-bottom-color:var(--accent);color:var(--text);font-weight:500}
.count{font-family:var(--mono);font-size:11px}
.cards{grid-template-columns:1fr;gap:0}
.card{background:none;border:0;border-bottom:1px solid var(--border);border-radius:0;padding:18px 0}
.card:hover{border-color:var(--border)}
.card .top{padding-right:0;gap:12px}
.card .zh{font-family:var(--serif);font-size:17px;font-weight:600}
.card .rn{display:inline;border:0;border-radius:0;padding:0;background:none;
  font-family:var(--mono);font-size:10.5px;color:var(--text2)}
.card .rn:hover{color:var(--accent)}
.card .st{font-family:var(--mono);font-size:10.5px;color:var(--text2)}
.card .fav{position:static;font-size:11px;filter:none;opacity:1;color:var(--text2);
  font-family:inherit;line-height:1.4;border-bottom:1px solid transparent;padding:0 0 1px}
.card .fav.on{color:var(--accent);border-bottom-color:var(--accent)}
.card .w{font-size:13px;color:var(--text2);margin-top:8px}
.card .who{font-size:11.5px;color:var(--text2);opacity:.9}
.card .tags{margin-top:10px;gap:16px;align-items:baseline}
.tag{background:none;color:var(--text2);font-size:11px;padding:0;border-radius:0}
.tag.u{background:none;color:var(--text2);margin-left:auto}
.tag.m{background:none;color:var(--accent)}
.card .tags .fit{font-size:10.5px;font-family:var(--mono);color:var(--text2)}
.src{background:none !important;font-family:var(--mono);font-size:10.5px;padding:0;color:var(--text2)}
.card .how{border-top:0;padding-top:0;margin-top:8px;font-size:11.5px;color:var(--text2)}
.card .how b{color:var(--text);font-weight:500}
.card .x{color:var(--star);font-size:11.5px}
.site-head{background:var(--bg);border-bottom:1px solid var(--border);padding:0}
.site-head .logo{font-family:var(--serif);font-weight:600;font-size:16px;letter-spacing:.01em}
.site-head .back{color:var(--text2);font-size:12px}
.tabbar{background:var(--nav);border-top:1px solid var(--border)}
@media(min-width:960px){
  .cards{grid-template-columns:1fr 1fr;column-gap:64px}
  .tabbar{display:none}
  body{padding-bottom:24px}
  .filters{top:0}
}
.guide code{background:none;border:0;border-bottom:1px solid var(--border);border-radius:0;
  padding:0 2px;font-family:var(--mono)}
.rule{background:none;border:0;border-top:1px solid var(--border);border-radius:0;padding:14px 0}
footer{margin-top:36px;border-top:1px solid var(--border);padding-top:16px;font-size:11.5px}
"""



def esc(s):
    return html_mod.escape(str(s), quote=True)


def fmt_star(n):
    return f"{n/1000:.1f}k" if n >= 1000 else str(n)


def build():
    d = json.load(open(AI_FILE, encoding="utf-8"))
    items = d["items"]
    plats = {p["id"]: p["zh"] for p in d["plats"]}
    uses = {u["id"]: u["zh"] for u in d["uses"]}
    hows = d["hows"]
    by_n = {i["n"]: i for i in items}

    # ---- 筛选条 ----
    def chips(kind, mapping, first="全部"):
        out = [f'<span class="chip on" data-{kind}="all">{first}</span>']
        cnt = {}
        for it in items:
            if kind == "plat":
                for p in it["p"]:
                    cnt[p] = cnt.get(p, 0) + 1
            else:
                cnt[it["u"]] = cnt.get(it["u"], 0) + 1
        for k, label in mapping.items():
            c = cnt.get(k, 0)
            if not c:
                continue
            out.append(f'<span class="chip" data-{kind}="{esc(k)}">{esc(label)}<span style="opacity:.6"> {c}</span></span>')
        return "".join(out)

    # ---- 卡片 ----
    cards = []
    for it in sorted(items, key=lambda x: (x["u"], -x["s"])):
        tags = "".join(f'<span class="tag">{esc(plats[p])}</span>' for p in it["p"])
        use_tag = f'<span class="tag u">{esc(uses[it["u"]])}</span>'
        mine = '<span class="tag m">作者在用</span>' if it.get("mine") else ""
        glyph, label, cls = SRC.get(it.get("src", "community"), SRC["community"])
        src_badge = f'<span class="src {cls}" title="来源：{esc(label)}">{glyph} {esc(label)}</span>'
        note = f'<p class="x">注意：{esc(it["x"])}</p>' if it.get("x") else ""
        cards.append(
            f'<article class="card" id="{esc(it["n"])}" data-p="{esc(" ".join(it["p"]))}" data-u="{esc(it["u"])}">'
            f'<div class="top"><span class="zh">{esc(it["zh"])}</span>{src_badge}'
            f'<a class="rn" href="https://github.com/{esc(it["n"])}" target="_blank" rel="noopener" '
            f'title="打开 GitHub 仓库">{esc(it["n"])}<span class="ext">↗</span></a>'
            f'<span class="right"><span class="st">★ {fmt_star(it["s"])}</span>'
            f'<button class="fav" data-n="{esc(it["n"])}" data-zh="{esc(it["zh"])}" '
            f'data-s="{it["s"]}" data-u="{esc(uses[it["u"]])}" '
            f'data-p="{esc(" / ".join(plats[p] for p in it["p"]))}" '
            f'aria-label="收藏" aria-pressed="false">收藏</button></span></div>'
            f'<p class="w">{esc(it["w"])}</p>'
            f'<p class="who">适合：{esc(it["who"])}</p>'
            f'<div class="tags"><span class="fit">适配</span>{tags}{use_tag}{mine}</div>'
            f'<p class="how"><b>怎么装：</b>{esc(hows.get(it["h"], ""))}</p>'
            f'{note}'
            f'</article>'
        )

    dsh_n = sum(1 for i in items if "dsh" in i["p"])

    # 主站项目数不写死：它一直在涨，写死过一次就再也对不上了
    try:
        n_site = len(bp.load_data()["repos"])
    except Exception:
        n_site = 183
    body = f"""
<div class="wrap">
 <div class="nav2"><a href="{BASE}/">← 回首页</a><a href="{BASE}/list.html">全部项目</a><a href="#dsh">DSH 专区</a><a href="{BASE}/weekly/">每周涨星</a></div>
 <h1>AI 技能库</h1>
 <p class="sub">这里是「装进 AI 助手里的东西」——skill、插件、MCP 服务器。和主站的 {n_site} 个开源项目分开收，因为那是装给你自己的软件，这些是装给 AI 的。</p>

 <div class="lead">
  <b>为什么单独一页：</b>主站按「干什么用」分类开源项目，但技能和插件不是软件，它们的分类轴是<b>装给哪个 AI</b> + <b>解决什么问题</b>。混在一起会两头都搜不到。
 </div>

 <div class="zone" id="dsh">
  <div class="zh-h"><span class="zt">DeepSeek Harness 专区</span><span class="zn">{dsh_n} 个</span></div>
  <p><b>DSH 跟别家不是一个路数。</b>Claude Code、Codex、Cursor 基本只能加 MCP，DSH 是万物皆插件：界面、输入框、浏览器、手机端、开机自启都能换，所以这一栏长得最快，也最容易挑花眼。<b>先想清楚要换掉哪一块</b>，再往下翻。</p>
  <a class="zb" href="?p=dsh">只看这 {dsh_n} 个 →</a>
  <a class="zm" href="{BASE}/ai/">还是看全部 {len(items)} 个</a>
 </div>

 <h2 class="sec" id="all">全部 {len(items)} 个 <span class="m">按平台和用途筛</span></h2>
 <div class="filters">
  <div class="frow"><span class="lab">平台</span>{chips("plat", plats)}</div>
  <div class="frow"><span class="lab">用途</span>{chips("use", uses)}</div>
  <div class="legend"><span><span class="src s-off">◆ 官方</span> 平台厂商自己出的</span>
   <span><span class="src s-big">▲ 大厂</span> 公司团队出品</span>
   <span><span class="src s-com">● 社区</span> 个人开发者</span></div>
 </div>
 <div class="count" id="cnt">共 {len(items)} 个</div>
 <div class="cards" id="cards">{''.join(cards)}</div>
 <div class="empty" id="empty" style="display:none">没有符合条件的，换个筛选试试。</div>

 <h2 class="sec">装之前先看这四条</h2>
 <div class="rule">
  <b>一、技能是「给 AI 的提示词」，不是代码。</b>它不会让你的模型变强，只会让模型按某种套路干活。模型本身不行，装什么都没有。<br>
  <b>二、别一次装十个。</b>每个技能都会往上下文里占地方，装多了互相抢指令，效果反而比裸装差。<br>
  <b>三、装之前看一眼它要什么权限。</b>能读文件、能执行命令、能联网的技能，等于把你的机器交给别人写的提示词。用 <a href="#NVIDIA/SkillSpector" style="color:var(--accent)">SkillSpector</a> 这类工具先扫一遍。<br>
  <b>四、看更新日期。</b>这个生态三个月就换代，2025 年的技能在 2026 年可能连语法都对不上。本页只收最近三个月有提交的。
 </div>

 <h2 class="sec">各平台装在哪</h2>
 <div class="guide">
  <b>Claude Code</b><br>插件：<code>/plugin</code> 打开市场搜名字；技能：放进 <code>.claude/skills/</code>；MCP：<code>claude mcp add</code>。<br>
  <b>Codex</b>：技能目录 <code>.codex/</code>，MCP 走 <code>~/.codex/config.toml</code>。<br>
  <b>Cursor</b>：规则放项目内 <code>.cursor/rules/</code>，MCP 在设置里加。<br>
  <b>DeepSeek Harness</b>：插件市场里直接搜；手动装则解压到工作区 <code>.skill/</code>。<br>
  <b>其他客户端</b>：只要是 MCP 客户端，配置里加一条命令即可，和上面几家通用。
 </div>

 <div class="rule">
  <b>收录标准</b>：能装在至少一个主流代理上 · 最近三个月有提交 · 不是纯链接清单（清单类单列）· 简介里写清适配哪个 AI，不用再点进仓库猜。<br>
  <b>数据</b>：星数和更新时间取自 GitHub，最后核对 {esc(d["updated"])}。技能类仓库改得快，装之前以仓库 README 为准。
 </div>

 <footer>
  共 {len(items)} 个 · 更新于 {esc(d["updated"])} · <a href="https://github.com/P0w3rD1n8/github-cn-finder">项目源码</a> · <a href="{BASE}/">回到发现器</a>
 </footer>
</div>
<script>
(function(){{
  var plats = document.querySelectorAll('[data-plat]'),
      uses  = document.querySelectorAll('[data-use]'),
      cards = [].slice.call(document.querySelectorAll('.card')),
      cnt   = document.getElementById('cnt'),
      empty = document.getElementById('empty'),
      curP = 'all', curU = 'all';
  function apply(){{
    var n = 0;
    cards.forEach(function(c){{
      var okP = curP === 'all' || (' ' + c.dataset.p + ' ').indexOf(' ' + curP + ' ') > -1;
      var okU = curU === 'all' || c.dataset.u === curU;
      var show = okP && okU;
      c.style.display = show ? '' : 'none';
      if (show) n++;
    }});
    cnt.textContent = '共 ' + n + ' 个' + (n === {len(items)} ? '' : '（已筛选）');
    empty.style.display = n ? 'none' : '';
  }}
  plats.forEach(function(el){{ el.addEventListener('click', function(){{
    plats.forEach(function(x){{ x.classList.remove('on'); }}); el.classList.add('on');
    curP = el.dataset.plat; apply();
  }}); }});
  uses.forEach(function(el){{ el.addEventListener('click', function(){{
    uses.forEach(function(x){{ x.classList.remove('on'); }}); el.classList.add('on');
    curU = el.dataset.use; apply();
  }}); }});
  // 支持 ?u=code&p=cc 直达
  var q = new URLSearchParams(location.search);
  var pu = q.get('u'), pp = q.get('p');
  if (pu) {{ var t = document.querySelector('[data-use="' + pu + '"]'); if (t) t.click(); }}
  if (pp) {{ var t2 = document.querySelector('[data-plat="' + pp + '"]'); if (t2) t2.click(); }}
  // ?p=dsh 时把标题换成专区版：同一页，只是收窄了范围，别让人以为跳走了
  if (pp === 'dsh') {{
    var h1 = document.querySelector('h1'), sb = document.querySelector('.sub');
    if (h1) h1.textContent = 'DSH 专区';
    if (sb) sb.textContent = 'DeepSeek Harness 的插件：能换界面、换输入框、换浏览器，也能装进手机。下面是全部 {len(items)} 个里筛出的 {dsh_n} 个，点「平台」的「全部」回到完整列表。';
    document.title = 'DSH 专区 · {dsh_n} 个 DeepSeek Harness 插件与技能';
  }}
}})();
</script>
"""

    FAV_SCRIPT = """<script>
/* v1.45.2 技能收藏；v1.45.3 加写保护 —— 11-30 那次收藏被清空的教训：
   读不出来的时候绝不写。宁可这次点不动，也不覆盖还存在的收藏。 */
(function(){
  var KEY = "gh_favs_ai", SNAP = "gh_favs_ai_snap";
  var corrupt = false, warned = false;
  function backup(k){
    try{ var raw = localStorage.getItem(k); if(raw) localStorage.setItem(k + "_bak_" + Date.now(), raw); }catch(e){}
  }
  function load(){
    var st = { names: new Set(), snap: {} };
    var rawF = null, rawS = null;
    try{ rawF = localStorage.getItem(KEY); rawS = localStorage.getItem(SNAP); }
    catch(e){ corrupt = true; return st; }
    if(rawF){
      try{
        var v = JSON.parse(rawF);
        if(Array.isArray(v)) st.names = new Set(v.filter(function(x){ return typeof x === "string"; }));
        else { corrupt = true; backup(KEY); }
      }catch(e){ corrupt = true; backup(KEY); }
    }
    if(rawS){
      try{
        var o = JSON.parse(rawS);
        if(o && typeof o === "object" && !Array.isArray(o)) st.snap = o;
        else { corrupt = true; backup(SNAP); }
      }catch(e){ corrupt = true; backup(SNAP); }
    }
    return st;
  }
  function write(k, val){
    var raw = JSON.stringify(val);
    try{ localStorage.setItem(k, raw); return localStorage.getItem(k) === raw; }
    catch(e){ return false; }
  }
  var state = load();
  function paint(){
    var bs = document.querySelectorAll(".card .fav");
    for(var i = 0; i < bs.length; i++){
      var b = bs[i], on = state.names.has(b.dataset.n);
      b.textContent = on ? "已收藏" : "收藏";
      b.className = on ? "fav on" : "fav";
      b.setAttribute("aria-pressed", on ? "true" : "false");
      b.setAttribute("aria-label", on ? "取消收藏" : "收藏");
    }
  }
  document.addEventListener("click", function(ev){
    var b = ev.target.closest ? ev.target.closest(".card .fav") : null;
    if(!b) return;
    var n = b.dataset.n;
    // 每次点击都重读一遍：别的标签页改过之后，不能用旧数据覆盖
    var st = load();
    if(st.names.has(n)){ st.names.delete(n); delete st.snap[n]; }
    else {
      st.names.add(n);
      st.snap[n] = { zh: b.dataset.zh, s: +b.dataset.s || 0, u: b.dataset.u || "", p: b.dataset.p || "" };
    }
    var okS = write(SNAP, st.snap);
    var okF = write(KEY, Array.from(st.names));
    if(!okF || !okS){
      alert("收藏没能存到本机（隐私模式或存储已满）。这次点击没有生效，原有收藏没动。");
      state = load(); paint();
      return;
    }
    if(corrupt && !warned){
      warned = true;
      alert("本机原有的技能收藏数据有损坏，已备份到 localStorage 的 *_bak_ 键。显示或保存可能不全，建议到「我的」页核对一下。");
    }
    state = st; paint();
  });
  window.addEventListener("storage", function(ev){
    if(ev.key === SNAP || ev.key === KEY){ corrupt = false; state = load(); paint(); }
  });
  paint();
})();
</script>
"""

    page = (
        '<!DOCTYPE html>\n<html lang="zh-CN" data-theme="dark">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
        '<script>(function(){var t="dark";try{var s=localStorage.getItem("gh_theme");t=(s==="light"||s==="dark")?s:(matchMedia("(prefers-color-scheme: light)").matches?"light":"dark");}catch(e){}document.documentElement.dataset.theme=t;})();</script>\n'
        "<title>AI 技能库 · 装给 AI 的 skill、插件和 MCP 服务器</title>\n"
        '<meta name="description" content="按平台和用途整理的 AI 技能库：Claude Code、Codex、Cursor、DeepSeek Harness 的 skill、插件与 MCP 服务器中文说明，写清每个装完会发生什么、适合哪个 AI。">\n'
        f'<link rel="canonical" href="{BASE}/ai/">\n'
        f'<link rel="icon" href="{BASE}/icon.svg" type="image/svg+xml">\n'
        '<meta name="theme-color" content="#0d1117">\n'
        '<meta property="og:title" content="AI 技能库 · 装给 AI 的 skill、插件和 MCP">\n'
        f'<meta property="og:description" content="{len(items)} 个 AI 技能与插件，按平台和用途整理，每个都写清装完会发生什么。">\n'
        f'<meta property="og:url" content="{BASE}/ai/">\n'
        '<meta property="og:type" content="website">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        f"<style>\n{bp.PAGE_CSS}{AI_CSS}\n</style>\n"
        "</head>\n<body>\n"
        f'<header class="site-head"><span class="logo">{SITE}</span>'
        f'<a class="back" href="{BASE}/">← 返回首页</a></header>\n'
        + body +
        "\n" + FAV_SCRIPT +
        "\n" + bp.render_nav("ai") +
        "</body>\n</html>\n"
    )

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print(f"✅ ai/index.html · {len(items)} 个 · {len(page)} 字节")


if __name__ == "__main__":
    build()