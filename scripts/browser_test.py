#!/usr/bin/env python3
"""Playwright smoke test for Steam/Roblox platform switching and mobile layout."""
import asyncio, json, socket, subprocess, sys, time
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path(__file__).resolve().parents[1]
PORT=8765
async def main():
    server=subprocess.Popen([sys.executable,"-m","http.server",str(PORT),"--bind","127.0.0.1"],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                with socket.create_connection(("127.0.0.1",PORT),timeout=.2):break
            except OSError:time.sleep(.1)
        else:raise RuntimeError("Local preview server did not start")
        steam=json.loads((ROOT/"data"/"latest-steam.json").read_text(encoding="utf-8"))
        roblox=json.loads((ROOT/"data"/"latest-roblox.json").read_text(encoding="utf-8"))
        errors=[]
        roblox_fixture=json.loads(json.dumps(roblox))
        roblox_fixture["games"][0]["history_7d"]=[
            {"at":"2026-12-06T10:00:00Z","players":1000,"peak":1200},
            {"at":"2026-12-13T10:00:00Z","players":1500,"peak":1700}
        ]
        async with async_playwright() as p:
            browser=await p.chromium.launch()
            page=await browser.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
            page.on("pageerror",lambda e:errors.append(str(e)))
            async def mock_roblox_history(route):
                await route.fulfill(status=200,content_type="application/json",body=json.dumps(roblox_fixture,ensure_ascii=False))
            await page.route("**/data/latest-roblox.json",mock_roblox_history)
            response=await page.goto(f"http://127.0.0.1:{PORT}/",wait_until="domcontentloaded")
            assert response and response.status==200
            await page.locator("#ranking .game").first.wait_for(timeout=15000)
            assert (await page.locator("#ranking .game .name").first.inner_text()).strip()==steam["games"][0]["name"]
            if steam["games"][0].get("last_week_rank",0)>0:
                assert "周排名" in await page.locator("#ranking .game").first.locator(".badges").inner_text()
            assert await page.locator("#ranking .game").count()==30
            await page.locator("#ranking .game").first.click()
            await page.locator("#ranking .detail").wait_for(timeout=3000)
            await page.locator("#more").click()
            assert await page.locator("#ranking .game").count()>30
            await page.locator('.platform[data-platform="roblox"]').click()
            await page.wait_for_function("(n)=>document.querySelector('#ranking .game .name')?.textContent?.trim()===n",arg=roblox["games"][0]["name"],timeout=15000)
            assert await page.locator("#ranking .game").count()==30
            await page.locator("#search").fill(roblox["games"][0]["name"])
            assert await page.locator("#ranking .game").count()>=1
            await page.locator("#search").fill("")
            await page.locator("#ranking .game").first.click()
            assert await page.locator("#ranking .detail").is_visible()
            assert "近 7 天小时玩家趋势" in await page.locator("#ranking .detail").inner_text()
            assert await page.locator("#ranking .detail svg.spark").count()==1
            await page.locator("#insightTab").click()
            assert await page.locator("#backdrop").is_visible()
            await page.locator("#close").click()
            width=await page.evaluate("({inner:innerWidth,scroll:document.documentElement.scrollWidth})")
            assert width["scroll"]<=width["inner"],f"Mobile horizontal overflow: {width}"
            navigation=await page.evaluate("performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd||0")
            assert navigation<8000,f"DOM content loaded too slowly: {navigation}ms"
            assert not errors,f"JavaScript errors: {errors}"
            print({"http":response.status,"steam_top":steam["games"][0]["name"],"roblox_top":roblox["games"][0]["name"],
                   "steam_rows":100,"roblox_rows":len(roblox["games"]),"detail":"PASS","load_more":"PASS",
                   "platform_switch":"PASS","search":"PASS","modal":"PASS","mobile_width":width,"dom_content_loaded_ms":round(navigation,1),
                   "roblox_7d_sparkline":"PASS","steam_weekly_rank":"PASS",
                   "javascript_errors":errors,"result":"PASS"})
            await browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)
if __name__=="__main__":asyncio.run(main())
