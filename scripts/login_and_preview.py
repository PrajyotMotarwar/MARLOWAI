import asyncio
from playwright.async_api import async_playwright

async def run_login_and_preview():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            headless=True
        )
        page = await browser.new_page(viewport={'width': 1500, 'height': 950})
        await page.goto('http://127.0.0.1:8000/', wait_until='domcontentloaded')
        await page.wait_for_timeout(1000)
        
        # Fill login form
        # Find username / email input
        inputs = await page.locator('input').all()
        print('Inputs count:', len(inputs))
        await inputs[0].fill('admin')
        await inputs[1].fill('admin123')
        
        # Click login button
        login_btn = page.locator('button:has-text("Login"), button:has-text("Sign in"), button:has-text("Sign In")').first
        await login_btn.click()
        await page.wait_for_timeout(2500)
        
        # Now click on AI Agents
        btn = page.locator('text=AI Agents').first
        await btn.click()
        await page.wait_for_timeout(2500)
        
        # Take full screenshot of the AI Agents page
        await page.screenshot(path='marlow_ai_agents_verified.png', full_page=False)
        print('SUCCESS: Verified screenshot saved to marlow_ai_agents_verified.png!')
        await browser.close()

if __name__ == '__main__':
    asyncio.run(run_login_and_preview())
