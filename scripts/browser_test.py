#!/usr/bin/env python3
"""Real Chromium smoke tests for the published GameRank mobile layout."""
import asyncio
from playwright.async_api import async_playwright

URL = "https://xj200488-sys.github.io/GameRank/"

async def main():
    errors = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page.on("pageerror", lambda error: errors.append(str(error)))
        response = await page.goto(URL, wait_until="networkidle", timeout=60000)
        assert response and response.status == 200, f"Homepage HTTP status: {response.status if response else 'none'}"
        await page.locator(".game").first.wait_for(timeout=20000)
        free_count = await page.locator(".game").count()
        assert free_count == 100, f"Expected 100 free games, got {free_count}"
        free_first = (await page.locator(".game-name").first.inner_text()).strip()
        assert free_first, "Free chart first game has no name"
        await page.locator("#paidTab").click()
        await page.wait_for_function("document.querySelector('#paidTab').getAttribute('aria-selected') === 'true'")
        await page.wait_for_function("document.querySelector('.game-name')?.textContent?.trim().length > 0")
        paid_count = await page.locator(".game").count()
        assert paid_count == 100, f"Expected 100 paid games, got {paid_count}"
        paid_first = (await page.locator(".game-name").first.inner_text()).strip()
        assert paid_first, "Paid chart first game has no name"
        await page.locator("#freeTab").click()
        await page.wait_for_function("document.querySelector('#freeTab').getAttribute('aria-selected') === 'true'")
        assert await page.locator(".game").count() == 100, "Switching back to free chart failed"
        app_links = await page.locator(".game-info a[href^='https://apps.apple.com/']").count()
        assert app_links > 0, "No App Store links rendered"
        images = await page.locator(".game img.art").count()
        loaded_images = await page.locator(".game img.art").evaluate_all("(imgs) => imgs.filter(i => i.complete && i.naturalWidth > 0).length")
        width = await page.evaluate("({inner: innerWidth, scroll: document.documentElement.scrollWidth})")
        assert width["scroll"] <= width["inner"], f"Horizontal overflow on mobile: {width}"
        transition = await page.locator(".list").evaluate("(e) => getComputedStyle(e).transitionDuration")
        assert transition != "0s", "List transition is disabled"
        assert not errors, f"Browser JavaScript errors: {errors}"
        print({
            "http": response.status,
            "free_games": free_count,
            "paid_games": paid_count,
            "free_first": free_first,
            "paid_first": paid_first,
            "app_store_links": app_links,
            "artwork_loaded": f"{loaded_images}/{images}",
            "mobile_width": width,
            "transition_duration": transition,
            "javascript_errors": errors,
            "result": "PASS"
        })
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
