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
"""
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'minitool-finder-pro')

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
        full, ini = py_of(name_zh)
        rows.append([
            r['n'], name_zh, r['d'], stars, r['l'] or m.get('lg', ''), r['c'],
            m.get('pa', ''), growth, d7, m.get('fk', 0), m.get('iu', 0),
            1 if m.get('ar') else 0, usage.get(r['n'], []), detail.get(r['n'], ''),
            full, ini, gfi.get(r['n']),
        ])

    rows.sort(key=lambda x: -x[3])

    os.makedirs(OUT, exist_ok=True)
    lines = [
        '/* 离线数据集：GitHub 中文发现器 Pro · 数据截至 ' +
        max((r[6] for r in rows if r[6]), default=''),
        ' * 字段: [仓库名, 中文名, 中文说明, star, 语言, 分类, 最近推送日, 24期涨幅%, 7日涨幅, fork, 未解决issue, 是否归档, 用途标签, 四段详情, 全拼, 首字母, 新手任务数]',
        ' * 由 scripts/build_pro.py 生成，不要手改。 */',
        'var PRO_DATA = [',
    ]
    lines += ['  ' + json.dumps(r, ensure_ascii=False) + ',' for r in rows]
    lines[-1] = lines[-1][:-1]
    lines.append('];')
    with open(os.path.join(OUT, 'pro-data.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')

    src_ai = os.path.join(ROOT, 'minitool-finder', 'ai-data.js')
    if os.path.exists(src_ai):
        shutil.copyfile(src_ai, os.path.join(OUT, 'ai-data.js'))

    n7 = sum(1 for r in rows if r[8] is not None)
    n24 = sum(1 for r in rows if r[7] is not None)
    print('pro-data.js: %d 条（7日涨幅可算 %d，24期涨幅可算 %d，无历史 %d）'
          % (len(rows), n7, n24, no_hist))
    n_gfi = sum(1 for r in rows if isinstance(r[16], int) and r[16] > 0)
    n_scan = sum(1 for r in rows if isinstance(r[16], int))
    print('新手任务: 已扫 %d 条，其中有 good first issue 的 %d 条' % (n_scan, n_gfi))
    print('体积: %.1f KB' % (os.path.getsize(os.path.join(OUT, 'pro-data.js')) / 1024))


if __name__ == '__main__':
    main()