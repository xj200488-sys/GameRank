#!/usr/bin/env python3
"""Chromium interaction checks for GameRank's CN/US responsive dashboard."""
import asyncio, json
from pathlib import Path
from playwright.async_api import async_playwright

URL = "https://xj200488-sys.github.io/GameRank/"
ROOT = Path(__file__).resolve().parents[1]


async def wait_first_game(page, expected):
    await page.wait_for_function(
        "(n)=>document.querySelector('.game .name')?.textContent?.trim()===n",
        arg=expected,
        timeout=30000,
    )


async def main():
    errors = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
        page.on("pageerror",lambda error:errors.append(str(error)))
        response = await page.goto(URL,wait_until="networkidle",timeout=60000)
        assert response and response.status==200

        cn = json.loads((ROOT/"data"/"latest.json").read_text(encoding="utf-8"))
        us = json.loads((ROOT/"data"/"latest-us.json").read_text(encoding="utf-8"))
        await page.locator(".game").first.wait_for(timeout=20000)
        first_free = cn["free"][0]["name"]
        assert (await page.locator(".game .name").first.inner_text()).strip()==first_free
        assert await page.locator(".game").count()==30
        assert await page.locator(".game .micro").count()==30
        await page.locator("#genreTags button[data-tag]:not([data-tag='全部'])").first.click()
        assert await page.locator(".game").count()>0
        await page.locator("#genreTags button[data-tag='全部']").click()
        await page.locator(".game").first.click()
        await page.locator(".game .detail").first.wait_for(timeout=5000)
        await page.locator("#more").click()
        assert await page.locator(".game").count()>30

        await page.locator(".switch button[data-kind='paid']").click()
        expected_paid = cn["paid"][0]["name"]
        await wait_first_game(page, expected_paid)
        assert await page.locator(".game").count()==30
        await page.locator(".switch button[data-kind='free']").click()
        await wait_first_game(page, first_free)

        await page.locator(".marketswitch button[data-market='us']").click()
        await wait_first_game(page, us["free"][0]["name"])
        assert "UNITED STATES" in await page.locator("#marketEyebrow").inner_text()
        await page.locator(".switch button[data-kind='paid']").click()
        await wait_first_game(page, us["paid"][0]["name"])
        await page.locator(".marketswitch button[data-market='cn']").click()
        await page.locator(".switch button[data-kind='free']").click()
        await wait_first_game(page, first_free)
        assert "CHINA" in await page.locator("#marketEyebrow").inner_text()

        width = await page.evaluate("({inner:innerWidth,scroll:document.documentElement.scrollWidth})")
        assert width["scroll"]<=width["inner"],f"Mobile overflow: {width}"
        assert not errors,f"Browser errors: {errors}"
        print({"http":response.status,"cn_free_first":first_free,"cn_paid_first":expected_paid,
               "us_free_first":us["free"][0]["name"],"us_paid_first":us["paid"][0]["name"],
               "category_filter":"PASS","detail_chart":"PASS","load_more":"PASS",
               "market_switch":"PASS","market_kind_switch":"PASS","micro_sparklines":"PASS",
               "mobile_width":width,"javascript_errors":errors,"result":"PASS"})
        await browser.close()


if __name__=="__main__":
    asyncio.run(main())
