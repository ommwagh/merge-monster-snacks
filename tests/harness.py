"""Shared helpers for the browser play-tests."""
import asyncio, json, pathlib
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent        # the repo folder (index.html lives here)
SHOTS = pathlib.Path(__file__).resolve().parent / 'test-screenshots'
SHOTS.mkdir(exist_ok=True)

class Run:
    def __init__(self, name):
        self.name = name
        self.errors = []
        self.results = []

    def check(self, label, ok, detail=''):
        self.results.append((label, bool(ok), detail))
        print(('PASS ' if ok else 'FAIL ') + label + (('  -> ' + str(detail)) if detail != '' else ''))

    def summary(self):
        fails = [r for r in self.results if not r[1]]
        print(f"\n{self.name}: {len(self.results) - len(fails)}/{len(self.results)} checks passed; console/page errors: {len(self.errors)}")
        for e in self.errors[:10]:
            print('  ERR', e)
        return not fails and not self.errors

async def open_game(p, folder, mobile=False, run=None):
    browser = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    if mobile:
        ctx = await browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
    else:
        ctx = await browser.new_context(viewport={'width': 400, 'height': 700})
    page = await ctx.new_page()
    if run is not None:
        page.on('console', lambda m: run.errors.append('console: ' + m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: run.errors.append('pageerror: ' + str(e)))
    await page.goto((ROOT / folder / 'index.html').as_uri())
    await page.wait_for_timeout(400)
    return browser, page

async def shot(page, name):
    path = SHOTS / (name + '.png')
    await page.screenshot(path=str(path))
    return str(path)

async def g(page, expr):
    return await page.evaluate('() => { const G = window.__game; return ' + expr + '; }')

async def canvas_point(page, gx, gy):
    """Convert game coords (400x700 space) to page coords."""
    return await page.evaluate(f'''() => {{ const r = document.getElementById('c').getBoundingClientRect();
        return [r.left + {gx} * r.width / 400, r.top + {gy} * r.height / 700]; }}''')
