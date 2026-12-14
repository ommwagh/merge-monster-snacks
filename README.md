# 👾 Merge Monster Snacks

Drop silly monsters in a jar and merge them all the way up to the **KING GLOOP**!

A free HTML5 game for kids aged 5–10. The whole game is **one `index.html` file**:

- no libraries or game engine
- no images or sound files (everything is drawn and played by code)
- no ads, no tracking and no data collection
- works offline on phones, tablets and computers

**▶ Play online:** https://ommwagh.github.io/merge-monster-snacks/

<p align="center"><img src="screenshots/title.png" width="260" alt="Merge Monster Snacks title screen"> <img src="screenshots/play.png" width="260" alt="Merge Monster Snacks play screen"></p>

## How to play
A drop-and-merge physics puzzle in the style of the "watermelon game". Drop monsters into the jar. When two of the **same** monster touch, they merge into the next one up:

Jelly Bean → Slime → Gloop → Fuzzball → Puddle Pup → Bubble Bob → Grumble → Mega Mush → **KING GLOOP** 👑

Two KING GLOOPs make a **ROYAL FEAST** (+100 points). Every monster you discover is saved in the chart at the bottom of the screen. Don't let the jar fill up past the red line!

The physics engine is custom-made: about 60 lines of circle physics, with no library.

**Controls:** Phone: drag to aim, then lift your finger to drop. Computer: move the mouse and click, or use `←` `→` and `Space`. Press `M` to mute.

Your best score and your mute setting are saved on your own device.

## Run it yourself
Download this repo and double-click `index.html`. That's it. You don't need a server or to install anything.

## Put it on itch.io
1. On itch.io, choose **Upload new project**. Set **Kind of project** to `HTML` and **Pricing** to `No payments`.
2. Zip **just the `index.html` file** (not the folder), upload the ZIP, and tick **"This file will be played in the browser"**.
3. Embed options: set the viewport to **400 × 700**, tick **Mobile friendly** (Portrait), and tick **Fullscreen button**.
4. Use `screenshots/cover.png` (630 × 500) as the cover image, and add the other screenshots.

Store page text you can paste in:
- **Short description:** Drop silly monsters in a jar and merge them into the KING GLOOP!
- **Genre:** Puzzle
- **Tags:** merge, puzzle, physics, kids, family-friendly, cute, monsters, mobile, casual
- **Description:**

> Drop monsters into the jar. When two of the same monster touch... SPLAT! They merge into a bigger, sillier monster. Can you go from Jelly Bean all the way to the KING GLOOP? Two Kings make a ROYAL FEAST! Discover all 9 monsters, but don't fill the jar past the red line.
>
> Controls: phone: drag to aim, lift to drop. Computer: mouse and click, or the arrow keys and Space.
> Made for kids aged 5-10. Free, with no ads and no tracking.

## Tests
Automated play-tests run in a real browser (Chromium with Playwright). **17 checks pass with zero console errors.** In these tests, a bot dropped 55 monsters and made 46 merges, and the tests also checked that nothing ever escapes the jar, that settled monsters don't sink into each other, the King merge, game over, saved discoveries, speed with 45 monsters, and phone drag-to-aim.

```bash
pip install playwright
python -m playwright install chromium
python tests/test_game.py
```

## Licence
[MIT](LICENSE) © 2026 Om Wagh
