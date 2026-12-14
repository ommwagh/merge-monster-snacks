import asyncio, math
from playwright.async_api import async_playwright
from harness import Run, open_game, shot, g, canvas_point

SANITY = '''() => { const G = window.__game; let bad = [], maxOv = 0;
  for (const b of G.bodies) {
    if (!isFinite(b.x) || !isFinite(b.y)) bad.push('NaN ' + b.id);
    if (b.x - b.r < 28 - 3 || b.x + b.r > 372 + 3 || b.y + b.r > 640 + 3) bad.push('out ' + b.id + ' ' + Math.round(b.x) + ',' + Math.round(b.y));
  }
  for (let i = 0; i < G.bodies.length; i++) for (let j = i + 1; j < G.bodies.length; j++) {
    const a = G.bodies[i], b = G.bodies[j]; const d = Math.hypot(a.x - b.x, a.y - b.y); const pen = a.r + b.r - d;
    if (pen > 0) maxOv = Math.max(maxOv, pen / Math.min(a.r, b.r));
  }
  return {bad, maxOv, n: G.bodies.length}; }'''

def body(lvl, x, y, born='G.t - 5'):
    r = [15, 20, 26, 33, 41, 50, 60, 71, 88][lvl]
    return f"{{id: 9000 + Math.random(), lvl: {lvl}, x: {x}, y: {y}, vx: 0, vy: 0, r: {r}, m: {r*r}, born: {born}, phase: 0}}"

async def bot_drop(page):
    s = await g(page, '({cur: G.cur, bodies: G.bodies.map(b => [b.lvl, b.x, b.y, b.r])})')
    cur = s['cur']; same = [b for b in s['bodies'] if b[0] == cur]
    if same:
        x = min(same, key=lambda b: b[2])[1]
    else:
        # drop into the lowest column
        best, bx = -1, 200
        for cx in range(50, 360, 20):
            top = min([b[2] - b[3] for b in s['bodies'] if abs(b[1] - cx) < b[3]] + [640])
            if top > best: best, bx = top, cx
        x = bx
    px, py = await canvas_point(page, x, 300)
    await page.mouse.move(px, py); await page.mouse.down(); await page.mouse.up()

async def main():
    run = Run('Merge Monster Snacks')
    async with async_playwright() as p:
        browser, page = await open_game(p, '', run=run)
        run.check('starts on title screen', await g(page, 'G.state') == 'ready')
        await shot(page, 'merge_1_title')
        x, y = await canvas_point(page, 200, 400)
        await page.mouse.click(x, y); await page.wait_for_timeout(200)
        run.check('click starts the game (no accidental drop)', await g(page, 'G.state') == 'play' and await g(page, 'G.bodies.length') == 0)

        worst = 0; problems = []
        for i in range(55):
            await bot_drop(page)
            await page.wait_for_timeout(560)
            s = await page.evaluate(SANITY)
            problems += s['bad']
            if i == 30: await shot(page, 'merge_2_midgame')
            if await g(page, 'G.state') != 'play': break
        st = await g(page, '({state: G.state, score: G.score, merges: G.merges, maxLvl: G.maxLvl, n: G.bodies.length})')
        run.check('monsters merge when two the same touch', st['merges'] >= 15, st)
        run.check('bigger monsters get made (reached Puddle Pup or higher)', st['maxLvl'] >= 4, st['maxLvl'])
        run.check('score goes up', st['score'] >= 60, st['score'])
        run.check('physics: nothing escapes the jar or goes NaN', not problems, problems[:5])
        await page.wait_for_timeout(2500)
        s = await page.evaluate(SANITY)
        run.check('physics: settled monsters do not sink into each other', s['maxOv'] < 0.12, round(s['maxOv'], 3))
        await shot(page, 'merge_3_settled')

        # keyboard
        dx0 = await g(page, 'G.dropX')
        await page.keyboard.down('ArrowLeft'); await page.wait_for_timeout(400); await page.keyboard.up('ArrowLeft')
        dx1 = await g(page, 'G.dropX')
        run.check('arrow keys move the dropper', dx1 < dx0 - 50 or dx1 < 60, (round(dx0), round(dx1)))
        n0 = await g(page, 'G.lastDrop')
        await page.keyboard.press('Space'); await page.wait_for_timeout(100)
        run.check('Space drops a monster', await g(page, 'G.lastDrop') != n0)

        # two KING GLOOPs vanish for +100
        await page.evaluate(f"() => {{ const G = window.__game; G.bodies = [{body(8, 110, 540)}, {body(8, 280, 540)}]; }}")
        sc0 = await g(page, 'G.score')
        await page.wait_for_timeout(300)
        st = await g(page, '({kings: G.kings, n: G.bodies.length, score: G.score})')
        run.check('two KING GLOOPs merge into a ROYAL FEAST (+100)', st['kings'] == 1 and st['n'] == 0 and st['score'] == sc0 + 100, st)
        await shot(page, 'merge_4_royal')

        # fill the jar -> game over
        stack = ','.join(body(3 + ((c + 2 * r) % 4), 85 + c * 115, 600 - r * 90) for r in range(8) for c in range(3))
        await page.evaluate(f"() => {{ const G = window.__game; G.bodies = [{stack}]; }}")
        await page.wait_for_timeout(1500)
        run.check('warning shows when monsters pass the red line', await g(page, 'G.dangerT') > 0)
        await shot(page, 'merge_5_toofull')
        for _ in range(30):
            await page.wait_for_timeout(200)
            if await g(page, 'G.state') == 'over': break
        st = await g(page, '({state: G.state, best: G.best})')
        run.check('jar stays too full -> game over', st['state'] == 'over', st)
        run.check('best score saved', await page.evaluate("localStorage.getItem('merge_best')") == str(st['best']))
        await page.wait_for_timeout(1200)
        await shot(page, 'merge_6_gameover')
        await page.mouse.click(x, y); await page.wait_for_timeout(100)
        run.check('tap returns to title', await g(page, 'G.state') == 'ready')
        seen = await page.evaluate("JSON.parse(localStorage.getItem('merge_seen'))")
        run.check('discovered monsters remembered for the chart', seen and sum(1 for v in seen if v) >= 5, seen)

        # performance with a full jar
        await page.evaluate(f"() => {{ const G = window.__game; G.state = 'over'; G.bodies = [" + ','.join(body(i % 9, 50 + (i % 9) * 36, 620 - (i // 9) * 40) for i in range(45)) + "]; }")
        ms = await page.evaluate("() => { const t0 = performance.now(); for (let i = 0; i < 120; i++) window.__step(1/60); return (performance.now() - t0) / 120; }")
        run.check('physics fast enough with 45 monsters, no merging (< 4 ms per frame)', ms < 4, f'{ms:.2f} ms')
        await browser.close()

        # phone: drag to aim, lift to drop
        browser, page = await open_game(p, '', mobile=True, run=run)
        cdp = await page.context.new_cdp_session(page)
        x, y = await canvas_point(page, 200, 400)
        await page.touchscreen.tap(x, y); await page.wait_for_timeout(700)
        ax, ay = await canvas_point(page, 100, 300); bx, by = await canvas_point(page, 300, 300)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': ax, 'y': ay}]})
        for i in range(8):
            f = (i + 1) / 8
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': ax + (bx - ax) * f, 'y': ay}]})
            await page.wait_for_timeout(30)
        n_before = await g(page, 'G.bodies.length')
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        await page.wait_for_timeout(60)
        st = await g(page, '({n: G.bodies.length, x: G.bodies.length ? G.bodies[0].x : 0})')
        run.check('touch: drag aims, lifting finger drops at that spot', n_before == 0 and st['n'] == 1 and abs(st['x'] - 300) < 8, st)
        await page.wait_for_timeout(800)
        await shot(page, 'merge_7_phone')
        await browser.close()
    ok = run.summary(); print('ALL GOOD' if ok else 'NEEDS FIXES')

asyncio.run(main())
