import asyncio
from playwright.async_api import async_playwright
from marlow.server.auth import create_session_token

async def capture():
    token = create_session_token('usr_b9396d2335401b38', 'arch_8d21dd')
    url = f'http://127.0.0.1:8000/?auth_token={token}'
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            headless=True
        )
        context = await browser.new_context(viewport={'width': 1500, 'height': 950})
        page = await context.new_page()
        await page.goto(url, wait_until='domcontentloaded')
        await page.wait_for_timeout(2500)
        
        # Click on 'AI Agents' button in the sidebar
        btn = page.locator('text=AI Agents').first
        await btn.click()
        await page.wait_for_timeout(2500)
        
        await page.screenshot(path='marlow_ai_agents_verified.png', full_page=False)
        print('SUCCESS: Saved marlow_ai_agents_verified.png')
        await browser.close()

if __name__ == '__main__':
    asyncio.run(capture())
