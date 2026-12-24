#!/usr/bin/env python3
"""Focused trust/search/navigation regressions; run after tools/build_site.py.

--links-only checks all internal href/src and fragments in docs without network.
"""
import copy
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SPEC = importlib.util.spec_from_file_location("build_site", ROOT / "tools" / "build_site.py")
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)


def checked_module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def generated_index():
    source = (DOCS / "assets" / "search-index.js").read_text(encoding="utf-8")
    match = re.fullmatch(r"window.SEARCH_INDEX = (.*);\n", source, re.S)
    if not match:
        raise AssertionError("unexpected search-index.js wrapper")
    return json.loads(match.group(1))


def internal_link_errors():
    """Stdlib-only, offline equivalent of the internal half of check_links.py."""
    errors = []
    checked_files = 0
    for page in sorted(DOCS.glob("*.html")):
        source = page.read_text(encoding="utf-8")
        for raw in re.findall(r'(?:href|src)="([^"]+)"', source):
            if raw.startswith(("mailto:", "tel:", "data:", "javascript:", "http", "//")):
                continue
            if raw.startswith("#"):
                target, fragment = page, raw[1:]
            else:
                path, _, fragment = raw.partition("#")
                path = path.split("?")[0]
                target = (page.parent / path).resolve()
                checked_files += 1
                if not target.exists():
                    errors.append(f"{page.name}: {raw} (missing file)")
                    continue
            if fragment and target.suffix == ".html":
                target_source = target.read_text(encoding="utf-8")
                if f'id="{fragment}"' not in target_source:
                    errors.append(f"{page.name}: {raw} (missing fragment)")
    return checked_files, errors


class CoreSourceTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "site" / "data" / "services.json").read_text(encoding="utf-8"))

    def test_all_156_service_actions_have_unique_persistent_ids(self):
        items = [item for service in self.data["services"] for item in service["items"]]
        ids = [item["id"] for item in items]
        self.assertEqual(156, len(items))
        self.assertEqual(len(ids), len(set(ids)))
        for action_id in ids:
            self.assertRegex(action_id, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

    def test_service_loader_rejects_duplicate_ids(self):
        changed = copy.deepcopy(self.data)
        changed["services"][0]["items"][1]["id"] = changed["services"][0]["items"][0]["id"]
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "services.json"
            path.write_text(json.dumps(changed), encoding="utf-8")
            with mock.patch.object(build, "SERVICES", path):
                with self.assertRaisesRegex(SystemExit, "повторный id"):
                    build.load_services()

    def test_reordering_actions_keeps_ids_attached_to_text(self):
        service = copy.deepcopy(self.data["services"][0])
        reordered = copy.deepcopy(service)
        reordered["items"].reverse()

        def render(value):
            md = build.checklist_md(value)
            body = build.render_checkbox_ids(build.transform(build.pandoc(md)))
            ids = re.findall(r'data-check-id="([^"]+)"', body)
            labels = [build.strip_tags(value) for value in re.findall(r"<label>(.*?)</label>", body, re.S)]
            return ids, dict(zip(ids, labels))

        original_ids, original = render(service)
        reversed_ids, after = render(reordered)
        self.assertEqual(original, after)
        self.assertEqual(original_ids[-1], reversed_ids[0])
        self.assertNotEqual(original_ids[0], reversed_ids[0])

    def test_full_text_search_and_section_deep_link(self):
        late_token = "уникальный-поздний-маркер"
        body = "<p>" + ("длинный текст " * 230) + "</p>"
        body += '<h2 id="pozdnij-razdel">Поздний раздел</h2><p>' + late_token + "</p>"
        records = build.search_records("long", "Длинная статья", "Практика", body)
        self.assertGreater(len(records[0]["x"]), 2000)
        self.assertIn(late_token, records[0]["x"])
        self.assertEqual("long.html#pozdnij-razdel", records[1]["u"])
        self.assertEqual("Поздний раздел", records[1]["t"])
        self.assertIn(late_token, records[1]["x"])

    def test_meta_description_uses_complete_editorial_text(self):
        lead = "Это полное редакционное описание. " * 10
        md = "> " + lead + "\n\n## Дальше\n\nТекст."
        self.assertEqual(build.plain(lead), build.page_description(md))
        self.assertGreater(len(build.page_description(md)), 180)
        self.assertEqual("Защита личных данных и мессенджеров: практические чек-листы.",
                         build.page_description("## Без лида"))

    def test_verified_history_covers_services_only_where_used(self):
        verify = checked_module("check_verified")
        self.assertEqual(["site/content/about.md"], verify.source_paths("about"))
        self.assertEqual(["site/content/whatsapp.md", "site/data/services.json"],
                         verify.source_paths("whatsapp"))

    def test_asset_cache_version_is_deterministic(self):
        first = build.cache_version()
        second = build.cache_version()
        self.assertEqual(first, second)
        self.assertRegex(first, r"^[0-9a-f]{12}$")


@unittest.skipUnless(shutil.which("node"), "Node.js is needed for focused JS regressions")
class ChecklistJavaScriptTests(unittest.TestCase):
    def test_legacy_migration_and_reorder_use_actual_browser_script(self):
        source = (ROOT / "site" / "assets" / "app.js").read_text(encoding="utf-8")
        start = source.index("  /* ---------- чек-листы ---------- */")
        end = source.index("  /* ---------- поиск ---------- */")
        script = source[start:end]
        harness = r"""
const vm = require('vm');
const assert = require('assert');
const fs = require('fs');
const script = fs.readFileSync(0, 'utf8');
function run(ids, storage) {
  const boxes = ids.map(id => {
    const li = { classList: { toggle() {} } };
    return {
      dataset: {checkId: id}, checked: false, disabled: true, listeners: {},
      addEventListener(type, fn) { this.listeners[type] = fn; },
      closest() { return li; }
    };
  });
  const counter = {textContent: ''};
  const reset = {addEventListener() {}};
  const summary = {
    className: '', innerHTML: '', hidden: true,
    querySelector(selector) { return selector === 'b' ? counter : reset; }
  };
  const document = {
    querySelectorAll() { return boxes; },
    createElement() { return summary; },
    body: {appendChild() {}}
  };
  const localStorage = {
    getItem(key) { return Object.prototype.hasOwnProperty.call(storage, key) ? storage[key] : null; },
    setItem(key, value) { storage[key] = String(value); },
    removeItem(key) { delete storage[key]; }
  };
  vm.runInNewContext(script, {document, localStorage, location: {pathname: '/whatsapp.html'}});
  return {boxes, storage};
}
let storage = {'checks:/whatsapp.html': JSON.stringify({0: 1, 2: 1})};
let first = run(['alpha', 'beta', 'gamma'], storage);
assert.deepStrictEqual(first.boxes.map(box => box.checked), [true, false, true]);
assert.strictEqual(storage['checks:/whatsapp.html'], undefined);
const value = JSON.parse(storage['checks-v2:/whatsapp.html']);
assert.strictEqual(value.v, 1);
assert.strictEqual(value.checks.alpha, true);
assert.strictEqual(value.checks.gamma, true);
assert.strictEqual(value.checks.beta, undefined);
let second = run(['gamma', 'beta', 'alpha'], storage);
assert.deepStrictEqual(second.boxes.map(box => box.checked), [true, false, true]);
console.log('checkbox migration and reorder: ok');
"""
        result = subprocess.run(["node", "-e", harness], input=script, text=True,
                                capture_output=True, check=False)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("checkbox migration and reorder: ok", result.stdout)

    def test_javascript_parses(self):
        subprocess.run(["node", "--check", str(ROOT / "site" / "assets" / "app.js")],
                       check=True, capture_output=True, text=True)


class GeneratedSiteTests(unittest.TestCase):
    def test_every_rendered_checkbox_has_an_id(self):
        count = 0
        for slug, _, _ in build.PAGES:
            page = DOCS / f"{slug}.html"
            boxes = re.findall(r"<input\b[^>]*type=\"checkbox\"[^>]*>",
                               page.read_text(encoding="utf-8"))
            seen = set()
            for box in boxes:
                self.assertIn("data-check-id=", box, page.name)
                self.assertRegex(box, r'\bid="check-[a-z0-9-]+"')
                action_id = re.search(r'data-check-id="([^"]+)"', box).group(1)
                self.assertNotIn(action_id, seen, page.name)
                seen.add(action_id)
                count += 1
        self.assertGreaterEqual(count, 156)

    def test_styleguide_is_direct_only_and_search_excludes_it(self):
        self.assertTrue((DOCS / "styleguide.html").exists())
        for slug, _, _ in build.PAGES:
            page = DOCS / f"{slug}.html"
            source = page.read_text(encoding="utf-8")
            nav = re.search(r'<nav aria-label="Разделы">(.*?)</nav>', source, re.S)
            self.assertIsNotNone(nav, page.name)
            self.assertNotIn('href="styleguide.html"', nav.group(1), page.name)
            pager = re.search(r'<nav class="pager".*?>(.*?)</nav>', source, re.S)
            self.assertIsNotNone(pager, page.name)
            self.assertNotIn('href="styleguide.html"', pager.group(1), page.name)
        self.assertFalse(any(item["u"].startswith("styleguide.html") for item in generated_index()))

    def test_generated_search_urls_and_sections_are_real(self):
        records = generated_index()
        deep_links = [item for item in records if "#" in item["u"]]
        self.assertGreater(len(deep_links), 250)
        for item in deep_links:
            path, fragment = item["u"].split("#", 1)
            self.assertIn(f'id="{fragment}"', (DOCS / path).read_text(encoding="utf-8"), item["u"])

    def test_controls_use_groups_and_named_toggle_buttons(self):
        source = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
        self.assertNotIn('role="radiogroup"', source)
        self.assertNotIn('role="listbox"', source)
        self.assertNotIn("Версия 0.4", source)
        for theme, name in (("01", "Кабинет"), ("02", "Журнал"), ("03", "Ночь"),
                            ("04", "Эксперимент"), ("05", "Хай-тек"), ("06", "Андеграунд")):
            self.assertIn(f'data-theme-btn="{theme}"', source)
            self.assertIn(f'aria-label="Тема {theme} — {name}"', source)

    def test_internal_links_and_fragment_targets(self):
        checked, errors = internal_link_errors()
        self.assertGreater(checked, 0)
        self.assertEqual([], errors, "\n".join(errors))


if __name__ == "__main__":
    if "--links-only" in sys.argv:
        count, failures = internal_link_errors()
        print(f"internal links checked: {count}; failures: {len(failures)}")
        for failure in failures:
            print(" -", failure)
        raise SystemExit(bool(failures))
    unittest.main()
