import asyncio
from playwright.async_api import async_playwright

async def capture_current():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            headless=True
        )
        context = await browser.new_context(viewport={'width': 1500, 'height': 950})
        page = await context.new_page()
        await page.goto('http://127.0.0.1:8000/', wait_until='domcontentloaded')
        await page.wait_for_timeout(2000)
        await page.screenshot(path='current_landing.png')
        content = await page.content()
        print('Page title:', await page.title())
        print('Has AuthPage:', 'Sign In' in content or 'Sign in' in content or 'auth' in content.lower())
        await browser.close()

if __name__ == '__main__':
    asyncio.run(capture_current())
