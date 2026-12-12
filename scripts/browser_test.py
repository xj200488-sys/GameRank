#!/usr/bin/env python3
"""Chromium interaction checks for GameRank's responsive category dashboard."""
import asyncio, json
from pathlib import Path
from playwright.async_api import async_playwright

URL = "https://xj200488-sys.github.io/GameRank/"
ROOT = Path(__file__).resolve().parents[1]

async def main():
    errors=[]
    async with async_playwright() as p:
        browser=await p.chromium.launch()
        page=await browser.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
        page.on("pageerror",lambda error:errors.append(str(error)))
        response=await page.goto(URL,wait_until="networkidle",timeout=60000)
        assert response and response.status==200
        charts=json.loads((ROOT/"data"/"latest.json").read_text(encoding="utf-8"))
        await page.locator(".game").first.wait_for(timeout=20000)
        first_free=charts["free"][0]["name"]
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
        expected_paid=charts["paid"][0]["name"]
        await page.wait_for_function("(n)=>document.querySelector('.game .name')?.textContent?.trim()===n",arg=expected_paid)
        assert await page.locator(".game").count()==30
        await page.locator(".switch button[data-kind='free']").click()
        await page.wait_for_function("(n)=>document.querySelector('.game .name')?.textContent?.trim()===n",arg=first_free)
        width=await page.evaluate("({inner:innerWidth,scroll:document.documentElement.scrollWidth})")
        assert width["scroll"]<=width["inner"],f"Mobile overflow: {width}"
        assert not errors,f"Browser errors: {errors}"
        print({"http":response.status,"free_first":first_free,"paid_first":expected_paid,
               "category_filter":"PASS","detail_chart":"PASS","load_more":"PASS",
               "micro_sparklines":"PASS","mobile_width":width,"javascript_errors":errors,"result":"PASS"})
        await browser.close()

if __name__=="__main__": asyncio.run(main())
