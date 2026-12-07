#!/usr/bin/env python3
"""news-image-20261206: renders entry.png (1024x1024) summing up world news
of Sunday 6 December 2026. Written from scratch with Pillow. House format:
paper background, teal + coral accents, huge date, hero story, story grid,
numbered world map, briefing strip, sources footer."""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 26  # outer margin

PAPER = (247, 241, 227)   # warm off-white
INK = (26, 46, 46)        # dark teal ink
TEAL = (15, 118, 110)
TEAL_DARK = (16, 52, 50)
TEAL_MID = (32, 92, 88)
CORAL = (232, 93, 61)
CORAL_DARK = (198, 70, 44)
CARD = (255, 253, 247)
LINE = (214, 203, 184)
MUTED = (96, 104, 100)
MAP_DOT = (96, 150, 138)  # land dots on the dark map
MAP_SEA = (16, 52, 50)

FDIR = "/usr/share/fonts/truetype/liberation/"
SERIF_B = FDIR + "LiberationSerif-Bold.ttf"
SERIF = FDIR + "LiberationSerif-Regular.ttf"
SERIF_I = FDIR + "LiberationSerif-Italic.ttf"
SANS_B = FDIR + "LiberationSans-Bold.ttf"
SANS = FDIR + "LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, color, max_w, leading, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def spaced(draw, x, y, text, fnt, color, tracking=2):
    """Draw uppercase text with letter tracking; returns width used."""
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=fnt, fill=color)
        cx += draw.textlength(ch, font=fnt) + tracking
    return cx - x


# ---------------------------------------------------------------- stories
# (number, headline, body, place, lon, lat, label dx, label dy)
HERO = (
    "HOUTHI DRONE STRIKES RIYADH SKYSCRAPER",
    "A Houthi drone hit Al Faisaliah Tower in Riyadh; no injuries were "
    "reported early. The Saudi-led coalition vowed a decisive military "
    "response.",
    "RIYADH, SAUDI ARABIA", 46.7, 24.7,
)

PANELS = [
    (2, "ISRAEL KILLS HAMAS MILITARY CHIEF",
     "Israeli forces killed Nafez Sabih, head of Hamas's military wing in "
     "Gaza, in a pre-dawn strike on a Gaza City apartment block; Hamas "
     "confirmed. Six Palestinians died, including two children.",
     "GAZA CITY", 34.5, 31.5, -17, 35),
    (3, "EISENKOT FORMS GOVERNMENT TO OUST NETANYAHU",
     "Opposition leader Gadi Eisenkot told President Herzog he has formed a "
     "government to replace Netanyahu, beating a midnight deadline. A "
     "Knesset confidence vote is expected within days.",
     "JERUSALEM", 35.2, 31.8, 15, -30),
    (4, "F-16 DOWNING WAS US FRIENDLY FIRE",
     "US Central Command said its preliminary assessment is that incorrect "
     "targeting by another American aircraft brought down a US F-16 near "
     "the Strait of Hormuz on 4 Dec. The pilot ejected and was rescued in "
     "good condition.",
     "STRAIT OF HORMUZ", 55.6, 26.7, -40, 22),
    (5, "FIVE TANKERS ABLAZE IN STRAIT OF HORMUZ",
     "Iran's Revolutionary Guard Navy said five oil tankers were struck by "
     "explosions and fires while transferring cargo in the eastern Strait "
     "of Hormuz; one tanker hit a sea mine.",
     "STRAIT OF HORMUZ", 56.9, 26.1, -12, 38),
    (6, "EIGHT HOSTAGES KILLED AT PAKISTAN MINE",
     "Militants attacked the Reko Diq copper-gold mine in Balochistan, "
     "killing eight hostages \u2014 one Australian, two South Africans and "
     "five Pakistanis. All the attackers were killed.",
     "REKO DIQ, PAKISTAN", 62.0, 29.0, 39, 38),
    (7, "NIGERIA MASSACRE DEATH TOLL HITS 80",
     "The death toll from three days of gunmen attacks on villages in "
     "Plateau State's Barkin Ladi area rose to 80, with more than 1,000 "
     "homes destroyed.",
     "BARKIN LADI, NIGERIA", 8.9, 9.5, 0, 0),
    (8, "TORNADOES RAVAGE SOUTHERN UNITED STATES",
     "Tornadoes and severe storms swept Arkansas, Louisiana, Mississippi "
     "and Texas; 4.8m people were under tornado watch. Arkansas declared "
     "a state of emergency.",
     "SILOAM SPRINGS, ARKANSAS", -94.5, 36.2, -44, -4),    (9, "MARKETS ROUT: NASDAQ PLUNGES 2.37%",
     "Friday's sell-off: Nasdaq -2.37%, S&P 500 -1.47% to 7,297.07. "
     "Nvidia fell 7%+ on stalled OpenAI revenue; gold near $3,794. "
     "FTSE 100 topped 11,000.",
     "NEW YORK", -74.0, 40.7, 28, 14),
    (10, "TRUMP DEMANDS GIANT FED RATE CUT",
     "President Trump demanded a giant interest rate cut in a Sunday Truth "
     "Social post, blaming the Fed for a dead housing market, days before "
     "a meeting where markets expect a quarter-point hike.",
     "WASHINGTON", -77.0, 38.9, -30, 22),
    (11, "RUSSIA STRIKES KILL 12 IN UKRAINE",
     "Russian drone and missile attacks since Friday evening killed 12 "
     "across Ukraine, including five killed and 40 injured in "
     "Zaporizhzhia. The Kaniv hydroelectric dam was targeted.",
     "ZAPORIZHZHIA / KYIV", 35.1, 47.9, -17, -6),
    (12, "VERSTAPPEN WINS ABU DHABI FINALE",
     "Max Verstappen won the season-ending Abu Dhabi Grand Prix for Red "
     "Bull, passing Oscar Piastri on the penultimate lap. New world "
     "champion Kimi Antonelli finished third.",
     "ABU DHABI", 54.4, 24.5, 27, 22),
    (13, "US ARMY EXECUTES FORT HOOD GUNMAN",
     "The US Army executed former Major Nidal Hasan, 56, by firing squad "
     "on Saturday \u2014 the first US military execution since 1961 \u2014 "
     "for the 2009 attack that killed 13.",
     "FORT HOOD, TEXAS", -97.8, 31.1, -16, 12),
]

BRIEFING = [
    ("Ecuador floods kill one, three missing", "Al Jazeera"),
    ("Gambians vote in presidential election; Barrow seeks third term", "The Hindu"),
    ("Fighting nears Uvira in eastern DR Congo", "Reuters / AFP"),
    ("Mar\u00eda Corina Machado's convoy stoned in Venezuela; no injuries", "AP"),
    ("France to halve tourist visas for Russians in 2027", "Le Monde / AFP"),
    ("Poland intercepts Russian Il-20 spy plane over the Baltic", "Euronews"),
    ("Australia's under-16 social media ban removed 1.5m accounts in year one", "ABC"),
    ("Surfer in his 20s killed by shark at Handkerchief Beach, NSW", "ABC"),
]

# Rough continent outlines (lon, lat) for the dotted world map.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-80, 73), (-75, 62), (-65, 60), (-55, 52), (-60, 45), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-92, 14),
     (-83, 9), (-79, 9), (-92, 15), (-105, 20), (-110, 24), (-114, 29),
     (-120, 34), (-125, 40), (-124, 48), (-135, 58), (-155, 58),
     (-165, 60), (-168, 66)],
    [(-55, 60), (-40, 60), (-32, 68), (-22, 70), (-25, 76), (-40, 80),
     (-58, 76), (-60, 70), (-55, 60)],
    [(-79, 9), (-72, 12), (-62, 11), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-68, -52),
     (-70, -55), (-73, -50), (-73, -40), (-73, -30), (-70, -20),
     (-77, -12), (-81, -6), (-80, 0), (-79, 9)],
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12), (51, 11),
     (48, 0), (41, -5), (40, -15), (36, -25), (32, -29), (26, -34),
     (19, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8),
     (-17, 15), (-16, 20), (-10, 31), (-6, 35)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 58), (10, 57), (18, 56),
     (21, 55), (24, 59), (28, 60), (30, 62), (35, 66), (40, 68), (55, 68),
     (68, 73), (75, 73), (90, 75), (110, 74), (130, 72), (150, 70),
     (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (142, 50),
     (140, 42), (135, 35), (130, 33), (127, 35), (122, 38), (120, 32),
     (110, 20), (105, 10), (100, 8), (98, 12), (95, 16), (92, 21),
     (88, 22), (80, 15), (77, 8), (73, 20), (66, 25), (61, 25), (57, 26),
     (52, 26), (50, 29), (48, 30), (44, 29), (40, 36), (36, 36), (30, 36),
     (26, 38), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44), (3, 43),
     (-2, 37), (-6, 36), (-10, 36)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (-1, 51), (-5, 50)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -32),
     (153, -27), (146, -19), (142, -11), (136, -12), (132, -11),
     (126, -14), (122, -17), (114, -21), (113, -22)],
    [(95, 5), (105, 0), (110, -7), (115, -8), (120, -10), (125, -9),
     (130, -3), (135, -4), (141, -8), (138, -6), (130, 0), (120, 0),
     (110, 0), (100, 0), (95, 5)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (145, 44),
     (143, 42), (140, 36), (135, 33), (131, 32), (130, 31)],
    [(167, -45), (170, -42), (174, -41), (178, -38), (176, -40),
     (172, -43), (167, -45)],
]


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y):
            xinters = (xj - xi) * (y - yi) / (yj - yi) + xi
            if x < xinters:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in CONTINENTS)


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# thin teal rules top and bottom
d.rectangle([0, 0, W, 6], fill=TEAL)
d.rectangle([0, H - 6, W, H], fill=TEAL)

# ---------------------------------------------------------------- header
# kicker row
spaced(d, M, 22, "THE WORLD IN ONE DAY", font(SANS_B, 13), TEAL, tracking=3)
# coral story-count block, top right
d.rectangle([846, 14, 998, 104], fill=CORAL)
d.text((872, 22), "13", font=font(SERIF_B, 44), fill=(255, 253, 247))
d.text((930, 34), "STORIES", font=font(SANS_B, 15), fill=(255, 253, 247))
d.text((930, 56), "ONE DAY", font=font(SANS_B, 15), fill=(255, 253, 247))
d.text((872, 76), "12 PANELS + HERO", font=font(SANS_B, 10), fill=(255, 235, 225))
# huge date
d.text((M, 44), "SUNDAY 6 DECEMBER 2026", font=font(SERIF_B, 46), fill=INK)
d.text((M, 96), "The day's most consequential stories \u2014 from Riyadh to Abu Dhabi, "
                "Gaza to Fort Hood.", font=font(SERIF_I, 14), fill=MUTED)
d.line([M, 118, 998, 118], fill=INK, width=2)

# ---------------------------------------------------------------- hero
HX0, HY0, HX1, HY1 = M, 128, 998, 258
d.rectangle([HX0, HY0, HX1, HY1], fill=TEAL_DARK)
d.rectangle([HX0, HY0, HX1, HY0 + 4], fill=CORAL)
# art panel on the right: stylised Al Faisaliah Tower + drone
AX0, AX1 = 690, 998
d.rectangle([AX0, HY0, AX1, HY1], fill=(21, 66, 63))
# skyline silhouettes
for bx, bw, bh in [(700, 26, 34), (730, 18, 52), (752, 30, 26), (786, 16, 44),
                   (806, 24, 30), (934, 22, 40), (960, 26, 28)]:
    d.rectangle([bx, HY1 - bh, bx + bw, HY1], fill=(28, 82, 78))
# the tower: tapered shaft with its globe
d.polygon([(872, HY1), (880, HY0 + 44), (894, HY0 + 44), (902, HY1)],
          fill=(247, 241, 227))
d.ellipse([866, HY0 + 18, 908, HY0 + 60], outline=(247, 241, 227), width=3)
d.line([887, HY0 + 60, 887, HY0 + 44], fill=(247, 241, 227), width=2)
d.line([866, HY0 + 39, 908, HY0 + 39], fill=(247, 241, 227), width=2)
for wy in (HY0 + 78, HY0 + 104, HY0 + 130):
    d.line([878, wy, 896, wy], fill=TEAL_DARK, width=2)
# drone + impact burst (coral)
dx0, dy0 = 838, HY0 + 42
d.ellipse([dx0 - 3, dy0 - 3, dx0 + 3, dy0 + 3], fill=CORAL)
for ox, oy in [(-10, -8), (10, -8), (-10, 8), (10, 8)]:
    d.ellipse([dx0 + ox - 3, dy0 + oy - 3, dx0 + ox + 3, dy0 + oy + 3],
              outline=CORAL, width=2)
    d.line([dx0, dy0, dx0 + ox, dy0 + oy], fill=CORAL, width=1)
for ang in range(0, 360, 45):
    import math as _m
    r1, r2 = 12, 22
    x1 = 887 + r1 * _m.cos(_m.radians(ang))
    y1 = HY0 + 39 + r1 * _m.sin(_m.radians(ang))
    x2 = 887 + r2 * _m.cos(_m.radians(ang))
    y2 = HY0 + 39 + r2 * _m.sin(_m.radians(ang))
    d.line([x1, y1, x2, y2], fill=CORAL, width=2)
d.text((AX0 + 10, HY1 - 20), "AL FAISALIAH TOWER, RIYADH",
       font=font(SANS_B, 9), fill=(180, 205, 198))
# hero text
d.text((M + 12, HY0 + 10), "1  \u25cf  TOP STORY", font=font(SANS_B, 12), fill=CORAL)
y = HY0 + 32
y = draw_wrapped(d, M + 12, y, HERO[0], font(SERIF_B, 24), (255, 253, 247),
                 640, 30, max_lines=1)
y = draw_wrapped(d, M + 12, y + 6, HERO[1], font(SANS, 13), (214, 228, 224),
                 640, 18, max_lines=2)
d.text((M + 12, HY1 - 20), HERO[2], font=font(SANS_B, 11), fill=CORAL)

# ---------------------------------------------------------------- world map
MX0, MY0, MX1, MY1 = M, 268, 998, 398
d.rectangle([MX0, MY0, MX1, MY1], fill=MAP_SEA)
d.rectangle([MX0, MY0, MX1, MY0 + 4], fill=CORAL)
d.text((M + 12, MY0 + 10), "WHERE IT HAPPENED  \u2014  1 IS THE HERO, 2\u201313 THE PANELS BELOW",
       font=font(SANS_B, 11), fill=(255, 253, 247))
MAP_W, MAP_H = MX1 - MX0, MY1 - MY0
LAT_TOP, LAT_BOT = 78.0, -56.0


def ll_to_xy(lon, lat):
    x = MX0 + (lon + 180.0) / 360.0 * MAP_W
    y = MY0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * MAP_H
    return x, y


# dotted-grid continents
step = 11
gx = MX0 + 6
while gx < MX1 - 4:
    gy = MY0 + 46
    while gy < MY1 - 4:
        lon = (gx - MX0) / MAP_W * 360.0 - 180.0
        lat = LAT_TOP - (gy - MY0) / MAP_H * (LAT_TOP - LAT_BOT)
        if on_land(lon, lat):
            d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=MAP_DOT)
        gy += step
    gx += step

# numbered coral dots: hero = 1, panels = 2..13
ALL_DOTS = [(1, HERO[3], HERO[4], 16, -28)] + [
    (n, lon, lat, dx, dy) for (n, _h, _b, _p, lon, lat, dx, dy) in PANELS
]
for num, lon, lat, dx, dy in ALL_DOTS:
    x, y = ll_to_xy(lon, lat)
    lx, ly = x + dx, y + dy
    if dx or dy:
        d.line([x, y, lx, ly], fill=(200, 220, 214), width=1)
    d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 253, 247))
    r = 10
    d.ellipse([lx - r, ly - r, lx + r, ly + r], fill=CORAL,
              outline=(255, 253, 247), width=1)
    label = str(num)
    tw = d.textlength(label, font=font(SANS_B, 11))
    d.text((lx - tw / 2, ly - 8), label, font=font(SANS_B, 11),
           fill=(255, 253, 247))


# ---------------------------------------------------------------- story grid
GX0, GY0 = M, 408
COLS, ROWS = 3, 4
GAP = 10
CW = (998 - M - (COLS - 1) * GAP) // COLS   # 314
CH = 107
for idx, (num, head, body, place, _lon, _lat, _dx, _dy) in enumerate(PANELS):
    col, row = idx % COLS, idx // COLS
    x0 = GX0 + col * (CW + GAP)
    y0 = GY0 + row * (CH + GAP)
    x1, y1 = x0 + CW, y0 + CH
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=LINE, width=1)
    d.rectangle([x0, y0, x0 + 4, y1], fill=CORAL if num % 2 else TEAL)
    # top row: number chip + place
    d.rectangle([x0 + 12, y0 + 8, x0 + 36, y0 + 26], fill=TEAL_DARK)
    lab = str(num)
    tw = d.textlength(lab, font=font(SANS_B, 11))
    d.text((x0 + 24 - tw / 2, y0 + 9), lab, font=font(SANS_B, 11),
           fill=(255, 253, 247))
    d.text((x0 + 42, y0 + 10), place, font=font(SANS_B, 10), fill=CORAL_DARK)
    # headline (2 lines) + body (3 lines)
    y = y0 + 30
    y = draw_wrapped(d, x0 + 12, y, head, font(SANS_B, 13), INK,
                     CW - 24, 15, max_lines=2)
    draw_wrapped(d, x0 + 12, y + 2, body, font(SANS, 10), (58, 66, 64),
                 CW - 24, 12, max_lines=3)

# ---------------------------------------------------------------- briefing strip
BX0, BY0, BX1, BY1 = M, 876, 998, 962
d.rectangle([BX0, BY0, BX1, BY1], fill=TEAL_DARK)
d.rectangle([BX0, BY0, BX1, BY0 + 3], fill=CORAL)
d.text((M + 12, BY0 + 9), "ALSO ON SUNDAY \u2014 THE BRIEFING",
       font=font(SANS_B, 11), fill=(255, 253, 247))
BW2 = (BX1 - BX0 - 24) // 2
for i, (item, src) in enumerate(BRIEFING):
    col, row = i % 2, i // 2
    x = BX0 + 12 + col * (BW2 + 12)
    y = BY0 + 30 + row * 14
    d.text((x, y), "\u25cf", font=font(SANS_B, 10), fill=CORAL)
    d.text((x + 12, y), item, font=font(SANS, 10), fill=(232, 240, 236))
    iw = d.textlength(item, font=font(SANS, 10))
    d.text((x + 12 + iw + 5, y), "(" + src + ")", font=font(SANS, 9),
           fill=(150, 185, 178))

# ---------------------------------------------------------------- footer
fy = 970
d.text((M, fy), "Sources: AP, Reuters, BBC, NPR, Al Jazeera, Bloomberg, The Times, "
                "Euronews, CNN, ABC, France 24, Gulf News, Fox Business, The Hindu, "
                "Le Monde / AFP, Formula1.com",
       font=font(SANS, 9), fill=MUTED)
d.text((M, fy + 13), "Market figures are Friday 4 Dec closes, reported over the weekend. "
                     "The Fort Hood execution and the Reko Diq attack happened on "
                     "5 Dec and were confirmed and reported on Sunday 6 Dec.",
       font=font(SANS_I if False else SANS, 9), fill=MUTED)
d.text((M, fy + 26), "SUNDAY 6 DECEMBER 2026  \u00b7  THE WORLD IN ONE DAY",
       font=font(SANS_B, 9), fill=TEAL)

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
