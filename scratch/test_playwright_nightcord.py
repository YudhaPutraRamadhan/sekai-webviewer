import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 800})
        
        page.on("console", lambda msg: print(f"[BROWSER CONSOLE] {msg.type}: {msg.text}"))
        page.on("pageerror", lambda err: print(f"[BROWSER ERROR] {err}"))
        
        print("Navigating to http://localhost:8080/web_viewer/index.html ...")
        await page.goto("http://localhost:8080/web_viewer/index.html")
        await page.wait_for_timeout(2000)
        
        # Switch to 3D Chibi section if not already
        await page.click("#nav-btn-mysekai")
        await page.wait_for_timeout(1000)
        
        chars_to_test = [
            ("Ena_Shinonome", 10, 13, ["wink", "ngantuk"], ["menganga", "bengong"]),
            ("Kanade_Yoisaki", 9, 13, ["ngantuk"], ["menganga", "bengong"]),
            ("Mafuyu_Asahina", 8, 13, ["lembut"], ["menganga", "bengong"]),
            ("Mizuki_Akiyama", 9, 12, ["wink"], ["bengong"]),
            ("Hatsune_Miku_25ji", 8, 12, ["lembut"], ["bengong"])
        ]
        
        for char_code, expected_eyes, expected_mouths, test_eyes, test_mouths in chars_to_test:
            print(f"\nTesting {char_code}...")
            # Click character button
            btn = page.locator(f"#btn-chibi-{char_code}")
            if await btn.count() > 0:
                await btn.click()
                await page.wait_for_timeout(1500)
            else:
                print(f"Warning: #btn-chibi-{char_code} not found directly, checking unit filter...")
            
            # Check badges
            eye_badge = await page.inner_text("#badge-mood-count")
            mouth_badge = await page.inner_text("#badge-mouth-count")
            print(f"  {char_code} Badges: Eyes='{eye_badge}' (Expected {expected_eyes}), Mouths='{mouth_badge}' (Expected {expected_mouths})")
            
            # Check Wink state
            wink_btn = page.locator("#btn-mood-wink")
            is_wink_disabled = await wink_btn.is_disabled()
            print(f"  Wink disabled: {is_wink_disabled} (Expected disabled for Kanade, Mafuyu, Miku)")
            
            # Check Ngantuk state
            ngantuk_btn = page.locator("#btn-mood-ngantuk")
            is_ngantuk_disabled = await ngantuk_btn.is_disabled()
            print(f"  Ngantuk disabled: {is_ngantuk_disabled} (Expected disabled for Mafuyu, Mizuki, Miku)")
            
            # Check Menganga state
            menganga_btn = page.locator("#btn-mouth-menganga")
            is_menganga_disabled = await menganga_btn.is_disabled()
            print(f"  Menganga disabled: {is_menganga_disabled} (Expected disabled for Mizuki, Miku)")
            
            # Test clicking an available eye and mouth
            for eye in test_eyes:
                await page.click(f"#btn-mood-{eye}")
                await page.wait_for_timeout(200)
            for mouth in test_mouths:
                await page.click(f"#btn-mouth-{mouth}")
                await page.wait_for_timeout(200)
                
            screenshot_path = f"scratch/test_{char_code}.png"
            await page.screenshot(path=screenshot_path)
            print(f"  Saved screenshot to {screenshot_path}")
            
        await browser.close()
        print("\nAll character tests completed successfully!")

asyncio.run(main())
