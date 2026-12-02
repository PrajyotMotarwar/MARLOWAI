import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            headless=True
        )
        page = await browser.new_page()
        await page.goto('http://127.0.0.1:8000/', wait_until='domcontentloaded')
        await page.wait_for_timeout(1000)
        await page.locator('input[placeholder="architect@marlow.ai"]').fill('admin')
        await page.locator('input[placeholder="Enter your password"]').fill('admin123')
        await page.locator('button[type="submit"]').click()
        await page.wait_for_timeout(3000)
        text = await page.locator('body').inner_text()
        print('PAGE TEXT FIRST 400 CHARS:', text[:400].replace('\n', ' -- '))
        await browser.close()

if __name__ == '__main__':
    asyncio.run(run())
