"""Slika za objavu (1080x1350) s karticama za Instagram i Facebook.

Upotreba: python3 tools/post.py items.json izlaz.jpg
items.json: {"title": "Dobro jutro, Zadre", "date_label": "Srijeda, 23. prosinca",
             "cards": [["OZNAKA", "Naslov", "Opis"], ...]}
"""
import json
import sys

from PIL import Image, ImageDraw

import reel

W, H = 1080, 1350
ORANGE, WHITE, MUTED, BOX = (238, 102, 54), (255, 255, 255), (170, 185, 205), (30, 48, 78)


def render(data, out):
    im = reel.background().resize((W, H))
    d = ImageDraw.Draw(im)
    logo = Image.open(reel.LOGO).convert("RGBA")
    logo = logo.resize((290, int(logo.height * 290 / logo.width)))
    im.paste(logo, ((W - 290) // 2, 55), logo)
    d.text((W // 2, 183), data["title"], font=reel.font("Inter-Bold.otf", 62), fill=WHITE, anchor="mm")
    d.text((W // 2, 242), data["date_label"], font=reel.font("Inter-Medium.otf", 33), fill=MUTED, anchor="mm")
    ft, fh, fs = (reel.font("Inter-Bold.otf", 22), reel.font("Inter-Bold.otf", 36), reel.font("Inter-Regular.otf", 27))
    cards = [(t, reel.wrap(d, h, fh, 880), reel.wrap(d, s, fs, 880)) for t, h, s in data["cards"]]
    heights = [92 + len(h) * 44 + len(s) * 36 for _, h, s in cards]
    room = H - 100 - 285 - sum(heights)
    if room < 10 * len(cards):
        sys.exit("Previše teksta: skrati kartice.")
    gap, y = min(24, room // len(cards)), 285
    for (tag, head, sub), height in zip(cards, heights):
        d.rounded_rectangle((60, y, W - 60, y + height), radius=24, fill=BOX)
        d.rounded_rectangle((90, y + 24, 118 + d.textlength(tag, font=ft), y + 58), radius=17, fill=ORANGE)
        d.text((104, y + 41), tag, font=ft, fill=WHITE, anchor="lm")
        yy = y + 70
        for line in head:
            d.text((90, yy), line, font=fh, fill=WHITE)
            yy += 44
        yy += 4
        for line in sub:
            d.text((90, yy), line, font=fs, fill=MUTED)
            yy += 36
        y += height + gap
    d.text((W // 2, H - 50), "Sve vijesti iz Zadra · idassa.click", font=reel.font("Inter-SemiBold.otf", 32),
           fill=ORANGE, anchor="mm")
    im.save(out, quality=92)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2])
