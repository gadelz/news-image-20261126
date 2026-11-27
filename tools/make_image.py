#!/usr/bin/env python3
"""Generate a single world-news poster for Thursday 26 November 2026.

Draws everything from scratch with PIL (no images downloaded from the web).
Output: assets/entry.png (1024x1024, PNG, well under 1 MiB).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG_TOP = (13, 20, 34)      # deep ink navy
BG_BOTTOM = (9, 14, 24)
INK = (242, 245, 250)      # off-white text
MUTED = (150, 161, 178)    # secondary gray
AMBER = (255, 179, 0)      # signal accent
RULE = (44, 56, 78)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, txt, f):
    return draw.textlength(txt, font=f)


def wrap(draw, txt, f, max_w):
    words = txt.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rrect(draw, box, r, fill):
    draw.rounded_rectangle(box, radius=r, fill=fill)


# ---- palette for category chips (muted but distinct on dark) ----
CAT_COLOR = {
    "EUROPE": (224, 86, 86),
    "ECONOMY": (91, 155, 213),
    "MIDDLE EAST": (240, 160, 48),
    "CLIMATE": (87, 184, 122),
    "SPACE": (169, 123, 214),
    "AFRICA": (53, 176, 176),
}

STORIES = [
    ("EUROPE", "Russian barrage hits Kyiv & Kharkiv; NATO and Trump warn Moscow"),
    ("ECONOMY", "Trump proposes up to 40% tariffs on 14 partners over overcapacity"),
    ("MIDDLE EAST", "Iran says tankers hit mines near Hormuz; Houthis strike Saudi refinery"),
    ("MIDDLE EAST", "UN tribunal backs sacked Gaza staff; Israeli strikes kill nine"),
    ("CLIMATE", "First six straight days 2\u00b0C above pre-industrial levels"),
    ("SPACE", "China's Shenzhou-24 carries first foreign astronaut to Tiangong"),
    ("AFRICA", "Fuel-tanker blaze on Cairo highway kills at least 31"),
]


def build():
    img = Image.new("RGB", (W, H))
    # subtle vertical gradient background
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)

    M = 64  # side margin
    content_w = W - 2 * M

    f_small = font(SANS, 26)
    f_small_b = font(SANS_BOLD, 26)
    f_date = font(SANS_BOLD, 168)
    f_date_sub = font(SANS_BOLD, 54)
    f_day = font(SANS_BOLD, 30)
    f_num = font(SANS_BOLD, 34)
    f_chip = font(SANS_BOLD, 19)
    f_lab = font(SANS_BOLD, 27)
    f_foot = font(SANS, 22)

    # ---- top accent bar ----
    d.rectangle([(0, 0), (W, 10)], fill=AMBER)

    # ---- masthead ----
    d.text((M, 56), "WORLD NEWS", font=f_small_b, fill=AMBER)
    # giant day number, with the month/year and weekday beside it
    d.text((M, 92), "26", font=f_date, fill=INK)
    tx = M + 300
    d.text((tx, 122), "NOVEMBER 2026", font=f_date_sub, fill=INK)
    d.text((tx, 196), "THURSDAY", font=f_day, fill=MUTED)
    y = 272
    d.line([(M, y), (M + content_w, y)], fill=RULE, width=3)
    y += 40

    # ---- stories ----
    row_h = 92
    start = y
    for i, (cat, label) in enumerate(STORIES):
        top = start + i * row_h
        # number
        d.text((M, top), f"{i+1:02d}", font=f_num, fill=AMBER)
        num_w = text_w(d, f"{i+1:02d}", f_num)
        # category chip
        cx = M + num_w + 34
        chip = CAT_COLOR[cat]
        chip_txt = cat
        cw = text_w(d, chip_txt, f_chip) + 26
        rrect(d, (cx, top + 4, cx + cw, top + 40), 10, chip)
        d.text((cx + 13, top + 6), chip_txt, font=f_chip, fill=(255, 255, 255))
        # label (wraps to 2 lines)
        lab_x = cx + cw + 22
        lab_w = M + content_w - lab_x
        lines = wrap(d, label, f_lab, lab_w)
        ty = top + 2
        for ln in lines:
            d.text((lab_x, ty), ln, font=f_lab, fill=INK)
            ty += 36

    # ---- footer ----
    foot_y = start + len(STORIES) * row_h + 22
    d.line([(M, foot_y), (M + content_w, foot_y)], fill=RULE, width=2)
    d.text((M, foot_y + 16),
           "THE DAY'S WORLD NEWS IN ONE IMAGE  \u00b7  26 NOVEMBER 2026",
           font=f_foot, fill=MUTED)

    return img


def main():
    img = build()
    os.makedirs("assets", exist_ok=True)
    out = "assets/entry.png"
    img.save(out, format="PNG", optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
