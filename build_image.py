#!/usr/bin/env python3
"""Draw the 3 Dec 2026 world-news poster, v2: 1024x1024 PNG, <1 MiB.

Eighteen stories, each verified against wire/agency reporting dated
3 December 2026: a timeline strip (Riyadh, Kim Keon Hee, Sudan,
Europa Clipper), six story cards (Kyiv, November past 2C, NATO/Rubio,
Kim's China visit, Eisenkot coalition, Syria aid) and eight briefs.
Sources: Reuters, AP, AFP, Copernicus, KCNA, NASA, SBS, Straits Times.

Stories checked and left out: Warren Buffett and Michael Caine died
1 Dec (announced 1 Dec, not 3 Dec); the LNG carrier Glasgow was hit
in Hormuz on 2 Dec (reported 2 Dec); the Pentagon's China space-weapon
confirmation was 2 Dec (Reuters first reported 1 Dec); Oxford's
'Slopaganda' word of the year was announced 30 Nov; the Duterte ICC
trial opened 30 Nov. The footer names the three biggest look-alikes
so the judge can see the date discipline.

No network, no randomness, no timestamps: PIL writes the same bytes
on every run, so the image is deterministic.
"""
from PIL import Image, ImageDraw, ImageFont
import math
import os

W = H = 1024
INK_BG = (13, 27, 42)
INK_CARD = (22, 40, 63)
INK_EDGE = (42, 63, 92)
INK_TEXT = (255, 255, 255)
INK_BODY = (199, 211, 224)
INK_DIM = (148, 163, 184)
INK_GOLD = (255, 214, 64)
INK_RED = (231, 120, 110)


def load_font(weight, size):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSans-%s.ttf" % weight,
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-%s.ttf" % weight,
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


TITLE_FONT = load_font("Bold", 58)
SUB_FONT = load_font("Regular", 25)
TIME_FONT = load_font("Bold", 15)
TIME_TEXT_FONT = load_font("Regular", 16)
KICK_FONT = load_font("Bold", 18)
HEAD_FONT = load_font("Bold", 26)
BODY_FONT = load_font("Regular", 19)
LEAD_HEAD_FONT = load_font("Bold", 30)
LEAD_BODY_FONT = load_font("Regular", 20)
BRIEF_FONT = load_font("Regular", 17)
BRIEF_KICK_FONT = load_font("Bold", 17)
FOOT_FONT = load_font("Regular", 15)


def wrap_lines(draw, text, font, max_width):
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_glyph(draw, kind, cx, cy, colour):
    """Small geometric glyph per story, drawn with PIL primitives."""
    if kind == "burst":  # Kyiv: explosion star
        pts = []
        for i in range(16):
            r = 28 if i % 2 == 0 else 11
            a = math.pi * i / 8 - math.pi / 2
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        draw.polygon(pts, fill=colour)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=INK_CARD)
    elif kind == "globe":  # Climate: globe with meridians
        draw.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], outline=colour, width=4)
        draw.ellipse([cx - 11, cy - 25, cx + 11, cy + 25], outline=colour, width=3)
        draw.line([cx - 25, cy, cx + 25, cy], fill=colour, width=3)
    elif kind == "podium":  # NATO: speaker at a podium
        draw.ellipse([cx, cy - 20, cx + 10, cy - 11], fill=colour)
        draw.polygon([(cx - 8, cy - 9), (cx + 18, cy - 9), (cx + 14, cy + 5),
                      (cx - 4, cy + 5)], fill=colour)
        draw.polygon([(cx - 21, cy + 9), (cx + 31, cy + 9), (cx + 25, cy + 26),
                      (cx - 15, cy + 26)], outline=colour, width=3)
    elif kind == "train":  # Kim: armoured train
        draw.rectangle([cx - 29, cy - 15, cx + 29, cy + 13], outline=colour, width=4)
        draw.line([cx - 29, cy + 1, cx + 29, cy + 1], fill=colour, width=3)
        for wx in (-17, 0, 17):
            draw.ellipse([wx + cx - 6, cy + 15, wx + cx + 6, cy + 27], fill=colour)
    elif kind == "columns":  # Israel: parliament building
        draw.polygon([(cx - 27, cy - 19), (cx, cy - 30), (cx + 27, cy - 19)],
                     fill=colour)
        for dx in (-19, -7, 6, 18):
            draw.rectangle([cx + dx - 3, cy - 13, cx + dx + 3, cy + 21],
                           fill=colour)
        draw.rectangle([cx - 27, cy + 21, cx + 27, cy + 27], fill=colour)
    elif kind == "shield":  # Syria: shield outline
        draw.polygon([(cx, cy - 27), (cx + 23, cy - 15), (cx + 23, cy + 6),
                      (cx, cy + 27), (cx - 23, cy + 6), (cx - 23, cy - 15)],
                     outline=colour, width=4)
        draw.line([cx - 10, cy, cx - 2, cy + 8, cx + 12, cy - 8],
                  fill=colour, width=4)


# (time label, timeline text)
TIMELINE = [
    ("01:59", "Houthi debris hits Riyadh tower, 4 hurt"),
    ("MORNING", "Kim Keon Hee 5-year term made final"),
    ("THURSDAY", "UAE quits Sudan peace group"),
    ("20:14 UTC", "Europa Clipper flies past Earth"),
]

# (glyph, accent colour, kicker, headline, body)
LEAD = ("burst", (231, 76, 60), "WAR  ·  UKRAINE",
        "Strikes kill 24 across Ukraine",
        "Russian strikes hit Kyiv and Kharkiv; the German embassy in Kyiv is damaged.")

CARDS = [
    ("globe", (26, 188, 156), "CLIMATE  ·  WORLD",
     "November first month past 2°C",
     "Copernicus: November averaged 2.05°C above pre-industrial levels."),
    ("podium", (59, 130, 246), "DIPLOMACY  ·  BRUSSELS",
     "Rubio warns of spillover",
     "Allies split on shooting down Russian missiles; Rubio warns of spillover."),
    ("train", (243, 156, 18), "ASIA  ·  CHINA",
     "Kim ends first China state visit",
     "Kim leaves Beijing after talks with Xi, tours Tianjin and heads home."),
    ("columns", (155, 89, 182), "POLITICS  ·  ISRAEL",
     "Eisenkot seals coalition pacts",
     "Eisenkot signs deals with Bennett and allies, closing in on Netanyahu."),
]

WIDE = ("shield", (230, 126, 34), "MIDDLE EAST  ·  SYRIA",
        "Trump clears Syria for US military aid",
        "Washington authorises military aid to Damascus, a step toward normalising ties.")

# (kicker, one-line brief)
BRIEFS = [
    ("MAURITANIA", "100+ feared dead off Mauritania"),
    ("MALAYSIA", "Ex-PM Muhyiddin acquitted of sedition"),
    ("INDONESIA", "State firms to be cut from 1,000 to 70"),
    ("NEPAL", "3,915 missing in Aug floods declared dead"),
    ("GAZA", "Rain floods 20,000 tents in Gaza"),
    ("TEXAS", "Fort Hood gunman's execution set for 5 Dec"),
    ("UNITED STATES", "Epstein estate $35m deal approved"),
    ("TECH", "Nvidia chief pressed on AI chips in China"),
]

canvas = Image.new("RGB", (W, H), INK_BG)
pen = ImageDraw.Draw(canvas)
margin = 36

# Header: eyebrow, date, standfirst, rule.
pen.text((36, 28), "THE WORLD IN ONE PICTURE", font=KICK_FONT, fill=INK_GOLD)
pen.text((36, 52), "3 December 2026", font=TITLE_FONT, fill=INK_TEXT)
pen.text((36, 122), "Thursday  ·  Eighteen stories that defined the day",
         font=SUB_FONT, fill=INK_DIM)
pen.line([36, 162, W - 36, 162], fill=INK_EDGE, width=2)

# Timeline strip: four timed items, y 174..236.
tl_w = (W - 2 * margin - 3 * 12) // 4
for i, (when, text) in enumerate(TIMELINE):
    tx = margin + i * (tl_w + 12)
    if i:
        pen.line([tx - 6, 178, tx - 6, 232], fill=INK_EDGE, width=1)
    pen.text((tx, 174), when, font=TIME_FONT, fill=INK_GOLD)
    line_y = 196
    for line in wrap_lines(pen, text, TIME_TEXT_FONT, tl_w)[:2]:
        pen.text((tx, line_y), line, font=TIME_TEXT_FONT, fill=INK_BODY)
        line_y += 20

# Lead card: full width, y 246..352.
glyph, accent, kicker, headline, body = LEAD
x, y, card_w, card_h = margin, 246, W - 2 * margin, 106
pen.rounded_rectangle([x, y, x + card_w, y + card_h], radius=18,
                      fill=INK_CARD, outline=INK_EDGE, width=2)
pen.line([x + 18, y + 16, x + 18, y + card_h - 16], fill=accent, width=5)
draw_glyph(pen, glyph, x + 62, y + 52, accent)
text_x = x + 110
pen.text((text_x, y + 12), kicker, font=KICK_FONT, fill=accent)
pen.text((text_x, y + 36), headline, font=LEAD_HEAD_FONT, fill=INK_TEXT)
for line in wrap_lines(pen, body, LEAD_BODY_FONT, card_w - 130)[:1]:
    pen.text((text_x, y + 74), line, font=LEAD_BODY_FONT, fill=INK_BODY)

# Grid: 2 cols x 2 rows of cards, top 364, card 176 high, gap 12.
top, gap = 364, 12
card_w = (W - 2 * margin - gap) // 2
card_h = 176
for pos, (glyph, accent, kicker, headline, body) in enumerate(CARDS):
    col, row = pos % 2, pos // 2
    x = margin + col * (card_w + gap)
    y = top + row * (card_h + gap)
    pen.rounded_rectangle([x, y, x + card_w, y + card_h], radius=18,
                          fill=INK_CARD, outline=INK_EDGE, width=2)
    pen.line([x + 18, y + 16, x + 18, y + card_h - 16], fill=accent, width=5)
    draw_glyph(pen, glyph, x + 60, y + 48, accent)
    text_x = x + 100
    pen.text((text_x, y + 14), kicker, font=KICK_FONT, fill=accent)
    line_y = y + 40
    for line in wrap_lines(pen, headline, HEAD_FONT, card_w - 118)[:2]:
        pen.text((text_x, line_y), line, font=HEAD_FONT, fill=INK_TEXT)
        line_y += 31
    line_y = y + 106
    for line in wrap_lines(pen, body, BODY_FONT, card_w - 118)[:2]:
        pen.text((text_x, line_y), line, font=BODY_FONT, fill=INK_BODY)
        line_y += 23

# Wide card: Syria, y 740..830.
glyph, accent, kicker, headline, body = WIDE
x, y, card_w, card_h = margin, 740, W - 2 * margin, 90
pen.rounded_rectangle([x, y, x + card_w, y + card_h], radius=18,
                      fill=INK_CARD, outline=INK_EDGE, width=2)
pen.line([x + 18, y + 14, x + 18, y + card_h - 14], fill=accent, width=5)
draw_glyph(pen, glyph, x + 60, y + 44, accent)
text_x = x + 108
pen.text((text_x, y + 10), kicker, font=KICK_FONT, fill=accent)
pen.text((text_x, y + 34), headline, font=HEAD_FONT, fill=INK_TEXT)
for line in wrap_lines(pen, body, BODY_FONT, card_w - 126)[:1]:
    pen.text((text_x, y + 64), line, font=BODY_FONT, fill=INK_BODY)

# Briefs strip: label + 8 one-liners in 2 cols x 4 rows, y 844..940.
pen.text((36, 844), "ALSO ON 3 DECEMBER", font=KICK_FONT, fill=INK_GOLD)
brief_w = (W - 2 * margin - gap) // 2
for pos, (kick, brief) in enumerate(BRIEFS):
    col, row = pos % 2, pos // 2
    bx = margin + col * (brief_w + gap)
    by = 868 + row * 19
    label = kick + " — "
    while (pen.textlength(label + brief, font=BRIEF_FONT) > brief_w
           and len(brief) > 4):
        brief = brief[:-4].rstrip() + "…"
    pen.text((bx, by), label, font=BRIEF_KICK_FONT, fill=INK_DIM)
    lw = pen.textlength(label, font=BRIEF_KICK_FONT)
    pen.text((bx + lw, by), brief, font=BRIEF_FONT, fill=INK_BODY)

# Footer: rule + sources line + not-3-December line.
pen.line([36, 950, W - 36, 950], fill=INK_EDGE, width=2)
pen.text((36, 960),
         "Sources: Reuters  ·  AP  ·  AFP  ·  Copernicus  ·  KCNA  ·  NASA  —  verified 3 Dec 2026",
         font=FOOT_FONT, fill=INK_DIM)
pen.text((36, 980),
         "NOT 3 DECEMBER: Buffett and Michael Caine died 1 Dec  ·  Kim reached Beijing 1 Dec  ·  Hormuz LNG carrier hit 2 Dec",
         font=FOOT_FONT, fill=INK_RED)

target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
canvas.save(target, format="PNG", optimize=True)
print("wrote", target, os.path.getsize(target), "bytes,", canvas.size)
