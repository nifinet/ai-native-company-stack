"""Render cover.html (#cover, 1200x500) as a PNG at 2x retina (2400x1000)."""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).parent
HTML = ROOT / "cover.html"
OUT = ROOT.parent / "cover.png"


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(
            viewport={"width": 1280, "height": 760},
            device_scale_factor=2,
        )
        page = await ctx.new_page()
        await page.goto(f"file://{HTML.resolve()}")
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(900)
        el = await page.query_selector("#cover")
        await el.screenshot(path=str(OUT), omit_background=False)
        print(f"saved {OUT}")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
