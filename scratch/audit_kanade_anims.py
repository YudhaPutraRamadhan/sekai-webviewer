import asyncio
import os
from playwright.async_api import async_playwright

ART_DIR = r"C:\Users\Windows\.gemini\antigravity\brain\4d78c374-c8f9-46a6-bd2a-617162dd1a0a"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("console", lambda msg: print(f"[CONSOLE {msg.type}] {msg.text}") if msg.type in ("error", "warning") else None)

        await page.goto("http://localhost:8080/web_viewer/index.html")
        await page.wait_for_timeout(1500)
        await page.click("#nav-btn-mysekai")
        await page.wait_for_timeout(800)

        # Click Kanade button in list
        await page.click("#btn-chibi-Kanade_Yoisaki")
        await page.wait_for_timeout(1500)

        anims = await page.evaluate("Object.keys(availableAnimationsMySekai)")
        print("Available anims on Kanade_Yoisaki.glb:", anims)

        for anim in anims:
            await page.evaluate(f"playMySekaiAnim('{anim}')")
            await page.wait_for_timeout(600)
            out_path = os.path.join(ART_DIR, f"audit_kanade_{anim}.png")
            await page.screenshot(path=out_path)
            print("Saved:", out_path)

        print("Page errors:", errors)
        await browser.close()

asyncio.run(main())
