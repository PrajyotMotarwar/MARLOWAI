import asyncio
from playwright.async_api import async_playwright

async def check():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            headless=True
        )
        page = await browser.new_page(viewport={'width': 1500, 'height': 950})
        await page.goto('http://127.0.0.1:8000/', wait_until='domcontentloaded')
        await page.wait_for_timeout(1000)
        await page.fill('input[placeholder="architect@marlow.ai"]', 'admin')
        await page.fill('input[placeholder="Enter your password"]', 'admin123')
        await page.click('button[type="submit"]')
        await page.wait_for_timeout(2000)
        await page.locator('button:has-text("AI Agents")').click()
        await page.wait_for_timeout(2500)
        
        selects = await page.locator('select').all()
        # Dropdown 0 is project selector, Dropdown 1..18 are the 18 agents
        for idx in range(1, len(selects)):
            opts = await selects[idx].locator('option').all_inner_texts()
            print(f'Agent {idx} options ({len(opts)}): {opts}')
            
        await browser.close()

if __name__ == '__main__':
    asyncio.run(check())
