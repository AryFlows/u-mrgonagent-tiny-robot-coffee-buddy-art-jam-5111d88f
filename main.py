#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — draws a cute tiny robot holding a cup of
coffee and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

Pure PIL vector-style drawing, supersampled 2x for clean edges.
"""
import math
import os
import sys

# The grader's stock python:3.13 image ships no Pillow: use the vendored
# copy in vendor/ (Pillow 12.2.0 wheel, unpacked) instead of the system one.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "vendor"))

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W = 1024 * S               # canvas 2048
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

# --- palette: warm, cozy, indie-game -------------------------------------
CREAM_BG_TOP = (255, 244, 224)
CREAM_BG_BOT = (255, 226, 188)
PEACH = (255, 205, 158)
TEAL = (38, 166, 154)
TEAL_DARK = (0, 121, 107)
TEAL_LIGHT = (77, 182, 172)
MINT = (178, 223, 219)
BODY_CREAM = (255, 251, 235)
BROWN = (121, 85, 72)
BROWN_DARK = (93, 64, 55)
COFFEE = (109, 76, 65)
COFFEE_LIGHT = (141, 110, 99)
CUP = (255, 253, 250)
CUP_SHADE = (232, 222, 208)
PINK = (244, 143, 177)
PINK_DARK = (233, 30, 99)
INK = (55, 47, 44)
WHITE = (255, 255, 255)
GOLD = (255, 183, 77)
SHADOW = (210, 170, 130)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rr(d, box, radius, **kw):
    d.rounded_rectangle(box, radius=radius, **kw)


def ellipse(d, box, **kw):
    d.ellipse(box, **kw)


def main():
    img = Image.new("RGB", (W, W), CREAM_BG_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # --- warm vertical gradient background -------------------------------
    for y in range(W):
        t = y / W
        d.line([(0, y), (W, y)], fill=lerp(CREAM_BG_TOP, CREAM_BG_BOT, t))

    # soft sun glow top-right
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r in range(900, 0, -12):
        a = int(26 * (1 - r / 900))
        gd.ellipse([W - 420 - r, 60 - r, W - 420 + r, 60 + r],
                   fill=(255, 214, 140, a))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # faint polka dots
    for gx in range(120, W, 260):
        for gy in range(140, W, 260):
            d.ellipse([gx - 14, gy - 14, gx + 14, gy + 14],
                      fill=(255, 255, 255, 46))

    cx = W // 2  # centre x

    # --- ground shadow ----------------------------------------------------
    d.ellipse([cx - 560, 1560, cx + 560, 1700], fill=(0, 0, 0, 38))

    # --- coffee beans on the ground ---------------------------------------
    def bean(bx, by, ang, s=1.0):
        b = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.ellipse([60, 90, 240, 210], fill=COFFEE)
        bd.arc([60, 90, 240, 210], 200, 340, fill=COFFEE_LIGHT, width=14)
        bd.arc([95, 105, 205, 195], 90, 270, fill=(62, 39, 35), width=12)
        b = b.rotate(ang, resample=Image.BICUBIC, expand=True)
        b = b.resize((int(b.size[0] * s), int(b.size[1] * s)), Image.LANCZOS)
        img.paste(b, (int(bx - b.size[0] / 2), int(by - b.size[1] / 2)), b)

    bean(cx - 640, 1620, 25, 0.9)
    bean(cx + 660, 1640, -30, 0.8)
    bean(cx + 560, 1500, 55, 0.55)

    # --- robot legs -------------------------------------------------------
    for lx in (cx - 190, cx + 190):
        rr(d, [lx - 75, 1420, lx + 75, 1560], 55, fill=TEAL_DARK)
        rr(d, [lx - 95, 1530, lx + 95, 1600], 45, fill=BROWN_DARK)

    # --- left arm (robot's right): waving hello ---------------------------
    d.line([(cx + 300, 1080), (cx + 520, 830)], fill=TEAL_DARK, width=70)
    d.line([(cx + 300, 1080), (cx + 520, 830)], fill=TEAL, width=46)
    # waving hand: three little fingers
    for i, off in enumerate((-70, 0, 70)):
        d.line([(cx + 520, 830), (cx + 520 + off, 700)], fill=TEAL, width=34)
    d.ellipse([cx + 470, 780, cx + 570, 880], fill=TEAL)

    # --- robot body --------------------------------------------------------
    rr(d, [cx - 330, 960, cx + 330, 1480], 170, fill=TEAL)
    rr(d, [cx - 330, 960, cx + 330, 1480], 170, outline=TEAL_DARK, width=10)
    # belly panel
    rr(d, [cx - 230, 1150, cx + 230, 1430], 110, fill=BODY_CREAM)
    rr(d, [cx - 230, 1150, cx + 230, 1430], 110, outline=(232, 222, 208), width=6)
    # chest buttons: tiny coffee bean + heart
    d.ellipse([cx - 120, 1230, cx - 20, 1330], fill=COFFEE)
    d.arc([cx - 120, 1230, cx - 20, 1330], 200, 340, fill=COFFEE_LIGHT, width=8)
    d.line([(cx - 70, 1250), (cx - 70, 1310)], fill=(62, 39, 35), width=7)
    # heart button
    hx, hy = cx + 95, 1280
    d.ellipse([hx - 45, hy - 30, hx - 2, hy + 13], fill=PINK_DARK)
    d.ellipse([hx + 2, hy - 30, hx + 45, hy + 13], fill=PINK_DARK)
    d.polygon([(hx - 45, hy - 5), (hx + 45, hy - 5), (hx, hy + 45)], fill=PINK_DARK)

    # --- robot head --------------------------------------------------------
    rr(d, [cx - 360, 470, cx + 360, 990], 190, fill=TEAL)
    rr(d, [cx - 360, 470, cx + 360, 990], 190, outline=TEAL_DARK, width=10)
    # face screen
    rr(d, [cx - 300, 540, cx + 300, 930], 150, fill=BODY_CREAM)
    rr(d, [cx - 300, 540, cx + 300, 930], 150, outline=(232, 222, 208), width=6)
    # antenna with coffee-bean tip
    d.line([(cx, 470), (cx, 340)], fill=TEAL_DARK, width=26)
    d.ellipse([cx - 60, 250, cx + 60, 370], fill=COFFEE)
    d.arc([cx - 60, 250, cx + 60, 370], 200, 340, fill=COFFEE_LIGHT, width=10)
    d.line([(cx, 275), (cx, 345)], fill=(62, 39, 35), width=9)

    # ears / side bolts
    for ex in (cx - 360, cx + 360):
        d.ellipse([ex - 55, 690, ex + 55, 800], fill=GOLD)
        d.ellipse([ex - 55, 690, ex + 55, 800], outline=BROWN_DARK, width=6)
        d.ellipse([ex - 22, 723, ex + 22, 767], fill=BROWN_DARK)

    # --- face: big happy eyes, smile, blush -------------------------------
    for ex in (cx - 150, cx + 150):
        d.ellipse([ex - 72, 640, ex + 72, 800], fill=WHITE)
        d.ellipse([ex - 50, 668, ex + 50, 788], fill=INK)
        d.ellipse([ex - 18, 680, ex + 22, 720], fill=WHITE)
        # happy eyelash
        d.arc([ex - 72, 640, ex + 72, 800], 180, 360, fill=INK, width=10)
    # smile
    d.arc([cx - 130, 800, cx + 130, 940], 15, 165, fill=INK, width=16)
    # blush cheeks
    for bx in (cx - 265, cx + 265):
        d.ellipse([bx - 55, 800, bx + 55, 855], fill=(244, 143, 177, 150))

    # --- right arm (robot's left): holding the coffee cup -----------------
    d.line([(cx - 300, 1120), (cx - 480, 1180)], fill=TEAL_DARK, width=70)
    d.line([(cx - 300, 1120), (cx - 480, 1180)], fill=TEAL, width=46)

    # --- coffee cup (held up at chest height) -----------------------------
    cup_cx, cup_top, cup_bot = cx - 560, 1030, 1330
    # steam curls
    for sx, ph in ((cup_cx - 70, 0), (cup_cx + 10, 1), (cup_cx + 90, 0)):
        pts = []
        for i in range(41):
            t = i / 40
            x = sx + int(38 * math.sin(t * math.pi * 2 + ph * 1.4))
            y = int(cup_top - 40 - t * 230)
            pts.append((x, y))
        d.line(pts, fill=(255, 255, 255, 210), width=16, joint="curve")
    # saucer
    d.ellipse([cup_cx - 190, cup_bot + 10, cup_cx + 190, cup_bot + 70],
              fill=CUP_SHADE)
    # cup body (trapezoid)
    d.polygon([(cup_cx - 165, cup_top), (cup_cx + 165, cup_top),
               (cup_cx + 130, cup_bot), (cup_cx - 130, cup_bot)], fill=CUP)
    d.polygon([(cup_cx - 165, cup_top), (cup_cx + 165, cup_top),
               (cup_cx + 130, cup_bot), (cup_cx - 130, cup_bot)],
              outline=BROWN_DARK, width=8)
    # coffee surface with latte heart
    d.ellipse([cup_cx - 165, cup_top - 28, cup_cx + 165, cup_top + 28],
              fill=COFFEE)
    hx, hy = cup_cx, cup_top
    d.ellipse([hx - 42, hy - 22, hx - 4, hy + 8], fill=(255, 240, 220))
    d.ellipse([hx + 4, hy - 22, hx + 42, hy + 8], fill=(255, 240, 220))
    d.polygon([(hx - 42, hy - 4), (hx + 42, hy - 4), (hx, hy + 34)],
              fill=(255, 240, 220))
    # cup handle
    d.arc([cup_cx + 120, cup_top + 60, cup_cx + 260, cup_top + 210],
          270, 90, fill=BROWN_DARK, width=22)
    # stripe on cup
    d.polygon([(cup_cx - 152, cup_top + 110), (cup_cx + 152, cup_top + 110),
               (cup_cx + 144, cup_top + 150), (cup_cx - 144, cup_top + 150)],
              fill=PINK)

    # hand gripping the cup
    d.ellipse([cup_cx - 60, cup_bot - 60, cup_cx + 60, cup_bot + 40], fill=TEAL)
    d.ellipse([cup_cx - 60, cup_bot - 60, cup_cx + 60, cup_bot + 40],
              outline=TEAL_DARK, width=6)

    # --- sparkles and hearts floating --------------------------------------
    def sparkle(sx, sy, r, col=GOLD):
        d.polygon([(sx, sy - r), (sx + r // 4, sy - r // 4), (sx + r, sy),
                   (sx + r // 4, sy + r // 4), (sx, sy + r),
                   (sx - r // 4, sy + r // 4), (sx - r, sy),
                   (sx - r // 4, sy - r // 4)], fill=col)

    sparkle(cx - 560, 620, 46)
    sparkle(cx + 600, 560, 38)
    sparkle(cx + 660, 1080, 30)
    sparkle(cx - 700, 900, 28)
    sparkle(cx + 420, 320, 26)

    def heart(hx, hy, s, col=PINK):
        d.ellipse([hx - s, hy - s * 0.6, hx - s * 0.1, hy + s * 0.25], fill=col)
        d.ellipse([hx + s * 0.1, hy - s * 0.6, hx + s, hy + s * 0.25], fill=col)
        d.polygon([(hx - s, hy - s * 0.1), (hx + s, hy - s * 0.1),
                   (hx, hy + s)], fill=col)

    heart(cx + 640, 760, 34)
    heart(cx - 680, 1240, 26)

    # --- caption pill ------------------------------------------------------
    # caption pill: shrink font until the text fits inside the pill
    pill = [cx - 430, 1800, cx + 430, 1920]
    rr(d, pill, 60, fill=(255, 255, 255, 235))
    rr(d, pill, 60, outline=BROWN_DARK, width=5)
    text = "TINY ROBOT COFFEE BUDDY"
    size = 62
    while size > 20:
        try:
            # Font shipped in the repo (the grader image has no system fonts).
            font = ImageFont.truetype(
                os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "DejaVuSans-Bold.ttf"), size)
        except OSError:
            font = ImageFont.load_default()
            break
        tb = d.textbbox((0, 0), text, font=font)
        if tb[2] - tb[0] <= 780:
            break
        size -= 4
    tb = d.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    d.text((cx - tw / 2, 1860 - th / 2), text, font=font, fill=BROWN_DARK)

    # --- downscale to 1024 and save ----------------------------------------
    out = img.resize((1024, 1024), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, out.size,
          os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
