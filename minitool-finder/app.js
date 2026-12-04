/* GitHub 中文发现器 · 离线小工具 v1.0.7
 * 纯前端、无网络请求；数据来自内置 tool-data.js（截至 2026-11-28）。
 * 功能：榜单、分类/用途筛选、搜索、四段详情、收藏（本地缓存）、AI 技能库。
 * v1.0.2 修：收藏改用异步 getStorage（之前同步取值拿到 Promise，读不到历史收藏）。
 * v1.0.7 加：AI 技能页顶部「DeepSeek Harness 专区」入口，技能库补到 97 条。
 */
(function () {
  'use strict';

  var NOW = Date.parse('2026-11-28T00:00:00+08:00');
  var DAY = 86400000;
  var PAGE = 20;
  var STORE_KEY = 'fav:v1';

  /* ---------------- 工具函数 ---------------- */

  function $(id) { return document.getElementById(id); }

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function daysSince(dateStr) {
    if (!dateStr) return null;
    var t = Date.parse(dateStr + 'T00:00:00+08:00');
    if (isNaN(t)) return null;
    return Math.floor((NOW - t) / DAY);
  }

  function fmtStars(n) {
    if (n >= 10000) return (n / 10000).toFixed(1) + ' 万';
    return String(n);
  }

  function clear(node) {
    while (node.firstChild) node.removeChild(node.firstChild);
  }

  /* ---------------- 内置数据 ---------------- */

  var RAW = window.TOOL_DATA || [];
  var ITEMS = RAW.map(function (r) {
    return {
      name: r[0], desc: r[1], stars: r[2], lang: r[3], cat: r[4],
      pushed: r[5], growth: r[6], forks: r[7], issues: r[8], archived: r[9],
      usage: r[10] || [], detail: r[11] || '', zh: r[12] || ''
    };
  });

  var BY_NAME = {};
  ITEMS.forEach(function (it) { BY_NAME[it.name] = it; });

  /* ---------------- 收藏（本地缓存） ---------------- */

  // 容器内用平台 Storage（客户端 9.46+）；浏览器预览退化为内存，不读写浏览器存储。
  // v1.0.2 修：容器 Storage 是异步的（success 回调 / Promise）。
  // 之前直接同步取返回值，拿到的是 Promise，r.data 永远 undefined → 每次打开都读不到收藏。
  var memStore = '';

  function storeLoad(done) {
    var mt = window.xhs && window.xhs.miniTool;
    var settled = false;
    function finish(v) {
      if (settled) return;
      settled = true;
      done(v);
    }
    if (mt && typeof mt.getStorage === 'function') {
      try {
        mt.getStorage({
          key: STORE_KEY,
          success: function (res) { finish(res && typeof res.data === 'string' ? res.data : ''); },
          fail: function () { finish(null); },
          complete: function () {}
        });
        setTimeout(function () { finish(null); }, 3000);   // 老客户端既不成功也不失败：标记"未知"，不能当成空
        return;
      } catch (e) {}
    }
    finish('');   // 浏览器预览：不写浏览器存储，当空处理
  }

  function storeSave(value) {
    var mt = window.xhs && window.xhs.miniTool;
    if (mt && typeof mt.setStorage === 'function') {
      try { mt.setStorage({ key: STORE_KEY, data: value }); return; } catch (e) {}
    }
    memStore = value;   // 预览环境：仅本次会话有效
  }

  var favs = [];
  var favsLoaded = false;      // 是否确实读到过存储（false = 还不知道云端有什么）
  var pendingRemove = [];      // 读取失败期间用户取消掉的收藏，合并时不能再被加回来

  function isFav(name) { return favs.indexOf(name) >= 0; }

  function syncFavButtons() {
    var nodes = document.querySelectorAll('[data-fav]');
    for (var i = 0; i < nodes.length; i++) {
      var on = isFav(nodes[i].getAttribute('data-fav'));
      nodes[i].className = 'row-fav' + (on ? ' is-on' : '');
      nodes[i].textContent = on ? '★' : '☆';
    }
  }

  function mergeNames(raw, local) {
    var out = local.slice();
    if (raw) {
      try {
        var arr = JSON.parse(raw);
        if (arr && arr.length) {
          for (var i = 0; i < arr.length; i++) {
            var n = arr[i];
            if (typeof n !== 'string') continue;
            if (pendingRemove.indexOf(n) >= 0) continue;
            if (out.indexOf(n) < 0) out.push(n);
          }
        }
      } catch (e) {}
    }
    return out;
  }

  // 异步读收藏：读完再渲染；项目下架/改名不影响已有收藏（不再按当前数据过滤）
  function loadFavs(done) {
    storeLoad(function (raw) {
      if (raw !== null) {
        favsLoaded = true;
        if (raw) {
          try {
            var arr = JSON.parse(raw);
            if (arr && arr.length) {
              for (var i = 0; i < arr.length; i++) {
                var n = arr[i];
                if (typeof n === 'string' && favs.indexOf(n) < 0) favs.push(n);
              }
            }
          } catch (e) {}
        }
      }
      if (typeof done === 'function') done();
    });
  }

  // 写之前必须确认"已经读到过存储"，否则会把云端已有的收藏覆盖成 1 个
  function persistFavs() {
    if (favsLoaded) { storeSave(JSON.stringify(favs)); return; }
    storeLoad(function (raw) {
      if (raw === null) {
        alert('读取收藏失败，为避免覆盖已有的收藏，这次没有保存。请稍后重试。');
        return;
      }
      favs = mergeNames(raw, favs);
      favsLoaded = true;
      storeSave(JSON.stringify(favs));
      renderFavs();
      syncFavButtons();
    });
  }

  function toggleFav(name) {
    var i = favs.indexOf(name);
    if (i >= 0) {
      favs.splice(i, 1);
      if (!favsLoaded) pendingRemove.push(name);
    } else {
      favs.push(name);
    }
    persistFavs();
  }

  /* ---------------- 「值不值得装」判断 ---------------- */

  function dimsOf(item) {
    var out = [];

    var d = daysSince(item.pushed);
    if (item.archived) {
      out.push({ k: '还在维护吗', v: '已归档', cls: 'r',
        x: '作者把它封存了，不会再修问题', key: '维护' });
    } else if (d === null) {
      out.push({ k: '还在维护吗', v: '看不出来', cls: 'y', x: '没有可用信息', key: '维护' });
    } else if (d <= 90) {
      out.push({ k: '还在维护吗', v: '活跃', cls: 'g',
        x: '最近一次推送 ' + item.pushed, key: '维护' });
    } else if (d <= 365) {
      out.push({ k: '还在维护吗', v: '偶尔动一下', cls: 'y',
        x: '最近一次推送 ' + item.pushed + '，差不多 ' + Math.round(d / 30) + ' 个月前', key: '维护' });
    } else {
      out.push({ k: '还在维护吗', v: '很久没动了', cls: 'r',
        x: '最近一次推送 ' + item.pushed + '，已超过一年', key: '维护' });
    }

    var g = item.growth;
    var forkRatio = item.stars ? item.forks / item.stars : 0;
    if (g >= 25 && item.stars >= 20000 && forkRatio < 0.05) {
      out.push({ k: '热度走势', v: '涨得太快，留个心眼', cls: 'y',
        x: '短时间涨 ' + g + '%，但 fork 只有 star 的 ' + Math.round(forkRatio * 100) + '%',
        key: '热度' });
    } else if (g >= 5) {
      out.push({ k: '热度走势', v: '在稳步涨', cls: 'g', x: '这一轮涨了 ' + g + '%', key: '热度' });
    } else if (g >= 1) {
      out.push({ k: '热度走势', v: '涨得慢', cls: 'y', x: '这一轮只涨了 ' + g + '%', key: '热度' });
    } else if (g >= 0) {
      out.push({ k: '热度走势', v: '基本没动', cls: 'y', x: '这一轮变化 ' + g + '%，热度停住了', key: '热度' });
    } else {
      out.push({ k: '热度走势', v: '在退', cls: 'r', x: '这一轮掉了 ' + Math.abs(g) + '%', key: '热度' });
    }

    var issueRatio = item.stars ? item.issues / item.stars : 0;
    if (issueRatio > 0.15) {
      out.push({ k: '社区', v: '问题堆积', cls: 'r',
        x: '未解决的 issue 有 ' + item.issues + ' 个，相对 star 数偏多', key: '社区' });
    } else if (forkRatio >= 0.08) {
      out.push({ k: '社区', v: '有人跟着改', cls: 'g',
        x: 'fork ' + fmtStars(item.forks) + '，说明有人真的在用、在改', key: '社区' });
    } else if (forkRatio >= 0.03) {
      out.push({ k: '社区', v: '围观多、动手少', cls: 'y',
        x: 'fork 只有 star 的 ' + Math.round(forkRatio * 100) + '%', key: '社区' });
    } else {
      out.push({ k: '社区', v: '基本纯围观', cls: 'y',
        x: 'fork 只有 ' + fmtStars(item.forks) + '，出了问题多半得自己扛', key: '社区' });
    }

    if (item.stars >= 20000) {
      out.push({ k: '用的人多不多', v: '人多，踩坑能搜到', cls: 'g',
        x: fmtStars(item.stars) + ' 星标', key: '规模' });
    } else if (item.stars >= 3000) {
      out.push({ k: '用的人多不多', v: '中等规模', cls: 'y',
        x: fmtStars(item.stars) + ' star，遇问题可能要自己想办法', key: '规模' });
    } else {
      out.push({ k: '用的人多不多', v: '小众，资料少', cls: 'y',
        x: fmtStars(item.stars) + ' 星标', key: '规模' });
    }

    return out;
  }

  var LEVELS = [
    { min: 7, lv: 3, t: '放心用', tx: '四个维度都过得去，可以当日常工具用。' },
    { min: 5, lv: 2, t: '可以用，但留条后路', tx: '能用，只是某一块有短板。先别把重要文件只放它一处。' },
    { min: 3, lv: 1, t: '谨慎，先小范围试', tx: '有明显短板。先拿它干点不重要的事，跑一周再说。' },
    { min: 0, lv: 0, t: '暂时别用', tx: '风险大于收益。同样的事，找个还在维护的替代品更省心。' }
  ];

  function levelOf(dims) {
    var sum = 0;
    for (var i = 0; i < dims.length; i++) {
      sum += dims[i].cls === 'g' ? 2 : (dims[i].cls === 'y' ? 1 : 0);
    }
    var lv = LEVELS[LEVELS.length - 1];
    for (var j = 0; j < LEVELS.length; j++) {
      if (sum >= LEVELS[j].min) { lv = LEVELS[j]; break; }
    }
    return { score: sum, max: dims.length * 2, level: lv };
  }

  function weakest(dims) {
    var order = { r: 0, y: 1, g: 2 };
    var worst = null;
    for (var i = 0; i < dims.length; i++) {
      if (!worst || order[dims[i].cls] < order[worst.cls]) worst = dims[i];
    }
    return worst;
  }

  var TODO_BY_KEY = {
    '维护': '先看它的最近更新日期。一年没动的项目，装之前先想好：出问题谁来修。',
    '热度': '去翻翻它最近的讨论区，看看大家在聊什么、有没有人已经换掉了。',
    '社区': '去它的 issue 列表翻两页，看看别人问的问题有人回没有。没人回，等于没有客服。',
    '规模': '用的人少，教程和踩坑记录就少。先搜一下有没有别人写过使用心得。'
  };

  /* ---------------- 视图切换 ---------------- */

  var views = { discover: $('view-discover'), ai: $('view-ai'), fav: $('view-fav'), detail: $('view-detail') };
  var backTo = 'discover';

  function show(name) {
    for (var k in views) {
      if (views.hasOwnProperty(k)) views[k].className = 'view' + (k === name ? '' : ' is-hide');
    }
    window.scrollTo(0, 0);
  }

  function tabOn(which) {
    var ids = { discover: 'tab-discover', ai: 'tab-ai', fav: 'tab-fav' };
    for (var k in ids) {
      if (ids.hasOwnProperty(k)) $(ids[k]).className = 'tab' + (k === which ? ' is-on' : '');
    }
  }

  /* ---------------- 榜单 ---------------- */

  function topBy(key, n) {
    return ITEMS.slice().sort(function (a, b) { return b[key] - a[key]; }).slice(0, n);
  }

  function renderBoards() {
    var box = $('boards');
    clear(box);

    addBoard(box, '最近涨得最快', topBy('growth', 5), function (it) {
      return '+' + it.growth + '%';
    });
    addBoard(box, '用的人最多', topBy('stars', 5), function (it) {
      return fmtStars(it.stars);
    });
  }

  function addBoard(box, title, items, valueOf) {
    var board = el('div', 'board');
    board.appendChild(el('div', 'board-t', title));
    items.forEach(function (it, i) {
      var row = el('button', 'brow');
      row.type = 'button';
      row.setAttribute('data-name', it.name);
      row.appendChild(el('span', 'brank', String(i + 1)));
      row.appendChild(el('span', 'bname', it.zh || it.name));
      row.appendChild(el('span', 'bval', valueOf(it)));
      board.appendChild(row);
    });
    box.appendChild(board);
  }

  $('boards').addEventListener('click', function (ev) {
    var node = ev.target;
    while (node && node !== this && !node.getAttribute('data-name')) node = node.parentNode;
    if (!node || node === this) return;
    var it = BY_NAME[node.getAttribute('data-name')];
    if (it) openDetail(it, 'discover');
  });

  /* ---------------- 用途 / 分类 ---------------- */

  var USES = [];
  (function buildUses() {
    var seen = {};
    ITEMS.forEach(function (it) {
      it.usage.forEach(function (u) { seen[u] = (seen[u] || 0) + 1; });
    });
    var order = ['普通用户', '程序员', '学编程', '自媒体创作者', '设计师', '视频剪辑', '游戏玩家', '自托管/运维'];
    order.forEach(function (u) { if (seen[u]) USES.push(u); });
    for (var u in seen) {
      if (seen.hasOwnProperty(u) && order.indexOf(u) < 0) USES.push(u);
    }
  })();

  var curUse = '全部';
  var curCat = '全部';
  var curQuery = '';
  var shown = 0;
  var filtered = [];

  function renderUses() {
    var box = $('uses');
    clear(box);
    var all = ['全部'].concat(USES);
    all.forEach(function (u) {
      var b = el('button', 'use' + (u === curUse ? ' is-on' : ''), u);
      b.type = 'button';
      b.setAttribute('data-use', u);
      box.appendChild(b);
    });
  }

  $('uses').addEventListener('click', function (ev) {
    var node = ev.target;
    while (node && node !== this && !node.getAttribute('data-use')) node = node.parentNode;
    if (!node || node === this) return;
    curUse = node.getAttribute('data-use');
    renderUses();
    applyFilter();
  });

  function categories() {
    var seen = {};
    var out = ['全部'];
    ITEMS.forEach(function (it) {
      if (!seen[it.cat]) { seen[it.cat] = 1; out.push(it.cat); }
    });
    return out;
  }

  function renderCats() {
    var box = $('cats');
    clear(box);
    categories().forEach(function (c) {
      var b = el('button', 'cat' + (c === curCat ? ' is-on' : ''), c);
      b.type = 'button';
      b.setAttribute('data-cat', c);
      box.appendChild(b);
    });
  }

  $('cats').addEventListener('click', function (ev) {
    var node = ev.target;
    while (node && node !== this && !node.getAttribute('data-cat')) node = node.parentNode;
    if (!node || node === this) return;
    curCat = node.getAttribute('data-cat');
    renderCats();
    applyFilter();
  });

  function matches(it, q) {
    if (curUse !== '全部' && it.usage.indexOf(curUse) < 0) return false;
    if (curCat !== '全部' && it.cat !== curCat) return false;
    if (!q) return true;
    return it.name.toLowerCase().indexOf(q) >= 0 ||
      it.desc.toLowerCase().indexOf(q) >= 0 ||
      it.cat.toLowerCase().indexOf(q) >= 0;
  }

  function applyFilter() {
    var q = curQuery.toLowerCase();
    filtered = ITEMS.filter(function (it) { return matches(it, q); });
    filtered.sort(function (a, b) { return b.stars - a.stars; });
    shown = 0;
    var list = $('list');
    clear(list);
    appendRows();
    $('empty').className = filtered.length ? 'empty is-hide' : 'empty';
    var filtering = q || curUse !== '全部' || curCat !== '全部';
    $('boards').className = filtering ? 'is-hide' : '';
    $('listNote').textContent = filtering
      ? '共 ' + filtered.length + ' 个' +
        (curUse === '全部' ? '' : ' · 用途：' + curUse) +
        (curCat === '全部' ? '' : ' · 分类：' + curCat)
      : '共 ' + filtered.length + ' 个，按星标排序';
    $('moreBar').className = filtered.length > shown ? 'bar' : 'bar is-hide';
  }

  function rowOf(it) {
    var row = el('div', 'row');
    row.setAttribute('data-name', it.name);

    var left = el('div', 'row-l');
    left.appendChild(el('div', 'row-n', it.zh || it.name));
    left.appendChild(el('div', 'row-d', it.desc));
    var tags = el('div', 'row-t');
    tags.textContent = it.usage.join(' · ') || it.cat;
    left.appendChild(tags);
    row.appendChild(left);

    var right = el('div', 'row-r');
    right.appendChild(el('div', 'row-s', fmtStars(it.stars)));
    right.appendChild(el('div', 'row-g', it.cat));
    row.appendChild(right);

    var fav = el('button', 'row-fav' + (isFav(it.name) ? ' is-on' : ''), isFav(it.name) ? '★' : '☆');
    fav.type = 'button';
    fav.setAttribute('data-fav', it.name);
    row.appendChild(fav);
    return row;
  }

  function appendRows() {
    var list = $('list');
    var end = Math.min(shown + PAGE, filtered.length);
    for (var i = shown; i < end; i++) {
      list.appendChild(rowOf(filtered[i]));
    }
    shown = end;
    $('moreBar').className = filtered.length > shown ? 'bar' : 'bar is-hide';
  }

  $('list').addEventListener('click', function (ev) {
    var node = ev.target;
    while (node && node !== this && !node.getAttribute('data-name')) node = node.parentNode;
    if (!node || node === this) return;
    var name = node.getAttribute('data-name');

    var hit = ev.target;
    while (hit && hit !== node && !hit.getAttribute('data-fav')) hit = hit.parentNode;
    if (hit && hit !== node && hit.getAttribute('data-fav')) {
      toggleFav(name);
      var on = isFav(name);
      hit.className = 'row-fav' + (on ? ' is-on' : '');
      hit.textContent = on ? '★' : '☆';
      return;
    }
    if (BY_NAME[name]) openDetail(BY_NAME[name], 'discover');
  });

  $('btnMore').addEventListener('click', appendRows);

  var timer = null;
  $('q').addEventListener('input', function () {
    var v = this.value || '';
    if (timer) clearTimeout(timer);
    timer = setTimeout(function () {
      curQuery = v.trim();
      applyFilter();
    }, 120);
  });

  /* ---------------- 收藏视图 ---------------- */

  function renderFavs() {
    var list = $('favList');
    clear(list);
    var items = favs.map(function (n) { return BY_NAME[n]; }).filter(Boolean);
    items.sort(function (a, b) { return b.stars - a.stars; });
    items.forEach(function (it) { list.appendChild(rowOf(it)); });
    $('favEmpty').className = items.length ? 'empty is-hide' : 'empty';
    $('favLead').textContent = items.length
      ? '已收藏 ' + favs.length + ' 个' + (favs.length > items.length ? '（其中 ' + (favs.length - items.length) + ' 个已从精选库下架，仍保留）' : '') + '。收藏存在手机本地，换设备不会同步。'
      : '收藏是存在你手机本地的，换设备不会同步。';
  }

  $('favList').addEventListener('click', function (ev) {
    var node = ev.target;
    while (node && node !== this && !node.getAttribute('data-name')) node = node.parentNode;
    if (!node || node === this) return;
    var name = node.getAttribute('data-name');

    var hit = ev.target;
    while (hit && hit !== node && !hit.getAttribute('data-fav')) hit = hit.parentNode;
    if (hit && hit !== node && hit.getAttribute('data-fav')) {
      toggleFav(name);
      renderFavs();
      return;
    }
    if (BY_NAME[name]) openDetail(BY_NAME[name], 'fav');
  });

  /* ---------------- AI 技能（装给 AI 用的） ---------------- */

  var AI_RAW = window.AI_DATA || [];
  var AI_PLATS = window.AI_PLATS || {};
  var AI_USES = window.AI_USES || {};

  var AIS = AI_RAW.map(function (r) {
    return {
      name: r[0], zh: r[1] || r[0], w: r[2] || '', who: r[3] || '',
      plats: r[4] || [], use: r[5] || '', how: r[6] || '', note: r[7] || '',
      stars: r[8] || 0, mine: !!r[9], src: r[10] || '', pushed: r[11] || ''
    };
  });

  var aiPlat = 'all';
  var aiUse = 'all';
  var aiQuery = '';

  function platName(id) { return AI_PLATS[id] || id; }
  function useName(id) { return AI_USES[id] || id; }

  var AI_DSH = AIS.filter(function (it) { return it.plats.indexOf('dsh') >= 0; }).length;

  function syncAiZone() {
    var zone = $('aiZone');
    if (!zone) return;
    $('aiZoneN').textContent = AI_DSH + ' 个';
    $('aiZoneBtn').textContent = '只看这 ' + AI_DSH + ' 个 →';
    zone.className = aiPlat === 'dsh' ? 'aizone is-hide' : 'aizone';
  }

  if ($('aiZoneBtn')) {
    $('aiZoneBtn').addEventListener('click', function () {
      aiPlat = 'dsh';
      aiUse = 'all';
      aiQuery = '';
      $('aq').value = '';
      renderAi();
    });
  }

  function aiPlatChips() {
    var seen = {};
    AIS.forEach(function (it) {
      it.plats.forEach(function (p) { seen[p] = (seen[p] || 0) + 1; });
    });
    var out = [];
    for (var id in AI_PLATS) {
      if (AI_PLATS.hasOwnProperty(id) && seen[id]) out.push(id);
    }
    return out;
  }

  function aiUseChips() {
    var seen = {};
    AIS.forEach(function (it) { if (it.use) seen[it.use] = (seen[it.use] || 0) + 1; });
    var out = [];
    for (var id in AI_USES) {
      if (AI_USES.hasOwnProperty(id) && seen[id]) out.push(id);
    }
    return out;
  }

  function renderAiChips() {
    var box = $('aplats');
    clear(box);
    var all = el('button', 'cat' + (aiPlat === 'all' ? ' is-on' : ''), '全部');
    all.type = 'button';
    all.setAttribute('data-plat', 'all');
    box.appendChild(all);
    aiPlatChips().forEach(function (id) {
      var b = el('button', 'cat' + (aiPlat === id ? ' is-on' : ''), platName(id));
      b.type = 'button';
      b.setAttribute('data-plat', id);
      box.appendChild(b);
    });

    var box2 = $('auses');
    clear(box2);
    var all2 = el('button', 'use' + (aiUse === 'all' ? ' is-on' : ''), '全部');
    all2.type = 'button';
    all2.setAttribute('data-use', 'all');
    box2.appendChild(all2);
    aiUseChips().forEach(function (id) {
      var b = el('button', 'use' + (aiUse === id ? ' is-on' : ''), useName(id));
      b.type = 'button';
      b.setAttribute('data-use', id);
      box2.appendChild(b);
    });
  }

  function aiMatch(it, q) {
    if (aiPlat !== 'all' && it.plats.indexOf(aiPlat) < 0) return false;
    if (aiUse !== 'all' && it.use !== aiUse) return false;
    if (!q) return true;
    var hay = (it.name + ' ' + it.zh + ' ' + it.w + ' ' + it.who + ' ' + it.note + ' ' +
      it.plats.map(platName).join(' ') + ' ' + useName(it.use)).toLowerCase();
    return hay.indexOf(q) >= 0;
  }

  function aiRow(it) {
    var row = el('div', 'arow');

    var h = el('div', 'arow-h');
    h.appendChild(el('span', 'aname', it.zh));
    if (it.mine) h.appendChild(el('span', 'abadge', '作者在用'));
    h.appendChild(el('span', 'astars', fmtStars(it.stars) + ' 星'));
    row.appendChild(h);

    row.appendChild(el('div', 'adesc', it.w));

    var meta = it.name;
    if (it.plats.length) meta += ' · 适配 ' + it.plats.map(platName).join(' / ');
    if (it.use) meta += ' · ' + useName(it.use);
    row.appendChild(el('div', 'ameta', meta));

    if (it.who) row.appendChild(el('div', 'ameta', '适合：' + it.who));
    if (it.note) row.appendChild(el('div', 'anote', '注意：' + it.note));
    return row;
  }

  function renderAi() {
    renderAiChips();
    syncAiZone();
    var q = aiQuery.toLowerCase();
    var rows = AIS.filter(function (it) { return aiMatch(it, q); });
    rows.sort(function (a, b) { return b.stars - a.stars; });

    var list = $('aiList');
    clear(list);
    rows.forEach(function (it) { list.appendChild(aiRow(it)); });
    $('aiEmpty').className = rows.length ? 'empty is-hide' : 'empty';

    var filtering = q || aiPlat !== 'all' || aiUse !== 'all';
    $('aiNote').textContent = (filtering ? '共 ' + rows.length + ' 条' : '共 ' + rows.length + ' 条，按星标排序') +
      (aiPlat === 'all' ? '' : ' · ' + platName(aiPlat)) +
      (aiUse === 'all' ? '' : ' · ' + useName(aiUse));
    $('aiLead').textContent = filtering
      ? '筛出来 ' + rows.length + ' 条。每条都写着装完可能出什么问题。'
      : '装给 AI 用的东西：skill、插件、MCP 服务器，共 ' + rows.length + ' 条。每条写清干什么、适合谁、注意什么。';
  }

  $('aplats').addEventListener('click', function (ev) {
    var node = ev.target;
    while (node && node !== this && !node.getAttribute('data-plat')) node = node.parentNode;
    if (!node || node === this) return;
    aiPlat = node.getAttribute('data-plat');
    renderAi();
  });

  $('auses').addEventListener('click', function (ev) {
    var node = ev.target;
    while (node && node !== this && !node.getAttribute('data-use')) node = node.parentNode;
    if (!node || node === this) return;
    aiUse = node.getAttribute('data-use');
    renderAi();
  });

  var aiTimer = null;
  $('aq').addEventListener('input', function () {
    var v = this.value || '';
    if (aiTimer) clearTimeout(aiTimer);
    aiTimer = setTimeout(function () { aiQuery = v.trim(); renderAi(); }, 120);
  });

  /* ---------------- 详情 ---------------- */

  function parseDetail(str) {
    if (!str) return [];
    var out = [];
    var lines = str.split('\n');
    for (var i = 0; i < lines.length; i++) {
      var line = lines[i].replace(/^\s+|\s+$/g, '');
      if (!line) continue;
      var p = line.indexOf('：');
      if (p < 0) out.push({ t: '', b: line });
      else out.push({ t: line.slice(0, p), b: line.slice(p + 1) });
    }
    return out;
  }

  function openDetail(it, from) {
    backTo = from || 'discover';
    var box = $('detailBody');
    clear(box);

    box.appendChild(el('div', 'd-name', it.zh || it.name));
    box.appendChild(el('div', 'd-desc', it.desc));
    box.appendChild(el('div', 'd-meta',
      it.name + ' · ' + it.cat + ' · ' + it.lang + ' · ' + fmtStars(it.stars) + ' 星标' +
      (it.usage.length ? ' · ' + it.usage.join(' / ') : '')));

    var favBar = el('div', 'favbar');
    var fb = el('button', 'favbtn' + (isFav(it.name) ? ' is-on' : ''),
      isFav(it.name) ? '★ 已收藏，点一下取消' : '☆ 收藏这个项目');
    fb.type = 'button';
    fb.addEventListener('click', function () {
      toggleFav(it.name);
      var on = isFav(it.name);
      fb.className = 'favbtn' + (on ? ' is-on' : '');
      fb.textContent = on ? '★ 已收藏，点一下取消' : '☆ 收藏这个项目';
      renderFavs();
    });
    favBar.appendChild(fb);
    box.appendChild(favBar);

    var dims = dimsOf(it);
    var res = levelOf(dims);

    var v = el('div', 'verdict');
    v.appendChild(el('div', 'verdict-lv lv' + res.level.lv, res.level.t));
    v.appendChild(el('div', 'verdict-tx', res.level.tx));
    box.appendChild(v);

    var secs = parseDetail(it.detail);
    if (secs.length) {
      var wrap = el('div', 'secs');
      wrap.appendChild(el('div', 'secs-t', '这是什么、能干什么'));
      secs.forEach(function (s) {
        var row = el('div', 'sec');
        if (s.t) row.appendChild(el('div', 'sec-t', s.t));
        row.appendChild(el('div', 'sec-b', s.b));
        wrap.appendChild(row);
      });
      box.appendChild(wrap);
    }

    var list = el('div', 'dims');
    list.appendChild(el('div', 'secs-t', '现在能不能放心用'));
    dims.forEach(function (d) {
      var row = el('div', 'dim');
      row.appendChild(el('span', 'dot ' + d.cls));
      var left = el('div', 'dim-l');
      left.appendChild(el('div', 'dim-k', d.k + '：' + d.v));
      if (d.x) left.appendChild(el('div', 'dim-x', d.x));
      row.appendChild(left);
      list.appendChild(row);
    });
    box.appendChild(list);

    var w = weakest(dims);
    var todo = el('div', 'todo');
    todo.appendChild(el('div', 'todo-t',
      res.level.lv === 3 ? '还能更稳一点的地方' : '最该先确认的一件事'));
    todo.appendChild(el('div', 'todo-x', TODO_BY_KEY[w.key] || '先用一周再决定。'));
    box.appendChild(todo);

    show('detail');
  }

  $('btnBack').addEventListener('click', function () {
    if (backTo === 'fav') { tabOn('fav'); renderFavs(); show('fav'); }
    else { tabOn('discover'); show('discover'); }
  });

  /* ---------------- 顶部切换 ---------------- */

  $('tab-discover').addEventListener('click', function () {
    tabOn('discover');
    show('discover');
  });

  $('tab-ai').addEventListener('click', function () {
    tabOn('ai');
    renderAi();
    show('ai');
  });

  $('tab-fav').addEventListener('click', function () {
    tabOn('fav');
    renderFavs();
    show('fav');
  });

  /* ---------------- 启动 ---------------- */

  renderBoards();
  renderUses();
  renderCats();
  applyFilter();
  renderFavs();
  renderAi();
  show('discover');
  tabOn('discover');

  loadFavs(function () {
    renderFavs();
    syncFavButtons();
  });
})();
