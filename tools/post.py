"""Slika s karticama za Instagram i Facebook: objava (1080x1350) ili story (1080x1920).

Upotreba: python3 tools/post.py items.json izlaz.jpg [story]
items.json: {"title": "Dobro jutro, Zadre", "date_label": "Srijeda, 23. prosinca",
             "cards": [["OZNAKA", "Naslov", "Opis"], ...]}
"""
import json
import sys

from PIL import Image, ImageDraw

import reel

W = 1080
# visina, vrh sadržaja (story ostavlja mjesta za sučelje aplikacije), dno, povećanje opisa
POST, STORY = (1350, 55, 50, 0), (1920, 230, 260, 5)
ORANGE, WHITE, MUTED, BOX = (238, 102, 54), (255, 255, 255), (170, 185, 205), (30, 48, 78)


def render(data, out, fmt=POST):
    H, top, foot, big = fmt
    im = reel.background().resize((W, H))
    d = ImageDraw.Draw(im)
    logo = Image.open(reel.LOGO).convert("RGBA")
    logo = logo.resize((290, int(logo.height * 290 / logo.width)))
    im.paste(logo, ((W - 290) // 2, top), logo)
    d.text((W // 2, top + 128), data["title"], font=reel.font("Inter-Bold.otf", 62), fill=WHITE, anchor="mm")
    d.text((W // 2, top + 187), data["date_label"], font=reel.font("Inter-Medium.otf", 33), fill=MUTED, anchor="mm")
    ft, fh, fs = (reel.font("Inter-Bold.otf", 22), reel.font("Inter-Bold.otf", 36 + big), reel.font("Inter-Regular.otf", 27 + big))
    lh, ls = 44 + big, 36 + big
    cards = [(t, reel.wrap(d, h, fh, 880), reel.wrap(d, s, fs, 880)) for t, h, s in data["cards"]]
    heights = [92 + len(h) * lh + len(s) * ls for _, h, s in cards]
    room = H - foot - 50 - (top + 230) - sum(heights)
    if room < 10 * len(cards):
        sys.exit("Previše teksta: skrati kartice.")
    gap, y = min(24, room // len(cards)), top + 230
    for (tag, head, sub), height in zip(cards, heights):
        d.rounded_rectangle((60, y, W - 60, y + height), radius=24, fill=BOX)
        d.rounded_rectangle((90, y + 24, 118 + d.textlength(tag, font=ft), y + 58), radius=17, fill=ORANGE)
        d.text((104, y + 41), tag, font=ft, fill=WHITE, anchor="lm")
        yy = y + 70
        for line in head:
            d.text((90, yy), line, font=fh, fill=WHITE)
            yy += lh
        yy += 4
        for line in sub:
            d.text((90, yy), line, font=fs, fill=MUTED)
            yy += ls
        y += height + gap
    d.text((W // 2, H - foot), "Sve vijesti iz Zadra · idassa.click", font=reel.font("Inter-SemiBold.otf", 32),
           fill=ORANGE, anchor="mm")
    im.save(out, quality=92)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        render(json.load(f), sys.argv[2], STORY if "story" in sys.argv[3:] else POST)
