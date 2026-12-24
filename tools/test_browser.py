#!/usr/bin/env python3
"""Opt-in real Chromium smoke test for mobile/search/storage. No external URLs.

Prerequisites: chromium and the Python ``websockets`` package. Build first. The
script serves a temporary docs copy on loopback and drives Chromium over CDP.
"""
import asyncio
import functools
import http.server
import json
import pathlib
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def json_request(url, method="GET"):
    with urllib.request.urlopen(urllib.request.Request(url, method=method), timeout=2) as response:
        return json.load(response)


class CDP:
    def __init__(self, ws):
        self.ws = ws
        self.next_id = 0

    async def call(self, method, params=None):
        self.next_id += 1
        ident = self.next_id
        await self.ws.send(json.dumps({"id": ident, "method": method, "params": params or {}}))
        while True:
            message = json.loads(await self.ws.recv())
            if message.get("id") == ident:
                if "error" in message:
                    raise AssertionError(f"{method}: {message['error']}")
                return message.get("result", {})

    async def js(self, expression):
        reply = await self.call("Runtime.evaluate", {
            "expression": expression, "returnByValue": True, "awaitPromise": True,
        })
        if reply.get("exceptionDetails"):
            raise AssertionError(reply["exceptionDetails"].get("text", "JS failure"))
        return reply["result"].get("value")

    async def wait(self, expression, label):
        for _ in range(200):
            if await self.js(expression):
                return
            await asyncio.sleep(0.05)
        raise AssertionError("timeout: " + label)

    async def key(self, key, code, vk):
        for event in ("keyDown", "keyUp"):
            await self.call("Input.dispatchKeyEvent", {
                "type": event, "key": key, "code": code, "windowsVirtualKeyCode": vk,
            })


async def exercise(cdp, copied_docs, base):
    await cdp.call("Page.enable")
    await cdp.call("Emulation.setDeviceMetricsOverride", {
        "width": 390, "height": 800, "deviceScaleFactor": 1, "mobile": True,
    })
    await cdp.call("Page.navigate", {"url": base + "/whatsapp.html"})
    await cdp.wait("document.readyState === 'complete' && !!window.SEARCH_INDEX", "initial load")
    assert await cdp.js("sidebar.inert && sidebar.getAttribute('aria-hidden') === 'true' && getComputedStyle(sidebar).visibility === 'hidden'")

    await cdp.js("menuBtn.click()")
    await cdp.wait("!sidebar.inert && sidebar.classList.contains('open')", "drawer opens")
    assert await cdp.js("sidebar.getAttribute('aria-hidden') === null && menuBtn.getAttribute('aria-expanded') === 'true' && sidebar.contains(document.activeElement)")
    await cdp.key("Escape", "Escape", 27)
    await cdp.wait("sidebar.inert && !sidebar.classList.contains('open')", "drawer Escape")
    assert await cdp.js("document.activeElement === menuBtn && sidebar.getAttribute('aria-hidden') === 'true'")

    await cdp.js("menuBtn.click()")
    await cdp.call("Emulation.setDeviceMetricsOverride", {
        "width": 1100, "height": 800, "deviceScaleFactor": 1, "mobile": False,
    })
    await cdp.wait("!sidebar.inert && !sidebar.classList.contains('open')", "desktop resize")
    assert await cdp.js("sidebar.getAttribute('aria-hidden') === null && document.body.style.overflow === ''")
    await cdp.call("Emulation.setDeviceMetricsOverride", {
        "width": 390, "height": 800, "deviceScaleFactor": 1, "mobile": True,
    })
    await cdp.wait("sidebar.inert && sidebar.getAttribute('aria-hidden') === 'true'", "mobile resize")
    print("mobile drawer, Escape, focus and resize: ok")

    await cdp.js("localStorage.removeItem('checks-v2:' + location.pathname); localStorage.setItem('checks:' + location.pathname, JSON.stringify({0: 1})); true")
    await cdp.call("Page.reload", {"ignoreCache": True})
    await cdp.wait("document.readyState === 'complete' && document.querySelectorAll('[data-check-id]').length > 0", "legacy load")
    original = await cdp.js("(() => {const b=[...document.querySelectorAll('[data-check-id]')].slice(0,2); return {ids:b.map(x=>x.dataset.checkId), checked:b.map(x=>x.checked)};})()")
    assert original["checked"] == [True, False], original
    migrated = await cdp.js("JSON.parse(localStorage.getItem('checks-v2:' + location.pathname))")
    assert migrated["v"] == 1 and migrated["checks"][original["ids"][0]] is True
    assert await cdp.js("localStorage.getItem('checks:' + location.pathname) === null")

    path = copied_docs / "whatsapp.html"
    source = path.read_text(encoding="utf-8")
    start = source.index('<ul class="task-list">')
    end = source.index("</ul>", start) + len("</ul>")
    block = source[start:end]
    rows = re.findall(r"<li>.*?</li>", block, re.S)
    swapped = block.replace(rows[0] + "\n" + rows[1], rows[1] + "\n" + rows[0], 1)
    assert swapped != block
    path.write_text(source[:start] + swapped + source[end:], encoding="utf-8")
    await cdp.call("Page.reload", {"ignoreCache": True})
    await cdp.wait("document.readyState === 'complete' && document.querySelectorAll('[data-check-id]').length > 0", "reordered load")
    after = await cdp.js("(() => {const b=[...document.querySelectorAll('[data-check-id]')].slice(0,2); return {ids:b.map(x=>x.dataset.checkId), checked:b.map(x=>x.checked)};})()")
    assert after["ids"] == list(reversed(original["ids"])), after
    assert after["checked"] == [False, True], after
    print("real localStorage migration and DOM reorder: ok")

    await cdp.call("Page.navigate", {"url": base + "/windows.html"})
    await cdp.wait("document.readyState === 'complete' && !!window.SEARCH_INDEX", "search page")
    query = await cdp.js("(() => {const r=SEARCH_INDEX.filter(x=>x.kind==='section'&&x.u.startsWith('windows.html#')).at(-1); const w=r.x.split(/\\s+/); window.expectedSearchUrl=r.u; const q=w.slice(-14).join(' '); searchBtn.focus(); searchBtn.click(); searchInput.value=q; searchInput.dispatchEvent(new Event('input',{bubbles:true})); return {url:r.u,q};})()")
    assert query["q"]
    assert await cdp.js("[...searchResults.querySelectorAll('a')].some(a=>a.getAttribute('href')===window.expectedSearchUrl)")
    assert await cdp.js("document.activeElement === searchInput && document.querySelector('.shell').inert")
    assert await cdp.js("!searchInput.hasAttribute('role') && searchResults.getAttribute('role') !== 'listbox'")
    await cdp.key("ArrowDown", "ArrowDown", 40)
    assert await cdp.js("document.activeElement === searchResults.querySelector('a')")
    await cdp.key("Escape", "Escape", 27)
    assert await cdp.js("searchModal.hidden && document.activeElement === searchBtn && !document.querySelector('.shell').inert")
    await cdp.js("searchBtn.click(); searchInput.value=" + json.dumps(query["q"]) + "; searchInput.dispatchEvent(new Event('input',{bubbles:true})); [...searchResults.querySelectorAll('a')].find(a=>a.getAttribute('href')===expectedSearchUrl).focus(); true")
    await cdp.key("Enter", "Enter", 13)
    await cdp.wait("location.hash.length > 1 && searchModal.hidden", "deep-link keyboard activation")
    print("late-section search, focus keys, Escape and deep link: ok")


async def run():
    import websockets
    with tempfile.TemporaryDirectory() as tmp:
        copied = pathlib.Path(tmp) / "docs"
        shutil.copytree(ROOT / "docs", copied)
        handler = functools.partial(QuietHandler, directory=str(copied))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        port = free_port()
        browser = subprocess.Popen([
            "chromium", "--headless", "--no-sandbox", "--disable-gpu",
            "--remote-allow-origins=*", f"--remote-debugging-port={port}",
            f"--user-data-dir={pathlib.Path(tmp) / 'chrome-profile'}", "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            version = None
            for _ in range(100):
                try:
                    version = json_request(f"http://127.0.0.1:{port}/json/version")
                    break
                except (OSError, ValueError):
                    await asyncio.sleep(0.05)
            if version is None:
                raise AssertionError("Chromium CDP did not start")
            target = json_request(f"http://127.0.0.1:{port}/json/new?about:blank", "PUT")
            async with websockets.connect(target["webSocketDebuggerUrl"], max_size=None) as ws:
                base = f"http://127.0.0.1:{server.server_port}"
                await asyncio.wait_for(exercise(CDP(ws), copied, base), timeout=60)
            print("Chromium headless smoke: ok; no external URLs requested")
        finally:
            browser.terminate()
            browser.wait(timeout=10)
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    if not shutil.which("chromium"):
        raise SystemExit("chromium not found")
    asyncio.run(run())
