#!/usr/bin/env python3
"""Playwright smoke test for the US App Store Top 10 charts and mobile UI."""
import asyncio
import json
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

        us = json.loads((ROOT / "data" / "latest-us.json").read_text(encoding="utf-8"))
        history = json.loads((ROOT / "data" / "history-us.json").read_text(encoding="utf-8"))
        assert len(us["free"]) == 10 and len(us["paid"]) == 10
        errors = []
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page(
                viewport={"width": 390, "height": 844}, device_scale_factor=2,
                accept_downloads=True
            )
            page.on("pageerror", lambda error: errors.append(str(error)))
            response = await page.goto(
                f"http://127.0.0.1:{PORT}/", wait_until="domcontentloaded"
            )
            assert response and response.status == 200
            await page.locator("#ranking .game").first.wait_for(timeout=15000)
            assert (await page.locator("#ranking .game .name").first.inner_text()).strip() == us["free"][0]["name"]
            assert await page.locator("#metrics .metric").count() == 0
            assert await page.locator("header.top").count() == 0
            assert await page.locator(".boards").count() == 0
            assert await page.locator("#dateStrip .date-chip").count() >= 1
            strip = page.locator("#dateStrip")
            strip_dimensions = await strip.evaluate("(el) => ({client: el.clientWidth, scroll: el.scrollWidth, overflow: getComputedStyle(el).overflowX})")
            assert strip_dimensions["overflow"] == "auto" and strip_dimensions["scroll"] >= strip_dimensions["client"]
            assert await page.locator("#ranking .game").count() == 10
            assert await page.locator("#more").count() == 0

            await page.locator("#ranking .game").first.click()
            await page.locator("#ranking .detail").wait_for(timeout=3000)
            assert "历史排名趋势" in await page.locator("#ranking .detail").inner_text()

            async with page.expect_download() as download_info:
                await page.locator("#exportCsv").click()
            download = await download_info.value
            assert "us-ios-free" in download.suggested_filename
            assert us["date"] in download.suggested_filename

            await page.locator("#movementFilter").select_option("all")
            await page.locator('[data-chart="paid"]').click()
            await page.wait_for_function(
                "(n) => document.querySelector('#ranking .game .name')?.textContent?.trim() === n",
                arg=us["paid"][0]["name"], timeout=15000
            )
            # The current assignment scope is US-only; verify historical date and
            # both chart types instead of clicking the retired China market tab.
            target = next((x for x in history if x.get("date") == "2026-12-10"), None)
            assert target and len(target.get("free", [])) >= 10 and len(target.get("paid", [])) >= 10
            await page.locator("#dateStrip [data-date=\"2026-12-10\"]").click()
            await page.wait_for_function(
                "() => document.querySelector('#snapshotLabel')?.textContent?.includes('2026-12-10')",
                timeout=5000
            )
            await page.locator('[data-chart="free"]').click()
            await page.wait_for_function(
                "(n) => document.querySelector('#ranking .game .name')?.textContent?.trim() === n",
                arg=target["free"][0]["name"], timeout=5000
            )
            await page.locator('[data-chart="paid"]').click()
            await page.wait_for_function(
                "(n) => document.querySelector('#ranking .game .name')?.textContent?.trim() === n",
                arg=target["paid"][0]["name"], timeout=5000
            )
            assert await page.locator("#ranking .game").count() == 10
            assert "AppWinners" in await page.locator("#sourceInfo").inner_text()
            assert "不是 Apple 实时 RSS 数据" in await page.locator("#sourceInfo").inner_text()
            assert (await page.locator("#historyAnalysis .insight strong").first.inner_text()).strip() == "7 / 7"
            await page.locator('[data-chart="free"]').click()
            await page.locator("#search").fill(target["free"][0]["name"])
            assert await page.locator("#ranking .game").count() == 1
            await page.locator("#search").fill("")
            await page.locator("#refreshData").click()
            await page.locator("#refreshData").wait_for(state="visible")
            await page.wait_for_function(
                "() => document.querySelector('#refreshData')?.textContent?.trim() === '刷新数据'",
                timeout=15000
            )

            width = await page.evaluate(
                "({inner: innerWidth, scroll: document.documentElement.scrollWidth})"
            )
            assert width["scroll"] <= width["inner"], f"Mobile horizontal overflow: {width}"
            navigation = await page.evaluate(
                "performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd || 0"
            )
            assert navigation < 8000, f"DOM content loaded too slowly: {navigation}ms"
            assert not errors, f"JavaScript errors: {errors}"
            print({
                "http": response.status,
                "us_free_source_rows": len(us["free"]), "us_paid_source_rows": len(us["paid"]),
                "ui_rows": 10,
                "details": "PASS", "CSV_export": "PASS", "chart_switching": "PASS",
                "historical_date_switching": "PASS", "swipeable_date_strip": strip_dimensions, "compact_header_metrics": "PASS", "search": "PASS", "refresh": "PASS",
                "mobile_width": width, "dom_content_loaded_ms": round(navigation, 1),
                "javascript_errors": errors, "result": "PASS"
            })
            await browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)


if __name__ == "__main__":
    asyncio.run(main())
