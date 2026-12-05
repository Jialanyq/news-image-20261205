#!/usr/bin/env python3
"""Draw a 1024x1024 newspaper front page for Saturday 5 December 2026.

Deterministic: no network, no clock, no randomness. Only Pillow + DejaVu.
Run:  python3 gen_image.py   -> writes entry.png next to this file.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 36
INK = (18, 18, 18)
SOFT = (90, 90, 90)
RULE = (18, 18, 18)
PAPER = (250, 247, 240)
ACCENT = (140, 30, 25)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, max_w):
    """Greedy word wrap; returns list of lines that all fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, f, fill=INK, leading=None):
    """Draw lines top-down; returns y just below the last line."""
    if leading is None:
        leading = int(f.size * 1.32)
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def draw_block(draw, text, x, y, f, max_w, fill=INK, max_lines=None):
    """Wrap + draw a paragraph; assert it fits the line budget."""
    lines = wrap(draw, text, f, max_w)
    if max_lines is not None:
        assert len(lines) <= max_lines, f"overflow: {lines!r} needs {len(lines)} lines"
    return draw_lines(draw, lines, x, y, f, fill=fill)


def rule(draw, y, weight=2, x0=None, x1=None):
    x0 = MARGIN if x0 is None else x0
    x1 = W - MARGIN if x1 is None else x1
    draw.rectangle([x0, y, x1, y + weight - 1], fill=RULE)
    return y + weight


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 26

    # ---------- Masthead ----------
    mast = font(SERIF_B, 70)
    title = "THE WORLD TODAY"
    tw = text_w(d, title, mast)
    d.text(((W - tw) / 2, y), title, font=mast, fill=INK)
    y += 82

    date_f = font(SANS_B, 17)
    date = "SATURDAY 5 DECEMBER 2026"
    dw = text_w(d, date, date_f)
    d.text(((W - dw) / 2, y), date, font=date_f, fill=ACCENT)
    y += 26

    tag_f = font(SERIF, 15)
    tag = "ONE DAY  ·  ONE PAGE  ·  THE WHOLE WORLD"
    gw = text_w(d, tag, tag_f)
    d.text(((W - gw) / 2, y), tag, font=tag_f, fill=SOFT)
    y += 26

    y = rule(d, y, 4)
    y = rule(d, y + 3, 1)
    y += 12

    # ---------- Lead story ----------
    kick_f = font(SANS_B, 13)
    d.text((MARGIN, y), "LEAD STORY", font=kick_f, fill=ACCENT)
    y += 22

    lead_head_f = font(SERIF_B, 33)
    lead_w = W - 2 * MARGIN
    y = draw_block(
        d,
        "At least 62 killed as unrest grips Indonesia's Papua region",
        MARGIN, y, lead_head_f, lead_w, max_lines=2,
    )
    y += 4
    lead_sum_f = font(SERIF, 16)
    y = draw_block(
        d,
        "At least 62 people were killed in unrest in Indonesia's Papua region "
        "this week, police said on Friday.",
        MARGIN, y, lead_sum_f, lead_w, max_lines=2,
    )
    y += 10
    y = rule(d, y, 1)
    y += 12

    # ---------- Three column stories ----------
    col_w = (W - 2 * MARGIN - 2 * 18) // 3
    col_x = [MARGIN, MARGIN + col_w + 18, MARGIN + 2 * (col_w + 18)]
    stories = [
        ("UKRAINE",
         "Russian strikes kill 25 in Ukraine and damage German embassy in Kyiv",
         "Russian strikes killed 25 people in Ukraine and damaged the German "
         "embassy building in Kyiv. Zelenskyy pressed allies for more interceptors."),
        ("RUSSIA",
         "Blast at Russia's top nuclear centre kills five; no radiation risk",
         "Five people were killed in an explosion and fire at Russia's largest "
         "nuclear research centre in Sarov. Authorities said there was no "
         "radiation risk from the blast."),
        ("STRAIT OF HORMUZ",
         "US destroys second Iranian sea drone in Strait of Hormuz",
         "US forces destroyed a second Iranian sea drone suspected of laying "
         "mines in the Strait of Hormuz. It was the second such strike in a week."),
    ]
    head_f = font(SERIF_B, 20)
    sum_f = font(SANS, 15)
    lab_f = font(SANS_B, 12)
    col_bottom = y
    for (label, head, summ), x in zip(stories, col_x):
        cy = y
        d.text((x, cy), label, font=lab_f, fill=ACCENT)
        cy += 20
        cy = draw_block(d, head, x, cy, head_f, col_w, max_lines=4)
        cy += 4
        cy = draw_block(d, summ, x, cy, sum_f, col_w, max_lines=5)
        col_bottom = max(col_bottom, cy)
    # vertical separators between columns
    for x in col_x[1:]:
        d.line([(x - 9, y), (x - 9, col_bottom)], fill=(200, 196, 188), width=1)
    y = col_bottom + 8
    y = rule(d, y, 1)
    y += 8

    # ---------- Around the World ----------
    sec_f = font(SANS_B, 16)
    d.text((MARGIN, y), "AROUND THE WORLD", font=sec_f, fill=INK)
    y += 24

    regions = [
        ("NORTH AMERICA", [
            "Ex-Trump adviser John Bolton is jailed for six months over classified information.",
            "US measles cases near 7,000 in 2026, triple last year's total.",
        ]),
        ("EUROPE", [
            "Christine Lagarde is elected chair of the World Economic Forum.",
            "Britain and France deny a purported leaders' call on Ukraine.",
        ]),
        ("MIDDLE EAST", [
            "Eisenkot rejects Netanyahu's unity offer as he nears forming a government.",
            "Heavy winter rain floods displaced persons' camps in Gaza.",
        ]),
        ("ASIA-PACIFIC", [
            "Kim Jong Un returns home after his first state visit to China in 44 years.",
            "India's central bank raises its key repo rate by 50 basis points to 6%.",
        ]),
        ("ECONOMY & TECH", [
            "The OECD projects global economic growth of 3.2% in 2026.",
            "Trump says the US leads the AI race as TSMC pledges another $100bn.",
        ]),
        ("CLIMATE & WORLD", [
            "A supersized El Niño will persist into 2027, prolonging extreme-weather risk (WMO).",
            "King Charles III and tech leaders unveil principles on AI risks.",
        ]),
        ("LATIN AMERICA & SPORT", [
            "Cuba condemns a 'flagrant' airspace violation after a jet flies over Havana.",
            "World Chess Championship 2026: Gukesh draws Game 7 against Sindarov.",
        ]),
        ("AFRICA", [
            "Ebola outbreak tops 12,500 cases with 6,166 deaths, Africa CDC says.",
            "US Supreme Court will not stop the Fort Hood attacker's execution.",
        ]),
    ]

    brief_w = (W - 2 * MARGIN - 24) // 2
    brief_x = [MARGIN, MARGIN + brief_w + 24]
    reg_f = font(SANS_B, 12)
    brief_f = font(SANS, 12)
    half = 4
    world_bottom = y
    for side in range(2):
        by = y
        for region, items in regions[side * half:(side + 1) * half]:
            d.text((brief_x[side], by), region, font=reg_f, fill=ACCENT)
            by += 17
            for item in items:
                by = draw_block(d, "•  " + item, brief_x[side], by,
                                brief_f, brief_w, max_lines=2)
                by += 2
            by += 6
        world_bottom = max(world_bottom, by)
    y = world_bottom + 4
    y = rule(d, y, 1)
    y += 10

    # ---------- The Day in Numbers ----------
    d.text((MARGIN, y), "THE DAY IN NUMBERS", font=sec_f, fill=INK)
    y += 26
    numbers = [
        ("62", "killed in unrest in Indonesia's Papua region"),
        ("25", "killed in Russian airstrikes on Ukraine"),
        ("3.2%", "OECD forecast for global economic growth in 2026"),
        ("12,500+", "Ebola cases in the outbreak, with 6,166 deaths"),
        ("$100bn", "TSMC's new pledge as the AI race heats up"),
    ]
    num_f = font(SERIF_B, 26)
    lab2_f = font(SANS, 11)
    cell_w = (W - 2 * MARGIN) // 5
    num_bottom = y
    for i, (num, label) in enumerate(numbers):
        cx = MARGIN + i * cell_w
        nw = text_w(d, num, num_f)
        d.text((cx + (cell_w - nw) / 2, y), num, font=num_f, fill=ACCENT)
        ny = y + 34
        # centred label lines under the number
        lab_lines = wrap(d, label, lab2_f, cell_w - 8)
        assert len(lab_lines) <= 3, f"number label overflow: {lab_lines!r}"
        for line in lab_lines:
            lw = text_w(d, line, lab2_f)
            d.text((cx + (cell_w - lw) / 2, ny), line, font=lab2_f, fill=INK)
            ny += int(lab2_f.size * 1.32)
        num_bottom = max(num_bottom, ny)
    y = num_bottom + 10
    y = rule(d, y, 1)
    y += 8

    # ---------- Footer ----------
    foot_f = font(SANS, 11)
    foot = ("Compiled from reports published on 5 December 2026  ·  Sources include "
            "Reuters, AP, Al Jazeera, Xinhua, WMO, Africa CDC and OECD.")
    fw = text_w(d, foot, foot_f)
    assert fw <= W - 2 * MARGIN, "footer too wide"
    d.text(((W - fw) / 2, y), foot, font=foot_f, fill=SOFT)
    y += 16

    assert y <= H - 12, f"layout overflow: ended at y={y}"
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}  {W}x{H}  bottom y={y}")


if __name__ == "__main__":
    main()
