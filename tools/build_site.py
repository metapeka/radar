#!/usr/bin/env python3
"""Собирает статическую вики из site/content/*.md в docs/ (GitHub Pages)."""
import datetime
import hashlib
import html
import json
import re
import shutil
import subprocess
import pathlib
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = ROOT / "docs"

NAV = [
    ("Начало", [("index", "Радар"), ("services", "Каталог сервисов"), ("about", "О проекте"),
                ("threat-model", "Модель угроз"),
                ("methodology", "Методика"), ("sources", "Здоровье источников"),
                ("charts", "Данные"), ("digest", "Сводка"), ("updates", "Обновления")]),
    ("Мессенджеры", [("comparison", "Сравнение"), ("whatsapp", "WhatsApp"), ("telegram", "Telegram"),
                     ("signal", "Signal"), ("max", "MAX"), ("max-research", "MAX: разбор")]),
    ("Платформы", [("macos", "macOS"), ("windows", "Windows"), ("linux", "Linux"),
                   ("ios", "iOS"), ("android", "Android")]),
    ("Семья", [("fam-phone", "Телефон за 15 минут"), ("fam-detect", "Какой у меня телефон"),
               ("push", "Пуши и обман"), ("fam-parent", "Чек-лист для родителя")]),
    ("How-to", [("howto", "Обзор задач"), ("howto-sessions", "Связанные устройства"),
                ("howto-artifacts", "Сохранение артефактов"), ("howto-baseline", "Базовая линия ПК"),
                ("resources", "Проверенные ресурсы")]),
    ("Практика", [("network", "Сеть и периметр"), ("monitoring", "Мониторинг"),
                  ("passwords", "Менеджеры паролей"), ("breaches", "Проверка утечек"),
                  ("mail", "Почта"),
                  ("browsers", "Браузеры"), ("routers", "Роутер"),
                  ("app-analysis", "Анализ приложений"), ("lab-bench", "Стенд для анализа"),
                  ("incident-response", "Реагирование"), ("diagnostics-ai", "Диагностика с AI"),
                  ("iphone-lab", "iPhone как стенд")]),
    ("VPN", [("vpn", "VPN: риски и безопасность"), ("vpn-apps", "Что может VPN-приложение"),
             ("vpn-incidents", "Инциденты с VPN")]),
]

FLAT = [(slug, label, group) for group, pages in NAV for slug, label in pages]
AUTHOR_PAGES = [("styleguide", "Элементы", "Для редакторов"),
                ("leaks-legal", "Правовая рамка (черновик)", "Черновики"),
                ("leaks-policy", "Политика утечек (черновик)", "Черновики"),
                ("leaks-review", "Материал для юрпроверки (черновик)", "Черновики")]
PAGES = FLAT + AUTHOR_PAGES

CALL_NOTES = {"note": "Контекст", "warning": "Важно", "ok": "Проверено", "myth": "Миф"}
MESSENGERS = {"WhatsApp", "Telegram", "Signal", "MAX"}
PLATFORMS = {"iPhone и iPad", "Windows 11", "Windows 10", "macOS", "Ubuntu и Debian", "Android"}


def pandoc(md: str) -> str:
    res = subprocess.run(
        ["pandoc", "--from", "markdown+task_lists+pipe_tables+smart+autolink_bare_uris+fenced_divs",
         "--to", "html", "--wrap=none"],
        input=md, capture_output=True, text=True, check=True,
    )
    return res.stdout


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def plain(md: str) -> str:
    s = re.sub(r"```.*?```", " ", md, flags=re.S)
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"^\s*[-*+]\s+\[.\]\s*", "", s, flags=re.M)
    s = re.sub(r"^\s*:::\s*\{[^}]*\}\s*$", " ", s, flags=re.M)
    s = re.sub(r"[#>*_|]", " ", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def annotate_checkboxes(md: str, slug: str) -> str:
    """Даёт обычным task list ID по тексту; сервисы уже имеют явный ID."""
    task = re.compile(r"^(\s*[-*+]\s+\[[ xX]\]\s+)")
    out = []
    for line in md.splitlines():
        match = task.match(line)
        if match and "<!--check-id:" not in line:
            label = plain(line[match.end():])
            digest = hashlib.sha256(label.encode("utf-8")).hexdigest()[:16]
            line = match.group(1) + f"<!--check-id:{slug}-task-{digest}-->" + line[match.end():]
        out.append(line)
    return "\n".join(out) + ("\n" if md.endswith("\n") else "")


def render_check_id(match: re.Match) -> str:
    action_id = match.group(1)
    return f'<input type="checkbox" id="check-{action_id}" data-check-id="{action_id}" />'


def render_checkbox_ids(body_html: str) -> str:
    """Переносит комментарии-маркеры из pandoc на сами input."""
    body_html = re.sub(
        r'<input type="checkbox"\s*/>\s*<!--check-id:([a-z0-9-]+)-->',
        render_check_id, body_html,
    )
    if "<!--check-id:" in body_html:
        raise SystemExit("не удалось перенести ID на checkbox")
    return body_html


def page_description(md: str) -> str:
    """Использует весь редакционный лид, не обрезая его по числу символов."""
    sm = re.search(r"^>\s*(.+)$", md, flags=re.M)
    return (plain(sm.group(1)) if sm else
            "Защита личных данных и мессенджеров: практические чек-листы.")


class TextExtractor(HTMLParser):
    BLOCKS = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "pre", "blockquote"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in self.BLOCKS:
            self.parts.append(" ")

    def handle_data(self, data):
        self.parts.append(data)

    def text(self) -> str:
        return re.sub(r"\s+", " ", "".join(self.parts)).strip()


def html_text(body_html: str) -> str:
    parser = TextExtractor()
    parser.feed(body_html)
    return parser.text()


def search_records(slug: str, title: str, group: str, body_html: str) -> list:
    """Полный HTML-текст страницы и каждый h2/h3 как отдельная deep-link запись."""
    full_text = html_text(body_html)
    heading = re.compile(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', flags=re.S)
    matches = list(heading.finditer(body_html))
    records = [{"u": f"{slug}.html", "t": title, "g": group,
                "h": [strip_tags(m.group(3)) for m in matches], "x": full_text,
                "kind": "page"}]
    for idx, match in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body_html)
        section_text = html_text(body_html[match.start():end])
        records.append({"u": f"{slug}.html#{match.group(2)}",
                        "t": strip_tags(match.group(3)), "g": f"{group} · {title}",
                        "h": [title], "x": section_text, "kind": "section"})
    return records


def cache_version() -> str:
    """Детерминированный cache-buster: не зависит от времени сборки."""
    digest = hashlib.sha256()
    files = [SITE / "template.html", SOURCES]
    for folder, pattern in ((SITE / "assets", "*"), (SITE / "content", "*.md"),
                            (SITE / "data", "*.json")):
        files.extend(p for p in folder.glob(pattern) if p.is_file())
    for path in sorted(files, key=lambda p: str(p.relative_to(ROOT))):
        digest.update(str(path.relative_to(ROOT)).encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()[:12]


def transform(body: str) -> str:
    """Бейджи приоритетов, scope у th, подписи таблиц и заголовки callout."""
    # Pandoc 3.7 перестал добавлять классы к строкам таблиц; служебные классы
    # не используются в стилях и мешают воспроизводимой сборке между версиями.
    body = re.sub(r'<tr class="(?:header|odd|even)">', "<tr>", body)
    body = re.sub(r"<td>\s*(?:<strong>)?P([012])(?:</strong>)?\s*</td>",
                  lambda m: f'<td><span class="badge p{m.group(1)}">P{m.group(1)}</span></td>', body)
    body = re.sub(r"<th(?=[\s>])(?![^>]*\bscope=)", '<th scope="col"', body)
    for cls, label in CALL_NOTES.items():
        body = body.replace(f'<div class="callout {cls}">',
                            f'<div class="callout {cls}"><span class="callout-title">{label}</span>')

    parts = re.split(r"(<h[23][^>]*>.*?</h[23]>)", body, flags=re.S)
    out, cur = [], "Таблица"
    for part in parts:
        if re.match(r"<h[23]", part):
            cur = strip_tags(part) or cur
        part = part.replace(
            "<table>",
            f'<table tabindex="0" aria-label="{html.escape(cur, quote=True)}">',
        )
        out.append(part)
    return "".join(out)


def build_nav(active: str) -> str:
    out = []
    for group, pages in NAV:
        links = []
        for slug, label in pages:
            cls = ' class="active"' if slug == active else ""
            aria = ' aria-current="page"' if slug == active else ""
            links.append(f'<a href="{slug}.html"{cls}{aria}>{html.escape(label)}</a>')
        out.append('<div class="nav-group">'
                   f'<div class="nav-title">{html.escape(group)}</div>'
                   + "".join(links) + "</div>")
    return "\n".join(out)


def build_toc(body: str) -> str:
    heads = re.findall(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', body, flags=re.S)
    if not heads:
        return '<div class="toc-empty">—</div>'
    return "\n".join(f'<a class="d{lvl}" href="#{hid}">{strip_tags(text)}</a>'
                     for lvl, hid, text in heads)


def build_pager(idx: int) -> str:
    parts = []
    if idx > 0:
        slug, label, _ = FLAT[idx - 1]
        parts.append(f'<a class="prev" href="{slug}.html"><span class="dir">Назад</span>{html.escape(label)}</a>')
    else:
        parts.append("<span></span>")
    if idx < len(FLAT) - 1:
        slug, label, _ = FLAT[idx + 1]
        parts.append(f'<a class="next" href="{slug}.html"><span class="dir">Дальше</span>{html.escape(label)}</a>')
    return "".join(parts)


def build_crumbs(group: str, title: str) -> str:
    return ('<a href="index.html">Главная</a><span class="sep">/</span>'
            f'<span>{html.escape(group)}</span><span class="sep">/</span>'
            f'<span class="here">{html.escape(title)}</span>')


# ---------- графики ----------

C = {
    "bg": "#ffffff", "fg": "#16181d", "muted": "#5b6270",
    "line": "#e3e6ec", "accent": "#245fda", "soft": "#eaf0fe",
    "ok_bg": "#d9f0e3", "ok_fg": "#0f5c3c",
    "no_bg": "#fbe3e3", "no_fg": "#9b1c1c",
    "na_bg": "#f4efd6", "na_fg": "#7a5f00",
}


def _txt(x, y, s, size=12, fill=None, anchor="middle", weight="400"):
    fill = fill or C["fg"]
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="-apple-system,Segoe UI,Roboto,Arial,sans-serif">{html.escape(s)}</text>')


def svg_cve(data: dict) -> str:
    rows = {r["year"]: max(len(r["ids"]), r["count"]) for r in data["cve_by_year"]}
    missing = {m["year"] for m in data.get("cve_missing_years", [])}
    years = list(range(2019, 2027))
    w, h, ml, mr, mt, mb = 780, 320, 48, 20, 28, 52
    plot_h = h - mt - mb
    maxv = 3
    bw = 52
    gap = (w - ml - mr - bw * len(years)) / (len(years) - 1)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">',
         f'<rect width="{w}" height="{h}" fill="{C["bg"]}"/>']
    for i in range(maxv + 1):
        y = mt + plot_h - plot_h * i / maxv
        s.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{w - mr}" y2="{y:.1f}" stroke="{C["line"]}" stroke-width="1"/>')
        s.append(_txt(ml - 10, y + 4, str(i), 11, C["muted"], "end"))
    for i, year in enumerate(years):
        x = ml + i * (bw + gap)
        cx = x + bw / 2
        s.append(_txt(cx, h - 22, str(year), 12, C["muted"]))
        if year in missing:
            s.append(f'<rect x="{x}" y="{mt + plot_h - 2}" width="{bw}" height="2" fill="{C["line"]}"/>')
            s.append(_txt(cx, mt + plot_h - 12, "н/д", 11, C["muted"]))
            continue
        v = rows.get(year, 0)
        bh = plot_h * v / maxv
        y = mt + plot_h - bh
        s.append(f'<rect x="{x}" y="{y:.1f}" width="{bw}" height="{bh:.1f}" rx="4" fill="{C["accent"]}" opacity="0.9"/>')
        s.append(_txt(cx, y - 7, str(v), 13, C["fg"], weight="700"))
    s.append(f'<line x1="{ml}" y1="{mt + plot_h}" x2="{w - mr}" y2="{mt + plot_h}" stroke="{C["muted"]}" stroke-width="1"/>')
    s.append("</svg>")
    return "".join(s)


def svg_ios(data: dict) -> str:
    rows = data["ios_matrix"]
    w, h = 780, 60 + len(rows) * 42 + 46
    label_w, cell_w = 300, 150
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">',
         f'<rect width="{w}" height="{h}" fill="{C["bg"]}"/>']
    heads = ["Функция", "16.7.x", "18.7.x", "26.x"]
    for i, t in enumerate(heads):
        x = label_w * 0 if i == 0 else label_w + (i - 1) * cell_w
        s.append(_txt(x + 10, 30, t, 12, C["muted"], "start", "700"))
    keys = {"yes": ("Да", C["ok_bg"], C["ok_fg"]),
            "no": ("Нет", C["no_bg"], C["no_fg"]),
            "not_guaranteed": ("Н/д", C["na_bg"], C["na_fg"])}
    for r, row in enumerate(rows):
        y = 46 + r * 42
        if r % 2 == 0:
            s.append(f'<rect x="0" y="{y}" width="{w}" height="42" fill="#fafafb"/>')
        s.append(_txt(10, y + 26, row["feature"], 12.5, C["fg"], "start"))
        for j, key in enumerate(("v16", "v18", "v26")):
            label, bg, fg = keys.get(row.get(key, "not_guaranteed"), keys["not_guaranteed"])
            x = label_w + j * cell_w
            s.append(f'<rect x="{x + 6}" y="{y + 9}" width="{cell_w - 12}" height="24" rx="12" fill="{bg}"/>')
            s.append(_txt(x + cell_w / 2, y + 26, label, 12, fg, "middle", "600"))
    s.append(_txt(10, h - 14, "Источник: таблица на странице iOS. Н/д — данных в таблице нет.", 11, C["muted"], "start"))
    s.append("</svg>")
    return "".join(s)


def render_charts() -> None:
    src = SITE / "data" / "charts.json"
    if not src.exists():
        print("графики: нет site/data/charts.json — пропуск")
        return
    data = json.loads(src.read_text())
    out = OUT / "assets" / "charts"
    out.mkdir(parents=True, exist_ok=True)
    if data.get("cve_by_year"):
        (out / "cve.svg").write_text(svg_cve(data), encoding="utf-8")
    if data.get("ios_matrix"):
        (out / "ios.svg").write_text(svg_ios(data), encoding="utf-8")
    print("графики:", ", ".join(p.name for p in sorted(out.glob("*.svg"))))


def load_verified() -> dict:
    """Даты проверки страниц: site/data/verified.json, ключ — slug."""
    src = SITE / "data" / "verified.json"
    if not src.exists():
        print("проверено: нет site/data/verified.json — бейджи пропущены")
        return {}
    pages = json.loads(src.read_text())["pages"]
    for slug, iso in pages.items():
        try:
            datetime.date.fromisoformat(iso)
        except ValueError:
            raise SystemExit(f"{src}: {slug}: нужна дата ГГГГ-ММ-ДД, получено {iso!r}")
    return pages


def verified_badge(iso: str) -> str:
    d = datetime.date.fromisoformat(iso)
    return (f'<p class="verified"><time datetime="{iso}">проверено '
            f'{d.day:02d}.{d.month:02d}.{d.year}</time></p>')


def report_verified(verified: dict) -> None:
    today = datetime.date.today()
    missing = [slug for slug, _, _ in PAGES if slug not in verified and slug not in GENERATED]
    extra = sorted(set(verified) - set(slug for slug, _, _ in PAGES))
    stale = sorted(s for s, iso in verified.items()
                   if (today - datetime.date.fromisoformat(iso)).days > 90)
    print(f"проверено: {len(verified)} из {len(PAGES) - len(GENERATED)} страниц")
    if missing:
        print("  без даты:", ", ".join(missing))
    if extra:
        print("  лишние ключи (нет такой страницы):", ", ".join(extra))
    if stale:
        print("  старше 90 дней:", ", ".join(stale))


SOURCES = ROOT / "provenance" / "sources.json"
SERVICES = SITE / "data" / "services.json"
GENERATED = {"sources", "services"}
STATIC_OUTPUT = {"roadmap-board.html"}  # standalone legacy page, not produced by this builder
KINDS = {"messenger": "мессенджер", "platform": "платформа",
         "password-manager": "менеджер паролей", "mail": "почта",
         "browser": "браузер", "router": "роутер"}


def fmt_date(iso: str) -> str:
    return datetime.date.fromisoformat(iso[:10]).strftime("%d.%m.%Y")


def sources_page():
    """«Здоровье источников» собирается из манифеста, а не из Markdown."""
    data = json.loads(SOURCES.read_text())
    today = datetime.date.today()
    rows, broken, stale = [], [], []
    ok7 = 0
    for s in data["sources"]:
        snaps = s.get("snapshots") or []
        last = snaps[-1] if snaps else None
        ok = next((x for x in reversed(snaps) if x.get("status") == 200), None)
        age = (today - datetime.date.fromisoformat(ok["retrieved"][:10])).days if ok else None
        if age is not None and age <= 7:
            ok7 += 1
        if age is None or age > 90:
            stale.append(s["title"])
        if not last or last.get("status") != 200:
            broken.append(s["title"])
        if not last:
            status = "нет снапшота"
        elif last.get("status") == 200:
            status = "200 — ок"
        else:
            status = f'ошибка {last.get("status")}'
        rows.append(
            f'<tr><td><a href="{html.escape(s["url"], quote=True)}">{html.escape(s["title"])}</a>'
            f'<br>{html.escape(s.get("publisher") or "")}</td>'
            f'<td>{fmt_date(s["published"]) if s.get("published") else "—"}</td>'
            f'<td>{fmt_date(ok["retrieved"]) if ok else "—"}</td>'
            f'<td>{html.escape(status)}</td></tr>')

    total = len(data["sources"])
    attention = []
    if broken:
        attention.append("<li>Последняя попытка не удалась: " + ", ".join(
            html.escape(b) for b in broken) + ".</li>")
    if stale:
        attention.append("<li>Без успешной проверки дольше 90 дней: " + ", ".join(
            html.escape(s) for s in stale) + ".</li>")
    attention_html = ("<ul>" + "".join(attention) + "</ul>" if attention
                      else "<p>Сейчас всё в порядке: все источники отвечают, проверки свежие.</p>")

    body = f"""<blockquote>
<p>Какие источники живы, когда их проверяли и что сломалось. Страница собирается из манифеста при каждой сборке.</p>
</blockquote>

<div class="callout note">
<p>Даты и статусы берутся из <code>provenance/sources.json</code>. Успешная проверка — последний снапшот с кодом 200. Полные снапшоты и хеши лежат в приватном хранилище; здесь только метаданные.</p>
</div>

<h2 id="сводка">Сводка</h2>
<p>Источников в манифесте: <b>{total}</b>. Успешная проверка за последние 7 дней: <b>{ok7} из {total}</b>. Манифест обновлён {fmt_date(data["updated"])}.</p>

<h2 id="источники">Источники</h2>
<table>
<thead><tr><th>Источник</th><th>Опубликован</th><th>Проверен</th><th>Статус</th></tr></thead>
<tbody>
{"".join(rows)}
</tbody>
</table>

<h2 id="что-требует-внимания">Что требует внимания</h2>
{attention_html}

<h2 id="как-это-устроено">Как это устроено</h2>
<p>Правила фиксации — в <a href="https://github.com/metapeka/radar/blob/master/provenance/README.md">provenance/README.md</a>, манифест — в <a href="https://github.com/metapeka/radar/blob/master/provenance/sources.json">sources.json</a>. Хеш фиксирует, что именно мы видели; он не доказывает авторство источника.</p>
"""
    desc = "Статус источников: когда проверены, что отвечает, что сломалось."
    return "Здоровье источников", desc, transform(body)


SITE_URL = "https://metapeka.github.io/radar/"


def _md_table(md: str, heading: str = ""):
    """Строки первой таблицы (без шапки и разделителя)."""
    if heading:
        md = md.split(heading, 1)[1]
    block, started = [], False
    for line in md.splitlines():
        if line.strip().startswith("|"):
            block.append(line)
            started = True
        elif started:
            break
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in block]
    return rows[2:]


def _iso_date(cell: str):
    try:
        return datetime.datetime.strptime(cell, "%d.%m.%Y").date().isoformat()
    except ValueError:
        return None


def _first_page(cell: str, default: str) -> str:
    m = re.search(r"\]\(([^)]+)\)", cell)
    return m.group(1) if m and m.group(1).endswith(".html") else default


def _digest_md() -> str:
    return (SITE / "content" / "digest.md").read_text()


def digest_cut() -> str:
    m = re.search(r"^#\s+Сводка:\s*(.+)$", _digest_md(), flags=re.M)
    if not m:
        raise SystemExit("digest.md: нет заголовка «# Сводка: …»")
    return m.group(1).strip()


def _radar_items(rows: list) -> str:
    items = []
    for row in rows:
        if len(row) != 4:
            raise SystemExit(f"digest.md: строка «Обновить сейчас» — нужно 4 колонки: {row}")
        platform, version, why, page = row
        if not platform or not version or not why:
            raise SystemExit(f"digest.md: пустая ячейка в «Обновить сейчас»: {row}")
        items.append(
            f'<li><b>{html.escape(platform)}</b>'
            f'<span class="radar-ver">{html.escape(version)}</span>'
            f'<span class="radar-why">{html.escape(why)}</span>'
            f'<a href="{html.escape(_first_page(page, "digest.html"), quote=True)}">Чек-лист</a></li>')
    return '<ul class="radar">\n' + "\n".join(items) + "\n</ul>\n"


def now_block() -> str:
    rows = _md_table(_digest_md(), "## Обновить сейчас")
    if len(rows) < 3:
        raise SystemExit("digest.md: в «Обновить сейчас» меньше трёх строк")
    messengers = [r for r in rows if r and r[0].strip() in MESSENGERS]
    platforms = [r for r in rows if r and r[0].strip() in PLATFORMS]
    admins = [r for r in rows
              if not (r and (r[0].strip() in MESSENGERS or r[0].strip() in PLATFORMS))]
    out = [f'<p class="radar-stamp">Данные на {html.escape(digest_cut())}</p>',
           '<h2 id="обновить-сейчас">Обновить сейчас</h2>']
    groups = (("сводка-по-мессенджерам", "Мессенджеры", messengers),
              ("платформы", "Платформы", platforms),
              ("системы-и-администраторы", "Системы и администраторы", admins))
    for anchor, title, group in groups:
        if group:
            out += [f'<h3 id="{anchor}">{title}</h3>', _radar_items(group)]
    return "\n".join(out) + "\n"


def week_block() -> str:
    rows = _md_table(_digest_md(), "## Главное за неделю")
    items = []
    for row in rows[:3]:
        if len(row) != 4:
            raise SystemExit(f"digest.md: строка «Главное за неделю» — нужно 4 колонки: {row}")
        date, what, who, action = row
        items.append(
            f'<li><time>{html.escape(date)}</time>'
            f'<div><b>{html.escape(plain(what))}</b>'
            f'<span>{html.escape(plain(who))} — {html.escape(plain(action))}</span></div></li>')
    if not items:
        raise SystemExit("digest.md: «Главное за неделю» пусто")
    return (
        '<h2 id="свежее-за-неделю">Свежее за неделю</h2>\n'
        '<ul class="week">\n' + "\n".join(items) + "\n</ul>\n"
        '<p class="more"><a href="digest.html">Вся сводка и источники</a></p>\n')


def changelog_block() -> str:
    rows = _md_table((SITE / "content" / "updates.md").read_text())
    items = []
    for date, what, pages in rows[:3]:
        items.append(
            f'<li><time>{html.escape(date)}</time>'
            f'<a href="{html.escape(_first_page(pages, "updates.html"), quote=True)}">'
            f'{html.escape(plain(what))}</a></li>')
    if not items:
        raise SystemExit("updates.md: журнал пуст")
    return (
        '<h2 id="изменения-сайта">Изменения сайта</h2>\n'
        '<ul class="changelog">\n' + "\n".join(items) + "\n</ul>\n"
        '<p class="more"><a href="updates.html">Все обновления</a></p>\n')


def _entry(kind: str, iso: str, title: str, link: str, summary: str) -> dict:
    digest = hashlib.sha1(title.encode("utf-8")).hexdigest()[:12]
    return {"id": f"tag:metapeka.github.io,{iso}:{kind}/{digest}", "title": title,
            "updated": iso, "link": link, "summary": summary}


def atom(title: str, subtitle: str, name: str, entries: list) -> str:
    entries.sort(key=lambda e: e["updated"], reverse=True)
    updated = entries[0]["updated"] if entries else datetime.date.today().isoformat()
    items = "".join(
        f'<entry><id>{html.escape(e["id"])}</id>'
        f'<title>{html.escape(e["title"])}</title>'
        f'<updated>{e["updated"]}T00:00:00Z</updated>'
        f'<link href="{html.escape(e["link"], quote=True)}"/>'
        f'<summary type="text">{html.escape(e["summary"])}</summary></entry>'
        for e in entries[:50])
    return ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
            f'<id>{SITE_URL}{name}</id>'
            f'<title>{html.escape(title)}</title>'
            f'<subtitle>{html.escape(subtitle)}</subtitle>'
            f'<updated>{updated}T00:00:00Z</updated>'
            f'<link rel="self" href="{SITE_URL}{name}"/>'
            f'<link href="{SITE_URL}"/>'
            '<author><name>Личная безопасность и мессенджеры</name></author>'
            f'{items}</feed>\n')


def render_feeds() -> None:
    entries = []
    for date, what, pages in _md_table((SITE / "content" / "updates.md").read_text()):
        iso = _iso_date(date)
        if iso:
            entries.append(_entry("updates", iso, plain(what),
                                  SITE_URL + _first_page(pages, "updates.html"), plain(pages)))
    (OUT / "feed-updates.xml").write_text(
        atom("Обновления сайта", "Что и когда менялось в вики", "feed-updates.xml", entries),
        encoding="utf-8")

    entries = []
    for row in _md_table((SITE / "content" / "digest.md").read_text(), "## Главное за неделю"):
        if len(row) < 4:
            continue
        date, what, who, action = row[:4]
        iso = _iso_date(date)
        if iso:
            entries.append(_entry("digest", iso, plain(what), SITE_URL + "digest.html",
                                  f"{plain(who)}: {plain(action)}"))
    (OUT / "feed-digest.xml").write_text(
        atom("Сводка за неделю", "Что изменилось в безопасности мессенджеров и устройств",
             "feed-digest.xml", entries),
        encoding="utf-8")


def load_services() -> dict:
    data = json.loads(SERVICES.read_text())
    services = {}
    action_ids = set()
    for s in data["services"]:
        slug = s.get("slug", "")
        if not slug or slug in services:
            raise SystemExit(f"{SERVICES}: пустой или повторный slug: {slug!r}")
        try:
            datetime.date.fromisoformat(s["verified"])
        except (KeyError, ValueError):
            raise SystemExit(f"{SERVICES}: {slug}: нужна дата verified в формате ГГГГ-ММ-ДД")
        if not s.get("items") or not s.get("platforms"):
            raise SystemExit(f"{SERVICES}: {slug}: нужны непустые items и platforms")
        if s.get("heading_level", 3) not in {3, 4}:
            raise SystemExit(f"{SERVICES}: {slug}: heading_level должен быть 3 или 4")
        for it in s["items"]:
            action_id = it.get("id", "")
            if (not isinstance(action_id, str)
                    or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", action_id)):
                raise SystemExit(f"{SERVICES}: {slug}: неверный id пункта {action_id!r}")
            if action_id in action_ids:
                raise SystemExit(f"{SERVICES}: повторный id пункта {action_id!r}")
            action_ids.add(action_id)
            if it.get("priority") not in {"P0", "P1", "P2"}:
                raise SystemExit(f"{SERVICES}: {slug}: неверный priority {it.get('priority')!r}")
            if not str(it.get("group", "")).startswith(it["priority"]):
                raise SystemExit(f"{SERVICES}: {slug}: group не начинается с {it['priority']}")
            if not it.get("text"):
                raise SystemExit(f"{SERVICES}: {slug}: пустой text")
        services[slug] = s
    return services


def checklist_md(service: dict) -> str:
    level = service.get("heading_level", 3)
    out, group = [], None
    for item in service["items"]:
        if item["group"] != group:
            group = item["group"]
            anchor = f" {{#{service['slug']}-{item['priority'].lower()}}}" if level > 3 else ""
            out.append(f"\n{'#' * level} {group}{anchor}\n")
        out.append(f"- [ ] <!--check-id:{item['id']}-->{item['text']}")
    return "\n".join(out) + "\n"


def expand_services(md: str, services: dict) -> str:
    def repl(m):
        slug = m.group(1)
        if slug not in services:
            raise SystemExit(f"<!--services:{slug}-->: нет записи в services.json")
        return checklist_md(services[slug])
    return re.sub(r"\[Чек-лист на сайте\]\([^)]+\)\s*<!--services:([a-z0-9-]+)-->", repl, md)


def report_services(services: dict) -> None:
    print(f"сервисы: {len(services)}, пунктов: {sum(len(s['items']) for s in services.values())}")
    texts = [p.read_text() for p in (SITE / "content").glob("*.md")]
    for slug in services:
        if not any(f"<!--services:{slug}-->" in t for t in texts):
            print(f"  нет плейсхолдера на страницах: {slug}")


def services_page(services: dict):
    rows = []
    for s in services.values():
        counts = [sum(1 for i in s["items"] if i["priority"] == p) for p in ("P0", "P1", "P2")]
        rows.append(
            f'<tr><td><a href="{html.escape(s["page"], quote=True)}">{html.escape(s["name"])}</a>'
            f'<br>{html.escape(KINDS.get(s["kind"], s["kind"]))}</td>'
            f'<td>{html.escape(", ".join(s["platforms"]))}</td>'
            f'<td>{" / ".join(str(n) for n in counts)}</td>'
            f'<td>{fmt_date(s["verified"])}</td></tr>')

    body = f"""<blockquote>
<p>Сервисы вики и их чек-листы: платформы, число пунктов, дата проверки.</p>
</blockquote>

<div class="callout note">
<p>Таблица и блоки чек-листов собираются из <code>site/data/services.json</code> при сборке. Вручную их не правят: правится JSON, страница пересобирается.</p>
</div>

<h2 id="сервисы">Сервисы</h2>
<table>
<thead><tr><th>Сервис</th><th>Платформы</th><th>Пункты P0 / P1 / P2</th><th>Проверено</th></tr></thead>
<tbody>
{"".join(rows)}
</tbody>
</table>

<h2 id="как-добавить-сервис">Как добавить сервис</h2>
<p>Добавьте запись в <a href="https://github.com/metapeka/radar/tree/master/site/data">services.json</a>: slug, название, тип, страница, платформы, дата проверки и пункты с приоритетом. В тексте страницы поставьте строку <code>[Чек-лист на сайте](URL) &lt;!--services:slug--&gt;</code> — сборка подставит блок чек-листа. Проверка сборки падает, если у пункта нет приоритета или группы.</p>
"""
    return "Каталог сервисов", "Сервисы вики: платформы, чек-листы и дата проверки.", transform(body)


def validate_profiles() -> None:
    allowed = {"elevated", "targeted"}
    bad = []
    for f in sorted((SITE / "content").glob("*.md")):
        for i, line in enumerate(f.read_text().splitlines(), 1):
            m = re.match(r":::\s*\{\.profile([^}]*)\}", line)
            if not m:
                continue
            classes = [c.lstrip(".") for c in m.group(1).split()]
            if len(classes) != 1 or set(classes) - allowed:
                bad.append(f"{f.name}:{i}: {line.strip()}")
    if bad:
        print("профили: проверьте разметку:")
        for b in bad:
            print("  -", b)
    else:
        print("профили: разметка корректна")


def clean_output() -> None:
    """Удаляет результаты этой сборки, сохраняя явно перечисленные standalone-файлы."""
    if not OUT.exists():
        return
    for page in OUT.glob("*.html"):
        if page.name not in STATIC_OUTPUT:
            page.unlink()
    assets = OUT / "assets"
    if assets.exists():
        shutil.rmtree(assets)
    for name in ("feed-updates.xml", "feed-digest.xml", ".nojekyll"):
        (OUT / name).unlink(missing_ok=True)


def repair_static_output() -> None:
    """Repository-only Markdown links do not exist on GitHub Pages."""
    board = OUT / "roadmap-board.html"
    if not board.exists():
        return
    source = board.read_text(encoding="utf-8")
    for name in ("GOAL.md", "VISION.md", "DESIGN.md", "CONTRIBUTING.md"):
        source = source.replace(f'href="{name}"',
                                f'href="https://github.com/metapeka/radar/blob/master/{name}"')
    board.write_text(source, encoding="utf-8")


def main(clean: bool = False) -> None:
    if clean:
        clean_output()
    validate_profiles()
    verified = load_verified()
    report_verified(verified)
    services = load_services()
    report_services(services)
    ver = cache_version()
    template = (SITE / "template.html").read_text().replace("<!--VER-->", ver)
    OUT.mkdir(exist_ok=True)
    (OUT / "assets").mkdir(exist_ok=True)
    for name in sorted(p.name for p in (SITE / "assets").glob("*.css")):
        (OUT / "assets" / name).write_text((SITE / "assets" / name).read_text())
    (OUT / "assets" / "app.js").write_text((SITE / "assets" / "app.js").read_text())

    render_charts()

    index = []
    for idx, (slug, label, group) in enumerate(PAGES):
        if slug == "sources":
            title, desc, body_html = sources_page()
            body_md = ""
        elif slug == "services":
            title, desc, body_html = services_page(services)
            body_md = ""
        else:
            src = SITE / "content" / f"{slug}.md"
            if not src.exists():
                raise SystemExit(f"нет файла: {src}")
            md = expand_services(src.read_text(), services)
            md = (md.replace("<!--stat:services-->", str(len(services)))
                    .replace("<!--stat:items-->", str(sum(len(x["items"]) for x in services.values())))
                    .replace("<!--stat:pages-->", str(len(verified))))
            m = re.match(r"#\s+(.+?)\s*\n", md)
            if not m:
                raise SystemExit(f"{src}: нужен заголовок '# ...' первой строкой")
            title = strip_tags(m.group(1))
            body_md = md[m.end():]

            if slug == "index":
                body_md = (body_md.replace("<!--now-->", now_block())
                           .replace("<!--week-->", week_block())
                           .replace("<!--changelog-->", changelog_block()))

            desc = page_description(body_md)

            body_md = annotate_checkboxes(body_md, slug)
            body_html = render_checkbox_ids(transform(pandoc(body_md)))
        page = (template
                .replace("<!--TITLE-->", html.escape(title))
                .replace("<!--DESC-->", html.escape(desc, quote=True))
                .replace("<!--NAV-->", build_nav(slug))
                .replace("<!--CRUMBS-->", "" if slug == "index" else build_crumbs(group, title))
                .replace("<!--PAGETITLE-->", html.escape(title))
                .replace("<!--VERIFIED-->", verified_badge(verified[slug]) if slug in verified else "")
                .replace("<!--CONTENT-->", body_html)
                .replace("<!--TOC-->", build_toc(body_html))
                .replace("<!--PAGER-->", build_pager(idx) if idx < len(FLAT) else ""))
        (OUT / f"{slug}.html").write_text(page, encoding="utf-8")

        if slug not in {page for page, _, _ in AUTHOR_PAGES}:
            index.extend(search_records(slug, title, group, body_html))

    render_feeds()
    repair_static_output()

    (OUT / "assets" / "search-index.js").write_text(
        "window.SEARCH_INDEX = " + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")

    (OUT / "404.html").write_text(
        template
        .replace("<!--TITLE-->", "Страница не найдена")
        .replace("<!--DESC-->", "Страница не найдена.")
        .replace("<!--NAV-->", build_nav(""))
        .replace("<!--CRUMBS-->", '<a href="index.html">Главная</a><span class="sep">/</span><span class="here">404</span>')
        .replace("<!--PAGETITLE-->", "Страница не найдена")
        .replace("<!--VERIFIED-->", "")
        .replace("<!--CONTENT-->",
                 '<p>Возможно, раздел переехал. Начните с <a href="index.html">обзора</a> '
                 'или воспользуйтесь поиском (клавиша <kbd>/</kbd>).</p>')
        .replace("<!--TOC-->", "")
        .replace("<!--PAGER-->", '<a href="index.html"><span class="dir">Назад</span>К обзору</a>'),
        encoding="utf-8")

    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"собрано страниц: {len(PAGES)} → {OUT}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clean", action="store_true",
                        help="удалить прежние результаты генератора перед сборкой")
    args = parser.parse_args()
    main(clean=args.clean)
