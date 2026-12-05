#!/usr/bin/env python3
"""Build-time renderer for the 5 December 2026 news card.

Draws a 1024x1024 broadsheet front page (masthead, full-width hero
photo, lead story, 2x2 grid of four more stories, Also Today strip)
with PIL and the bundled Noto fonts, then writes entry.png beside
this script. The grader entrypoint (main.py) only copies that PNG,
because the sandbox provides the standard library alone.

Usage: python3 render_card.py [output_path]
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(ROOT, "fonts")
HERO_FILE = os.path.join(ROOT, "assets", "hero.jpg")

# Palette (editorial-news-card-design skill, broadsheet variant)
PAPER = (245, 242, 235)
INK = (20, 19, 16)
RED = (166, 28, 36)
BAND = (234, 229, 219)
HAIRLINE = (216, 210, 196)
BODY_GREY = (75, 70, 60)
META_GREY = (107, 103, 92)
FAINT = (138, 133, 120)

SIZE = 1024
MARGIN = 48
INNER = SIZE - 2 * MARGIN  # 928 px of usable width

MASTHEAD = "THE DAILY BRIEF"
META_LINE = "WORLD \u2022 SATURDAY, DECEMBER 5, 2026"

LEAD_KICKER = "LEAD STORY \u2022 MIDDLE EAST"
LEAD_HEADLINE = "Fighter Down Over Hormuz; Drone Boat Rescues Pilot"
LEAD_SAPO = "US F-16 lost over strait carrying a fifth of the world's oil, officials say."
HERO_CAPTION = "A fighter over the Strait of Hormuz, where tankers struck naval mines."

# (numeral, category, headline, sapo)
GRID = [
    ("02", "NUCLEAR \u2022 RUSSIA",
     "Blast at Sarov Nuclear Centre Kills Five",
     "Officials say no radiation risk; UN watchdog seeks details."),
    ("03", "MARKETS \u2022 TECHNOLOGY",
     "Nvidia Delays Filing; AI Shares Tumble",
     "Nasdaq falls 2.4% as board probe unsettles investors."),
    ("04", "UNITED STATES \u2022 JUSTICE",
     "First Military Execution Since 1961",
     "Court clears Fort Hood firing squad for Saturday."),
    ("05", "UKRAINE \u2022 EUROPE",
     "Kyiv Under Fresh Ballistic Barrage",
     "Capital has barely half the power it needs this winter."),
]

ALSO_TODAY = [
    ("USA", "Ex-adviser John Bolton jailed six months over classified files"),
    ("North Korea", "Kim Jong Un returns home after China state visit"),
    ("Gaza", "Winter rains flood displacement camps, UN warns"),
]

FOOTER = "Sources: AP \u2022 Reuters \u2022 BBC \u2022 Al Jazeera"

_FONT_FILES = {
    "display": "NotoSerifDisplay-Black.ttf",
    "display_bold": "NotoSerifDisplay-Bold.ttf",
    "serif_bold": "NotoSerif-Bold.ttf",
    "sans": "NotoSans-Regular.ttf",
    "sans_bold": "NotoSans-Bold.ttf",
    "sans_semi": "NotoSans-SemiBold.ttf",
}
_cache = {}


def typeface(style, px):
    key = (style, px)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, _FONT_FILES[style]), px)
    return _cache[key]


def tracked(draw, x, y, text, fnt, colour, spacing, anchor="left"):
    """Draw letter-spaced text; returns the total width used."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + spacing * max(0, len(text) - 1)
    if anchor == "center":
        x -= total / 2
    elif anchor == "right":
        x -= total
    cursor = x
    for ch, w in zip(text, widths):
        draw.text((cursor, y), ch, font=fnt, fill=colour)
        cursor += w + spacing
    return total


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def cover_crop(img, width, height, v_bias=0.5):
    """Crop img to the target aspect, then resize to fit.

    v_bias picks where the vertical window sits: 0 keeps the top of
    the frame, 1 keeps the bottom. The hero photo needs a low bias
    so the jet stays in frame while the tanker enters at the base.
    """
    src_w, src_h = img.size
    scale = max(width / src_w, height / src_h)
    new_w, new_h = int(src_w * scale + 0.5), int(src_h * scale + 0.5)
    resized = img.resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - width) // 2
    top = int((new_h - height) * v_bias)
    return resized.crop((left, top, left + width, top + height))


def render(out_path):
    canvas = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(canvas)
    y = 30

    # --- Masthead -------------------------------------------------------
    mast_font = typeface("display", 56)
    tracked(draw, SIZE / 2, y, MASTHEAD, mast_font, INK, 1.5, anchor="center")
    y += 70
    tracked(draw, SIZE / 2, y, META_LINE, typeface("sans_bold", 16), META_GREY, 2.2, anchor="center")
    y += 28
    draw.line([(MARGIN, y), (MARGIN + INNER, y)], fill=INK, width=5)
    draw.line([(MARGIN, y + 8), (MARGIN + INNER, y + 8)], fill=INK, width=1)
    y += 22

    # --- Hero photo + caption ------------------------------------------
    hero_h = 278
    hero = cover_crop(Image.open(HERO_FILE).convert("RGB"), INNER, hero_h, v_bias=0.48)
    canvas.paste(hero, (MARGIN, y))
    y += hero_h + 7
    draw.text((MARGIN, y), HERO_CAPTION, font=typeface("sans", 14), fill=FAINT)
    y += 25

    # --- Lead story -----------------------------------------------------
    tracked(draw, MARGIN, y, LEAD_KICKER, typeface("sans_bold", 16), RED, 1.8)
    y += 24
    lead_font = typeface("display", 42)
    for line in wrap(draw, LEAD_HEADLINE, lead_font, INNER):
        draw.text((MARGIN, y), line, font=lead_font, fill=INK)
        y += 47
    y += 1
    draw.text((MARGIN, y), LEAD_SAPO, font=typeface("sans", 18), fill=BODY_GREY)
    y += 30

    # --- 2x2 grid --------------------------------------------------------
    draw.line([(MARGIN, y), (MARGIN + INNER, y)], fill=HAIRLINE, width=1)
    col_w = INNER // 2
    row_h = 124
    for idx, (num, cat, headline, sapo) in enumerate(GRID):
        col, row = idx % 2, idx // 2
        cx = MARGIN + col * col_w
        cy = y + row * row_h
        pad_l = 0 if col == 0 else 26
        pad_r = 26 if col == 0 else 0
        text_w = col_w - pad_l - pad_r
        tx = cx + pad_l
        ty = cy + 14
        num_font = typeface("display", 32)
        draw.text((tx, ty), num, font=num_font, fill=RED)
        num_w = draw.textlength(num, font=num_font)
        tracked(draw, tx + num_w + 12, ty + 12, cat, typeface("sans_bold", 12), FAINT, 1.4)
        ty += 44
        head_font = typeface("serif_bold", 22)
        for line in wrap(draw, headline, head_font, text_w)[:2]:
            draw.text((tx, ty), line, font=head_font, fill=INK)
            ty += 26
        sapo_font = typeface("sans", 15)
        for line in wrap(draw, sapo, sapo_font, text_w)[:2]:
            draw.text((tx, ty), line, font=sapo_font, fill=BODY_GREY)
            ty += 20
        if col == 1:
            draw.line([(cx, cy + 8), (cx, cy + row_h - 8)], fill=HAIRLINE, width=1)
    y += 2 * row_h
    draw.line([(MARGIN, y), (MARGIN + INNER, y)], fill=HAIRLINE, width=1)

    # --- Also Today band -------------------------------------------------
    y += 14
    band_h = 110
    draw.rectangle([MARGIN, y, MARGIN + INNER, y + band_h], fill=BAND)
    draw.line([(MARGIN, y), (MARGIN + INNER, y)], fill=RED, width=3)
    by = y + 11
    tracked(draw, MARGIN + 22, by, "ALSO TODAY", typeface("sans_bold", 15), RED, 1.8)
    by += 24
    for place, brief in ALSO_TODAY:
        label = place + " \u2014 "
        draw.text((MARGIN + 22, by), label, font=typeface("sans_bold", 16), fill=INK)
        lw = draw.textlength(label, font=typeface("sans_bold", 16))
        draw.text((MARGIN + 22 + lw, by), brief, font=typeface("sans", 16), fill=BODY_GREY)
        by += 23
    y += band_h + 12

    # --- Footer -----------------------------------------------------------
    draw.line([(MARGIN, y), (MARGIN + INNER, y)], fill=HAIRLINE, width=1)
    y += 10
    foot_font = typeface("sans", 14)
    fw = draw.textlength(FOOTER, font=foot_font)
    draw.text(((SIZE - fw) / 2, y), FOOTER, font=foot_font, fill=FAINT)

    canvas.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    dest = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "entry.png")
    render(dest)
    print("wrote", dest, os.path.getsize(dest), "bytes")
