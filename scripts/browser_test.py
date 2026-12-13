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
            await page.locator("#view-ranking").wait_for(state="visible", timeout=5000)
            await page.locator("#ranking .game").first.wait_for(timeout=15000)
            assert (await page.locator("#ranking .game .name").first.inner_text()).strip() == us["free"][0]["name"]
            assert await page.locator("#metrics .metric").count() == 0
            assert await page.locator("header.top").count() == 0
            assert await page.locator(".boards").count() == 0
            hero_style = await page.locator(".hero").evaluate("(el) => ({background: getComputedStyle(el).backgroundImage, color: getComputedStyle(el).color})")
            assert hero_style["background"].startswith("linear-gradient")
            assert hero_style["color"] != "rgb(0, 0, 0)"
            assert await page.locator("#dateStrip .date-chip").count() >= 1
            strip = page.locator("#dateStrip")
            strip_dimensions = await strip.evaluate("(el) => ({client: el.clientWidth, scroll: el.scrollWidth, overflow: getComputedStyle(el).overflowX})")
            assert strip_dimensions["overflow"] == "auto" and strip_dimensions["scroll"] > strip_dimensions["client"]
            assert await page.locator("#ranking .game").count() == 10
            assert await page.locator("#more").count() == 0

            await page.locator("#ranking .game").first.click()
            await page.locator("#ranking .detail").wait_for(timeout=3000)
            assert "近七日排名波动" in await page.locator("#ranking .detail").inner_text()
            first_row = page.locator("#ranking .game").first
            assert await first_row.get_attribute("role") == "button"
            assert await first_row.get_attribute("aria-expanded") == "true"
            second_row = page.locator("#ranking .game").nth(1)
            await second_row.focus()
            await page.keyboard.press("Enter")
            assert await second_row.get_attribute("aria-expanded") == "true"
            await second_row.focus()
            await page.keyboard.press("Space")
            await page.wait_for_function(
                "() => document.querySelectorAll('#ranking .game')[1]?.getAttribute('aria-expanded') === 'false'",
                timeout=3000
            )
            if await page.locator("#ranking .game img").count():
                await page.locator("#ranking .game img").first.evaluate("(img) => img.onerror()")
                assert await page.locator("#ranking .game .cover-fallback").count() >= 1

            async with page.expect_download() as download_info:
                await page.locator("#exportCsv").click()
            download = await download_info.value
            assert "us-ios-free" in download.suggested_filename
            assert us["date"] in download.suggested_filename

            assert await page.locator("#topPodium").is_visible()
            assert await page.locator("#topPodium .podium-card").count() == 3
            assert "冠军" in await page.locator("#topPodium").inner_text()
            assert await page.locator("#topPodium .podium-1").count() == 1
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
            await page.wait_for_function(
                "() => { const el = document.querySelector('#sourceInfo'); return !!el && el.innerText.trim().includes('来源'); }",
                timeout=5000
            )
            source_info = await page.locator("#sourceInfo").inner_text()
            assert source_info.strip() and "来源" in source_info
            assert "不是 Apple 实时 RSS 数据" in source_info
            assert "项目提供的历史排名清单" in source_info
            assert "非日期专属核验页" in source_info
            assert await page.locator("#historyAnalysis").count() == 0
            await page.locator('[data-chart="free"]').click()
            await page.wait_for_function(
                "() => document.querySelector('#sourceInfo strong')?.textContent?.includes('Top Free')",
                timeout=5000
            )
            free_source_info = await page.locator("#sourceInfo").inner_text()
            assert "AppWinners" in free_source_info
            await page.locator("#search").fill(target["free"][0]["name"])
            assert await page.locator("#ranking .game").count() == 1
            await page.locator("#search").fill("")
            # Three essential views: ranking, daily movement, and seven-day trend.
            assert await page.locator(".product-tab").count() == 3
            await page.locator('[data-product-view="movement"]').click()
            assert await page.locator("#view-movement").is_visible()
            assert await page.locator(".highlight-panel").is_visible()
            assert await page.locator("#spotlights .spotlight-card").count() == 4
            assert "稳定游戏" in await page.locator("#spotlights").inner_text()
            spotlight_rows = page.locator("#spotlights .spotlight-full-row")
            assert await page.locator("#spotlights .spotlight-card").count() == 4
            assert await spotlight_rows.count() == 10, "All ten games must appear in exactly one movement category"
            assert await page.locator("#spotlights .spotlight-full-row .spotlight-cover").count() == 10
            await page.locator('[data-product-view="trend"]').click()
            assert await page.locator("#view-trend").is_visible()
            assert await page.locator("#advancedAnalytics").is_visible()
            assert await page.locator("#trendGame option").count() >= 2
            assert await page.locator("#sevenDayChart svg").count() == 1
            assert await page.locator("#trendSummary .trend-summary-item").count() == 4
            await page.locator("#trendGame").select_option(value=us["free"][0]["id"])
            assert us["free"][0]["name"] in await page.locator("#trendDescription").inner_text()
            assert await page.locator("#trendGameIdentity .trend-cover").count() == 1
            assert us["free"][0]["name"] in await page.locator("#trendGameIdentity").inner_text()
            assert await page.locator("#sevenDayChart .trend-point").count() >= 1
            assert await page.locator("#sevenDayChart .trend-states").count() == 0
            await page.locator("#sevenDayChart .trend-point").first.click()
            assert "第" in await page.locator("#trendPointTooltip").inner_text()
            assert await page.locator("#marketRadar").count() == 0
            assert await page.locator("#competitorCompare").count() == 0
            await page.locator('[data-product-view="ranking"]').click()
            assert await page.locator("#view-ranking").is_visible()
            assert await page.locator("#rankingPanel").is_visible()
            await page.locator("#refreshData").click()
            await page.locator("#refreshData").wait_for(state="visible")
            await page.wait_for_function(
                "() => document.querySelector('#refreshData')?.textContent?.trim() === '重新载入数据'",
                timeout=15000
            )

            width = await page.evaluate(
                "({inner: innerWidth, scroll: document.documentElement.scrollWidth})"
            )
            assert width["scroll"] <= width["inner"], f"Mobile horizontal overflow: {width}"
            await page.set_viewport_size({"width": 1024, "height": 900})
            desktop_width = await page.evaluate(
                "({inner: innerWidth, scroll: document.documentElement.scrollWidth})"
            )
            assert desktop_width["scroll"] <= desktop_width["inner"], f"Desktop horizontal overflow: {desktop_width}"
            assert await page.locator(".highlight-panel .spotlight-card").count() == 4
            await page.set_viewport_size({"width": 390, "height": 844})
            await page.set_viewport_size({"width": 320, "height": 740})
            narrow_width = await page.evaluate(
                "({inner: innerWidth, scroll: document.documentElement.scrollWidth})"
            )
            if narrow_width["scroll"] > narrow_width["inner"]:
                offenders = await page.evaluate("""() => [...document.querySelectorAll('body *')].map(el => {
                    const r = el.getBoundingClientRect();
                    return {el, tag: el.tagName, id: el.id, className: String(el.className || '').slice(0,100),
                            left: Math.round(r.left), right: Math.round(r.right),
                            width: Math.round(r.width), scrollWidth: el.scrollWidth,
                            text: (el.innerText || '').slice(0,70)};
                }).filter(x => (x.right > innerWidth + 1 || x.left < -1) && !document.querySelector('#dateStrip')?.contains(x.el))
                  .sort((a,b) => b.right - a.right).slice(0,20).map(({el,...x})=>x)""")
                strip_debug = await page.evaluate("""() => {
                    const el = document.querySelector('#dateStrip');
                    const shell = el?.parentElement;
                    const info = x => x && ({rect: (() => { const r=x.getBoundingClientRect(); return {left:r.left,right:r.right,width:r.width}; })(),
                        clientWidth:x.clientWidth,scrollWidth:x.scrollWidth,overflowX:getComputedStyle(x).overflowX,
                        flex:getComputedStyle(x).flex,minWidth:getComputedStyle(x).minWidth});
                    return {html:info(document.documentElement),body:info(document.body),shell:info(shell),strip:info(el),scrollX};
                }""")
                raise AssertionError(f"Narrow mobile horizontal overflow: {narrow_width}; offenders={offenders}; strip={strip_debug}")
            await page.set_viewport_size({"width": 390, "height": 844})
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
                "mobile_width": width, "narrow_mobile_width": narrow_width, "keyboard_accessibility": "PASS", "artwork_fallback": "PASS", "dom_content_loaded_ms": round(navigation, 1),
                "javascript_errors": errors, "result": "PASS"
            })
            await browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)


if __name__ == "__main__":
    asyncio.run(main())
