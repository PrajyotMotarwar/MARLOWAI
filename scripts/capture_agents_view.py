import asyncio
from playwright.async_api import async_playwright

async def capture():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            headless=True
        )
        context = await browser.new_context(viewport={'width': 1500, 'height': 950})
        page = await context.new_page()
        
        # Navigate to web app
        await page.goto('http://127.0.0.1:8000/', wait_until='domcontentloaded')
        await page.wait_for_timeout(1000)
        
        # Fill login form
        await page.fill('input[type="text"]', 'admin')
        await page.fill('input[type="password"]', 'admin123')
        await page.click('button[type="submit"]')
        await page.wait_for_timeout(2000)
        
        # Look for button that contains 'AI Agents'
        print('Navigating to AI Agents tab...')
        agent_tab = page.locator('button:has-text("AI Agents")')
        await agent_tab.click()
        await page.wait_for_timeout(2500)
        
        # Take verified screenshot
        await page.screenshot(path='marlow_ai_agents_verified.png', full_page=False)
        print('SUCCESS: marlow_ai_agents_verified.png captured!')
        
        # Inspect the select dropdown for Marlow
        selects = await page.locator('select').all()
        print(f'Total select dropdowns: {len(selects)}')
        for idx in range(min(3, len(selects))):
            opts = await selects[idx].locator('option').all_inner_texts()
            print(f'Agent {idx+1} dropdown options ({len(opts)} options):', opts)
            
        await browser.close()

if __name__ == '__main__':
    asyncio.run(capture())
