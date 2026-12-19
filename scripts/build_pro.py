#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 GitHub 中文发现器 Pro 的离线数据 pro-data.js。

来源：data.js（人工策展的中文名/说明/四段详情/用途标签）+ repos.json（star 历史）
产出：minitool-finder-pro/pro-data.js
      minitool-finder-pro/ai-data.js（与免费版同一份，复制自 minitool-finder/）

字段（数组顺序）：
  0 仓库全名   1 中文名   2 中文说明   3 star   4 语言   5 分类   6 最近推送日
  7 24 期涨幅% 8 7 日涨幅（绝对值，可能为负）  9 fork  10 未解决 issue  11 是否归档
  12 用途标签[]  13 四段详情  14 全拼（小写，无空格）  15 首字母
  16 新手任务数（good first issue，扫描所得，可能为 null）
  17 上手方式（点点就用/装软件/敲命令）  18 上手耗时（<10min/半小时/1小时+）
  19 硬性要求[]（gpu/key/docker）

上手方式与耗时：优先取 content/发现器Pro-成本校准.json 的人工校准值，
没校准的按语言/分类/安装包标记推断（推断值有偏差，页面会注明「估算」）。
"""
import json
import os
import re
import shutil
import sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'minitool-finder-pro')
COST = os.path.join(ROOT, 'content', '发现器Pro-成本校准.json')
# Pro 专属补充项目（站点与免费版不收录，不入库）：完整字段由人工写，这里只合并
EXTRA = os.path.join(ROOT, 'content', '发现器Pro-补充项目.json')

# 没人工校准时的推断规则：内容型仓库=点点就用；py 项目=敲命令；有安装包=装软件
APP_WORDS = ('安装包', '桌面客户端', '桌面端', '桌面版', '一键安装', '图形界面', '下载安装', '客户端版')
INSTALL_LANGS = ('Dart', 'Kotlin', 'C#', 'Swift')
INSTALL_CATS = ('办公与效率', '影音与直播', '游戏娱乐', '文件与系统', '手机 App')

def guess_cost(name, lang, cat, desc):
    low = name.lower()
    if cat == '学编程' or 'awesome' in low or 'roadmap' in low:
        return '点点就用', '<10min', []
    if any(w in (desc or '') for w in APP_WORDS) or lang in INSTALL_LANGS or cat in INSTALL_CATS:
        return '装软件', '<10min', []
    return '敲命令', '半小时', []

try:
    from pypinyin import lazy_pinyin, Style
except ImportError:
    print('缺 pypinyin：先建 venv 并 pip install pypinyin', file=sys.stderr)
    raise


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def block(js, name):
    i = js.index('const ' + name)
    j = js.index('\n};', i)
    return js[i:j]


def py_of(text):
    """返回 (全拼, 首字母)；非汉字原样保留为分隔。"""
    if not text:
        return '', ''
    full = ''.join(lazy_pinyin(text, style=Style.NORMAL, errors='default'))
    ini = ''.join(lazy_pinyin(text, style=Style.FIRST_LETTER, errors='default'))
    full = re.sub(r'[^a-z0-9]', '', full.lower())
    ini = re.sub(r'[^a-z0-9]', '', ini.lower())
    return full, ini


def main():
    js = read(os.path.join(ROOT, 'data.js'))
    meta = json.loads(read(os.path.join(ROOT, 'repos.json')))['repos']

    # 新手任务数量（.tmp-pw/contrib.json，由 .tmp-pw/scan_contrib.py 扫 GitHub search API 得到）
    gfi = {}
    gfi_path = os.path.join(ROOT, '.tmp-pw', 'contrib.json')
    if os.path.exists(gfi_path):
        try:
            gfi = {k: v for k, v in json.loads(read(gfi_path)).items()
                   if isinstance(v, int)}
        except Exception:
            gfi = {}

    repos = []
    for m in re.finditer(r'\{n:"([^"]+)",d:"((?:[^"\\]|\\.)*)",s:(\d+),l:"([^"]*)",c:"([^"]+)"\}',
                         block(js, 'REPOS')):
        repos.append({
            'n': m.group(1),
            'd': json.loads('"' + m.group(2) + '"'),
            's': int(m.group(3)),
            'l': m.group(4),
            'c': m.group(5),
        })

    usage = {m.group(1): re.findall(r'"([^"]+)"', m.group(2))
             for m in re.finditer(r'"([^"]+)"\s*:\s*\[([^\]]*)\]', block(js, 'USAGE'))}
    detail = {m.group(1): json.loads('"' + m.group(2) + '"')
              for m in re.finditer(r'"([^"]+)"\s*:\s*"((?:[^"\\]|\\.)*)"', block(js, 'DETAIL'))}
    zh = {m.group(1): json.loads('"' + m.group(2) + '"')
          for m in re.finditer(r'"([^"]+)"\s*:\s*"((?:[^"\\]|\\.)*)"', block(js, 'REPO_ZH'))}

    cost_map = {}
    try:
        if os.path.exists(COST):
            cost_map = json.loads(read(COST))
            cost_map.pop('_meta', None)
    except Exception:
        cost_map = {}

    rows = []
    no_hist = 0
    for r in repos:
        m = meta.get(r['n'], {})
        hist = m.get('hist') or []
        stars = m.get('ps') or m.get('s') or r['s']
        d24 = stars - hist[0] if len(hist) >= 2 else None
        d7 = stars - hist[-8] if len(hist) >= 8 else None
        if not hist:
            no_hist += 1
        growth = round(d24 / hist[0] * 100, 1) if d24 is not None and hist[0] else None
        name_zh = zh.get(r['n'], '')
        full, ini_py = py_of(name_zh)
        c = cost_map.get(r['n'])
        if c:
            easy, ctime, needs = c.get('easy', ''), c.get('cost', ''), c.get('needs', [])
            curated = 1
        else:
            easy, ctime, needs = guess_cost(r['n'], r['l'] or m.get('lg', ''), r['c'], r['d'])
            curated = 0
        rows.append([
            r['n'], name_zh, r['d'], stars, r['l'] or m.get('lg', ''), r['c'],
            m.get('pa', ''), growth, d7, m.get('fk', 0), m.get('iu', 0),
            1 if m.get('ar') else 0, usage.get(r['n'], []), detail.get(r['n'], ''),
            full, ini_py, gfi.get(r['n']), easy, ctime, needs, curated,
            [int(x) for x in hist],
        ])

    # Pro 专属补充项目：不在 data.js / repos.json 里，人工写好整行字段，只补进 Pro 数据。
    # 如果补充项目后来进了基础库，就把它当作 Pro 人工文案/上手成本的覆盖：
    # star、历史、fork、issue、推送时间、新手任务等实时字段仍用基础行，不能因为新入库就退回推断成本。
    extra_added = 0
    extra_overlaid = 0
    if os.path.exists(EXTRA):
        have = {r[0]: i for i, r in enumerate(rows)}
        for e in json.loads(read(EXTRA)):
            repo = e.get('repo')
            if not repo:
                continue
            if repo in have:
                row = rows[have[repo]]
                name_zh = e.get('zh') or row[1]
                row[1] = name_zh
                if 'desc' in e:
                    row[2] = e['desc']
                if 'usage' in e:
                    row[12] = e['usage']
                if 'detail' in e:
                    row[13] = e['detail']
                row[14], row[15] = py_of(name_zh)
                if 'easy' in e:
                    row[17] = e['easy']
                if 'cost' in e:
                    row[18] = e['cost']
                if 'needs' in e:
                    row[19] = e['needs'] or []
                if 'curated' in e:
                    row[20] = int(e['curated'] or 0)
                extra_overlaid += 1
                continue
            name_zh = e.get('zh', '')
            full, ini_py = e.get('py') or py_of(name_zh)
            rows.append([
                repo, name_zh, e.get('desc', ''), int(e.get('stars', 0)),
                e.get('lang', ''), e.get('cat', '开发者工具'), e.get('pushed', ''),
                e.get('g24', None), e.get('d7', None), int(e.get('forks', 0)),
                int(e.get('issues', 0)), 1 if e.get('archived') else 0,
                e.get('usage', []), e.get('detail', ''), full, ini_py,
                int(e.get('gfi', 0)), e.get('easy', '敲命令'), e.get('cost', '半小时'),
                e.get('needs', []), int(e.get('curated', 1)), [],
            ])
            have[repo] = len(rows) - 1
            extra_added += 1
    if extra_added or extra_overlaid:
        print('补充项目合并：新增 %d 条，覆盖基础库人工文案 %d 条' % (
            extra_added, extra_overlaid))

    rows.sort(key=lambda x: -x[3])

    os.makedirs(OUT, exist_ok=True)
    lines = [
        '/* 离线数据集：GitHub 中文发现器 Pro · 数据截至 ' +
        max((r[6] for r in rows if r[6]), default=''),
        ' * 字段: [仓库名, 中文名, 中文说明, star, 语言, 分类, 最近推送日, 24期涨幅%, 7日涨幅, fork, 未解决issue, 是否归档, 用途标签, 四段详情, 全拼, 首字母, 新手任务数, 上手方式, 上手耗时, 硬性要求, 成本是否人工校准, 24天星数序列]',
        ' * 由 scripts/build_pro.py 生成，不要手改。 */',
        'var PRO_DATA = [',
    ]
    lines += ['  ' + json.dumps(r, ensure_ascii=False) + ',' for r in rows]
    lines[-1] = lines[-1][:-1]
    lines.append('];')
    with open(os.path.join(OUT, 'pro-data.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')

    sys.path.insert(0, os.path.join(ROOT, 'scripts'))
    import build_minitool
    SKILLS = os.path.join(ROOT, 'content', '发现器Pro-技能补充.json')
    extra_skills = []
    if os.path.exists(SKILLS):
        extra_skills = json.load(open(SKILLS, encoding='utf-8'))
    ai_text, ai_n, _ = build_minitool.render_ai(extra=extra_skills)
    with open(os.path.join(OUT, 'ai-data.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(ai_text)
    print('ai-data.js: %d 条（免费口径 %d + Pro 补充 %d）' % (
        ai_n, ai_n - len(extra_skills), len(extra_skills)))

    # 近 7 天 star 涨得最快：ai.json 每天自动提交，快照由 .tmp-pro/seed_ai_weekly.py 从 git 历史生成
    SNAP = os.path.join(ROOT, 'content', '发现器Pro-AI技能快照.json')
    if os.path.exists(SNAP):
        with open(SNAP, encoding='utf-8') as f:
            snap = json.load(f)
        dates = snap.get('dates') or []
        zh = {}
        with open(os.path.join(ROOT, 'ai.json'), encoding='utf-8') as f:
            for it in json.load(f).get('items', []):
                zh[it['n']] = it.get('zh') or it['n']
        for e in extra_skills:
            zh[e['n']] = e.get('zh') or e['n']
        gains = []
        span = ''
        if len(dates) >= 2:
            latest_day = dates[-1]
            latest = snap['stars'][latest_day]
            # 优先取整 7 天前的那一期；没有就退到 ≥6 天内最近一期，再不行用最早一期
            want = (date.fromisoformat(latest_day) - timedelta(days=7)).isoformat()
            base_day = want if want in snap['stars'] else None
            if base_day is None:
                for d in reversed(dates[:-1]):
                    if (date.fromisoformat(latest_day) - date.fromisoformat(d)).days >= 6:
                        base_day = d
                        break
            base_day = base_day or dates[0]
            span = '%s → %s' % (base_day[5:], latest_day[5:])
            base = snap['stars'][base_day]
            for repo, cur in latest.items():
                if repo not in base or repo not in zh:
                    continue
                gains.append([repo, zh[repo], int(cur), int(cur) - int(base[repo])])
            gains.sort(key=lambda x: -x[3])
            gains = [g for g in gains if g[3] > 0][:10]
        head = ('/* AI 技能近 7 天 star 涨幅 · %s · %d 条\n'
                ' * 来源：ai.json 每日自动提交里的 s 字段，由 content/发现器Pro-AI技能快照.json 相减\n'
                ' * 字段: rows = [仓库, 中文名, 当前 star, 7 天增量] */\n' % (
                    span or '-', len(gains)))
        body = json.dumps({'span': span, 'rows': gains}, ensure_ascii=False,
                          separators=(',', ':'))
        with open(os.path.join(OUT, 'ai-gain.js'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(head + 'window.AI_GAIN = ' + body + ';\n')
        print('ai-gain.js: %d 条（%s）' % (len(gains), span or '-'))

    # 从麻烦出发：10 套最小方案（人工写，仓库名必须真实存在）
    SOLS = os.path.join(ROOT, 'content', '发现器Pro-方案.json')
    names = set(r[0] for r in rows) | set(r[0].lower() for r in rows)
    if os.path.exists(SOLS):
        with open(SOLS, encoding='utf-8') as f:
            sols = json.load(f)['solutions']
        missing = []
        for s in sols:
            for nm in [s['main'][0]] + [p[0] for p in s['partners']]:
                if nm.lower() not in names:
                    missing.append(nm)
        if missing:
            raise SystemExit('方案里的仓库不在库里: %s' % ', '.join(missing))
        with open(os.path.join(OUT, 'solutions-data.js'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('/* 从麻烦出发的 10 套最小方案，由 scripts/build_pro.py 生成，人工写于 '
                    'content/发现器Pro-方案.json */\n')
            f.write('window.SOLS = ')
            f.write(json.dumps(sols, ensure_ascii=False, indent=1))
            f.write(';\n')
        print('solutions-data.js: %d 套方案' % len(sols))

    # 涨星榜历史档案：拿 weekly.json 的每周快照前后相减，留最近 6 周，供榜单页回看
    WK = os.path.join(ROOT, 'weekly.json')
    if os.path.exists(WK):
        with open(WK, encoding='utf-8') as f:
            snaps = json.load(f).get('snapshots') or []
        zh_of = {r[0]: (r[1] or r[0]) for r in rows}
        weeks = []
        for a, b in list(zip(snaps, snaps[1:]))[-6:]:
            sa, sb = a.get('stars') or {}, b.get('stars') or {}
            wk_rows = []
            for k, v in sb.items():
                if k not in sa or k not in zh_of:
                    continue  # 快照里新出现的仓库没有基数，算差值会虚高
                d = v - sa[k]
                if d > 0:
                    wk_rows.append([k, zh_of[k], int(d), int(v)])
            wk_rows.sort(key=lambda x: -x[2])
            weeks.append({'from': a.get('date', ''), 'to': b.get('date', ''),
                          'rows': wk_rows[:10]})
        weeks.reverse()  # 新的在前
        with open(os.path.join(OUT, 'rank-archive.js'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('/* 涨星榜历史档案：每个自然周相邻快照的 star 增量 Top 10，\n'
                    ' * 字段: [仓库, 中文名, 增量, 总star]。由 scripts/build_pro.py 生成，不要手改。 */\n')
            f.write('window.RANK_ARCHIVE = ')
            f.write(json.dumps(weeks, ensure_ascii=False, separators=(',', ':')))
            f.write(';\n')
        print('rank-archive.js: %d 周（最近 %s → %s）'
              % (len(weeks), weeks[0]['from'] if weeks else '', weeks[0]['to'] if weeks else ''))

    n7 = sum(1 for r in rows if r[8] is not None)
    n24 = sum(1 for r in rows if r[7] is not None)
    print('pro-data.js: %d 条（7日涨幅可算 %d，24期涨幅可算 %d，无历史 %d）'
          % (len(rows), n7, n24, no_hist))
    n_gfi = sum(1 for r in rows if isinstance(r[16], int) and r[16] > 0)
    n_scan = sum(1 for r in rows if isinstance(r[16], int))
    print('新手任务: 已扫 %d 条，其中有 good first issue 的 %d 条' % (n_scan, n_gfi))
    n_cur = sum(1 for r in rows if r[20] == 1)
    print('上手成本: 人工校准 %d 条，推断 %d 条' % (n_cur, len(rows) - n_cur))
    print('体积: %.1f KB' % (os.path.getsize(os.path.join(OUT, 'pro-data.js')) / 1024))


if __name__ == '__main__':
    main()
