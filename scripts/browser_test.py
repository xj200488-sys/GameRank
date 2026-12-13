#!/usr/bin/env python3
"""Playwright smoke test for the WeChat mini-game Top 10 homepage."""
import asyncio
import socket
import subprocess
import sys
import time
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
PORT = 8765


async def main():
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    try:
        for _ in range(50):
            try:
                with socket.create_connection(("127.0.0.1", PORT), timeout=.2):
                    break
            except OSError:
                time.sleep(.1)
        else:
            raise RuntimeError("Local preview server did not start")

        errors = []
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            page.on("pageerror", lambda error: errors.append(str(error)))
            response = await page.goto(f"http://127.0.0.1:{PORT}/", wait_until="domcontentloaded")
            assert response and response.status == 200
            await page.locator("#ranking .empty").wait_for(timeout=10000)
            assert "暂无已验证" in await page.locator("#ranking").inner_text()
            assert await page.locator(".tab").count() == 2
            assert await page.locator("#datePicker").count() == 1

            await page.locator('[data-chart="most_played"]').click()
            assert await page.locator("#chartTitle").inner_text() == "畅玩榜"
            assert await page.locator('[data-chart="most_played"]').get_attribute("aria-selected") == "true"
            await page.locator('[data-chart="bestseller"]').click()
            assert await page.locator("#chartTitle").inner_text() == "畅销榜"

            await page.locator("#datePicker").fill("2026-12-12")
            await page.locator("#datePicker").dispatch_event("change")
            await page.locator("#ranking .empty").wait_for(timeout=5000)

            width = await page.evaluate("({inner: innerWidth, scroll: document.documentElement.scrollWidth})")
            assert width["scroll"] <= width["inner"], f"Mobile horizontal overflow: {width}"
            navigation = await page.evaluate("performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd || 0")
            assert navigation < 8000, f"DOM content loaded too slowly: {navigation}ms"
            assert not errors, f"JavaScript errors: {errors}"
            await page.set_viewport_size({"width": 1280, "height": 900})
            desktop = await page.evaluate("({inner: innerWidth, scroll: document.documentElement.scrollWidth})")
            assert desktop["scroll"] <= desktop["inner"], f"Desktop horizontal overflow: {desktop}"
            print({
                "http": response.status, "chart_switching": "PASS",
                "missing_data_state": "PASS", "date_selection": "PASS",
                "mobile_width": width, "desktop_width": desktop,
                "dom_content_loaded_ms": round(navigation, 1),
                "javascript_errors": errors, "result": "PASS"
            })
            await browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)


if __name__ == "__main__":
    asyncio.run(main())
