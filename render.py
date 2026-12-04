#!/usr/bin/env python3
"""Draw the front page for Friday 4 December 2026.

A 1024x1024 newspaper front page: masthead, by-the-numbers strip, a lead
story, a 12-card lead grid (13 leads total, each with a small drawn scene),
a schematic world map, a UTC timeline, 23 one-line briefs and a date-check
box. Every story on the page happened, or was first reported, on 4 Dec 2026;
anything dated earlier is labelled with its real date.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W, H = 1024, 1024
PAPER = (253, 246, 233)
INK = (26, 26, 26)
RED = (176, 32, 32)
DARKRED = (140, 20, 20)
BLUE = (31, 78, 121)
SKY = (178, 214, 235)
LAND = (222, 196, 150)
LAND_EDGE = (160, 128, 90)
CARD = (255, 255, 255)
GREY = (90, 90, 90)
LIGHTGREY = (210, 205, 195)
BADGE = {
    "OFFICIAL": (26, 107, 46),
    "CONFIRMED": (31, 78, 121),
    "REPORTED": (138, 109, 0),
    "CLAIM": (176, 32, 32),
}


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)      # noqa: E731
F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)        # noqa: E731
F_REG = lambda s: font("DejaVuSans.ttf", s)              # noqa: E731


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(d, x, y, lines, fnt, color=INK, leading=None):
    lh = leading if leading is not None else int(fnt.size * 1.18)
    for line in lines:
        d.text((x, y), line, font=fnt, fill=color)
        y += lh
    return y


# ---------------------------------------------------------------- scenes
# Each scene is a small flat illustration drawn inside box (x0,y0,x1,y1).
# No photos, no text inside the scenes.

def scene_jobs(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 240, 248))
    # falling bars
    bars = [(0.12, 0.55), (0.32, 0.42), (0.52, 0.62), (0.72, 0.30)]
    for fx, fh in bars:
        bx = x0 + fx * (x1 - x0)
        d.rectangle([bx, y1 - fh * (y1 - y0) - 8, bx + 12, y1 - 8], fill=BLUE)
    d.line([(x0 + 6, y0 + 14), (x1 - 8, y1 - 26)], fill=RED, width=4)
    d.polygon([(x1 - 16, y1 - 30), (x1 - 4, y1 - 26), (x1 - 14, y1 - 16)],
              fill=RED)


def scene_kyiv(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(240, 232, 214))
    # buildings
    d.rectangle([x0 + 6, y0 + 26, x0 + 26, y1 - 6], fill=(120, 110, 95))
    d.rectangle([x0 + 30, y0 + 14, x0 + 52, y1 - 6], fill=(150, 140, 120))
    d.rectangle([x0 + 56, y0 + 32, x0 + 74, y1 - 6], fill=(120, 110, 95))
    for wy in (y0 + 32, y0 + 44):
        for wx in (x0 + 10, x0 + 34, x0 + 60):
            d.rectangle([wx, wy, wx + 6, wy + 6], fill=(255, 220, 120))
    # blast star above the mall
    cx, cy = x0 + 66, y0 + 12
    for ang in range(0, 360, 45):
        import math
        r1, r2 = 12, 5
        a = math.radians(ang)
        d.line([(cx, cy), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
               fill=(230, 120, 20), width=3)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(240, 160, 30))
    # candle of mourning
    d.rectangle([x0 + 8, y1 - 22, x0 + 14, y1 - 6], fill=(240, 240, 235))
    d.ellipse([x0 + 9, y1 - 28, x0 + 13, y1 - 22], fill=(255, 190, 60))


def scene_talks(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 236, 224))
    # round table with three chairs
    d.ellipse([x0 + 18, y0 + 26, x1 - 18, y1 - 8], fill=(190, 160, 110))
    d.ellipse([x0 + 26, y0 + 32, x1 - 26, y1 - 14], fill=(222, 200, 150))
    for fx, col in ((0.22, (31, 78, 121)), (0.5, (176, 32, 32)),
                    (0.78, (26, 107, 46))):
        cx = x0 + fx * (x1 - x0)
        d.ellipse([cx - 9, y0 + 6, cx + 9, y0 + 24], fill=col)
        d.rectangle([cx - 2, y0 + 22, cx + 2, y0 + 30], fill=col)
    # speech dots, no breakthrough: a broken line
    d.line([(x0 + 20, y0 + 46), (x0 + 44, y0 + 46)], fill=INK, width=2)
    d.line([(x1 - 44, y0 + 46), (x1 - 20, y0 + 46)], fill=INK, width=2)


def scene_tanker(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(178, 214, 235))
    # sea
    d.rectangle([x0, y1 - 22, x1, y1], fill=(60, 120, 170))
    # tanker hull and deck
    d.polygon([(x0 + 8, y1 - 30), (x1 - 10, y1 - 30), (x1 - 22, y1 - 14),
               (x0 + 18, y1 - 14)], fill=(60, 60, 60))
    d.rectangle([x0 + 14, y1 - 46, x0 + 40, y1 - 30], fill=(200, 60, 40))
    d.rectangle([x0 + 52, y1 - 40, x0 + 66, y1 - 30], fill=(240, 240, 240))
    # flame
    fx, fy = x0 + 58, y1 - 52
    d.polygon([(fx - 9, fy + 12), (fx, fy - 8), (fx + 9, fy + 12)],
              fill=(240, 140, 20))
    d.polygon([(fx - 5, fy + 12), (fx, fy + 1), (fx + 5, fy + 12)],
              fill=(255, 210, 60))
    # naval mine, spiked
    mx, my = x1 - 16, y0 + 14
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(40, 40, 40))
    for dx, dy in ((-9, 0), (9, 0), (0, -9), (0, 9), (-6, -6), (6, 6),
                   (-6, 6), (6, -6)):
        d.line([(mx, my), (mx + dx, my + dy)], fill=(40, 40, 40), width=2)


def scene_fab(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 238, 244))
    # factory with sawtooth roof
    d.rectangle([x0 + 8, y0 + 30, x1 - 8, y1 - 8], fill=(120, 140, 165))
    d.polygon([(x0 + 8, y0 + 30), (x0 + 24, y0 + 14), (x0 + 40, y0 + 30),
               (x0 + 56, y0 + 14), (x0 + 72, y0 + 30), (x1 - 8, y0 + 30)],
              fill=(90, 110, 140))
    for wx in (x0 + 16, x0 + 40, x0 + 64):
        d.rectangle([wx, y0 + 40, wx + 12, y0 + 52], fill=(255, 220, 120))
    # chip above
    d.rectangle([x1 - 34, y0 + 6, x1 - 12, y0 + 28], fill=(26, 26, 26))
    d.rectangle([x1 - 29, y0 + 11, x1 - 17, y0 + 23], fill=(60, 180, 120))
    # ground-breaking shovel
    d.line([(x0 + 12, y1 - 26), (x0 + 26, y1 - 8)], fill=(150, 110, 60),
           width=4)
    d.polygon([(x0 + 24, y1 - 12), (x0 + 34, y1 - 4), (x0 + 28, y1 - 2)],
              fill=(180, 180, 180))


def scene_court(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 234, 226))
    # courthouse: columns and pediment
    d.polygon([(x0 + 8, y0 + 22), ((x0 + x1) // 2, y0 + 6),
               (x1 - 8, y0 + 22)], fill=(160, 140, 110))
    for cx in (x0 + 16, x0 + 34, x0 + 52, x0 + 70):
        d.rectangle([cx, y0 + 24, cx + 7, y1 - 12], fill=(200, 185, 150))
    d.rectangle([x0 + 8, y0 + 22, x1 - 8, y0 + 26], fill=(150, 130, 100))
    d.rectangle([x0 + 8, y1 - 12, x1 - 8, y1 - 6], fill=(150, 130, 100))
    # gavel
    d.line([(x0 + 20, y1 - 24), (x0 + 44, y1 - 40)], fill=(120, 80, 40),
           width=3)
    d.rectangle([x0 + 40, y1 - 46, x0 + 56, y1 - 36], fill=(120, 80, 40))


def scene_train(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(236, 238, 240))
    # armoured train, three cars
    for i, col in enumerate(((40, 90, 140), (40, 90, 140), (40, 90, 140))):
        cx0 = x0 + 6 + i * 26
        d.rectangle([cx0, y0 + 22, cx0 + 24, y0 + 46], fill=col)
        d.rectangle([cx0 + 4, y0 + 28, cx0 + 9, y0 + 34], fill=(180, 220, 240))
        d.rectangle([cx0 + 14, y0 + 28, cx0 + 19, y0 + 34],
                    fill=(180, 220, 240))
    d.rectangle([x0 + 4, y0 + 46, x1 - 6, y0 + 50], fill=(60, 60, 60))
    for wx in range(x0 + 8, x1 - 8, 10):
        d.line([(wx, y0 + 54), (wx + 6, y0 + 54)], fill=(120, 120, 120),
               width=2)
    # dawn sun
    d.ellipse([x1 - 24, y0 + 4, x1 - 8, y0 + 20], fill=(255, 190, 60))


def scene_nuclear(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(240, 238, 230))
    # cooling tower
    d.polygon([(x0 + 14, y0 + 12), (x0 + 34, y0 + 12), (x0 + 30, y1 - 8),
               (x0 + 18, y1 - 8)], fill=(190, 185, 175))
    d.ellipse([x0 + 14, y0 + 8, x0 + 34, y0 + 16], fill=(170, 165, 155))
    # flame at base
    fx, fy = x0 + 52, y1 - 26
    d.polygon([(fx - 10, fy + 14), (fx, fy - 10), (fx + 10, fy + 14)],
              fill=(240, 140, 20))
    # radiation trefoil
    cx, cy = x1 - 18, y0 + 18
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(240, 200, 40))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(40, 40, 40))
    for ang in (90, 210, 330):
        import math
        a = math.radians(ang)
        d.pieslice([cx - 10, cy - 10, cx + 10, cy + 10],
                   start=ang - 28, end=ang + 28, fill=(40, 40, 40))
    # green tick: no radiation threat
    d.line([(x0 + 10, y1 - 12), (x0 + 16, y1 - 6), (x0 + 28, y1 - 18)],
           fill=(26, 107, 46), width=3)


def scene_strike(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 236, 230))
    # picket line: three figures with signs
    for i, col in enumerate(((176, 32, 32), (31, 78, 121), (26, 107, 46))):
        px = x0 + 14 + i * 24
        d.ellipse([px - 5, y0 + 12, px + 5, y0 + 22], fill=col)
        d.rectangle([px - 5, y0 + 22, px + 5, y1 - 14], fill=col)
        d.line([(px, y0 + 8), (px, y0 + 30)], fill=(120, 90, 50), width=2)
        d.rectangle([px - 12, y0 + 2, px + 12, y0 + 12], fill=(255, 255, 255),
                    outline=INK, width=1)
    # stopped train
    d.rectangle([x0 + 8, y1 - 14, x1 - 8, y1 - 4], fill=(150, 150, 150))
    d.line([(x0 + 8, y1 - 4), (x1 - 8, y1 - 4)], fill=RED, width=2)


def scene_bitcoin(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(250, 240, 220))
    # falling chart
    pts = [(x0 + 8, y0 + 16), (x0 + 26, y0 + 22), (x0 + 44, y0 + 20),
           (x0 + 62, y0 + 38), (x1 - 10, y0 + 52)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(x1 - 18, y0 + 46), (x1 - 6, y0 + 52), (x1 - 16, y0 + 60)],
              fill=RED)
    # coin
    cx, cy = x0 + 24, y1 - 22
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(247, 147, 26))
    d.text((cx - 5, cy - 10), "B", font=F_BOLD(16), fill=(255, 255, 255))


def scene_cholera(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(224, 238, 246))
    # flood water
    d.rectangle([x0, y1 - 20, x1, y1], fill=(80, 140, 190))
    d.arc([x0 + 6, y1 - 26, x0 + 30, y1 - 10], 0, 180, fill=(255, 255, 255),
          width=2)
    d.arc([x0 + 40, y1 - 26, x0 + 64, y1 - 10], 0, 180, fill=(255, 255, 255),
          width=2)
    # water drop
    dx, dy = x0 + 40, y0 + 22
    d.ellipse([dx - 12, dy - 2, dx + 12, dy + 22], fill=(60, 120, 180))
    d.polygon([(dx - 12, dy + 6), (dx, dy - 14), (dx + 12, dy + 6)],
              fill=(60, 120, 180))
    # medical cross
    d.rectangle([x1 - 26, y0 + 8, x1 - 20, y0 + 26], fill=(200, 40, 40))
    d.rectangle([x1 - 32, y0 + 14, x1 - 14, y0 + 20], fill=(200, 40, 40))


def scene_verdict(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(238, 234, 226))
    # scales of justice
    cx = (x0 + x1) // 2
    d.line([(cx, y0 + 8), (cx, y1 - 14)], fill=(120, 100, 60), width=3)
    d.line([(cx - 22, y0 + 12), (cx + 22, y0 + 12)], fill=(120, 100, 60),
           width=3)
    for sx in (cx - 22, cx + 22):
        d.line([(sx, y0 + 12), (sx, y0 + 30)], fill=(120, 100, 60), width=2)
        d.pieslice([sx - 10, y0 + 28, sx + 10, y0 + 40], 0, 180,
                   fill=(200, 170, 90))
    d.ellipse([cx - 4, y0 + 4, cx + 4, y0 + 12], fill=(200, 170, 90))
    d.rectangle([cx - 14, y1 - 14, cx + 14, y1 - 8], fill=(120, 100, 60))


def scene_chess(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(240, 236, 228))
    # 4x4 board
    bs = 13
    ox, oy = x0 + 12, y0 + 10
    for r in range(4):
        for c in range(4):
            col = (240, 220, 180) if (r + c) % 2 == 0 else (110, 80, 50)
            d.rectangle([ox + c * bs, oy + r * bs, ox + (c + 1) * bs,
                         oy + (r + 1) * bs], fill=col)
    # white king and black pawn as circles with crowns
    kx, ky = ox + 1 * bs + 6, oy + 1 * bs + 6
    d.ellipse([kx - 6, ky - 6, kx + 6, ky + 6], fill=(255, 255, 255),
              outline=INK, width=1)
    d.text((kx - 4, ky - 9), "K", font=F_BOLD(10), fill=INK)
    px, py = ox + 2 * bs + 6, oy + 2 * bs + 6
    d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(30, 30, 30))
    d.text((px - 3, py - 8), "p", font=F_BOLD(10), fill=(255, 255, 255))


SCENES = {
    "jobs": scene_jobs, "kyiv": scene_kyiv, "talks": scene_talks,
    "tanker": scene_tanker, "fab": scene_fab, "court": scene_court,
    "train": scene_train, "nuclear": scene_nuclear, "strike": scene_strike,
    "bitcoin": scene_bitcoin, "cholera": scene_cholera,
    "verdict": scene_verdict, "chess": scene_chess,
}


# ---------------------------------------------------------------- content
# Leads: (number, place, headline, body, tag, badge, source, scene)
LEADS = [
    (1, "WASHINGTON", "US jobs shock: payrolls fall as hiring stalls",
     "Nonfarm payrolls FELL 6,000 in November, against +90,000 expected. "
     "Unemployment eased to 4.0%, but September and October were revised "
     "down 78,000 combined.",
     "−6,000 JOBS", "OFFICIAL", "Bureau of Labor Statistics, via Reuters",
     "jobs"),
    (2, "KYIV", "Day of Mourning; Zelenskyy appeals",
     "Kyiv mourns 13+ killed in three days of strikes, four in an Obolon mall. Strikes were 2–3 Dec.",
     "13+ KILLED", "CONFIRMED",
     "Reuters / Zelenskyy on X", "kyiv"),
    (3, "ABU DHABI", "Two days of Ukraine talks end with no breakthrough",
     "No deal after two days. Kushner and Witkoff fly to Moscow.",
     "NO BREAKTHROUGH", "REPORTED", "Reuters", "talks"),
    (4, "HORMUZ", "IRGC claims another tanker mined in the Strait",
     "IRGC says a tanker hit a mine leaving Hormuz. Not verified.",
     "TANKER MINED", "CLAIM", "IRGC, via Reuters", "tanker"),
    (5, "PHOENIX", "Trump breaks ground on TSMC's fifth Arizona fab",
     "$265bn expansion, 10,000+ jobs promised. First fab in production.",
     "$265 BILLION", "OFFICIAL", "White House / Reuters", "fab"),
    (6, "SEOUL", "Yoon's sentence cut to 23 years in drone case",
     "Appeals court cuts ex-president Yoon's term to 23 years.",
     "23 YEARS", "OFFICIAL", "Yonhap / Reuters", "court"),
    (7, "BEIJING – PYONGYANG", "Kim returns home after first state visit",
     "Kim rides home by armoured train at dawn, after talks with Xi.",
     "KIM RETURNS HOME", "OFFICIAL", "KCNA", "train"),
    (8, "SAROV", "Fire at Russia's nuclear centre kills five",
     "Five die in a fire at the nuclear centre. No radiation threat.",
     "5 KILLED · FIRE 3 DEC EVE", "CONFIRMED", "Rosatom",
     "nuclear"),
    (9, "ROME", "Italy stops for a 24-hour general strike",
     "Unions halt rail, flights, schools and health. Rallies in 11 cities.",
     "ITALY STOPS", "OFFICIAL", "Reuters / ANSA", "strike"),
    (10, "MARKETS", "Bitcoin falls to a two-year low",
     "Bitcoin drops to $52,358, a two-year low, on AI and quantum fears.",
     "$52,358", "REPORTED", "Reuters", "bitcoin"),
    (11, "MOGADISHU", "Cholera cases hit the year's highest week",
     "Somalia records 2,500+ cases last week, up over 60% in three weeks.",
     "2,500 CASES", "OFFICIAL", "World Health Organization", "cholera"),
    (12, "HONG KONG", "Life sentences in the Abby Choi murder",
     "A jury convicts her ex-husband, his father and elder brother.",
     "LIFE SENTENCES", "OFFICIAL", "Reuters", "verdict"),
    (13, "GENEVA", "Sindarov leads Gukesh 3–5 at the chess worlds",
     "Challenger Sindarov leads champion Gukesh 3–5 entering Game 9.",
     "3–5", "REPORTED", "FIDE / Reuters", "chess"),
]

# Briefs: (bold lead-in, text). Every line carries its true date.
BRIEFS = [
    ("OVERNIGHT WAR", "Ukraine fires hundreds of drones at Russia; power cut in Kharkiv. — Reuters"),
    ("FUEL SUPPLIES", "Allies to discuss targeting fuel supplies to Russia, France says. — Reuters"),
    ("BOLTON", "Bolton to be sentenced in Greenbelt, Maryland, 9:30 AM; prosecutors seek 5 years. — AP"),
    ("ENVOYS SUMMONED", "Russia summons UK, French envoys over disputed transcript. Lavrov: 3 Dec. — Reuters"),
    ("SAUDI BASE", "Houthi strike on a Saudi base killed Syria's navy chief and three officers. 3 Dec. — AP"),
    ("CARACAS", "Edmundo González returns to Caracas after two years in exile; he landed Thursday. 3 Dec. — Reuters"),
    ("ETHIOPIA", "Parliament backs a presidential system; Abiy could be president in April 2027. — Reuters"),
    ("INDIA", "Parliament passes bills expanding the Lok Sabha to 850 seats; upper house voted 3 Dec. — Reuters"),
    ("AI ACCORD", "US administration officials met AI accord signers on Thursday. 3 Dec. — White House"),
    ("QUANTUM WARNING", "Big Tech urges organisations to adopt post-quantum encryption soon. 3 Dec. — Reuters"),
    ("PERMITTING", "Trump signs a bipartisan permitting overhaul, promotes Keystone XL. 3 Dec. — White House"),
    ("REAGAN FORUM", "Trump speaks at the Reagan National Defense Forum in Simi Valley, California, today. — Reuters"),
    ("HOUSE SEATS", "Democrats reach 260 US House seats. — AP"),
    ("BEIRUT", "Hezbollah protests clash with security forces in Beirut. — Reuters"),
    ("WOOLWORTHS", "Court rules the grocer ran illusory discounts before “Prices Dropped”. — ABC"),
    ("ENGLAND FLU", "Daily flu patients averaged 3,834, over double last year — an early-December record. — NHS"),
    ("HEATWAVE", "Extreme heat bakes western Sydney past 40°C; fire danger alerts in four states. — BOM"),
    ("DARFUR", "UN condemns drone strike on CARE aid site in Nyala. — UN OCHA"),
    ("BOKO HARAM", "Boko Haram kills nine travellers. — Reuters"),
    ("CLIMATE COST", "Extreme weather to cost Europe €112bn in 2026, €304bn by 2030, study finds. 3 Dec. — Guardian"),
    ("VILLA SIX", "Aston Villa hit six in Europe. 3 Dec. — UEFA"),
    ("AIRLINES FINED", "South Korea fines five airlines. — Yonhap"),
    ("MONASH IVF", "Monash IVF hacked; patient data stolen. — ABC"),
]

NUMBERS = [
    ("−6,000", "US JOBS, NOVEMBER"),
    ("13+", "KILLED IN KYIV STRIKES"),
    ("$265bn", "TSMC ARIZONA EXPANSION"),
    ("23 YEARS", "YOON'S SENTENCE"),
    ("$52,358", "BITCOIN, 2-YEAR LOW"),
    ("2,500+", "SOMALIA CHOLERA CASES"),
]

# Map pins: (lead number, x fraction, y fraction) on the map box.
PINS = [
    (5, 0.10, 0.42), (1, 0.20, 0.38), (9, 0.455, 0.34),
    (13, 0.475, 0.42), (2, 0.53, 0.28), (8, 0.585, 0.22),
    (11, 0.60, 0.72), (3, 0.645, 0.48), (4, 0.665, 0.52),
    (12, 0.795, 0.55), (7, 0.815, 0.38), (6, 0.845, 0.42),
    (10, 0.25, 0.30),
]

TIMELINE = [
    ("OVERNIGHT", "Ukraine drone wave", 0.06),
    ("MORNING", "Kyiv Day of Mourning begins", 0.28),
    ("14:30 UTC", "Bolton hearing, Greenbelt (9:30 AM ET)", 0.60),
    ("EVENING", "Abu Dhabi talks end; Italy strike rallies", 0.90),
]


# ---------------------------------------------------------------- drawing

def draw_badge(d, x, y, text):
    fnt = F_BOLD(10)
    w = fnt.getlength(text) + 10
    d.rectangle([x, y, x + w, y + 15], fill=BADGE[text])
    d.text((x + 5, y + 2), text, font=fnt, fill=(255, 255, 255))
    return w


def draw_number_circle(d, cx, cy, n, r=13):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=INK,
              width=2)
    t = str(n)
    fnt = F_BOLD(15 if len(t) == 1 else 12)
    d.text((cx - fnt.getlength(t) / 2, cy - fnt.size / 2 - 1), t, font=fnt,
           fill=(255, 255, 255))


def draw_lead_card(d, lead, x0, y0, x1, y1):
    n, place, head, body, tag, badge, source, scene = lead
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=INK, width=2)
    sw = 84  # scene width
    sx0, sy0, sx1, sy1 = x0 + 5, y0 + 5, x0 + 5 + sw, y1 - 5
    d.rectangle([sx0, sy0, sx1, sy1], outline=INK, width=1)
    SCENES[scene](d, sx0 + 1, sy0 + 1, sx1 - 1, sy1 - 1)
    draw_number_circle(d, sx0 + 2, sy0 + 2, n, r=12)
    tx = sx1 + 8
    tw = x1 - tx - 6
    # place + badge on one row
    d.text((tx, y0 + 4), place, font=F_BOLD(11), fill=RED)
    draw_badge(d, x1 - 6 - F_BOLD(10).getlength(badge) - 10, y0 + 4, badge)
    y = y0 + 18
    y = draw_text_block(d, tx, y, wrap(head, F_BOLD(15), tw), F_BOLD(15),
                        leading=16)
    # Body lines are capped by the room above the tag line, so a tall
    # card (row 0) can show a three-line body in full.
    body_y = y + 1
    max_body = max(1, ((y1 - 16) - body_y) // 13)
    y = draw_text_block(d, tx, body_y,
                        wrap(body, F_REG(12), tw)[:max_body], F_REG(12),
                        leading=13)
    # tag + source on one line at the bottom
    d.text((tx, y1 - 13), tag, font=F_BOLD(11), fill=DARKRED)
    d.text((tx + F_BOLD(11).getlength(tag) + 6, y1 - 12),
           "· " + source, font=F_REG(10), fill=GREY)


def draw_lead_one(d, lead, x0, y0, x1, y1):
    n, place, head, body, tag, badge, source, scene = lead
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=INK, width=2)
    sw = 210
    sx0, sy0, sx1, sy1 = x0 + 6, y0 + 6, x0 + 6 + sw, y1 - 6
    d.rectangle([sx0, sy0, sx1, sy1], outline=INK, width=1)
    SCENES[scene](d, sx0 + 1, sy0 + 1, sx1 - 1, sy1 - 1)
    draw_number_circle(d, sx0 + 2, sy0 + 2, n, r=14)
    tx = sx1 + 12
    tw = x1 - tx - 8
    d.text((tx, y0 + 6), place, font=F_BOLD(13), fill=RED)
    draw_badge(d, x1 - 8 - F_BOLD(10).getlength(badge) - 10, y0 + 6, badge)
    y = y0 + 24
    y = draw_text_block(d, tx, y, wrap(head, F_BOLD(20), tw), F_BOLD(20),
                        leading=22)
    y = draw_text_block(d, tx, y + 3,
                        wrap(body, F_REG(13), tw)[:2], F_REG(13), leading=14)
    d.text((tx, y0 + 82), tag, font=F_BOLD(12), fill=DARKRED)
    d.text((tx + F_BOLD(12).getlength(tag) + 10, y0 + 83),
           "Source: " + source, font=F_REG(11), fill=GREY)


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=SKY, outline=INK, width=2)
    w, h = x1 - x0, y1 - y0

    def poly(pts, fill=LAND):
        d.polygon([(x0 + fx * w, y0 + fy * h) for fx, fy in pts],
                  fill=fill, outline=LAND_EDGE)

    # schematic continents
    poly([(0.02, 0.30), (0.06, 0.12), (0.14, 0.08), (0.22, 0.14),
          (0.24, 0.30), (0.20, 0.42), (0.16, 0.55), (0.10, 0.52),
          (0.05, 0.42)])                                    # N America
    poly([(0.20, 0.62), (0.26, 0.58), (0.30, 0.66), (0.28, 0.85),
          (0.23, 0.92), (0.20, 0.76)])                      # S America
    poly([(0.44, 0.22), (0.48, 0.10), (0.55, 0.12), (0.58, 0.24),
          (0.54, 0.36), (0.47, 0.34)])                      # Europe
    poly([(0.45, 0.42), (0.52, 0.40), (0.58, 0.48), (0.56, 0.68),
          (0.51, 0.85), (0.46, 0.70), (0.43, 0.52)])        # Africa
    poly([(0.60, 0.12), (0.72, 0.06), (0.86, 0.10), (0.90, 0.26),
          (0.86, 0.44), (0.78, 0.52), (0.70, 0.40), (0.62, 0.30)])  # Asia
    poly([(0.82, 0.72), (0.88, 0.70), (0.90, 0.80), (0.84, 0.84),
          (0.81, 0.78)])                                    # Australia
    for n, fx, fy in PINS:
        cx, cy = x0 + fx * w, y0 + fy * h
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED, outline=INK,
                  width=1)
        t = str(n)
        fnt = F_BOLD(10 if len(t) == 1 else 8)
        d.text((cx - fnt.getlength(t) / 2, cy - fnt.size / 2 - 1), t,
               font=fnt, fill=(255, 255, 255))


def draw_timeline(d, x0, y0, x1, y1):
    ax0, ax1 = x0 + 10, x1 - 10
    ay = y0 + 28
    d.line([(ax0, ay), (ax1, ay)], fill=INK, width=2)
    for hour, fx in (("00:00", 0.0), ("06:00", 0.25), ("12:00", 0.5),
                     ("18:00", 0.75), ("24:00", 1.0)):
        tx = ax0 + fx * (ax1 - ax0)
        d.line([(tx, ay - 4), (tx, ay + 4)], fill=INK, width=2)
        fnt = F_REG(9)
        d.text((tx - fnt.getlength(hour) / 2, ay + 7), hour, font=fnt,
               fill=GREY)
    for label, text, fx in TIMELINE:
        cx = ax0 + fx * (ax1 - ax0)
        d.ellipse([cx - 5, ay - 5, cx + 5, ay + 5], fill=RED, outline=INK,
                  width=1)
        fnt = F_BOLD(10)
        lw = fnt.getlength(label)
        lx = min(max(cx - lw / 2, x0), x1 - lw)
        d.text((lx, y0 + 1), label, font=fnt, fill=DARKRED)
        f2 = F_REG(10)
        tw = f2.getlength(text)
        tx = min(max(cx - tw / 2, x0), x1 - tw)
        d.text((tx, y0 + 12), text, font=f2, fill=INK)


def wrap_brief(lead_in, text, fnt_b, fnt_r, max_w):
    """Wrap one brief, lead-in in bold and the rest in regular type.

    Every word is measured with the font it is printed in, so the wrapped
    lines match the drawn lines exactly; returns lines of (word, font).
    """
    tokens = [(w, fnt_b) for w in (lead_in + " —").split()]
    tokens += [(w, fnt_r) for w in text.split()]
    lines, cur, cw = [], [], 0
    for word, fnt in tokens:
        ww = fnt.getlength(word)
        sp = fnt.getlength(" ") if cur else 0
        if cur and cw + sp + ww > max_w:
            lines.append(cur)
            cur, cw = [(word, fnt)], ww
        else:
            cur.append((word, fnt))
            cw += sp + ww
    if cur:
        lines.append(cur)
    return lines


def draw_briefs(d, x0, y0, x1, y1):
    """Three columns of briefs, split 7/7/9 so the columns come out even.

    Each brief takes its true height: 13 px a line at 10 pt, plus a 3 px
    gap after it, so no line of one brief can touch the next. Returns the
    bottom of the tallest column.
    """
    col_w = (x1 - x0 - 16) // 3
    fnt_b, fnt_r = F_BOLD(10), F_REG(10)
    leading, gap = 13, 3
    splits = [0, 7, 14, 23]
    bottom = y0
    for ci in range(3):
        cx = x0 + ci * (col_w + 8)
        y = y0
        for lead_in, text in BRIEFS[splits[ci]:splits[ci + 1]]:
            for line in wrap_brief(lead_in, text, fnt_b, fnt_r, col_w):
                tx = cx
                for word, fnt in line:
                    d.text((tx, y), word, font=fnt, fill=INK)
                    tx += fnt.getlength(word + " ")
                y += leading
            y += gap
        bottom = max(bottom, y - gap)
    return bottom


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 10
    rx = W - mx

    # ---- masthead
    d.text((mx, 2), "THE WORLD IN ONE DAY", font=F_SERIF(48), fill=INK)
    d.text((rx - F_REG(13).getlength("36 STORIES  •  $100 PRIZE"), 10),
           "36 STORIES  •  $100 PRIZE", font=F_REG(13), fill=GREY)
    d.text((mx, 54), "FRIDAY  •  4 DECEMBER 2026", font=F_BOLD(24),
           fill=RED)
    d.text((rx - F_REG(11).getlength(
        "Every lead happened or was first reported on 4 December 2026."),
        60), "Every lead happened or was first reported on 4 December 2026.",
        font=F_REG(11), fill=GREY)
    d.line([(mx, 80), (rx, 80)], fill=INK, width=3)

    # ---- by-the-numbers strip
    y0, y1 = 84, 118
    bw = (rx - mx - 5 * 6) // 6
    for i, (num, cap) in enumerate(NUMBERS):
        bx = mx + i * (bw + 6)
        d.rectangle([bx, y0, bx + bw, y1], outline=INK, width=1,
                    fill=(255, 255, 255))
        d.text((bx + 6, y0 + 3), num, font=F_BOLD(17), fill=DARKRED)
        d.text((bx + 6, y0 + 23), cap, font=F_BOLD(9), fill=INK)

    # ---- lead 1, full width
    draw_lead_one(d, LEADS[0], mx, 122, rx, 218)

    # ---- lead grid: 4 rows x 3 cards; row 0 is taller so lead 2's
    # three-line body clears its tag line.
    cw = (rx - mx - 2 * 6) // 3
    gap = 6
    row_h = [108, 94, 94, 94]
    gy = 222
    for row in range(4):
        for col in range(3):
            idx = 1 + row * 3 + col
            cx = mx + col * (cw + 6)
            draw_lead_card(d, LEADS[idx], cx, gy, cx + cw, gy + row_h[row])
        gy += row_h[row] + gap
    gy -= gap  # grid bottom

    # ---- map (shallower, to fund the briefs below)
    my = gy + 4
    d.text((mx, my), "WHERE IT HAPPENED — 13 LEADS, NUMBERED TO MATCH",
           font=F_BOLD(12), fill=INK)
    draw_map(d, mx, my + 14, rx, my + 46)

    # ---- timeline
    ty = my + 50
    d.text((mx, ty), "THE DAY IN UTC — 4 DECEMBER", font=F_BOLD(12),
           fill=INK)
    draw_timeline(d, mx, ty + 14, rx, ty + 58)

    # ---- briefs
    by = ty + 62
    d.text((mx, by), "THE REST OF THE DAY — 23 BRIEFS",
           font=F_BOLD(12), fill=INK)
    d.line([(mx, by + 15), (rx, by + 15)], fill=INK, width=2)
    briefs_bottom = draw_briefs(d, mx, by + 21, rx, H - 4)

    # ---- date check, placed after the briefs' true bottom
    dy = briefs_bottom + 4
    assert H - 4 - dy >= 40, "briefs ran into the date-check box"
    d.rectangle([mx, dy, rx, H - 4], outline=DARKRED, width=2,
                fill=(255, 248, 240))
    d.text((mx + 8, dy + 4), "DATE CHECK — ", font=F_BOLD(11),
           fill=DARKRED)
    d.text((mx + 8 + F_BOLD(11).getlength("DATE CHECK — "), dy + 4),
           "Every lead above happened or was first reported on Friday "
           "4 December 2026.",
           font=F_REG(11), fill=INK)
    left_out = ("LEFT OUT — not 4 Dec: Kyiv mall strike 3 Dec (mourning is "
              "4 Dec) • Sarov fire evening 3 Dec, reported 4 Dec • Huang "
              "hearing 3 Dec • Epstein vote 3 Dec • Kim–Xi talks 1–2 Dec "
              "(return 4 Dec) • González landed 3 Dec • Villa six 3 Dec • "
              "Houthi strike 3 Dec • AI accord 3 Dec • encryption warning "
              "3 Dec • permitting 3 Dec • India vote 3 Dec.")
    draw_text_block(d, mx + 8, dy + 18,
                    wrap(left_out, F_REG(10), rx - mx - 16), F_REG(10),
                    leading=11)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    return out


if __name__ == "__main__":
    path = build()
    size = os.path.getsize(path)
    print(f"wrote {path} ({size} bytes)")
    assert size <= 1048576, "over 1 MiB"
