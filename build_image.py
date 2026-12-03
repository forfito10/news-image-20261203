#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news poster (1024x1024, deterministic).

Layout, my own design: newspaper masthead, a four-moment timeline strip,
six feature cards with hand-drawn pictograms, eight briefs in two columns,
and a footer that keeps three famous non-3-December stories out of the day.

Run:  python3 build_image.py [output-path]
Default output is entry.png next to this file. Pillow only.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

INK = (18, 24, 33)
PAPER = (248, 244, 236)
CARD = (255, 255, 255)
RED = (178, 34, 30)
BLUE = (29, 78, 137)
GOLD = (176, 124, 20)
GREY = (96, 100, 108)
FAINT = (214, 208, 196)
TEAL = (16, 110, 104)

W = H = 1024
MARGIN = 26


def load(size, bold=False, serif=False):
    name = "DejaVuSerif-Bold.ttf" if serif else (
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def wrap(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width` pixels."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def para(draw, xy, text, font, color, width, leading):
    """Draw wrapped text; returns the y just below the last line."""
    x, y = xy
    for line in wrap(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=color)
        y += leading
    return y


def burst(draw, cx, cy, r_out, r_in, spikes, fill):
    """Starburst polygon centred on (cx, cy)."""
    import math
    pts = []
    for i in range(spikes * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / spikes - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def draw_pictogram(draw, kind, box):
    """A small flat pictogram inside box=(x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "blast":
        burst(draw, cx, cy, 30, 13, 9, (232, 126, 32))
        burst(draw, cx, cy, 18, 8, 9, (245, 196, 66))
        draw.rectangle([x0 + 6, y1 - 14, x1 - 6, y1 - 6], fill=INK)
        draw.rectangle([x0 + 12, y1 - 24, x0 + 22, y1 - 14], fill=INK)
        draw.rectangle([x1 - 22, y1 - 22, x1 - 12, y1 - 14], fill=INK)
    elif kind == "thermo":
        draw.rounded_rectangle([cx - 9, y0 + 4, cx + 9, y1 - 16],
                               radius=9, outline=INK, width=3)
        draw.ellipse([cx - 15, y1 - 26, cx + 15, y1 + 2],
                     fill=RED, outline=INK, width=3)
        draw.rectangle([cx - 4, y0 + 12, cx + 4, y1 - 16], fill=RED)
        draw.line([cx + 14, y0 + 12, cx + 20, y0 + 12], fill=INK, width=2)
        draw.line([cx + 14, y0 + 24, cx + 20, y0 + 24], fill=INK, width=2)
    elif kind == "shield":
        draw.polygon([(cx, y0 + 4), (x1 - 4, y0 + 12), (x1 - 4, cy + 8),
                      (cx, y1 - 2), (x0 + 4, cy + 8), (x0 + 4, y0 + 12)],
                     outline=BLUE, width=4)
        burst(draw, cx, cy - 2, 12, 5, 5, GOLD)
    elif kind == "flags":
        draw.line([x0 + 10, y0 + 4, x0 + 10, y1 - 4], fill=INK, width=3)
        draw.line([x1 - 10, y0 + 10, x1 - 10, y1 - 4], fill=INK, width=3)
        draw.polygon([(x0 + 10, y0 + 4), (cx + 2, y0 + 4),
                      (cx - 4, y0 + 18), (x0 + 10, y0 + 18)], fill=RED)
        draw.polygon([(x1 - 10, y0 + 10), (cx - 2, y0 + 10),
                      (cx + 4, y0 + 24), (x1 - 10, y0 + 24)], fill=BLUE)
    elif kind == "rings":
        draw.ellipse([x0 + 4, y0 + 10, cx + 10, y1 - 10],
                     outline=TEAL, width=5)
        draw.ellipse([cx - 10, y0 + 10, x1 - 4, y1 - 10],
                     outline=RED, width=5)
    elif kind == "crate":
        draw.rectangle([x0 + 6, y0 + 12, x1 - 6, y1 - 6],
                       outline=INK, width=3)
        draw.line([x0 + 6, y0 + 12, x1 - 6, y1 - 6], fill=INK, width=2)
        draw.line([x1 - 6, y0 + 12, x0 + 6, y1 - 6], fill=INK, width=2)
        draw.rectangle([cx - 12, y0 + 2, cx + 12, y0 + 12],
                       fill=GOLD, outline=INK, width=2)


TIMELINE = [
    ("01:59", "RIYADH",
     "Intercepted Houthi missile debris hits an office tower; 4 hurt."),
    ("SEOUL", "TOP COURT",
     "Top court makes Kim Keon Hee's five-year gifts term final."),
    ("ABU DHABI", "SUDAN",
     "The UAE quits the four-nation group trying to end Sudan's war."),
    ("20:14 UTC", "SPACE",
     "Europa Clipper swings past Earth, 3,200 km up, en route to Jupiter."),
]

FEATURES = [
    ("blast", RED, "KYIV UNDER FIRE",
     "Russian drones and missiles kill at least 24 across Ukraine; the German embassy in Kyiv is damaged. 10 dead in Kyiv, 6 at a Kharkiv bus station."),
    ("thermo", RED, "A 2\u00b0C NOVEMBER",
     "November 2026 averages 2.05\u00b0C above pre-industrial \u2014 the first month ever past 2\u00b0C."),
    ("shield", BLUE, "NATO WARNS OF SPILLOVER",
     "At NATO talks in Brussels, US Secretary of State Rubio warns Russia's war could spread into NATO territory."),
    ("flags", BLUE, "KIM LEAVES CHINA",
     "Kim Jong Un ends his state visit to China and heads home after talks in Beijing."),
    ("rings", TEAL, "EISENKOT'S PACTS",
     "Gadi Eisenkot signs coalition pacts, redrawing Israel's opposition alliances."),
    ("crate", GOLD, "SYRIA CLEARED FOR US AID",
     "Trump clears Syria for US military aid, opening the door to Pentagon support for Damascus."),
]

BRIEFS = [
    ("MAURITANIA", "Migrant boat from Senegal runs aground off Mauritania; more than 100 feared dead."),
    ("MALAYSIA", "Court clears ex-PM Muhyiddin Yassin of sedition after a royal pardon."),
    ("INDONESIA", "At least 17 killed in unrest in Papua."),
    ("NEPAL", "3,915 missing from August's glacier flood declared dead, including 623 foreigners."),
    ("GAZA", "Storms flood 20,000 tents sheltering displaced families."),
    ("FORT HOOD", "Appeals court clears the execution of Nidal Hasan, the 2009 shooter, for Saturday."),
    ("EPSTEIN FILES", "Congress passes a bill forcing the Justice Dept. to release more Epstein files."),
    ("NVIDIA", "CEO Jensen Huang faces Congress over AI chips reaching China."),
]

NOT_TODAY = ("Warren Buffett died 1 Dec \u00b7 Michael Caine died 1 Dec \u00b7 "
             "Kim Jong Un reached Beijing 1 Dec \u00b7 LNG carrier hit near Hormuz 2 Dec")


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, W - 13, H - 13], outline=INK, width=3)
    d.rectangle([18, 18, W - 19, H - 19], outline=FAINT, width=1)

    # ---- Masthead ----
    kick = load(14, bold=True)
    d.text((W // 2, 34), "T H E   W O R L D   I N   O N E   D A Y",
           font=kick, fill=RED, anchor="ma")
    title = load(46, serif=True)
    d.text((W // 2, 56), "Thursday, 3 December 2026",
           font=title, fill=INK, anchor="ma")
    sub = load(16)
    d.text((W // 2, 112),
           "Eighteen stories, verified \u2014 from Riyadh at 01:59 to a spacecraft's swing past Earth at 20:14 UTC",
           font=sub, fill=GREY, anchor="ma")
    d.line([MARGIN, 138, W - MARGIN, 138], fill=INK, width=2)
    d.line([MARGIN, 142, W - MARGIN, 142], fill=INK, width=1)

    # ---- Timeline strip: the day in four moments ----
    label = load(14, bold=True)
    d.text((MARGIN, 154), "THE DAY IN FOUR MOMENTS", font=label, fill=RED)
    cell_w, gap = 236, 12
    y0, y1 = 172, 268
    time_f, tag_f, body_f = load(17, bold=True), load(12, bold=True), load(12)
    for i, (when, tag, text) in enumerate(TIMELINE):
        x0 = MARGIN + i * (cell_w + gap)
        d.rectangle([x0, y0, x0 + cell_w, y1], fill=CARD, outline=INK, width=1)
        d.rectangle([x0, y0, x0 + cell_w, y0 + 5], fill=RED)
        d.text((x0 + 10, y0 + 12), when, font=time_f, fill=RED)
        d.text((x0 + 10, y0 + 34), tag, font=tag_f, fill=BLUE)
        para(d, (x0 + 10, y0 + 52), text, body_f, INK, cell_w - 20, 15)

    # ---- Six feature cards ----
    d.text((MARGIN, 280), "THE BIG STORIES", font=label, fill=RED)
    card_w, card_h, cg = 314, 150, 12
    head_f, cardbody_f = load(16, bold=True), load(13)
    cy0 = 300
    for idx, (icon, accent, head, body) in enumerate(FEATURES):
        row, col = divmod(idx, 3)
        x0 = MARGIN + col * (card_w + cg)
        y0 = cy0 + row * (card_h + cg)
        d.rectangle([x0, y0, x0 + card_w, y0 + card_h],
                    fill=CARD, outline=INK, width=1)
        d.rectangle([x0, y0, x0 + card_w, y0 + 6], fill=accent)
        draw_pictogram(d, icon, (x0 + 8, y0 + 14, x0 + 72, y0 + 78))
        hx = x0 + 80
        hy = para(d, (hx, y0 + 14), head, head_f, INK, card_w - 90, 19)
        para(d, (x0 + 10, y0 + 80), body, cardbody_f, INK, card_w - 20, 15)

    # ---- Eight briefs, two columns ----
    by = cy0 + 2 * card_h + cg + 12
    d.text((MARGIN, by), "IN BRIEF \u2014 EIGHT MORE FROM 3 DECEMBER",
           font=label, fill=RED)
    brief_y = by + 26
    col_w = (W - 2 * MARGIN - 20) // 2
    lead_f, brief_f = load(14, bold=True), load(13)
    for idx, (lead, text) in enumerate(BRIEFS):
        col, row = divmod(idx, 4)
        x0 = MARGIN + col * (col_w + 20)
        y0 = brief_y + row * 60
        d.text((x0, y0), "\u2022  " + lead, font=lead_f, fill=INK)
        para(d, (x0 + 16, y0 + 20), text, brief_f, INK, col_w - 16, 15)
        if row < 3:
            d.line([x0, y0 + 54, x0 + col_w, y0 + 54], fill=FAINT, width=1)

    # ---- Footer: what is NOT 3 December ----
    fy = brief_y + 4 * 60 + 8
    d.line([MARGIN, fy, W - MARGIN, fy], fill=INK, width=2)
    d.text((MARGIN, fy + 10), "NOT 3 DECEMBER \u2014 do not mistake these for today's news:",
           font=load(13, bold=True), fill=RED)
    para(d, (MARGIN, fy + 32), NOT_TODAY, load(13), INK, W - 2 * MARGIN, 16)
    d.text((W // 2, H - 42),
           "All 18 stories first reported 3 Dec 2026  \u00b7  Drawn by code \u2014 no photographs  \u00b7  make.fun news-image-20261203",
           font=load(12), fill=GREY, anchor="ma")
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "entry.png")
    img = render()
    img.save(out, format="PNG")
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
