# build_image.py — draws the news-image-20261127 front page (1024x1024 PNG).
# Run once in this session:  python3 build_image.py
# Writes entry.png next to this file. Deterministic: same input files give
# the same bytes every run (no timestamps, no randomness, no network).
# The entrypoint main.py only copies entry.png; this script is the record
# of how the image was drawn, kept in the repo for review.

import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

CREAM = (247, 241, 222)
PAPER = (250, 245, 228)
INK = (28, 24, 18)
GREY = (105, 100, 88)
RED = (178, 32, 27)
DARKRED = (140, 22, 18)
OCEAN = (207, 224, 232)
LAND = (232, 214, 168)
LAND_EDGE = (138, 122, 82)
GRID = (185, 205, 214)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width` px."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, font, width, max_lines=None):
    """Wrap text, optionally trimming to max_lines with an ellipsis."""
    lines = wrap(draw, text, font, width)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " ...", font=font) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + " ..."
    return lines


def para(draw, x, y, text, font, width, fill=INK, leading=None, max_lines=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    leading = leading or int(font.size * 1.18)
    for line in fit_text(draw, text, font, width, max_lines):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def centre(draw, cx, y, text, font, fill):
    draw.text((cx, y), text, font=font, fill=fill, anchor="ma")


def hero_scene(path, tw, th):
    """Centre-crop a scene photo to the target box and resize it."""
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    target = tw / th
    if sw / sh > target:
        nw = int(sh * target)
        im = im.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
    else:
        nh = int(sw / target)
        im = im.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
    return im.resize((tw, th), Image.LANCZOS)


# ---------------------------------------------------------------- content
# Region colours (used in the region bar, datelines and map pins).
REGIONS = {
    "ME": (166, 30, 30),
    "EU": (32, 80, 140),
    "EA": (31, 122, 92),
    "SEA": (106, 74, 158),
    "AF": (181, 106, 24),
    "NA": (47, 111, 143),
    "SA": (168, 58, 110),
    "OC": (61, 143, 163),
    "SAM": (90, 138, 42),
}
REGION_BAR = [
    ("ME", 4, "ME 4"), ("EU", 5, "EU 5"), ("EA", 4, "E ASIA 4"),
    ("SEA", 4, "SE ASIA 4"), ("AF", 5, "AFRICA 5"), ("NA", 4, "N AMER 4"),
    ("SA", 3, "S ASIA 3"), ("OC", 3, "OCEANIA 3"), ("SAM", 3, "S AMER 3"),
]

TIMELINE = [
    ("00:30", "Drone breaches Latvian airspace"),
    ("05:04", "NZ final count: hung parliament"),
    ("07:00", "Shanghai closes +3.6%"),
    ("13:30", "US deficit $149.5B"),
    ("15:48", "Turkey-Iran gas deal reported"),
    ("DAWN", "Gaza strike targets Hamas chief's son"),
    ("EARLY HRS", "EU leaders leave; Friday talks off"),
]

NUMBERS = [
    ("65 of 130", "NZ coalition seats — one short"),
    ("€1.58tn", "EU budget left undecided"),
    ("34", "dead in Ecuador floods; 80,000+ affected"),
    ("+3.6%", "Shanghai +3.6%, ChiNext +10.6%"),
    ("123", "Mackenzie manslaughter counts"),
    ("$149.5bn", "US goods deficit, widest since Mar 2025"),
]

HEROES = [
    {
        "num": 1, "region": "OC",
        "chip": "65 OF 130  •  ONE SHORT",
        "scene": "assets/hero1_nz.png",
        "place": "WELLINGTON  •  NEW ZEALAND",
        "source": "AP  •  EVENING REPORT",
        "headline": "Final count leaves New Zealand with a hung parliament",
        "body": ("National-led bloc takes 65 of 130 seats — one short of a majority. "
                 "The new centrist Opportunity Party, with 7 seats, holds the balance "
                 "of power. 484,865 special votes flipped Wairarapa by 81 and "
                 "Hamilton East by 173."),
        "badge": "CONFIRMED",
    },
    {
        "num": 2, "region": "EU",
        "chip": "€1.6TN  •  NO DEAL",
        "scene": "assets/hero2_eu.png",
        "place": "BRUSSELS  •  EUROPE",
        "source": "KREAB  •  REUTERS",
        "headline": "EU leaders leave Brussels summit with no budget deal",
        "body": ("Twelve hours of talks collapse as seven states walk out. Costa's "
                 "€1.58tn compromise budget (2028–2034) and the €45bn (about $49bn) "
                 "Ukraine loan are deferred to 17–18 Dec. Friday talks cancelled."),
        "badge": "CONFIRMED",
    },
    {
        "num": 3, "region": "ME",
        "chip": "7 KILLED  •  SON SURVIVES",
        "scene": "assets/hero3_gaza.png",
        "place": "GAZA CITY  •  GAZA",
        "source": "REUTERS  •  AFP",
        "headline": "Israeli dawn strike targets Hamas chief's last surviving son",
        "body": ("Izzeldeen al-Hayya survives the dawn strike on his Rimal apartment; "
                 "his family is wounded. Gaza civil defence says 7 were killed across "
                 "Gaza on Friday, straining the year-old ceasefire."),
        "badge": "REPORTED",
    },
]

MIDDLES = [
    {
        "num": 4, "region": "SAM", "kind": "flood",
        "place": "PIURA  •  PERU", "source": "AFP",
        "headline": "El Niño floods swamp Piura; 34 dead in Ecuador",
        "body": "Waist-high water after 12 hours of rain; 80,000+ affected, 47,000 harmed or displaced.",
    },
    {
        "num": 5, "region": "EA", "kind": "stocks",
        "place": "SHANGHAI  •  CHINA", "source": "DOW JONES",
        "headline": "China stocks surge on Beijing support pledge",
        "body": "Shanghai +3.6%, ChiNext +10.6% — best session in two years after Li Qiang's pledge.",
    },
    {
        "num": 6, "region": "AF", "kind": "bars",
        "place": "MOMBASA  •  KENYA", "source": "TBS NEWS",
        "headline": "Cult leader Mackenzie guilty on 123 counts",
        "body": "Court convicts the doomsday preacher of 123 manslaughter counts over Shakahola deaths.",
    },
    {
        "num": 7, "region": "NA", "kind": "scales",
        "place": "OTTAWA  •  CANADA", "source": "WSJ",
        "headline": "Top court largely upholds Quebec symbols ban",
        "body": "Supreme Court rules 6–1 that Bill 21 stands under the notwithstanding clause.",
    },
    {
        "num": 8, "region": "SEA", "kind": "trade",
        "place": "HANOI  •  VIETNAM", "source": "CLASH REPORT",
        "headline": "CPTPP opens accession talks with three nations",
        "body": "Indonesia, Philippines and UAE get working groups — biggest expansion since 2018.",
    },
    {
        "num": 9, "region": "EU", "kind": "drone",
        "place": "LUDZA  •  LATVIA", "source": "REUTERS",
        "headline": "Drone breaches Latvian airspace; NATO jets scrambled",
        "body": "Unidentified drone crosses near the Russian border at 02:30; alert lifted 02:55.",
    },
    {
        "num": 10, "region": "SA", "kind": "ship",
        "place": "NEW DELHI  •  INDIA", "source": "PTI",
        "headline": "Jaishankar: attacks on shipping 'unacceptable'",
        "body": "At IORA, India urges a global response after 20 Indian seafarers died in attacks.",
    },
    {
        "num": 11, "region": "EU", "kind": "mic",
        "place": "KYIV  •  UKRAINE", "source": "BBC",
        "headline": "Zelensky: calling Putin Trump's 'friend' is 'strange'",
        "body": "'He's an aggressor, and a killer... He can't be a friend,' he tells the BBC.",
    },
    {
        "num": 12, "region": "AF", "kind": "convoy",
        "place": "LUBERO  •  DR CONGO", "source": "PEOPLE DAILY",
        "headline": "Uganda withdraws troops from eastern DR Congo",
        "body": "UPDF to leave Lubero within two weeks, ending nearly two years against ADF remnants.",
    },
    {
        "num": 13, "region": "ME", "kind": "jet",
        "place": "HENGAM ISLAND  •  IRAN", "source": "IANS",
        "headline": "IRGC says it fired warning shots at a US F-16",
        "body": "Claim unconfirmed; the US did not immediately comment.",
    },
]

# (number, text, source tag) — #21 carries a CLAIM tag: neither side
# officially announced the deal; Bloomberg reported it on Friday.
# #25, #18 and #27 are worded as Friday developments, not Friday events.
BRIEFS = [
    (14, "US goods deficit widest since Mar 2025, $149.5B; imports record $365.3B", "REUTERS"),
    (15, "Wall Street rebounds on Black Friday; S&P 500 +1.6% to 7,297.49", "ARGUS"),
    (16, "Mexico files formal complaint with US over DEA tip line", "REUTERS"),
    (17, "Chile sentences ex-Army chief Izurieta to 5 years + 1 day for money laundering", "GROUND NEWS"),
    (18, "Brazil markets rally Friday after Lula names Trabuco finance minister", "SAWTI"),
    (19, "France slips into technical recession as INSEE revises GDP down", "LE MONDE"),
    (20, "Estonia puts air defences on higher readiness after Baltic drone alerts", "BYTES EUROPE"),
    (21, "Turkey extends Iran gas import deal to 2032, reported Friday  CLAIM", "RIGZONE"),
    (22, "Iran truckers' strike enters sixth day, spreads to 20 cities", "BREITBART"),
    (23, "Burundi bars main opposition leader Rwasa from 2027 race", "AFP"),
    (24, "Kenya ex-governor Obado jailed 25 years for Sharon Otieno murder", "PEOPLE DAILY"),
    (25, "Guinea-Bissau junta delays elections to Nov 2028, first reported Friday", "SPECTATOR AFRICA"),
    (26, "Pakistan Shaheens beat Bangladesh A by 5 wickets, reach Asia Cup final", "ITDC INDIA"),
    (27, "PTI condemns bid to detain JUI-F chief Fazlur Rehman; sit-ins end", "FREEDOM PRESS"),
    (28, "KOSPI surges 4.34% to 4,915.68; Samsung +4.55%, SK hynix +5.41%", "KOREA JOONGANG DAILY"),
    (29, "China finalises blockchain digital-identity rules, effective 1 Mar 2027", "CRYPTONEWS"),
    (30, "China launches Yaogan-50 04 satellite on Long March-6", "XINHUA"),
    (31, "Moody's upgrades Vietnam to Ba1, stable outlook", "MORNINGSTAR"),
    (32, "Philippines posts record $6.95bn trade deficit in October", "BUSINESSWORLD"),
    (33, "Singapore median income tops S$6,000 for first time", "CNA"),
    (34, "Australia: AFAC bushfire outlook — heightened risk in 6 of 8 states", "AFAC"),
    (35, "Australia passes gas reservation law, up to 20% of LNG for domestic use", "ALP"),
]

DATE_CHECK = ("NOT 27 NOV:  Hong Kong fire anniversary — 26 Nov  •  Shenzhou-24 launch — 25 Nov  •  "
              "Giza tanker blast, 31 killed — 25 Nov  •  Hormuz tanker mines / Jazan refinery strike — 26 Nov  •  "
              "Taiwan elections — 28 Nov  •  ECB chief nominated — 26 Nov  •  Trump Thanksgiving calls — 26 Nov  •  "
              "COP31 collapse — 22 Nov  •  Flinders Island bushfire — 26 Nov  •  Bank of Korea rate rise — 26 Nov  •  "
              "Laos leaves LDC list — 24 Nov  •  Macy's parade postponed — 26 Nov")

# ------------------------------------------------------------------- map
# Simplified continent outlines as (lon, lat) points, equirectangular.
# Coarse on purpose: at 490x190 px only the recognisable shapes matter.
NORTH_AMERICA = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
    (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29),
    (-110, 24), (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12),
    (-83, 9), (-80, 8), (-79, 9), (-83, 10), (-87, 13), (-90, 14), (-92, 15),
    (-95, 17), (-97, 19), (-97, 22), (-97, 26), (-93, 30), (-89, 30),
    (-84, 30), (-81, 25), (-80, 32), (-76, 35), (-74, 40), (-70, 42),
    (-68, 45), (-65, 44), (-60, 47), (-55, 47), (-60, 52), (-64, 58),
    (-68, 58), (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69),
    (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
    (-20, 74), (-25, 76), (-35, 78), (-50, 76), (-58, 74), (-60, 70), (-58, 64)]
SOUTH_AMERICA = [(-80, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
    (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
    (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -35), (-52, -32),
    (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
    (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
    (-77, 8), (-80, 9)]
AFRICA = [(-17, 15), (-17, 20), (-15, 25), (-10, 30), (-6, 33), (-2, 35),
    (5, 37), (10, 37), (11, 34), (15, 32), (20, 32), (25, 32), (30, 31),
    (32, 31), (34, 28), (35, 23), (37, 20), (39, 15), (41, 11), (43, 11),
    (46, 11), (48, 11), (51, 12), (51, 10), (48, 5), (44, 0), (41, -3),
    (40, -8), (40, -12), (39, -17), (36, -20), (33, -26), (29, -30),
    (27, -33), (20, -35), (17, -32), (15, -27), (13, -20), (12, -15),
    (12, -10), (13, -5), (9, -1), (9, 4), (4, 6), (-2, 5), (-8, 5),
    (-13, 8), (-17, 12), (-17, 15)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (44, -25),
    (43, -21), (44, -16)]
EURASIA = [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 49), (2, 51),
    (5, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (13, 66),
    (18, 69), (25, 71), (30, 70), (35, 68), (40, 68), (45, 68), (50, 69),
    (55, 68), (60, 69), (65, 69), (70, 72), (75, 73), (80, 73), (85, 74),
    (90, 75), (95, 76), (100, 77), (105, 78), (110, 74), (115, 73), (120, 73),
    (125, 72), (130, 72), (135, 72), (140, 72), (145, 72), (150, 70),
    (155, 69), (158, 66), (160, 62), (162, 58), (158, 52), (156, 50),
    (150, 59), (142, 54), (141, 50), (140, 45), (138, 42), (135, 38),
    (132, 35), (130, 33), (127, 35), (126, 38), (127, 40), (130, 42),
    (132, 43), (135, 44), (138, 46), (140, 40), (141, 38), (139, 35),
    (137, 34), (135, 33), (132, 33), (130, 31), (128, 30), (126, 28),
    (124, 26), (122, 28), (120, 25), (118, 25), (116, 23), (114, 22),
    (112, 22), (110, 20), (108, 18), (106, 16), (105, 10), (104, 9),
    (103, 7), (101, 6), (100, 7), (99, 10), (98, 12), (97, 15), (94, 17),
    (92, 21), (89, 22), (86, 20), (83, 17), (80, 13), (77, 8), (75, 12),
    (73, 17), (72, 21), (70, 22), (67, 24), (64, 25), (61, 25), (59, 25),
    (57, 26), (54, 26), (52, 28), (50, 29), (48, 30), (50, 28), (52, 26),
    (54, 25), (56, 26), (58, 24), (59, 22), (57, 19), (55, 17), (52, 15),
    (48, 14), (45, 13), (43, 12), (42, 15), (40, 18), (39, 21), (38, 24),
    (37, 27), (35, 29), (36, 31), (36, 36), (33, 36), (30, 36), (27, 37),
    (23, 36), (22, 38), (19, 40), (18, 40), (16, 38), (15, 40), (13, 41),
    (11, 43), (8, 44), (6, 43), (3, 43), (0, 40), (-2, 37), (-5, 36), (-9, 37)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
    (-3, 50), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
    (141, 41), (142, 43), (144, 44), (143, 42), (141, 39), (140, 36),
    (139, 34), (137, 34), (134, 34), (132, 33), (130, 31)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33),
    (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38),
    (150, -37), (153, -32), (153, -27), (150, -23), (146, -19), (142, -15),
    (142, -11), (140, -17), (139, -17), (136, -15), (135, -12), (132, -11),
    (130, -13), (129, -15), (126, -14), (124, -15), (122, -17), (120, -20),
    (117, -20), (114, -22)]
TASMANIA = [(145, -41), (148, -41), (148, -43), (146, -44), (145, -41)]
BORNEO = [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (114, -4),
    (110, -2), (109, 1)]
SUMATRA = [(95, 5), (100, 0), (104, -3), (106, -6), (104, -5), (101, -1),
    (97, 3), (95, 5)]
JAVA = [(105, -6), (110, -7), (114, -8), (114, -7), (110, -6), (105, -6)]
NEW_GUINEA = [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9),
    (147, -9), (143, -8), (138, -8), (134, -4), (131, -1)]
PHILIPPINES = [(120, 18), (122, 18), (122, 14), (121, 11), (123, 10),
    (124, 11), (126, 7), (122, 7), (120, 10), (120, 18)]
SRI_LANKA = [(80, 9), (81, 7), (80, 6), (79, 8), (80, 9)]
NZ_NORTH = [(174, -37), (176, -38), (178, -38), (176, -40), (174, -41),
    (173, -39), (174, -37)]
NZ_SOUTH = [(168, -44), (170, -43), (172, -41), (173, -42), (171, -44),
    (169, -46), (167, -45), (168, -44)]
LAND_POLYS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, MADAGASCAR,
    EURASIA, UK, JAPAN, AUSTRALIA, TASMANIA, BORNEO, SUMATRA, JAVA,
    NEW_GUINEA, PHILIPPINES, SRI_LANKA, NZ_NORTH, NZ_SOUTH]

# (story no, lon, lat, region, dx, dy) — dx/dy nudge crowded pins apart.
PINS = [
    (1, 174.78, -41.29, "OC", 0, 0),
    (2, 4.35, 50.85, "EU", 5, -6),
    (3, 34.45, 31.52, "ME", 0, 0),
    (4, -80.63, -5.19, "SAM", 0, 0),
    (5, 121.47, 31.23, "EA", 0, 0),
    (6, 39.67, -4.05, "AF", 0, 0),
    (7, -75.70, 45.42, "NA", 0, 0),
    (8, 105.85, 21.03, "SEA", -6, -4),
    (9, 27.72, 56.55, "EU", -3, 6),
    (10, 77.21, 28.61, "SA", 0, 0),
    (11, 30.52, 50.45, "EU", 3, 5),
    (12, 29.23, -0.92, "AF", 0, 0),
    (13, 55.88, 26.65, "ME", 0, 0),
    (14, -77.04, 38.90, "NA", 0, 0),
    (15, -74.01, 40.71, "NA", 4, 5),
    (16, -99.13, 19.43, "NA", 0, 0),
    (17, -70.66, -33.45, "SAM", 0, 0),
    (18, -47.88, -15.79, "SAM", 0, 0),
    (19, 2.35, 48.85, "EU", -6, -3),
    (20, 24.75, 59.44, "EU", 6, 2),
    (21, 32.86, 39.93, "ME", 0, 0),
    (22, 51.39, 35.69, "ME", 4, -4),
    (23, 29.36, -3.38, "AF", 0, 0),
    (24, 36.82, -1.29, "AF", 5, 4),
    (25, -15.58, 11.86, "AF", 0, 0),
    (26, 74.36, 31.52, "SA", 0, 0),
    (27, 73.05, 33.68, "SA", -5, -4),
    (28, 126.98, 37.57, "EA", 0, 0),
    (29, 116.40, 39.90, "EA", 0, 0),
    (30, 111.61, 38.85, "EA", -4, 5),
    (31, 105.85, 21.03, "SEA", 6, 5),
    (32, 120.98, 14.60, "SEA", 0, 0),
    (33, 103.82, 1.35, "SEA", 0, 0),
    (34, 151.21, -33.87, "OC", 0, 0),
    (35, 149.13, -35.28, "OC", 0, -5),
]

# ------------------------------------------------------- middle scenes
# Small flat vector scenes, drawn with PIL primitives only. Each takes the
# ImageDraw, the box (x, y, w, h) and draws inside it.

def scene_flood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 96, 140))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(24, 58, 96))
    for i, yy in enumerate((0.60, 0.72, 0.84)):
        d.arc([x - 8 + i * 6, y + h * yy, x + w // 3 + i * 6, y + h * yy + 16],
              180, 360, fill=(180, 210, 235), width=2)
        d.arc([x + w // 2 + i * 6, y + h * yy + 4, x + w + i * 6,
               y + h * yy + 20], 180, 360, fill=(180, 210, 235), width=2)
    for rx in (0.12, 0.55):
        bx = x + w * rx
        d.polygon([(bx, y + h * 0.52), (bx + 16, y + h * 0.30),
                   (bx + 32, y + h * 0.52)], fill=(140, 60, 40))
        d.rectangle([bx + 3, y + h * 0.52, bx + 29, y + h * 0.62],
                    fill=(110, 48, 32))


def scene_stocks(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 68, 44))
    for gx in range(1, 6):
        d.line([x + w * gx / 6, y, x + w * gx / 6, y + h],
               fill=(40, 100, 70), width=1)
    for gy in range(1, 4):
        d.line([x, y + h * gy / 4, x + w, y + h * gy / 4],
               fill=(40, 100, 70), width=1)
    pts = [(x + 6, y + h * 0.78), (x + w * 0.3, y + h * 0.62),
           (x + w * 0.5, y + h * 0.68), (x + w * 0.72, y + h * 0.38),
           (x + w - 10, y + h * 0.16)]
    d.line(pts, fill=(120, 230, 140), width=3, joint="curve")
    d.polygon([(x + w - 10, y + h * 0.16), (x + w - 24, y + h * 0.16),
               (x + w - 10, y + h * 0.02)], fill=(120, 230, 140))


def scene_bars(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(74, 66, 60))
    for i in range(7):
        bx = x + 12 + i * (w - 24) / 6
        d.rectangle([bx, y + 3, bx + 5, y + h - 3], fill=(190, 185, 175))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(52, 46, 42))
    d.ellipse([x + w * 0.42, y + h * 0.30, x + w * 0.58, y + h * 0.62],
              fill=(178, 32, 27))


def scene_scales(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(158, 188, 214))
    cx, top = x + w / 2, y + 6
    d.line([cx, top, cx, y + h - 8], fill=(30, 50, 90), width=2)
    d.line([x + 18, top + 8, x + w - 18, top + 8], fill=(30, 50, 90), width=2)
    for sx in (x + 18, x + w - 18):
        d.line([sx, top + 8, sx - 12, y + h * 0.62], fill=(30, 50, 90), width=1)
        d.line([sx, top + 8, sx + 12, y + h * 0.62], fill=(30, 50, 90), width=1)
        d.arc([sx - 12, y + h * 0.58, sx + 12, y + h * 0.78], 0, 180,
              fill=(30, 50, 90), width=2)
    d.ellipse([cx - 3, y + h - 10, cx + 3, y + h - 4], fill=(30, 50, 90))


def scene_trade(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 96, 110))
    d.ellipse([x + 8, y + 4, x + 34, y + h - 4], outline=(240, 240, 230),
              width=2)
    d.line([x + 8, y + h / 2, x + 34, y + h / 2], fill=(240, 240, 230), width=1)
    d.arc([x + 16, y + 4, x + 26, y + h - 4], 270, 90, fill=(240, 240, 230),
          width=1)
    for i, col in enumerate(((210, 80, 40), (240, 200, 60), (120, 200, 90))):
        bx = x + 44 + i * 48
        d.rectangle([bx, y + 8, bx + 40, y + h - 8], fill=col)
        d.line([bx, y + 14, bx + 40, y + 14], fill=(255, 255, 255), width=1)


def scene_drone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 32, 58))
    for sx, sy in ((0.3, 0.4), (0.7, 0.55)):
        cx, cy = x + w * sx, y + h * sy
        d.ellipse([cx - 8, cy - 4, cx + 8, cy + 4], fill=(200, 205, 215))
        d.line([cx - 16, cy - 8, cx + 16, cy - 8], fill=(200, 205, 215), width=2)
        d.line([cx - 16, cy + 8, cx + 16, cy + 8], fill=(200, 205, 215), width=2)
    tx, ty = x + w - 26, y + 5
    d.polygon([(tx, ty), (tx + 22, ty), (tx + 11, ty + 18)], fill=(230, 150, 30))
    d.text((tx + 11, ty + 4), "!", font=F(SANSB, 11), fill=(20, 20, 20),
           anchor="ma")


def scene_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 92, 138))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(20, 60, 100))
    for i, yy in enumerate((0.70, 0.84)):
        d.arc([x + i * 20, y + h * yy, x + 60 + i * 20, y + h * yy + 12],
              180, 360, fill=(200, 225, 245), width=2)
    hx = x + w * 0.18
    d.polygon([(hx, y + h * 0.58), (hx + w * 0.62, y + h * 0.58),
               (hx + w * 0.56, y + h * 0.72), (hx + w * 0.06, y + h * 0.72)],
              fill=(40, 40, 48))
    for i, col in enumerate(((200, 70, 50), (60, 140, 90), (220, 180, 60))):
        d.rectangle([hx + 14 + i * 30, y + h * 0.30, hx + 40 + i * 30,
                     y + h * 0.56], fill=col)


def scene_mic(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 58, 128))
    cx = x + w * 0.30
    d.ellipse([cx - 11, y + 5, cx + 11, y + 27], fill=(235, 235, 240))
    d.rectangle([cx - 2, y + 27, cx + 2, y + h - 4], fill=(235, 235, 240))
    for r in (16, 24, 32):
        d.arc([cx - r, y + 12 - r + 8, cx + r, y + 12 + r + 8], -55, 55,
              fill=(240, 210, 90), width=2)
    d.polygon([(x + w * 0.62, y + h * 0.75), (x + w * 0.72, y + h * 0.30),
               (x + w * 0.82, y + h * 0.75)], fill=(240, 210, 90))
    d.rectangle([x + w * 0.60, y + h * 0.75, x + w * 0.84, y + h * 0.82],
                fill=(240, 210, 90))


def scene_convoy(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(128, 118, 72))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(88, 80, 48))
    d.rectangle([x + 16, y + h * 0.34, x + 108, y + h * 0.62], fill=(60, 62, 58))
    d.rectangle([x + 112, y + h * 0.42, x + 142, y + h * 0.62], fill=(70, 72, 68))
    d.rectangle([x + 118, y + h * 0.46, x + 132, y + h * 0.54],
                fill=(170, 210, 235))
    for wx in (38, 92, 128):
        d.ellipse([x + wx, y + h * 0.60, x + wx + 12, y + h * 0.60 + 12],
                  fill=(25, 25, 25))
    d.polygon([(x + w - 34, y + 6), (x + w - 10, y + 6), (x + w - 22, y + 18)],
              fill=(230, 150, 30))


def scene_jet(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(140, 155, 175))
    d.ellipse([x + w - 40, y + 4, x + w - 8, y + 36], fill=(240, 235, 220))
    cx, cy = x + w * 0.42, y + h * 0.52
    d.polygon([(cx - 52, cy), (cx + 52, cy - 5), (cx + 66, cy),
               (cx + 52, cy + 5)], fill=(52, 58, 68))
    d.polygon([(cx - 6, cy), (cx + 16, cy - 18), (cx + 26, cy - 18),
               (cx + 18, cy)], fill=(52, 58, 68))
    d.polygon([(cx - 6, cy), (cx + 16, cy + 18), (cx + 26, cy + 18),
               (cx + 18, cy)], fill=(52, 58, 68))
    d.polygon([(cx - 52, cy), (cx - 40, cy - 8), (cx - 34, cy),
               (cx - 40, cy + 8)], fill=(120, 60, 40))


SCENES = {"flood": scene_flood, "stocks": scene_stocks, "bars": scene_bars,
          "scales": scene_scales, "trade": scene_trade, "drone": scene_drone,
          "ship": scene_ship, "mic": scene_mic, "convoy": scene_convoy,
          "jet": scene_jet}

# ------------------------------------------------------------ composition

def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=3)

    # ---- kicker strip
    d.text((14, 4), "THE WORLD IN ONE DAY", font=F(SANSB, 12), fill=RED)
    centre(d, 512, 5, "DAY 331 OF 2026", F(SANSB, 10), GREY)
    d.text((1010, 5), "ALL TIMES UTC  •  RANKED BY CONSEQUENCE",
           font=F(SANSB, 10), fill=GREY, anchor="ra")
    d.line([14, 21, 1010, 21], fill=INK, width=2)

    # ---- masthead
    centre(d, 512, 24, "Friday 27 November 2026", F(SERIF, 46), INK)
    d.line([14, 76, 1010, 76], fill=INK, width=1)
    centre(d, 512, 81, "35 STORIES  •  9 REGIONS  •  EVERY ONE DATED "
           "FRIDAY 27 NOVEMBER 2026", F(SANSB, 14), RED)

    # ---- red ticker: the three hero headlines, shortened
    d.rectangle([14, 100, 1010, 120], fill=RED)
    centre(d, 512, 103, "HUNG PARLIAMENT IN NEW ZEALAND  •  "
           "EU BUDGET SUMMIT COLLAPSES  •  GAZA STRIKE TARGETS "
           "HAMAS CHIEF'S SON", F(SANSB, 12), (255, 255, 255))

    # ---- timeline: first reported (UTC)
    d.rectangle([14, 124, 158, 152], fill=INK)
    centre(d, 86, 133, "FIRST REPORTED", F(SANSB, 9), (255, 255, 255))
    centre(d, 86, 143, "(UTC)", F(SANSB, 9), (255, 255, 255))
    colw = (1010 - 164) / 7
    for i, (t, label) in enumerate(TIMELINE):
        cx = 164 + i * colw
        d.text((cx + 4, 124), t, font=F(SANSB, 9), fill=RED)
        para(d, cx + 4, 136, label, F(SANS, 8), colw - 8, leading=9,
             max_lines=2)

    # ---- numbers strip
    for i, (num, cap) in enumerate(NUMBERS):
        cx = 14 + i * 166
        d.text((cx, 156), num, font=F(SERIF, 23), fill=INK)
        para(d, cx, 182, cap, F(SANS, 8), 158, leading=9.5, max_lines=2)

    # ---- region bar
    d.rectangle([14, 200, 140, 216], fill=INK)
    centre(d, 77, 204, "STORIES BY REGION", F(SANSB, 9), (255, 255, 255))
    bx, bw = 146, 1010 - 146
    unit = bw / 35.0
    for code, count, label in REGION_BAR:
        seg = count * unit
        d.rectangle([bx, 200, bx + seg - 1, 216], fill=REGIONS[code])
        centre(d, bx + seg / 2, 204, label, F(SANSB, 8), (255, 255, 255))
        bx += seg

    # ---- heroes
    colw, gap = 326, 9
    for hi, hero in enumerate(HEROES):
        hx = 14 + hi * (colw + gap)
        d.rectangle([hx, 220, hx + colw, 238], fill=RED)
        centre(d, hx + colw / 2, 223, hero["chip"], F(SANSB, 12),
               (255, 255, 255))
        scene = hero_scene(os.path.join(BASE, hero["scene"]), colw, 150)
        img.paste(scene, (hx, 240))
        d.rectangle([hx, 240, hx + colw, 390], outline=INK, width=1)
        # honesty badge overlaid on the scene's top-right corner
        tag = hero["badge"]
        tw = d.textlength(tag, font=F(SANSB, 8)) + 14
        d.rectangle([hx + colw - tw - 6, 246, hx + colw - 6, 263],
                    fill=(255, 255, 255), outline=RED, width=1)
        centre(d, hx + colw - tw / 2 - 6, 248, tag, F(SANSB, 8), RED)
        # dateline row
        cy = 399
        d.ellipse([hx, cy - 9, hx + 18, cy + 9], fill=RED)
        centre(d, hx + 9, cy - 7, str(hero["num"]), F(SANSB, 11),
               (255, 255, 255))
        d.text((hx + 24, cy - 7), hero["place"], font=F(SANSB, 10), fill=RED)
        d.text((hx + colw, cy - 6), hero["source"], font=F(SANS, 8),
               fill=GREY, anchor="ra")
        # headline + body
        para(d, hx, 413, hero["headline"], F(SERIF, 17), colw, leading=19,
             max_lines=2)
        para(d, hx, 451, hero["body"], F(SANS, 10), colw, leading=12,
             max_lines=4)

    # ---- middles: two rows of five
    mcolw, mgap = 195, 5
    for mi, m in enumerate(MIDDLES):
        row, col = divmod(mi, 5)
        mx = 14 + col * (mcolw + mgap)
        my = 504 + row * 96
        SCENES[m["kind"]](d, mx, my, mcolw, 32)
        d.rectangle([mx, my, mx + mcolw, my + 32], outline=INK, width=1)
        cy = my + 45
        d.ellipse([mx, cy - 8, mx + 16, cy + 8], fill=REGIONS[m["region"]])
        centre(d, mx + 8, cy - 6, str(m["num"]), F(SANSB, 9),
               (255, 255, 255))
        d.text((mx + 21, cy - 6), m["place"], font=F(SANSB, 8),
               fill=REGIONS[m["region"]])
        d.text((mx + mcolw, cy - 6), m["source"], font=F(SANS, 7),
               fill=GREY, anchor="ra")
        para(d, mx, my + 53, m["headline"], F(SANSB, 10), mcolw,
             leading=12, max_lines=2)
        para(d, mx, my + 77, m["body"], F(SANS, 8), mcolw, leading=9.5,
             max_lines=2)

    # ---- map + briefs headers
    d.rectangle([14, 696, 170, 712], fill=INK)
    centre(d, 92, 699, "WHERE IT HAPPENED", F(SANSB, 9), (255, 255, 255))
    d.rectangle([516, 696, 1010, 712], fill=INK)
    centre(d, 763, 699, "ALSO ON FRIDAY 27 NOVEMBER — 22 MORE DATED BRIEFS",
           F(SANSB, 9), (255, 255, 255))

    # ---- map: real continents, equirectangular, pins at true lon/lat
    map_x, map_y, map_w, map_h = 14, 716, 490, 182
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], fill=OCEAN)
    lon0, lon1, lat0, lat1 = -168.0, 192.0, -58.0, 86.0

    def proj(lon, lat):
        return (map_x + (lon - lon0) / (lon1 - lon0) * map_w,
                map_y + (lat1 - lat) / (lat1 - lat0) * map_h)

    for lon in range(-150, 181, 30):
        gx, _ = proj(lon, 0)
        d.line([gx, map_y, gx, map_y + map_h], fill=GRID, width=1)
    for lat in (-40, -20, 0, 20, 40, 60):
        _, gy = proj(0, lat)
        d.line([map_x, gy, map_x + map_w, gy], fill=GRID, width=1)
    for poly in LAND_POLYS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    for num, lon, lat, region, dx, dy in PINS:
        px, py = proj(lon, lat)
        px, py = px + dx, py + dy
        d.ellipse([px - 6.5, py - 6.5, px + 6.5, py + 6.5],
                  fill=REGIONS[region], outline=(255, 255, 255), width=1)
        centre(d, px, py - 5, str(num), F(SANSB, 7), (255, 255, 255))
    d.rectangle([map_x, map_y, map_x + map_w, map_y + map_h], outline=INK,
                width=1)
    d.text((map_x + 5, map_y + map_h - 12), "pin = story no.",
           font=F(SANS, 7), fill=GREY)

    # ---- briefs: 22 numbered one-liners with source tags
    bx0, by0 = 516, 716
    f_num = F(SANSB, 8)
    f_txt = F(SANS, 8)
    f_src = F(SANSB, 7)
    for i, (num, text, src) in enumerate(BRIEFS):
        ly = by0 + i * 8.2
        d.text((bx0, ly), str(num), font=f_num, fill=RED)
        tx = bx0 + 18
        line = text + "  —  " + src
        if d.textlength(line, font=f_txt) > 1010 - tx:
            while d.textlength(line + "...", font=f_txt) > 1010 - tx:
                line = line[:-1]
            line += "..."
        d.text((tx, ly), line, font=f_txt, fill=INK)

    # ---- DATE CHECK strip (must not be clipped: 3 lines max, own box)
    d.rectangle([14, 902, 1010, 952], fill=RED)
    d.text((24, 916), "DATE", font=F(SANSB, 12), fill=(255, 255, 255))
    d.text((24, 930), "CHECK", font=F(SANSB, 12), fill=(255, 255, 255))
    para(d, 116, 907, DATE_CHECK, F(SANS, 9), 884, leading=12.5,
         max_lines=3, fill=(255, 255, 255))

    # ---- HOW SURE legend
    d.text((14, 958), "HOW SURE", font=F(SANSB, 9), fill=INK)
    legend = [((31, 122, 58), "CONFIRMED  2+ outlets"),
              ((32, 80, 140), "OFFICIAL  on the record"),
              ((181, 106, 24), "REPORTED  single wire / local"),
              ((166, 30, 30), "CLAIM  one side's account")]
    lx = 92
    for col, label in legend:
        d.rectangle([lx, 959, lx + 8, 967], fill=col)
        d.text((lx + 12, 958), label, font=F(SANS, 8), fill=INK)
        lx += 12 + d.textlength(label, font=F(SANS, 8)) + 16
    d.text((1010, 958), "Scenes: AI art (heroes)  •  drawn (middles)",
           font=F(SANS, 8), fill=GREY, anchor="ra")

    # ---- source footer
    d.text((14, 978), "Sources: AP, Reuters, AFP, The Conversation, Kreab, "
           "TBS News, Morningstar, WSJ, Le Monde, Xinhua, PSA, "
           "BusinessWorld, CNA, AFAC, ALP and the outlets named in each brief.",
           font=F(SANS, 8), fill=GREY)
    d.text((14, 990), "Every story happened on, or was first reported on, "
           "Friday 27 November 2026 (UTC). All maps and drawings are "
           "original work.", font=F(SANS, 8), fill=GREY)
    return img


def main():
    img = build()
    out = os.path.join(BASE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print(f"entry.png: {img.size[0]}x{img.size[1]}, {size} bytes "
          f"({size / 1048576:.2f} MiB), limit 1048576")
    if size > 1048576:
        raise SystemExit("entry.png is over the 1 MiB cap")


if __name__ == "__main__":
    main()
