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
        async with async_playwright() as p:
            browser=await p.chromium.launch()
            page=await browser.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
            page.on("pageerror",lambda e:errors.append(str(e)))
            response=await page.goto(f"http://127.0.0.1:{PORT}/",wait_until="domcontentloaded")
            assert response and response.status==200
            await page.locator("#ranking .game").first.wait_for(timeout=15000)
            assert (await page.locator("#ranking .game .name").first.inner_text()).strip()==steam["games"][0]["name"]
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
            await page.locator("#insightTab").click()
            assert "数据口径" in await page.locator("#modalBody").inner_text()
            await page.locator("#close").click()
            width=await page.evaluate("({inner:innerWidth,scroll:document.documentElement.scrollWidth})")
            assert width["scroll"]<=width["inner"],f"Mobile horizontal overflow: {width}"
            assert not errors,f"JavaScript errors: {errors}"
            print({"http":response.status,"steam_top":steam["games"][0]["name"],"roblox_top":roblox["games"][0]["name"],
                   "steam_rows":100,"roblox_rows":len(roblox["games"]),"detail":"PASS","load_more":"PASS",
                   "platform_switch":"PASS","search":"PASS","modal":"PASS","mobile_width":width,
                   "javascript_errors":errors,"result":"PASS"})
            await browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)
if __name__=="__main__":asyncio.run(main())
