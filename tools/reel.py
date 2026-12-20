"""Reel "5 vijesti dana" za Facebook/Instagram (1080x1920, ~20 s, instrumentalna glazba).

Upotreba:  python3 tools/reel.py items.json static/reel/5-vijesti-YYYY-MM-DD.mp4
items.json: {"date_label": "20. prosinca",
             "items": [["SPORT", "Naslov", "Podnaslov", "Izvor"], ... točno 5]}

Samo tekst na brendiranoj podlozi; fotografije s portala ne koristimo (nisu naše).
Glazba se generira ovdje (bez autorskih prava). Treba Pillow, numpy i ffmpeg.
Uz video sprema i naslovnu sliku (.jpg istog imena).
"""
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw

W, H = 1080, 1920
BLUE, OR, WHITE = (52, 102, 173), (238, 102, 54), (255, 255, 255)
FONTS = "/usr/share/fonts/opentype/inter/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "static", "reel", "logo.png")


def font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(FONTS + name, size)


def background():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(17 + 20 * t), int(27 + 40 * t), int(42 + 80 * t)))
    return im


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def slides(date_label, items):
    logo = Image.open(LOGO).convert("RGBA")
    lw = 620
    logo = logo.resize((lw, int(logo.height * lw / logo.width)))
    small = logo.resize((340, int(logo.height * 340 / lw)))
    out = []

    im = background()
    d = ImageDraw.Draw(im)
    im.paste(logo, ((W - lw) // 2, 520), logo)
    d.text((W // 2, 860), "5 vijesti dana", font=font("InterDisplay-Bold.otf", 96), fill=WHITE, anchor="mm")
    d.text((W // 2, 970), "Zadar i županija · " + date_label, font=font("Inter-Medium.otf", 44),
           fill=(180, 200, 230), anchor="mm")
    d.rounded_rectangle((W // 2 - 60, 1040, W // 2 + 60, 1052), 6, fill=OR)
    out.append((im, 2.5))

    for i, (tag, title, sub, src) in enumerate(items, 1):
        im = background()
        d = ImageDraw.Draw(im)
        d.text((90, 330), f"{i}/{len(items)}", font=font("InterDisplay-Bold.otf", 150), fill=OR)
        tf = font("Inter-Bold.otf", 40)
        tw = d.textlength(tag, font=tf)
        d.rounded_rectangle((90, 560, 90 + tw + 56, 628), 34, fill=BLUE)
        d.text((118, 594), tag, font=tf, fill=WHITE, anchor="lm")
        hf = font("InterDisplay-Bold.otf", 92)
        y = 700
        for ln in wrap(d, title, hf, W - 180):
            d.text((90, y), ln, font=hf, fill=WHITE)
            y += 110
        y += 30
        sf = font("Inter-Regular.otf", 52)
        for ln in wrap(d, sub, sf, W - 180):
            d.text((90, y), ln, font=sf, fill=(190, 205, 230))
            y += 68
        d.text((90, y + 40), "Izvor: " + src, font=font("Inter-Medium.otf", 40), fill=(140, 160, 190))
        im.paste(small, (90, 1660), small)
        out.append((im, 3.0))

    im = background()
    d = ImageDraw.Draw(im)
    im.paste(logo, ((W - lw) // 2, 620), logo)
    big = font("InterDisplay-Bold.otf", 80)
    d.text((W // 2, 950), "Sve vijesti iz Zadra", font=big, fill=WHITE, anchor="mm")
    d.text((W // 2, 1050), "na jednom mjestu", font=big, fill=WHITE, anchor="mm")
    d.rounded_rectangle((W // 2 - 300, 1160, W // 2 + 300, 1270), 55, fill=OR)
    d.text((W // 2, 1215), "idassa.click", font=font("Inter-Bold.otf", 58), fill=WHITE, anchor="mm")
    out.append((im, 3.0))
    return out


def music(path, dur, sr=44100):
    n = int(sr * dur)
    out = np.zeros(n)
    beat = 60 / 104
    bar = 4 * beat
    chords = [[48, 55, 60, 64, 67], [43, 55, 59, 62, 67], [45, 57, 60, 64, 69], [41, 53, 57, 60, 65]]

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def env(length, a, r):
        e = np.ones(length)
        A, R = int(a * sr), int(r * sr)
        e[:A] = np.linspace(0, 1, A)
        e[-R:] *= np.linspace(1, 0, R)
        return e

    k, start = 0, 0.0
    while start < dur:
        ch = chords[k % 4]
        s = int(start * sr)
        L = min(int(bar * sr), n - s)
        tt = np.arange(L) / sr
        pad = sum(np.sin(2 * np.pi * hz(m) * tt) * 0.5 + np.sin(2 * np.pi * hz(m) * 1.003 * tt) * 0.5
                  for m in ch[1:4]) / 3
        out[s:s + L] += 0.16 * pad * env(L, 0.4, 0.5)
        out[s:s + L] += 0.22 * np.sin(2 * np.pi * hz(ch[0] - 12) * tt) * env(L, 0.02, 0.3)
        arp = [ch[2] + 12, ch[3] + 12, ch[4] + 12, ch[3] + 12]
        for i in range(8):
            ps = start + i * beat / 2
            if ps >= dur:
                break
            s2 = int(ps * sr)
            L2 = min(int(0.6 * sr), n - s2)
            t2 = np.arange(L2) / sr
            f = hz(arp[i % 4])
            out[s2:s2 + L2] += 0.12 * (np.sin(2 * np.pi * f * t2) + 0.3 * np.sin(4 * np.pi * f * t2)) * np.exp(-t2 * 6)
        if start >= bar:
            for i in range(4):
                ps = start + i * beat
                if ps >= dur:
                    break
                s3 = int(ps * sr)
                L3 = min(int(0.25 * sr), n - s3)
                t3 = np.arange(L3) / sr
                out[s3:s3 + L3] += 0.35 * np.sin(2 * np.pi * (50 + 90 * np.exp(-t3 * 30)) * t3) * np.exp(-t3 * 14)
        start += bar
        k += 1
    fi, fo = int(0.3 * sr), int(1.0 * sr)
    out[:fi] *= np.linspace(0, 1, fi)
    out[-fo:] *= np.linspace(1, 0, fo)
    out = out / np.max(np.abs(out)) * 0.8
    st = np.stack([out, np.roll(out, int(0.012 * sr))], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def main(items_path, out_path):
    data = json.load(open(items_path, encoding="utf-8"))
    sl = slides(data["date_label"], data["items"])
    work = tempfile.mkdtemp()
    lst = ""
    for i, (im, t) in enumerate(sl):
        p = os.path.join(work, f"s{i}.jpg")
        im.save(p, quality=92)
        lst += f"file '{p}'\nduration {t}\n"
    lst += f"file '{os.path.join(work, f's{len(sl) - 1}.jpg')}'\n"
    open(os.path.join(work, "l.txt"), "w").write(lst)
    dur = sum(t for _, t in sl) + 1 / 30
    wav = os.path.join(work, "m.wav")
    music(wav, dur)
    out_path = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", os.path.join(work, "l.txt"), "-i", wav,
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    sl[0][0].save(os.path.splitext(out_path)[0] + ".jpg", quality=90)
    print(out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
