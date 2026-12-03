#!/usr/bin/env python3
"""Draw 'The World in One Day — Thursday 3 December 2026' as a dense
1024x1024 newspaper poster with PIL (DejaVu fonts, flat colours).

Design: masthead + one hero scene (Kyiv) + 12 drawn scene tiles +
a 33-story index = 46 dated stories, 12 regions, 13 drawn scenes,
plus a day timeline in the footer. Every story is real news of
3 December 2026, researched from Reuters/AP/AFP/BBC/Copernicus/NASA
coverage on the day (see REPORT.md for the source list).

Run: python3 gen.py  -> writes entry.png next to this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W = H = 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
MUTED = (90, 86, 76)
NAVY = (15, 42, 74)
NAVY2 = (23, 58, 96)
GOLD = (242, 193, 78)
RED = (192, 57, 43)
RULE = (216, 210, 192)
TILE_BG = (255, 255, 255)

# ---------------------------------------------------------------- stories
# 13 drawn scenes: the hero (Kyiv) + 12 tiles. Each tile: key, region,
# headline (<= 34 chars/line, 2 lines), sub (<= 44 chars/line, 2 lines).
TILES = [
    ("kharkiv", "UKRAINE",
     "KHARKIV MOURNS SIX",
     "Missile hits the main bus station; 13 buses wrecked, day of mourning"),
    ("obolon", "UKRAINE",
     "MISSILE HITS KYIV MALL",
     "4 killed, 7 hurt at Obolon shopping centre; fires in the capital"),
    ("kim", "EAST ASIA",
     "KIM LEAVES CHINA",
     "First state visit in 44 years ends; Xi pledges deeper cooperation"),
    ("keonhee", "EAST ASIA",
     "EX-FIRST LADY: 5 YEARS UPHELD",
     "Court confirms term; total now 9 years"),
    ("climate", "GLOBAL",
     "NOVEMBER BREAKS 2\u00b0C",
     "First month ever above 2\u00b0C: 2.05\u00b0C, peaking at 2.3\u00b0C on 28 Nov"),
    ("australia", "OCEANIA",
     "AUSTRALIA: 40\u00b0C IN EVERY STATE",
     "Heat dome grips country; Sydney 37\u00b0C"),
    ("mauritania", "WEST AFRICA",
     "224 DEAD OFF MAURITANIA",
     "Migrant boat toll reaches 224 of 395 aboard; 171 survive"),
    ("riyadh", "MIDDLE EAST",
     "MISSILE DEBRIS HITS RIYADH TOWER",
     "4 hurt as debris falls on Olaya tower"),
    ("clipper", "GLOBAL",
     "CLIPPER FLIES BY AT 20:14 UTC",
     "NASA probe slingshots past Earth, 3,200 km up, toward Jupiter"),
    ("spaceweapon", "N. AMERICA",
     "PENTAGON: CHINA TESTED SPACE WEAPON",
     "Orbital kinetic weapon tested in Oct"),
    ("lebanon", "MIDDLE EAST",
     "UN: WAR CRIMES IN LEBANON",
     "Report finds both sides committed crimes; Israel rejects it"),
    ("markets", "N. AMERICA",
     "DOW UP, NASDAQ DOWN",
     "Dow +322, Nasdaq \u22120.45%; Nvidia \u22123%; Bitcoin $59,333"),
]

# 33 more stories for the index: (headline, region).
INDEX = [
    ("Zaporizhzhia toll rises to 5", "UKR"),
    ("Drones hit Nizhnekamsk plant", "RUS"),
    ("Drones hit Ulyanovsk aircraft plant", "RUS"),
    ("Zelensky rebukes Trump on Putin", "UKR"),
    ("NATO split over downing missiles", "EUR"),
    ("Rubio warns Ukraine war could spread", "N.AM"),
    ("NATO seat offered for Donbas deal", "UKR"),
    ("Estonia shuts border with Russia", "EUR"),
    ("UK sanctions 17 over Rassvet plan", "EUR"),
    ("Germany summons Russian envoy", "EUR"),
    ("Japan scrambles jets on China patrol", "E.ASIA"),
    ("Kim\u2013Xi summit drops denuclearisation", "E.ASIA"),
    ("S. Korea tightens crypto rules", "E.ASIA"),
    ("India stocks lose \u20b97tn in selloff", "S.ASIA"),
    ("Hormuz tanker mines; Brent tops $96", "M.EAST"),
    ("Netanyahu urges US strike on Iran", "M.EAST"),
    ("Trump urges $1.5tn military budget", "N.AM"),
    ("Trump weighs US stake in Nvidia", "N.AM"),
    ("Huang testifies 12 hrs on chips, China", "N.AM"),
    ("US Q3 GDP grows 4.3%", "N.AM"),
    ("10-yr yield 5.076%; Dec hike base case", "N.AM"),
    ("Trump accepts Democratic midterm win", "N.AM"),
    ("Mercosur summit opens in Montevideo", "S.AM"),
    ("Brazil economy shrinks 0.4% in Q3", "S.AM"),
    ("Venezuela signs $6.4B PDVSA oil deal", "S.AM"),
    ("Ecuador floods kill 34 as El Ni\u00f1o bites", "S.AM"),
    ("Nayarit blockades burn 31 vehicles", "N.AM"),
    ("Kenya starts commercial oil output", "AFR"),
    ("Sudan: UAE quits Quad peace group", "AFR"),
    ("Thousands flee DRC fighting to Burundi", "AFR"),
    ("Nigeria: 40+ killed in Borgu massacre", "AFR"),
    ("Hakimi named African Player of the Year", "AFR"),
    ("Newcastle 2\u20131 Man Utd; Barnes double", "EUR"),
]

REGIONS = ["UKRAINE", "RUSSIA", "EAST ASIA", "MIDDLE EAST", "WEST AFRICA",
           "EUROPE", "N. AMERICA", "OCEANIA", "SOUTH ASIA", "AFRICA",
           "S. AMERICA", "GLOBAL"]
assert len(TILES) == 12 and len(INDEX) == 33 and len(REGIONS) == 12
assert 1 + len(TILES) + len(INDEX) == 46


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def trunc(d, text, fnt, max_w):
    if d.textlength(text, font=fnt) <= max_w:
        return text
    while text and d.textlength(text + "\u2026", font=fnt) > max_w:
        text = text[:-1]
    return text + "\u2026"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def burst(d, cx, cy, r, color):
    """Simple 8-point explosion star."""
    pts = []
    for i in range(16):
        ang = 3.14159 * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * __import__("math").cos(ang),
                    cy + rr * __import__("math").sin(ang)))
    d.polygon(pts, fill=color)


def draw_masthead(d):
    d.rectangle([0, 0, W, 100], fill=NAVY)
    d.rectangle([0, 96, W, 100], fill=GOLD)
    f_title = font(F_B, 46)
    f_date = font(F_R, 22)
    d.text((16, 12), "THE WORLD IN ONE DAY", font=f_title, fill=(255, 255, 255))
    d.text((16, 62), "Thursday, 3 December 2026", font=f_date, fill=GOLD)
    f_big = font(F_B, 30)
    f_small = font(F_B, 17)
    right = "46 STORIES"
    tw = d.textlength(right, font=f_big)
    d.text((W - 16 - tw, 10), right, font=f_big, fill=GOLD)
    right2 = "12 REGIONS  \u00b7  13 SCENES"
    tw2 = d.textlength(right2, font=f_small)
    d.text((W - 16 - tw2, 52), right2, font=f_small, fill=(255, 255, 255))
    d.text((W - 16 - d.textlength("DAY TIMELINE INSIDE", font=f_small), 74),
           "DAY TIMELINE INSIDE", font=f_small, fill=(200, 205, 215))


def draw_hero(d):
    """Kyiv at dusk: gradient sky, skyline, drones, blasts, caption bar."""
    import math
    x0, y0, x1, y1 = 0, 100, W, 292
    top, bot = (16, 28, 54), (94, 52, 28)
    bands = 48
    for i in range(bands):
        t = i / bands
        y = y0 + (y1 - y0) * i // bands
        y2 = y0 + (y1 - y0) * (i + 1) // bands
        d.rectangle([x0, y, x1, y2], fill=lerp(top, bot, t))
    # stars / drone dots
    for (sx, sy) in [(60, 118), (180, 132), (330, 112), (520, 126), (700, 116),
                     (880, 128), (950, 112), (430, 140), (760, 142)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(240, 220, 180))
    # skyline silhouettes
    base = y1 - 58
    d.rectangle([0, base, W, y1], fill=(10, 16, 30))
    for (bx, bw, bh) in [(0, 60, 46), (70, 46, 70), (126, 70, 38), (206, 40, 84),
                          (256, 66, 52), (332, 44, 96), (386, 80, 44),
                          (476, 52, 72), (538, 70, 40), (618, 44, 88),
                          (672, 76, 50), (758, 48, 66), (816, 70, 42),
                          (896, 54, 78), (960, 64, 48)]:
        d.rectangle([bx, base - bh, bx + bw, base], fill=(8, 12, 24))
    # bell tower + dome (St Sophia silhouette)
    d.rectangle([700, base - 118, 716, base], fill=(8, 12, 24))
    d.polygon([(694, base - 118), (722, base - 118), (708, base - 142)],
              fill=(8, 12, 24))
    d.ellipse([636, base - 96, 676, base - 56], fill=(8, 12, 24))
    d.rectangle([650, base - 56, 662, base], fill=(8, 12, 24))
    # explosion bursts
    burst(d, 300, base - 40, 26, (255, 176, 32))
    burst(d, 300, base - 40, 15, (255, 236, 160))
    burst(d, 850, base - 66, 20, (255, 140, 40))
    burst(d, 850, base - 66, 11, (255, 220, 120))
    # smoke
    for (sx, sy, sr) in [(272, base - 78, 22), (300, base - 96, 26),
                         (330, base - 80, 18), (828, base - 96, 18),
                         (872, base - 108, 22)]:
        d.ellipse([sx - sr, sy - sr // 2, sx + sr, sy + sr // 2],
                  fill=(120, 110, 100))
    # caption bar
    d.rectangle([0, y1 - 58, W, y1], fill=(10, 16, 30))
    f_h = font(F_B, 30)
    f_s = font(F_R, 17)
    d.text((16, y1 - 54), "KYIV COUNTS 24 DEAD", font=f_h, fill=(255, 255, 255))
    sub = ("Russian strikes kill 24 across Ukraine; German embassy and National "
           "Opera damaged  \u2014  UKRAINE \u00b7 3 DEC")
    d.text((16, y1 - 22), sub, font=f_s, fill=(220, 222, 228))


# ---------------------------------------------------------------- pictograms
# Each draws a small flat scene inside box (x0,y0,x1,y1) on draw object d.

def pic_kharkiv(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(214, 228, 240))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(120, 128, 136))
    # bus
    d.rectangle([x0 + 26, y0 + 30, x1 - 26, y0 + 66], fill=(38, 84, 124))
    d.rectangle([x0 + 34, y0 + 38, x0 + 58, y0 + 52], fill=(180, 220, 240))
    d.rectangle([x0 + 66, y0 + 38, x0 + 90, y0 + 52], fill=(180, 220, 240))
    d.rectangle([x0 + 98, y0 + 38, x0 + 122, y0 + 52], fill=(180, 220, 240))
    d.ellipse([x0 + 40, y0 + 64, x0 + 56, y0 + 80], fill=(20, 20, 20))
    d.ellipse([x0 + 100, y0 + 64, x0 + 116, y0 + 80], fill=(20, 20, 20))
    # smoke + candle
    d.ellipse([x0 + 150, y0 + 12, x0 + 170, y0 + 32], fill=(150, 150, 150))
    d.ellipse([x0 + 162, y0 + 4, x0 + 178, y0 + 20], fill=(170, 170, 170))
    d.rectangle([x0 + 188, y0 + 44, x0 + 192, y0 + 66], fill=(240, 240, 230))
    d.ellipse([x0 + 186, y0 + 36, x0 + 194, y0 + 46], fill=(255, 176, 32))


def pic_obolon(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(240, 222, 208))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(120, 128, 136))
    # shopping centre block
    d.rectangle([x0 + 30, y0 + 34, x1 - 30, y0 + 74], fill=(150, 96, 70))
    for i in range(4):
        wx = x0 + 42 + i * 34
        d.rectangle([wx, y0 + 42, wx + 22, y0 + 58], fill=(190, 220, 235))
    # flame on roof
    burst(d, x0 + 118, y0 + 22, 16, (255, 120, 30))
    burst(d, x0 + 118, y0 + 22, 9, (255, 210, 90))
    d.ellipse([x0 + 60, y0 + 8, x0 + 84, y0 + 26], fill=(150, 150, 150))
    d.ellipse([x0 + 160, y0 + 10, x0 + 182, y0 + 28], fill=(165, 165, 165))


def pic_kim(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 222, 208))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(120, 128, 136))
    # train front
    d.rectangle([x0 + 78, y0 + 26, x0 + 158, y0 + 72], fill=(30, 60, 90))
    d.rectangle([x0 + 86, y0 + 34, x0 + 118, y0 + 50], fill=(180, 220, 240))
    d.rectangle([x0 + 126, y0 + 34, x0 + 150, y0 + 50], fill=(180, 220, 240))
    d.ellipse([x0 + 92, y0 + 70, x0 + 106, y0 + 80], fill=(20, 20, 20))
    d.ellipse([x0 + 130, y0 + 70, x0 + 144, y0 + 80], fill=(20, 20, 20))
    # two flags
    d.polygon([(x0 + 30, y0 + 16), (x0 + 30, y0 + 52), (x0 + 62, y0 + 34)],
              fill=(200, 40, 40))
    d.polygon([(x1 - 30, y0 + 16), (x1 - 30, y0 + 52), (x1 - 62, y0 + 34)],
              fill=(220, 60, 60))
    d.ellipse([x0 + 40, y0 + 26, x0 + 48, y0 + 34], fill=(255, 220, 60))
    d.ellipse([x1 - 48, y0 + 26, x1 - 40, y0 + 34], fill=(255, 220, 60))


def pic_keonhee(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(228, 226, 220))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(120, 128, 136))
    # courthouse columns
    d.rectangle([x0 + 40, y0 + 26, x1 - 40, y0 + 36], fill=(90, 90, 96))
    for cx in (x0 + 52, x0 + 92, x0 + 132, x0 + 172):
        d.rectangle([cx, y0 + 36, cx + 12, y0 + 70], fill=(150, 148, 140))
    d.rectangle([x0 + 40, y0 + 70, x1 - 40, y0 + 78], fill=(90, 90, 96))
    # gavel
    d.rectangle([x0 + 96, y0 + 44, x0 + 140, y0 + 54], fill=(120, 72, 40),
                outline=(80, 48, 24))
    d.rectangle([x0 + 116, y0 + 54, x0 + 122, y0 + 68], fill=(120, 72, 40))


def pic_climate(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(240, 226, 210))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(120, 128, 136))
    # globe
    cx, cy, r = x0 + 70, y0 + 42, 28
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(80, 140, 190),
              outline=(30, 70, 110), width=2)
    d.ellipse([cx - 20, cy - 8, cx - 2, cy + 8], fill=(90, 160, 90))
    d.ellipse([cx + 4, cy + 6, cx + 20, cy + 18], fill=(90, 160, 90))
    # thermometer
    d.rectangle([x0 + 150, y0 + 12, x0 + 162, y0 + 58], fill=(255, 255, 255),
                outline=(60, 60, 60))
    d.rectangle([x0 + 153, y0 + 34, x0 + 159, y0 + 58], fill=(220, 40, 30))
    d.ellipse([x0 + 144, y0 + 54, x0 + 168, y0 + 78], fill=(220, 40, 30))
    d.text((x0 + 176, y0 + 30), "2\u00b0C", font=font(F_B, 20), fill=(192, 57, 43))


def pic_australia(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(250, 232, 190))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(190, 150, 90))
    # sun
    cx, cy = x0 + 118, y0 + 34
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(255, 176, 32))
    for i in range(8):
        import math
        a = math.pi * i / 4
        d.line([(cx + 28 * math.cos(a), cy + 28 * math.sin(a)),
                (cx + 38 * math.cos(a), cy + 38 * math.sin(a))],
               fill=(255, 140, 30), width=3)
    # ground + thermometer
    d.rectangle([x0, y0 + 62, x1, y1 - 22], fill=(214, 164, 110))
    d.text((x0 + 24, y0 + 58), "46\u00b0C", font=font(F_B, 22), fill=(150, 30, 20))
    d.rectangle([x0 + 170, y0 + 56, x0 + 210, y0 + 66], fill=(120, 70, 40))


def pic_mauritania(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(190, 214, 232))
    # waves
    for wy in (y0 + 52, y0 + 64, y0 + 76):
        for wx in range(x0 + 6, x1 - 6, 24):
            d.arc([wx, wy, wx + 24, wy + 14], 180, 360, fill=(40, 90, 140),
                  width=3)
    # capsized boat hull
    d.polygon([(x0 + 70, y0 + 30), (x0 + 166, y0 + 30), (x0 + 150, y0 + 48),
               (x0 + 86, y0 + 48)], fill=(120, 72, 40))
    d.rectangle([x0 + 96, y0 + 48, x0 + 140, y0 + 54], fill=(90, 54, 30))
    # life ring
    d.ellipse([x0 + 176, y0 + 44, x0 + 200, y0 + 68], fill=(255, 255, 255),
              outline=(220, 60, 40), width=5)


def pic_riyadh(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(226, 232, 240))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(120, 128, 136))
    # Faisaliah-style tower: shaft + globe
    d.rectangle([x0 + 100, y0 + 26, x0 + 136, y0 + 74], fill=(90, 100, 116))
    d.ellipse([x0 + 92, y0 + 10, x0 + 144, y0 + 44], fill=(140, 160, 190),
              outline=(70, 84, 104), width=2)
    d.rectangle([x0 + 44, y0 + 52, x0 + 84, y0 + 74], fill=(120, 128, 140))
    d.rectangle([x0 + 152, y0 + 58, x0 + 196, y0 + 74], fill=(120, 128, 140))
    # falling debris
    burst(d, x0 + 170, y0 + 30, 8, (255, 140, 30))
    for (dx, dy) in [(x0 + 60, y0 + 18), (x0 + 200, y0 + 14), (x0 + 210, y0 + 40)]:
        d.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(60, 60, 60))


def pic_clipper(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(12, 20, 44))
    # stars
    for (sx, sy) in [(x0 + 20, y0 + 12), (x0 + 60, y0 + 26), (x0 + 200, y0 + 10),
                     (x0 + 220, y0 + 40), (x0 + 40, y0 + 48), (x0 + 150, y0 + 52)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
    # Earth
    cx, cy, r = x0 + 70, y0 + 46, 26
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 130, 190))
    d.ellipse([cx - 18, cy - 6, cx - 2, cy + 8], fill=(90, 170, 100))
    d.ellipse([cx + 2, cy + 8, cx + 16, cy + 18], fill=(90, 170, 100))
    # orbit arc + spacecraft
    d.arc([x0 + 40, y0 - 10, x1 - 20, y0 + 90], 300, 60, fill=(242, 193, 78),
          width=2)
    d.polygon([(x0 + 168, y0 + 22), (x0 + 196, y0 + 30), (x0 + 168, y0 + 38)],
              fill=(230, 230, 230))
    d.rectangle([x0 + 150, y0 + 26, x0 + 170, y0 + 34], fill=(180, 180, 190))
    d.rectangle([x0 + 196, y0 + 24, x0 + 214, y0 + 28], fill=(242, 193, 78))
    d.rectangle([x0 + 196, y0 + 32, x0 + 214, y0 + 36], fill=(242, 193, 78))


def pic_spaceweapon(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(14, 22, 48))
    for (sx, sy) in [(x0 + 18, y0 + 12), (x0 + 200, y0 + 16), (x0 + 220, y0 + 50),
                     (x0 + 30, y0 + 58)]:
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
    # satellite
    d.rectangle([x0 + 92, y0 + 30, x0 + 144, y0 + 50], fill=(190, 195, 205))
    d.rectangle([x0 + 60, y0 + 36, x0 + 92, y0 + 44], fill=(60, 90, 180))
    d.rectangle([x0 + 144, y0 + 36, x0 + 176, y0 + 44], fill=(60, 90, 180))
    d.ellipse([x0 + 112, y0 + 22, x0 + 124, y0 + 32], fill=(242, 193, 78))
    # crosshair
    cx, cy, r = x0 + 118, y0 + 40, 30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 80, 60), width=2)
    d.line([(cx - r - 8, cy), (cx - r + 4, cy)], fill=(255, 80, 60), width=2)
    d.line([(cx + r - 4, cy), (cx + r + 8, cy)], fill=(255, 80, 60), width=2)
    d.line([(cx, cy - r - 8), (cx, cy - r + 4)], fill=(255, 80, 60), width=2)
    d.line([(cx, cy + r - 4), (cx, cy + r + 8)], fill=(255, 80, 60), width=2)


def pic_lebanon(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 228, 220))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(120, 128, 136))
    # scales of justice
    d.rectangle([x0 + 116, y0 + 14, x0 + 120, y0 + 66], fill=(60, 60, 66))
    d.rectangle([x0 + 84, y0 + 66, x0 + 152, y0 + 72], fill=(60, 60, 66))
    d.line([(x0 + 76, y0 + 22), (x0 + 160, y0 + 22)], fill=(60, 60, 66), width=3)
    for px, py in [(x0 + 84, y0 + 30), (x0 + 152, y0 + 30)]:
        d.line([(px, y0 + 22), (px, py)], fill=(60, 60, 66), width=2)
        d.polygon([(px - 14, py), (px + 14, py), (px, py + 12)], fill=(150, 130, 80))
    # broken column
    d.rectangle([x0 + 36, y0 + 44, x0 + 52, y0 + 72], fill=(170, 166, 156))
    d.polygon([(x0 + 36, y0 + 44), (x0 + 52, y0 + 44), (x0 + 46, y0 + 32),
               (x0 + 40, y0 + 38)], fill=(170, 166, 156))
    d.rectangle([x0 + 188, y0 + 50, x0 + 200, y0 + 72], fill=(170, 166, 156))


def pic_markets(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(226, 236, 226))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(120, 128, 136))
    # axes
    d.line([(x0 + 30, y0 + 14), (x0 + 30, y0 + 66)], fill=(60, 60, 60), width=2)
    d.line([(x0 + 30, y0 + 66), (x0 + 206, y0 + 66)], fill=(60, 60, 60), width=2)
    # two lines: one up (green), one down (red)
    d.line([(x0 + 34, y0 + 56), (x0 + 80, y0 + 44), (x0 + 126, y0 + 48),
            (x0 + 172, y0 + 26), (x0 + 202, y0 + 20)], fill=(30, 140, 70),
           width=3, joint="curve")
    d.line([(x0 + 34, y0 + 26), (x0 + 80, y0 + 38), (x0 + 126, y0 + 34),
            (x0 + 172, y0 + 52), (x0 + 202, y0 + 58)], fill=(192, 57, 43),
           width=3, joint="curve")
    d.text((x0 + 168, y0 + 6), "$", font=font(F_B, 18), fill=(30, 90, 50))


PICS = {"kharkiv": pic_kharkiv, "obolon": pic_obolon, "kim": pic_kim,
        "keonhee": pic_keonhee, "climate": pic_climate,
        "australia": pic_australia, "mauritania": pic_mauritania,
        "riyadh": pic_riyadh, "clipper": pic_clipper,
        "spaceweapon": pic_spaceweapon, "lebanon": pic_lebanon,
        "markets": pic_markets}


def draw_tiles(d, img):
    """12 scene tiles: 4 columns x 3 rows, y 292..716."""
    x0, y0 = 8, 292
    tw, th, gap = 246, 136, 8
    f_head = font(F_B, 13)
    f_sub = font(F_R, 11)
    f_tag = font(F_B, 10)
    for i, (key, region, head, sub) in enumerate(TILES):
        col, row = i % 4, i // 4
        tx = x0 + col * (tw + gap)
        ty = y0 + row * (th + gap)
        d.rectangle([tx, ty, tx + tw, ty + th], fill=TILE_BG,
                    outline=RULE, width=1)
        # pictogram strip (top 64 px): draw at 84 px, scale down to fit
        tmp = Image.new("RGB", (tw, 84), TILE_BG)
        td = ImageDraw.Draw(tmp)
        PICS[key](td, 0, 0, tw, 84)
        tmp = tmp.resize((tw, 64), Image.LANCZOS)
        img.paste(tmp, (tx + 1, ty + 1))
        d.line([(tx, ty + 65), (tx + tw, ty + 65)], fill=RULE, width=1)
        # headline (up to 2 lines, 13px bold)
        lines = wrap(d, head, f_head, tw - 12)
        ly = ty + 70
        for ln in lines[:2]:
            d.text((tx + 6, ly), ln, font=f_head, fill=INK)
            ly += 15
        # sub: 2 lines if headline took 1 line, else 1 truncated line,
        # so it never collides with the region tag at the tile bottom.
        if len(lines) > 1:
            d.text((tx + 6, ly), trunc(d, sub, f_sub, tw - 12),
                   font=f_sub, fill=MUTED)
        else:
            slines = wrap(d, sub, f_sub, tw - 12)
            for ln in slines[:2]:
                d.text((tx + 6, ly), ln, font=f_sub, fill=MUTED)
                ly += 13
        # region tag, bottom-left
        d.text((tx + 6, ty + th - 14), region, font=f_tag, fill=RED)


def draw_index(d):
    """33 more stories: 3 columns x 11 rows, y 716..1000."""
    f_hd = font(F_B, 15)
    d.rectangle([0, 716, W, 744], fill=NAVY)
    d.text((12, 720), "THE DAY IN 33 MORE STORIES  \u2014  3 DECEMBER 2026",
           font=f_hd, fill=(255, 255, 255))
    d.text((W - 12 - d.textlength("ALL DATED 3 DEC 2026", font=f_hd), 720),
           "ALL DATED 3 DEC 2026", font=f_hd, fill=GOLD)
    f_item = font(F_R, 12)
    f_reg = font(F_B, 11)
    col_w = 320
    xs = [12, 352, 692]
    for i, (head, region) in enumerate(INDEX):
        col, row = i % 3, i // 3
        x = xs[col]
        y = 752 + row * 22
        d.text((x, y), "\u2022", font=f_item, fill=RED)
        line = head + "  \u2014  " + region
        line = trunc(d, line, f_item, col_w - 14)
        d.text((x + 12, y), line, font=f_item, fill=INK)


def draw_footer(d):
    d.rectangle([0, 1000, W, H], fill=(10, 16, 30))
    f_f = font(F_R, 11)
    txt = ("DAY TIMELINE   01:59 Riyadh debris  \u00b7  08:56 Kyiv mall hit  "
           "\u00b7  20:14 Clipper flyby     |     Sources: Reuters \u00b7 AP \u00b7 "
           "AFP \u00b7 BBC \u00b7 Copernicus \u00b7 NASA")
    d.text((12, 1006), txt, font=f_f, fill=(210, 212, 218))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_hero(d)
    draw_tiles(d, img)
    draw_index(d)
    draw_footer(d)
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out}: {size} bytes, {img.size[0]}x{img.size[1]}")
    assert size <= 1048576, "over 1 MiB"
    assert img.size == (1024, 1024)
    return out


if __name__ == "__main__":
    build()
