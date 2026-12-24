(function () {
  'use strict';

  /* ---------- боковое меню ---------- */
  var sidebar = document.getElementById('sidebar');
  var menuBtn = document.getElementById('menuBtn');
  var mobileNav = window.matchMedia('(max-width: 860px)');

  function setMenu(open, returnFocus) {
    var focusWasInside = sidebar.contains(document.activeElement);
    sidebar.classList.toggle('open', open);
    sidebar.inert = !open;
    sidebar.setAttribute('aria-hidden', 'true');
    if (open) sidebar.removeAttribute('aria-hidden');
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
    document.body.style.overflow = open ? 'hidden' : '';
    if (!open && (returnFocus || focusWasInside)) menuBtn.focus();
  }

  function syncMenuMode() {
    if (mobileNav.matches) {
      setMenu(sidebar.classList.contains('open'), false);
    } else {
      sidebar.classList.remove('open');
      sidebar.inert = false;
      sidebar.removeAttribute('aria-hidden');
      menuBtn.setAttribute('aria-expanded', 'false');
      menuBtn.setAttribute('aria-label', 'Открыть меню');
      document.body.style.overflow = '';
    }
  }

  if (menuBtn && sidebar) {
    syncMenuMode();
    if (mobileNav.addEventListener) mobileNav.addEventListener('change', syncMenuMode);
    else mobileNav.addListener(syncMenuMode);
    menuBtn.addEventListener('click', function () {
      var open = !sidebar.classList.contains('open');
      setMenu(open, false);
      if (open) {
        var first = sidebar.querySelector('a');
        if (first) first.focus();
      }
    });
    sidebar.querySelectorAll('nav a').forEach(function (link) {
      link.addEventListener('click', function () {
        if (mobileNav.matches) setMenu(false, false);
      });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && mobileNav.matches && sidebar.classList.contains('open')) setMenu(false, true);
    });
    document.addEventListener('click', function (e) {
      if (!mobileNav.matches || !sidebar.classList.contains('open')) return;
      if (!sidebar.contains(e.target) && !menuBtn.contains(e.target)) setMenu(false, false);
    });
  }

  /* ---------- прогресс чтения ---------- */
  var bar = document.getElementById('progress');
  if (bar) {
    var onScroll = function () {
      var h = document.documentElement;
      var max = h.scrollHeight - h.clientHeight;
      bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + '%';
    };
    document.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    onScroll();
  }

  /* ---------- ссылки на заголовки ---------- */
  document.querySelectorAll('article h2[id], article h3[id]').forEach(function (h) {
    var a = document.createElement('a');
    a.className = 'anchor';
    a.href = '#' + h.id;
    a.setAttribute('aria-label', 'Ссылка на раздел: ' + h.textContent.trim());
    a.textContent = '#';
    h.appendChild(a);
  });

  /* ---------- чек-листы ---------- */
  var KEY = 'checks-v2:' + location.pathname;
  var LEGACY_KEY = 'checks:' + location.pathname;
  var boxes = Array.prototype.slice.call(document.querySelectorAll('article input[type=checkbox][data-check-id]'));
  if (boxes.length) {
    var saved = Object.create(null);
    var legacy = null;
    try {
      var current = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (current && current.v === 1 && current.checks && !Array.isArray(current.checks)) {
        Object.keys(current.checks).forEach(function (id) {
          if (current.checks[id] === true) saved[id] = true;
        });
      }
      if (!current) legacy = JSON.parse(localStorage.getItem(LEGACY_KEY) || 'null');
    } catch (e) { saved = Object.create(null); legacy = null; }

    var summary = document.createElement('div');
    summary.className = 'check-summary';
    summary.innerHTML = '<span>Сделано <b>0</b> из ' + boxes.length + '</span>' +
      '<button type="button" id="checkReset">Сбросить</button>';
    document.body.appendChild(summary);

    var counter = summary.querySelector('b');
    var reset = summary.querySelector('#checkReset');

    function paint() {
      var done = 0;
      boxes.forEach(function (b) {
        if (b.checked) done++;
        var li = b.closest('li');
        if (li) li.classList.toggle('done', b.checked);
      });
      counter.textContent = String(done);
      summary.hidden = false;
    }
    function store() {
      var state = Object.create(null);
      boxes.forEach(function (b) {
        if (b.checked) state[b.dataset.checkId] = true;
      });
      try {
        localStorage.setItem(KEY, JSON.stringify({ v: 1, checks: state }));
        localStorage.removeItem(LEGACY_KEY);
      } catch (e) { /* приватный режим */ }
    }

    boxes.forEach(function (b, i) {
      b.disabled = false;
      if (saved[b.dataset.checkId] ||
          (legacy && !Array.isArray(legacy) && legacy[i] === 1)) b.checked = true;
      b.addEventListener('change', function () { store(); paint(); });
    });
    reset.addEventListener('click', function () {
      boxes.forEach(function (b) { b.checked = false; });
      store();
      paint();
    });
    // Переносим старую позиционную запись один раз: дальше участвуют только ID.
    if (legacy && !Array.isArray(legacy)) store();
    paint();
  }

  /* ---------- поиск ---------- */
  var modal = document.getElementById('searchModal');
  var input = document.getElementById('searchInput');
  var results = document.getElementById('searchResults');
  var status = document.getElementById('searchStatus');
  var items = window.SEARCH_INDEX || [];
  var lastFocus = null;

  function focusables() {
    return modal.querySelectorAll('a[href],button,input,[tabindex]:not([tabindex="-1"])');
  }
  function setBackgroundInert(value) {
    var shell = document.querySelector('.shell');
    var topbar = document.querySelector('.topbar');
    if (shell) shell.inert = value;
    if (topbar) topbar.inert = value;
  }
  function openSearch() {
    if (!modal.hidden) return;
    lastFocus = document.activeElement;
    modal.hidden = false;
    setBackgroundInert(true);
    input.value = '';
    render('');
    input.focus();
  }
  function closeSearch() {
    modal.hidden = true;
    setBackgroundInert(false);
    if (lastFocus && document.contains(lastFocus)) lastFocus.focus();
    lastFocus = null;
  }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function score(item, q) {
    var s = 0;
    if (item.t.toLowerCase().indexOf(q) === 0) s += 60;
    if (item.t.toLowerCase().indexOf(q) > -1) s += 30;
    if ((item.h || []).join(' ').toLowerCase().indexOf(q) > -1) s += 18;
    if ((item.x || '').toLowerCase().indexOf(q) > -1) s += 8;
    return s;
  }
  function snippet(item, q) {
    var x = item.x || '';
    var i = x.toLowerCase().indexOf(q);
    if (i < 0) return x.slice(0, 110);
    var start = Math.max(0, i - 45);
    return (start > 0 ? '…' : '') + x.slice(start, start + 130).trim() + '…';
  }
  function render(q) {
    q = q.trim().toLowerCase();
    var list = q
      ? items.map(function (it) { return { it: it, s: score(it, q) }; })
          .filter(function (r) { return r.s > 0; })
          .sort(function (a, b) { return b.s - a.s; })
          .slice(0, 16).map(function (r) { return r.it; })
      : items.filter(function (it) { return it.kind === 'page'; }).slice(0, 10);
    status.textContent = list.length ? 'Найдено результатов: ' + list.length : 'Ничего не найдено';
    if (!list.length) {
      results.innerHTML = '<div class="no-res">Ничего не найдено. Попробуйте «бэкап», «сессия», «2FA», «MVT».</div>';
      return;
    }
    results.innerHTML = list.map(function (it) {
      return '<a class="sr-item" href="' + esc(it.u) + '">' +
        '<div class="sr-path">' + esc(it.g || '') + '</div>' +
        '<div class="sr-title">' + esc(it.t) + '</div>' +
        '<div class="sr-snip">' + esc(snippet(it, q || it.t.toLowerCase())) + '</div></a>';
    }).join('');
  }
  function move(d) {
    var nodes = Array.prototype.slice.call(results.querySelectorAll('.sr-item'));
    if (!nodes.length) return;
    var current = nodes.indexOf(document.activeElement);
    if (current < 0) {
      nodes[d > 0 ? 0 : nodes.length - 1].focus();
    } else if (d < 0 && current === 0) {
      input.focus();
    } else {
      nodes[(current + d + nodes.length) % nodes.length].focus();
    }
  }

  var searchBtn = document.getElementById('searchBtn');
  if (searchBtn && modal && input && results && status) {
    searchBtn.addEventListener('click', openSearch);
    modal.addEventListener('click', function (e) { if (e.target === modal) closeSearch(); });
    results.addEventListener('click', function (e) {
      if (e.target.closest('a[href]')) closeSearch();
    });
    input.addEventListener('input', function () { render(input.value); });
    modal.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        move(e.key === 'ArrowDown' ? 1 : -1);
      } else if (e.key === 'Enter' && document.activeElement === input) {
        var first = results.querySelector('.sr-item');
        if (first) window.location.href = first.getAttribute('href');
      } else if (e.key === 'Tab') {
        var f = focusables();
        if (!f.length) return;
        var firstFocusable = f[0], lastFocusable = f[f.length - 1];
        if (e.shiftKey && document.activeElement === firstFocusable) { e.preventDefault(); lastFocusable.focus(); }
        else if (!e.shiftKey && document.activeElement === lastFocusable) { e.preventDefault(); firstFocusable.focus(); }
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !modal.hidden) { closeSearch(); return; }
      var active = document.activeElement;
      var tag = (active && active.tagName) || '';
      if (e.key === '/' && !e.altKey && !e.ctrlKey && !e.metaKey &&
          !/^(INPUT|TEXTAREA|SELECT)$/.test(tag) && !(active && active.isContentEditable)) {
        e.preventDefault();
        openSearch();
      }
    });
  }
})();

/* ---------- фильтр таблиц по платформам ---------- */
(function () {
  var MAP = [
    { key: "mac", re: /mac\s*os/i, label: "macOS" },
    { key: "win", re: /^win/i, label: "Windows" },
    { key: "linux", re: /linux/i, label: "Linux" },
    { key: "ios", re: /^ios/i, label: "iOS" },
    { key: "android", re: /^andr/i, label: "Android" }
  ];

  function textOf(el) { return (el.textContent || "").trim(); }

  document.querySelectorAll("article table").forEach(function (table) {
    var headCells = table.querySelectorAll("thead th");
    if (!headCells.length) headCells = table.querySelectorAll("tr:first-child th");
    if (!headCells.length) return;

    var cols = {};
    headCells.forEach(function (th, i) {
      var t = textOf(th);
      MAP.forEach(function (p) { if (p.re.test(t)) cols[p.key] = i; });
    });
    if (Object.keys(cols).length < 3) return;

    var bodyRows = Array.prototype.slice.call(table.querySelectorAll("tbody tr"));
    if (!bodyRows.length) return;

    var box = document.createElement("div");
    box.className = "table-filter";
    box.setAttribute("role", "group");
    box.setAttribute("aria-label", "Фильтр по платформе");

    var status = document.createElement("span");
    status.className = "table-filter-count";
    status.setAttribute("aria-live", "polite");

    function apply(key) {
      var shown = 0;
      bodyRows.forEach(function (row) {
        var cells = row.children;
        var hide = false;
        if (key && cells[cols[key]] !== undefined) {
          var v = textOf(cells[cols[key]]);
          hide = (v === "—" || v === "-" || v === "");
        }
        row.hidden = hide;
        if (!hide) shown++;
      });
      status.textContent = "показано " + shown + " из " + bodyRows.length;
      box.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b.dataset.key === key));
      });
    }

    function addButton(key, label) {
      var b = document.createElement("button");
      b.type = "button";
      b.dataset.key = key;
      b.textContent = label;
      b.setAttribute("aria-pressed", "false");
      b.addEventListener("click", function () {
        apply(b.getAttribute("aria-pressed") === "true" || key === "" ? "" : key);
      });
      box.appendChild(b);
    }

    addButton("", "Все");
    MAP.forEach(function (p) { if (cols[p.key] !== undefined) addButton(p.key, p.label); });
    box.appendChild(status);
    table.parentNode.insertBefore(box, table);
    apply("");
  });
})();

/* ---------- профили риска ---------- */
(function () {
  var root = document.documentElement;
  var order = { basic: 0, elevated: 1, targeted: 2 };
  var btns = Array.prototype.slice.call(document.querySelectorAll('.profile-switch button[data-profile]'));
  if (!btns.length) return;

  var groups = {
    elevated: Array.prototype.slice.call(document.querySelectorAll('.profile.elevated')),
    targeted: Array.prototype.slice.call(document.querySelectorAll('.profile.targeted'))
  };
  var hint = document.querySelector('.profile-hint');

  function countFor(p) {
    if (p === 'basic') return 0;
    if (p === 'elevated') return groups.elevated.length;
    return groups.elevated.length + groups.targeted.length;
  }
  function firstBlock(p) {
    if (p === 'targeted' && groups.targeted.length) return groups.targeted[0];
    if (groups.elevated.length) return groups.elevated[0];
    return groups.targeted.length ? groups.targeted[0] : null;
  }

  btns.forEach(function (b) {
    var n = countFor(b.dataset.profile);
    var cnt = document.createElement('span');
    cnt.className = 'cnt';
    cnt.textContent = String(n);
    b.appendChild(cnt);
    b.dataset.count = String(n);
    if (!n) b.title = 'На этой странице нет отдельных пунктов для этого профиля';
  });

  function updateHint() {
    if (!hint) return;
    var e = groups.elevated.length, t = groups.targeted.length;
    if (!e && !t) { hint.textContent = 'Дополнительных блоков на странице нет'; return; }
    var parts = [];
    if (e) parts.push('повышенный — ' + e);
    if (t) parts.push('целевой — ' + t);
    hint.textContent = 'На странице: ' + parts.join(', ');
  }

  function toast(msg, target) {
    var old = document.querySelector('.toast');
    if (old) old.remove();
    var el = document.createElement('div');
    el.className = 'toast';
    el.setAttribute('role', 'status');
    var span = document.createElement('span');
    span.textContent = msg;
    el.appendChild(span);
    if (target) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = 'Показать';
      btn.addEventListener('click', function () {
        target.scrollIntoView({ block: 'start' });
        el.remove();
      });
      el.appendChild(btn);
    }
    document.body.appendChild(el);
    setTimeout(function () { if (el.parentNode) el.remove(); }, 7000);
  }

  function apply(p, persist, announce) {
    if (!(p in order)) p = 'basic';
    root.dataset.profile = p;
    btns.forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.profile === p));
    });
    if (persist) {
      try { localStorage.setItem('profile', p); } catch (e) {}
    }
    if (announce) {
      var n = countFor(p);
      if (!n) {
        toast('Для профиля «' + (p === 'elevated' ? 'повышенный' : 'целевой') +
              '» на этой странице отдельных пунктов нет');
      } else {
        var block = firstBlock(p);
        toast('Профиль изменён: добавлено блоков — ' + n, block);
      }
    }
  }

  function revealHash() {
    if (!location.hash) return;
    var id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (e) { return; }
    var el = document.getElementById(id);
    if (!el) return;
    var box = el.closest('.profile');
    if (!box) return;
    var need = box.classList.contains('targeted') ? 'targeted' : 'elevated';
    if (order[need] > order[root.dataset.profile || 'basic']) apply(need, true, false);
  }

  apply(root.dataset.profile || 'basic', false, false);
  updateHint();
  revealHash();

  btns.forEach(function (b) {
    b.addEventListener('click', function () { apply(b.dataset.profile, true, true); });
  });
  window.addEventListener('hashchange', revealHash);
})();

/* ---------- таймлайн: развернуть всё ---------- */
(function () {
  var items = Array.prototype.slice.call(document.querySelectorAll('details.tl'));
  if (!items.length) return;
  var btn = document.querySelector('[data-tl-toggle]');

  function allOpen() {
    return items.every(function (d) { return d.open; });
  }

  function label() {
    if (!btn) return;
    btn.textContent = allOpen() ? 'Свернуть всё' : 'Развернуть всё';
    btn.setAttribute('aria-pressed', String(allOpen()));
  }

  if (btn) {
    btn.addEventListener('click', function () {
      var open = !allOpen();
      items.forEach(function (d) { d.open = open; });
      label();
    });
    items.forEach(function (d) { d.addEventListener('toggle', label); });
    label();
  }

  window.addEventListener('beforeprint', function () {
    items.forEach(function (d) {
      d.dataset.wasOpen = d.open ? '1' : '0';
      d.open = true;
    });
  });

  window.addEventListener('afterprint', function () {
    items.forEach(function (d) {
      if (d.dataset.wasOpen === '0') d.open = false;
    });
  });
})();

/* ---------- темы ---------- */
(function () {
  var root = document.documentElement;
  var THEMES = [
    { id: '01', name: 'Кабинет' },
    { id: '02', name: 'Журнал' },
    { id: '03', name: 'Ночь' },
    { id: '04', name: 'Эксперимент' },
    { id: '05', name: 'Хай-тек' },
    { id: '06', name: 'Андеграунд' }
  ];
  var link = document.querySelector('link[data-theme-link]');
  var btns = Array.prototype.slice.call(document.querySelectorAll('[data-theme-btn]'));
  if (!link || !btns.length) return;
  var base = link.getAttribute('href').replace(/tokens-[\w-]+\.css/, '').replace(/\?.*$/, '');

  function swap(id) {
    var next = base + 'tokens-' + id + '.css' + (location.search.match(/[?&]v=(\d+)/) ? '?v=' + RegExp.$1 : '');
    if (link.getAttribute('href') === next) return;
    var old = link;
    var fresh = old.cloneNode();
    fresh.href = next;
    fresh.addEventListener('load', function () { if (old.parentNode) old.remove(); });
    fresh.addEventListener('error', function () { fresh.remove(); });
    old.parentNode.insertBefore(fresh, old.nextSibling);
    link = fresh;
  }

  function apply(id, persist) {
    var t = THEMES.filter(function (x) { return x.id === id; })[0];
    if (!t) return;
    root.dataset.theme = t.id;
    swap(t.id);
    btns.forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.themeBtn === t.id));
    });
    if (persist) { try { localStorage.setItem('theme', t.id); } catch (e) {} }
    var url = new URL(location.href);
    if (t.id === '01') url.searchParams.delete('theme'); else url.searchParams.set('theme', t.id);
    history.replaceState(null, '', url);
  }

  apply(root.dataset.theme || '01', false);

  btns.forEach(function (b) {
    b.addEventListener('click', function () { apply(b.dataset.themeBtn, true); });
  });

  document.addEventListener('keydown', function (e) {
    if (!e.altKey || !(e.ctrlKey || e.metaKey)) return;
    var t = THEMES.filter(function (x) { return x.id === e.key; })[0];
    if (!t) return;
    e.preventDefault();
    apply(t.id, true);
  });
})();
