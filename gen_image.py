#!/usr/bin/env python3
"""Draw the World Frontpage for Friday 27 November 2026 (1024x1024, deterministic).

No network, no randomness, no timestamps. Run: python3 gen_image.py [out.png]
"""
import hashlib
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
GRAY = (90, 90, 90)
LIGHT_GRAY = (180, 180, 175)
CARD_BG = (255, 255, 255)
RULE = (60, 60, 60)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SERIF_I = FD + "DejaVuSerif-Italic.ttf"
SANS = FD + "DejaVuSans.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"
SANS_O = FD + "DejaVuSans-Oblique.ttf"

WARNINGS = []


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, width):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            while d.textlength(w, font=font) > width and len(w) > 1:
                lo, hi = 1, len(w)
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    if d.textlength(w[:mid], font=font) <= width:
                        lo = mid
                    else:
                        hi = mid - 1
                lines.append(w[:lo])
                w = w[lo:]
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, path, sizes, width, max_lines, tag=""):
    """Try font sizes descending until text fits in max_lines; warn if it cannot."""
    for s in sizes:
        f = F(path, s)
        lines = wrap(d, text, f, width)
        if len(lines) <= max_lines:
            return f, lines
    f = F(path, sizes[-1])
    lines = wrap(d, text, f, width)
    WARNINGS.append("TRUNCATED %s: %r -> %d lines" % (tag, text, len(lines)))
    return f, lines[:max_lines]


def fit_one_line(d, text, path, sizes, width, tag=""):
    for s in sizes:
        f = F(path, s)
        if d.textlength(text, font=f) <= width:
            return f
    WARNINGS.append("TOO WIDE %s: %r" % (tag, text))
    return F(path, sizes[-1])


# ---------------------------------------------------------------- regions
REGIONS = {
    "Europe": "#1f618d",
    "Middle East": "#935116",
    "East Asia": "#922b21",
    "Southeast Asia": "#1e8449",
    "South Asia": "#6c3483",
    "Africa": "#ca6f1e",
    "North America": "#148f77",
    "Latin America": "#c2185b",
    "Oceania": "#455a64",
    "Global": "#7f8c8d",
}
REGION_COUNTS = [
    ("Europe", 6), ("Middle East", 3), ("East Asia", 4), ("Southeast Asia", 4),
    ("South Asia", 4), ("Africa", 5), ("North America", 5), ("Latin America", 3),
    ("Oceania", 3), ("Global", 3),
]
CHIP_LABEL = {
    "Europe": "EUROPE", "Middle East": "M. EAST", "East Asia": "E. ASIA",
    "Southeast Asia": "SE ASIA", "South Asia": "S. ASIA", "Africa": "AFRICA",
    "North America": "N. AMERICA", "Latin America": "LAT. AMERICA",
    "Oceania": "OCEANIA", "Global": "GLOBAL",
}
TRUST_COLOR = {
    "OFFICIAL": "#1e8449", "REPORTED": "#1f618d",
    "CLAIM": "#922b21", "CONFIRMED": "#145a32",
}

# ---------------------------------------------------------------- data
LEADS = [
    dict(n=1, region="Europe", kicker="BRUSSELS · EU",
         headline="EU summit backs Ukraine loan — but no final deal",
         body="24/27 dukung pinjaman \u20ac45 miliar; final tertunda ke KTT Desember.",
         source="Reuters", trust="CONFIRMED", scene="eu"),
    dict(n=2, region="Europe", kicker="MADRID · ELECTION",
         headline="Spain votes Sunday — campaign ends at midnight",
         body="Polling akhir: PP ~31%, PSOE ~29%, Vox ~18%; PP+Vox 187\u2013199/350.",
         source="El Pa\u00eds", trust="REPORTED", scene="spain"),
    dict(n=3, region="Middle East", kicker="GAZA · WAR",
         headline="Gaza: strike targets Hamas chief's son — he survives",
         body="Izz al-Din al-Hayya selamat, 6 terluka; AP: 5 tewas di Gaza Jumat.",
         source="JPost / AP", trust="CONFIRMED", scene="gaza"),
    dict(n=4, region="East Asia", kicker="SHANGHAI · MARKETS",
         headline="China stocks surge — biggest gains in 2+ years",
         body="CSI300 +4,2%, STAR 50 +15%, semikonduktor +19% (rekor).",
         source="Reuters", trust="CONFIRMED", scene="china"),
    dict(n=5, region="East Asia", kicker="TAIPEI · ELECTION",
         headline="Taiwan votes Saturday — 30 PLA jets cross the line",
         body="30 jet China, 26 lewati garis tengah; Chiang vs Puma Shen.",
         source="Reuters", trust="CONFIRMED", scene="taiwan"),
    dict(n=6, region="Southeast Asia", kicker="THE HAGUE · JUSTICE",
         headline="Duterte faces ICC trial from Monday",
         body="81 th, 3 dakwaan: 85 pembunuhan + 2 percobaan, 500+ korban.",
         source="Reuters", trust="CONFIRMED", scene="icc"),
    dict(n=7, region="South Asia", kicker="NEW DELHI · POLITICS",
         headline="Modi backs bigger parliament — women get a third",
         body="Lok Sabha +50% pada 2029, sepertiga kursi untuk perempuan.",
         source="Reuters", trust="REPORTED", scene="india"),
    dict(n=8, region="Africa", kicker="PLATEAU · ATTACK",
         headline="Nigeria: gunmen kill at least 17 villagers",
         body="Bersenjata bunuh \u226517 penduduk desa di Plateau, kata polisi Jumat.",
         source="Reuters", trust="CONFIRMED", scene="nigeria"),
    dict(n=9, region="North America", kicker="NEW YORK · MARKETS",
         headline="Wall Street's best week since 2022",
         body="S&P 7.297,49 +1,6%; Dow 50.774,94 +1,18%; Nasdaq +2,31%.",
         source="CNBC / Reuters", trust="CONFIRMED", scene="nyse"),
    dict(n=10, region="North America", kicker="PITTSBURGH · NFL",
         headline="Steelers stun Broncos 27\u20135 on Black Friday",
         body="Rudolph 9/15 142 yds 1 TD; Nix 22/40 169 yds 2 INT; Watt TD + pick-6.",
         source="USA Today", trust="CONFIRMED", scene="nfl"),
    dict(n=11, region="Latin America", kicker="S\u00c3O PAULO · MARKETS",
         headline="Brazil markets rally on new finance chief",
         body="Real +4,7% ke 5,47, tutup +4% di 5,51; Trabuco, 75, jadi menkeu.",
         source="Reuters", trust="CONFIRMED", scene="brazil"),
    dict(n=12, region="Oceania", kicker="WELLINGTON · ELECTION",
         headline="New Zealand hung parliament — 65\u201365",
         body="National 40, Labour 36, Greens 17, ACT 13; Opportunity kingmaker.",
         source="AP", trust="CONFIRMED", scene="nz"),
    dict(n=13, region="Global", kicker="ROME · HUNGER",
         headline="16 hunger hotspots — famine risk grows",
         body="16 hotspot, naik dari 13; Sudan & Sudan Selatan terancam; 9 juta orang.",
         source="FAO / WFP", trust="OFFICIAL", scene="hunger"),
]

LIST_ITEMS = [
    (14, "Europe", "Canary Islands: at least 8 migrants dead on boat", "Reuters"),
    (15, "Europe", "Russian flotilla turns back after warship sunk", "Reuters"),
    (16, "Europe", "Bank of England warns bank tax will hit borrowers", "The Banker"),
    (17, "Europe", "France, Germany race to 'Le Pen-proof' EU budget", "Reuters"),
    (18, "Middle East", "Hormuz: missing crewman found dead after tanker attack", "Reuters"),
    (19, "Middle East", "Trump backs Iraq PM's drive to disarm militias", "Reuters"),
    (20, "East Asia", "Tokyo core CPI 2.9% — 16-month high", "Reuters"),
    (21, "East Asia", "KOSPI jumps 4.34% as chips rally", "Aju Press"),
    (22, "Southeast Asia", "Bogor mine: 27 trapped — 13 dead, 14 missing", "Basarnas"),
    (23, "Southeast Asia", "CPTPP opens accession talks — UAE, Indonesia, Philippines", "Reuters"),
    (24, "Southeast Asia", "Myanmar junta rejects parts of ICJ genocide ruling", "Aju Press"),
    (25, "South Asia", "RBI eases cash rule for banks", "Reuters"),
    (26, "South Asia", "Adani targets $23.72bn capex next year", "Reuters"),
    (27, "South Asia", "Brands shift $254m of orders out of Bangladesh", "Reuters"),
    (28, "Africa", "Sudan: RSF attacks kill at least 14", "Reuters"),
    (29, "Africa", "Sudan army says it retook RSF stronghold al-Mazroub", "Al Jazeera"),
    (30, "Africa", "RSF intel chief quits and apologises", "Al Sudani"),
    (31, "Africa", "South Africa: ANC seals Joburg coalition deal", "SAnews"),
    (32, "North America", "Thanksgiving storm: 1M without power into Friday", "Reuters"),
    (33, "North America", "Canada fast-tracks 800-km Arctic highway", "CTV"),
    (34, "North America", "Canada top court upholds Quebec secularism law 6\u20131", "Canadian Press"),
    (35, "Latin America", "US pressed Venezuela, Iraq to quit OPEC", "Reuters"),
    (36, "Latin America", "Mexico weighs limits of wage-hike strategy", "Reuters"),
    (37, "Oceania", "Australia passes 20% gas reservation for home market", "Reuters"),
    (38, "Oceania", "Rocket Lab flies its 101st Electron rocket", "Rocket Lab"),
    (39, "Global", "UN chief condemns Kuwait drone attack", "UN News"),
    (40, "Global", "Gold jumps 2.9% to $3,668.50", "Market data"),
]

BIG_NUMBERS = [
    ("65\u201365", "NZ HUNG PARLIAMENT"),
    ("+4,2%", "CSI300, SHANGHAI"),
    ("27\u20135", "STEELERS\u2013BRONCOS"),
    ("16", "HUNGER HOTSPOTS"),
    ("20%", "AUSTRALIA LNG RESERVE"),
    ("484.865", "NZ SPECIAL VOTES"),
]

UTC_EVENTS = [
    ("00:15", "Electron 101 lifts off"),
    ("01:00", "NZ hung parliament 65\u201365"),
    ("03:00", "Bogor: 27 trapped, 13 dead"),
    ("05:16", "Australia gas reserve law"),
    ("07:00", "China close: CSI300 +4,2%"),
    ("09:25", "CPTPP accession agreed"),
    ("12:15", "Nigeria: 17 villagers killed"),
]

PIN_LONLAT = {
    1: (4.35, 50.85), 2: (-3.7, 40.42), 3: (34.47, 31.5), 4: (121.47, 31.23),
    5: (121.56, 25.03), 6: (4.3, 52.07), 7: (77.21, 28.61), 8: (8.9, 9.93),
    9: (-74.0, 40.71), 10: (-79.99, 40.44), 11: (-46.63, -23.55),
    12: (174.78, -41.29), 13: (12.5, 41.9),
}
# display offsets (dx, dy) to keep close pins apart; leader line to true spot
PIN_OFFSET = {
    1: (0, 0), 2: (0, 0), 3: (0, 0), 4: (0, -11), 5: (9, 11), 6: (0, -15),
    7: (0, 0), 8: (0, 0), 9: (11, -9), 10: (-13, 12), 11: (0, 0),
    12: (0, 0), 13: (11, 7),
}

CONTINENTS = {
    "North America": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
        (-80, 73), (-70, 62), (-60, 52), (-55, 47), (-65, 44), (-75, 38),
        (-81, 26), (-84, 30), (-90, 29), (-97, 26), (-97, 16), (-90, 14),
        (-83, 9), (-77, 4), (-80, 7), (-90, 14), (-105, 20), (-114, 28),
        (-120, 34), (-125, 40), (-124, 48), (-130, 55), (-150, 61), (-168, 66)],
    "South America": [(-80, 9), (-75, -2), (-81, -12), (-77, -18), (-70, -23),
        (-73, -44), (-66, -55), (-65, -45), (-57, -35), (-48, -27), (-41, -22),
        (-35, -8), (-44, 2), (-55, 6), (-65, 10), (-75, 10), (-80, 9)],
    "Africa": [(-6, 35), (-10, 31), (-17, 21), (-17, 15), (-12, 8), (-4, 5),
        (6, 4), (12, -1), (12, -10), (13, -17), (16, -28), (20, -35),
        (32, -29), (35, -24), (40, -15), (42, -5), (51, 2), (51, 11),
        (44, 11), (38, 18), (35, 28), (28, 32), (15, 32), (10, 37),
        (0, 36), (-6, 35)],
    "Europe": [(-10, 36), (-9, 43), (-2, 44), (-4, 48), (0, 51), (5, 53),
        (8, 57), (12, 56), (21, 55), (28, 60), (30, 65), (25, 71), (14, 67),
        (5, 60), (0, 53), (-5, 48), (-9, 44), (-10, 36)],
    "Asia": [(30, 70), (50, 69), (70, 72), (90, 75), (110, 76), (130, 72),
        (150, 70), (170, 67), (178, 65), (162, 56), (150, 59), (140, 50),
        (130, 42), (122, 38), (122, 28), (110, 21), (105, 10), (100, 7),
        (95, 15), (90, 22), (80, 13), (77, 8), (72, 20), (66, 25),
        (58, 26), (50, 29), (44, 29), (38, 36), (30, 36), (30, 46),
        (30, 60), (30, 70)],
    "Australia": [(113, -22), (114, -30), (118, -35), (124, -33), (132, -32),
        (138, -35), (145, -38), (153, -32), (153, -27), (150, -22),
        (142, -15), (142, -11), (135, -15), (130, -13), (122, -17), (113, -22)],
    "Indonesia": [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8),
        (120, -10), (125, -9), (130, -3), (135, -4), (140, -8), (95, 5)],
}

DATE_CHECK_TEXT = (
    "Left out \u2014 happened other days: Thu 26 Nov: Kyiv strike \u00b7 Gaza strikes "
    "\u00b7 Cairo tanker 31 dead \u00b7 Bangkok refinery blast \u00b7 BOK hike 3.25% "
    "\u00b7 Kuwait drones kill 2 Italians \u00b7 Ebola 12,021 cases \u00b7 Bears\u2013Lions "
    "39\u201335, Eagles\u2013Cowboys 39\u201338, Chiefs\u2013Bills 13\u201310 \u00b7 Jazan "
    "refinery strike \u00b7 US chip curbs \u00b7 Wed 25 Nov: SpaceX 1M satellites "
    "\u00b7 Tue 24 Nov: Huawei verdict \u00b7 Mon 23 Nov: Nvidia +31%"
)


# ---------------------------------------------------------------- scenes
def scene_layer(w, h, painter):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    painter(d, w, h)
    return img


def _sky(d, w, h, top, bottom):
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c + (255,))


def _flag_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h // 2], fill=(0, 91, 187, 255))
    d.rectangle([x, y + h // 2, x + w, y + h], fill=(255, 213, 0, 255))


def _building(d, x, y, w, h, col):
    d.rectangle([x, y, x + w, y + h], fill=col)
    d.polygon([(x - 3, y), (x + w // 2, y - 10), (x + w + 3, y)], fill=col)
    for i in range(4):
        cx = x + 4 + i * (w - 8) // 3
        d.rectangle([cx, y + 4, cx + 3, y + h], fill=(255, 255, 255, 220))


def _chart_up(d, w, h, col, n=5):
    pts = []
    for i in range(n):
        pts.append((6 + i * (w - 16) // (n - 1), h - 8 - int((h - 22) * (i / (n - 1)) ** 1.4)))
    d.line(pts, fill=col, width=3)
    d.polygon([(pts[-1][0] - 7, pts[-1][1] + 2), (pts[-1][0] + 4, pts[-1][1] + 2),
               (pts[-1][0] - 1, pts[-1][1] - 8)], fill=col)


def _ballot_box(d, x, y, w, h):
    d.rectangle([x, y + h // 3, x + w, y + h], fill=(235, 235, 230, 255),
                outline=(80, 80, 80, 255))
    d.rectangle([x + w // 4, y + h // 3 + 3, x + 3 * w // 4, y + h // 3 + 6],
                fill=(40, 40, 40, 255))
    d.rectangle([x + w // 3, y, x + 2 * w // 3, y + h // 3 + 2],
                fill=(200, 40, 40, 255), outline=(120, 20, 20, 255))


def _jet(d, x, y, s, col):
    d.polygon([(x, y - s), (x + s * 2, y), (x, y + s // 3), (x + s // 2, y)],
              fill=col)


def paint_eu(d, w, h):
    _sky(d, w, h, (200, 220, 240), (240, 244, 250))
    _building(d, 6, h - 34, w - 12, 26, (90, 110, 140, 255))
    d.ellipse([w // 2 - 14, h - 52, w // 2 + 14, h - 30], fill=(60, 80, 120, 255))
    _flag_ukraine(d, w - 30, 6, 24, 14)
    f = F(SANS_B, 15)
    d.text((6, 4), "\u20ac45bn", font=f, fill=(20, 60, 120, 255))


def paint_spain(d, w, h):
    d.rectangle([0, 0, w, h // 3], fill=(198, 12, 48, 255))
    d.rectangle([0, h // 3, w, 2 * h // 3], fill=(255, 196, 0, 255))
    d.rectangle([0, 2 * h // 3, w, h], fill=(198, 12, 48, 255))
    _ballot_box(d, w // 2 - 14, h - 30, 28, 24)
    d.ellipse([6, 6, 22, 22], fill=(255, 255, 255, 230))
    d.text((10, 6), "\u2713", font=F(SANS_B, 12), fill=(198, 12, 48, 255))


def paint_gaza(d, w, h):
    _sky(d, w, h, (250, 220, 170), (240, 200, 150))
    d.ellipse([w - 24, 4, w - 8, 20], fill=(255, 190, 80, 255))
    hs = [26, 40, 32, 48, 36, 30, 44]
    x = 2
    for hh in hs:
        d.rectangle([x, h - hh, x + 12, h], fill=(90, 80, 95, 255))
        x += 14
    d.rectangle([w // 2 - 4, h - 58, w // 2 + 4, h - 40], fill=(70, 60, 75, 255))
    d.ellipse([w // 2 - 8, h - 66, w // 2 + 8, h - 54], fill=(70, 60, 75, 255))


def paint_china(d, w, h):
    d.rectangle([0, 0, w, h], fill=(250, 250, 248, 255))
    for i in range(1, 4):
        y = i * h // 4
        d.line([(0, y), (w, y)], fill=(225, 225, 225, 255))
    for i, (x, hh, col) in enumerate([(10, 12, (220, 60, 50, 255)),
                                      (24, 20, (220, 60, 50, 255)),
                                      (38, 16, (40, 140, 80, 255)),
                                      (52, 30, (220, 60, 50, 255)),
                                      (66, 42, (220, 60, 50, 255))]):
        d.rectangle([x, h - 8 - hh, x + 8, h - 8], fill=col)
    _chart_up(d, w, h, (200, 40, 30, 255), 5)


def paint_taiwan(d, w, h):
    _sky(d, w, h, (210, 230, 245), (245, 248, 252))
    d.line([(0, h // 2), (w, h // 2 - 6)], fill=(200, 40, 40, 255), width=2)
    d.polygon([(w // 2 - 8, 6), (w // 2 + 6, 12), (w // 2 + 4, h - 14),
               (w // 2 - 6, h - 8)], fill=(40, 140, 80, 255))
    _jet(d, 4, 14, 7, (60, 60, 60, 255))
    _jet(d, w - 26, h - 22, 6, (60, 60, 60, 255))
    _ballot_box(d, w - 24, 4, 18, 15)


def paint_icc(d, w, h):
    _sky(d, w, h, (225, 230, 240), (248, 248, 250))
    _building(d, 8, h - 30, w - 16, 22, (120, 120, 130, 255))
    d.polygon([(w // 2 - 4, 4), (w // 2 + 4, 4), (w // 2, 12)], fill=(0, 56, 147, 255))
    d.rectangle([w // 2 - 12, 6, w // 2 + 12, 10], fill=(0, 56, 147, 255))
    d.rectangle([w // 2 - 12, 12, w // 2 + 12, 16], fill=(206, 17, 38, 255))
    d.ellipse([w // 2 - 2, 8, w // 2 + 2, 12], fill=(255, 255, 255, 255))


def paint_india(d, w, h):
    _sky(d, w, h, (250, 235, 200), (252, 246, 235))
    d.ellipse([6, h - 34, w - 6, h - 6], fill=(150, 110, 80, 255))
    d.rectangle([10, h - 22, w - 10, h - 12], fill=(120, 85, 60, 255))
    for i in range(5):
        cx = 14 + i * (w - 28) // 4
        d.rectangle([cx, h - 20, cx + 3, h - 12], fill=(255, 255, 255, 220))
    fx, fy = w - 30, 4
    d.rectangle([fx, fy, fx + 24, fy + 4], fill=(255, 153, 51, 255))
    d.rectangle([fx, fy + 4, fx + 24, fy + 8], fill=(255, 255, 255, 255))
    d.rectangle([fx, fy + 8, fx + 24, fy + 12], fill=(19, 136, 8, 255))
    d.ellipse([fx + 10, fy + 5, fx + 14, fy + 9], fill=(0, 56, 147, 255))


def paint_nigeria(d, w, h):
    _sky(d, w, h, (250, 225, 180), (245, 235, 210))
    d.ellipse([4, 4, 20, 20], fill=(255, 180, 60, 255))
    d.polygon([(w // 2 - 16, 10), (w // 2 + 12, 8), (w // 2 + 18, 26),
               (w // 2 + 4, 40), (w // 2 - 14, 30)], fill=(40, 140, 80, 255))
    for x, hh in [(8, 16), (26, 20), (w - 26, 18)]:
        d.polygon([(x, h - hh), (x + 8, h - hh - 8), (x + 16, h - hh)],
                  fill=(150, 90, 50, 255))
        d.rectangle([x + 2, h - hh, x + 14, h], fill=(200, 160, 110, 255))


def paint_nyse(d, w, h):
    d.rectangle([0, 0, w, h], fill=(20, 40, 60, 255))
    d.rectangle([4, 4, w - 4, 18], fill=(10, 25, 40, 255))
    d.text((7, 6), "S&P 7.297", font=F(SANS_B, 10), fill=(255, 255, 255, 255))
    d.text((w - 34, 6), "+1,6%", font=F(SANS_B, 10), fill=(80, 220, 120, 255))
    for i, hh in enumerate([8, 14, 11, 20, 26]):
        x = 8 + i * 14
        d.rectangle([x, h - 6 - hh, x + 8, h - 6], fill=(60, 180, 110, 255))
    _chart_up(d, w, h, (80, 220, 120, 255), 4)


def paint_nfl(d, w, h):
    d.rectangle([0, 0, w, h], fill=(30, 90, 50, 255))
    d.ellipse([-10, h - 30, w + 10, h + 30], fill=(60, 140, 80, 255))
    d.ellipse([w // 4, h - 18, 3 * w // 4, h - 2], fill=(220, 220, 220, 255))
    d.rectangle([w // 2 - 26, 4, w // 2 + 26, 22], fill=(15, 15, 15, 255),
                outline=(255, 255, 255, 255))
    d.text((w // 2 - 20, 7), "27\u20135", font=F(SANS_B, 12),
           fill=(255, 210, 60, 255))


def paint_brazil(d, w, h):
    d.rectangle([0, 0, w, h], fill=(0, 140, 70, 255))
    d.polygon([(w // 2, 6), (w - 8, h // 2), (w // 2, h - 6), (8, h // 2)],
              fill=(255, 210, 0, 255))
    d.ellipse([w // 2 - 13, h // 2 - 13, w // 2 + 13, h // 2 + 13],
              fill=(0, 50, 160, 255))
    d.arc([w // 2 - 13, h // 2 - 13, w // 2 + 13, h // 2 + 13], 200, 340,
          fill=(255, 255, 255, 255))
    _chart_up(d, w, h, (255, 255, 255, 255), 4)


def paint_nz(d, w, h):
    _sky(d, w, h, (200, 225, 240), (245, 248, 250))
    d.rectangle([8, h - 30, w - 8, h - 8], fill=(120, 95, 70, 255))
    d.ellipse([w // 2 - 12, h - 52, w // 2 + 12, h - 28], fill=(140, 115, 85, 255))
    d.rectangle([w // 2 - 16, 4, w // 2 + 16, 20], fill=(15, 15, 15, 255),
                outline=(255, 255, 255, 255))
    d.text((w // 2 - 13, 6), "65\u201365", font=F(SANS_B, 11),
           fill=(255, 210, 60, 255))


def paint_hunger(d, w, h):
    _sky(d, w, h, (220, 235, 250), (248, 248, 250))
    cx, cy, r = w // 2 - 8, h // 2 + 2, 20
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 140, 200, 255))
    d.ellipse([cx - 12, cy - 8, cx + 2, cy + 2], fill=(80, 180, 90, 255))
    d.ellipse([cx + 2, cy + 6, cx + 14, cy + 16], fill=(80, 180, 90, 255))
    for i in range(3):
        x = w - 22 + i * 6
        d.line([(x, h - 6), (x, h - 26)], fill=(200, 160, 40, 255), width=2)
        d.ellipse([x - 2, h - 30, x + 2, h - 24], fill=(220, 180, 60, 255))
    d.ellipse([6, h - 16, 22, h - 2], fill=(180, 120, 60, 255))


SCENES = {
    "eu": paint_eu, "spain": paint_spain, "gaza": paint_gaza,
    "china": paint_china, "taiwan": paint_taiwan, "icc": paint_icc,
    "india": paint_india, "nigeria": paint_nigeria, "nyse": paint_nyse,
    "nfl": paint_nfl, "brazil": paint_brazil, "nz": paint_nz,
    "hunger": paint_hunger,
}


# ---------------------------------------------------------------- drawing
def draw_tag(d, x, y, text):
    col = TRUST_COLOR[text]
    f = F(SANS_B, 8)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 10, y + 13], radius=6, fill=col)
    d.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))


def draw_card(img, d, x, y, w, h, lead, big):
    rc = REGIONS[lead["region"]]
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=(120, 120, 120))
    d.rectangle([x + 1, y + 1, x + w - 1, y + 4], fill=rc)
    tag = lead["trust"]
    if big:
        sw, sh = 110, h - 2
        layer = scene_layer(sw, sh, SCENES[lead["scene"]])
        img.paste(layer, (x + 1, y + 1), layer)
        tx, tw = x + 120, w - 130
        d.rectangle([x + 112, y + 1, x + 114, y + h - 1], fill=(220, 220, 220))
        ky = y + 12
        f_k = F(SANS_B, 9)
        d.text((tx, ky), lead["kicker"], font=f_k, fill=rc)
        draw_tag(d, tx + tw - 62, ky - 1, tag)
        f_h, hl = fit(d, lead["headline"], SANS_B, [13, 12, 11], tw, 2,
                      tag="headline %d" % lead["n"])
        yy = y + 30
        for ln in hl:
            d.text((tx, yy), ln, font=f_h, fill=INK)
            yy += 16
        f_b, bl = fit(d, lead["body"], SANS, [10, 9], tw, 2,
                      tag="body %d" % lead["n"])
        yy = y + 66
        for ln in bl:
            d.text((tx, yy), ln, font=f_b, fill=(50, 50, 50))
            yy += 13
        d.line([(tx, y + 100), (tx + tw, y + 100)], fill=LIGHT_GRAY)
        d.text((tx, y + 106), lead["source"], font=F(SANS_O, 9), fill=GRAY)
        d.text((tx, y + 120), "No. %d" % lead["n"], font=F(SANS_B, 8), fill=rc)
    else:
        sw, sh = w - 2, 46
        layer = scene_layer(sw, sh, SCENES[lead["scene"]])
        img.paste(layer, (x + 1, y + 4), layer)
        tx, tw = x + 6, w - 12
        ky = y + 54
        f_k = F(SANS_B, 9)
        d.text((tx, ky), lead["kicker"], font=f_k, fill=rc)
        draw_tag(d, x + w - 68, ky - 1, tag)
        f_h, hl = fit(d, lead["headline"], SANS_B, [12, 11, 10], tw, 2,
                      tag="headline %d" % lead["n"])
        yy = y + 68
        for ln in hl:
            d.text((tx, yy), ln, font=f_h, fill=INK)
            yy += 14
        f_b, bl = fit(d, lead["body"], SANS, [10, 9], tw, 2,
                      tag="body %d" % lead["n"])
        yy = y + 98
        for ln in bl:
            d.text((tx, yy), ln, font=f_b, fill=(50, 50, 50))
            yy += 12
        d.text((tx, y + 124), lead["source"], font=F(SANS_O, 8), fill=GRAY)
        d.text((x + w - 24, y + 124), "No. %d" % lead["n"],
               font=F(SANS_B, 8), fill=rc)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    f_mast = F(SERIF_B, 34)
    t = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(t, font=f_mast)) / 2, 6), t, font=f_mast, fill=INK)
    f_kick = F(SANS_B, 11)
    t = "40 STORIES \u00b7 10 REGIONS \u00b7 EVERY ONE DATED FRIDAY 27 NOVEMBER 2026"
    d.text(((W - d.textlength(t, font=f_kick)) / 2, 44), t, font=f_kick,
           fill=(60, 60, 60))
    d.line([(10, 62), (1014, 62)], fill=RULE, width=2)
    d.line([(10, 65), (1014, 65)], fill=RULE, width=1)

    # ---- date + sub-headline
    f_date = F(SERIF_B, 22)
    d.text((10, 72), "FRIDAY 27 NOVEMBER 2026", font=f_date, fill=INK)
    f_sub = F(SERIF_I, 12)
    sub = ("EU summit backs Ukraine loan but no deal \u00b7 China stocks surge "
           "\u00b7 NZ hung parliament 65\u201365")
    d.text((1014 - d.textlength(sub, font=f_sub), 76), sub, font=f_sub,
           fill=(160, 30, 30))
    d.line([(10, 100), (1014, 100)], fill=RULE, width=1)

    # ---- big numbers strip
    y0, y1 = 104, 140
    cw = 1004 / 6
    for i, (num, lab) in enumerate(BIG_NUMBERS):
        cx = 10 + i * cw
        if i:
            d.line([(cx, y0 + 4), (cx, y1 - 4)], fill=LIGHT_GRAY)
        f_n = F(SANS_B, 20)
        d.text((cx + (cw - d.textlength(num, font=f_n)) / 2, y0 + 2), num,
               font=f_n, fill=INK)
        f_l = F(SANS_B, 8)
        d.text((cx + (cw - d.textlength(lab, font=f_l)) / 2, y0 + 26), lab,
               font=f_l, fill=GRAY)
    d.line([(10, y1), (1014, y1)], fill=RULE, width=1)

    # ---- UTC strip
    d.text((10, 146), "FRIDAY IN UTC", font=F(SANS_B, 10), fill=INK)
    d.line([(108, 151), (1014, 151)], fill=LIGHT_GRAY)
    ew = (1014 - 10) / 7
    for i, (tm, txt) in enumerate(UTC_EVENTS):
        ex = 10 + i * ew
        if i:
            d.line([(ex - 3, 160), (ex - 3, 190)], fill=LIGHT_GRAY)
        d.text((ex, 160), tm, font=F(SANS_B, 10), fill=(160, 30, 30))
        f_u, lines = fit(d, txt, SANS, [9, 8], ew - 8, 1, tag="utc %s" % tm)
        yy = 174
        for ln in lines:
            d.text((ex, yy), ln, font=f_u, fill=(40, 40, 40))
            yy += 10
    d.line([(10, 192), (1014, 192)], fill=RULE, width=1)

    # ---- region chips
    chip_w = 1004 / 10
    for i, (name, cnt) in enumerate(REGION_COUNTS):
        cx = 10 + i * chip_w
        label = "%s %d" % (CHIP_LABEL[name], cnt)
        f_c = fit_one_line(d, label, SANS_B, [9, 8], chip_w - 8,
                           tag="chip %s" % name)
        d.rounded_rectangle([cx + 1, 196, cx + chip_w - 1, 214], radius=8,
                            fill=REGIONS[name])
        d.text((cx + (chip_w - d.textlength(label, font=f_c)) / 2, 201), label,
               font=f_c, fill=(255, 255, 255))

    # ---- lead cards
    row1_y, row2_y, row3_y = 218, 362, 506
    card_h = 140
    big_w = (1004 - 2 * 8) / 3
    for i in range(3):
        draw_card(img, d, int(10 + i * (big_w + 8)), row1_y, int(big_w),
                  card_h, LEADS[i], big=True)
    small_w = (1004 - 4 * 6) / 5
    for i in range(5):
        draw_card(img, d, int(10 + i * (small_w + 6)), row2_y, int(small_w),
                  card_h, LEADS[3 + i], big=False)
    for i in range(5):
        draw_card(img, d, int(10 + i * (small_w + 6)), row3_y, int(small_w),
                  card_h, LEADS[8 + i], big=False)

    # ---- bottom section titles
    d.text((10, 652), "WHERE IT HAPPENED", font=F(SANS_B, 11), fill=INK)
    d.text((314 - d.textlength("13 illustrated stories pinned", font=F(SANS, 9)),
            654), "13 illustrated stories pinned", font=F(SANS, 9), fill=GRAY)
    d.text((320, 652), "THE REST OF THE DAY \u2014 STORIES 14\u201340",
           font=F(SANS_B, 11), fill=INK)
    d.line([(10, 668), (1014, 668)], fill=RULE, width=1)

    # ---- map
    mx0, my0, mx1, my1 = 14, 674, 302, 904
    d.rectangle([mx0, my0, mx1, my1], fill=(235, 242, 248),
                outline=(140, 140, 140))
    mw, mh = mx1 - mx0, my1 - my0

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360.0 * mw,
                my0 + (90 - lat) / 150.0 * mh)

    for lon in range(-180, 181, 30):
        x, _ = proj(lon, 90)
        d.line([(x, my0), (x, my1)], fill=(210, 220, 230))
    for lat in range(-60, 91, 30):
        _, y = proj(0, lat)
        d.line([(mx0, y), (mx1, y)], fill=(210, 220, 230))
    for name, pts in CONTINENTS.items():
        poly = [proj(lon, lat) for lon, lat in pts]
        d.polygon(poly, fill=(205, 220, 195), outline=(110, 130, 100))
    for n, lead in enumerate(LEADS, start=1):
        lon, lat = PIN_LONLAT[n]
        px, py = proj(lon, lat)
        dx, dy = PIN_OFFSET[n]
        cx, cy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            d.line([(px, py), (cx, cy)], fill=(90, 90, 90), width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(90, 90, 90))
        r = 8
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=REGIONS[lead["region"]], outline=(255, 255, 255), width=1)
        f_n = F(SANS_B, 9)
        s = str(n)
        d.text((cx - d.textlength(s, font=f_n) / 2, cy - 5), s, font=f_n,
               fill=(255, 255, 255))

    # ---- list 14-40, two columns
    col_x = [320, 672]
    col_w = 342
    for ci in range(2):
        items = LIST_ITEMS[ci * 14:(ci + 1) * 14] if ci == 0 else LIST_ITEMS[14:]
        yy = 674
        for n, region, head, src in items:
            num = "%d." % n
            f_num = F(SANS_B, 9)
            d.text((col_x[ci], yy), num, font=f_num, fill=REGIONS[region])
            nx = col_x[ci] + d.textlength(num, font=f_num) + 4
            line = "%s \u2014 %s" % (head, src)
            f_l = fit_one_line(d, line, SANS, [9, 8], col_x[ci] + col_w - nx,
                               tag="list %d" % n)
            d.text((nx, yy), line, font=f_l, fill=(30, 30, 30))
            yy += 17
    d.line([(664, 674), (664, 904)], fill=LIGHT_GRAY)

    # ---- HOW SURE legend
    d.text((10, 914), "HOW SURE:", font=F(SANS_B, 10), fill=INK)
    legend = [("OFFICIAL", "on the record", "#1e8449"),
              ("REPORTED", "wires / outlets", "#1f618d"),
              ("CLAIM", "one side's account, unverified", "#922b21"),
              ("CONFIRMED", "2+ outlets", "#145a32")]
    lx = 82
    for tag, desc, col in legend:
        d.ellipse([lx, 916, lx + 9, 925], fill=col)
        f_t = F(SANS_B, 9)
        d.text((lx + 12, 915), tag, font=f_t, fill=INK)
        tx = lx + 12 + d.textlength(tag, font=f_t) + 4
        d.text((tx, 915), desc, font=F(SANS, 9), fill=GRAY)
        lx = tx + d.textlength(desc, font=F(SANS, 9)) + 22

    # ---- DATE CHECK box
    d.rounded_rectangle([10, 938, 1014, 990], radius=4,
                        fill=(255, 248, 225), outline=(150, 120, 40), width=1)
    d.text((20, 944), "DATE CHECK", font=F(SANS_B, 11), fill=(120, 80, 0))
    # First line starts right of the title (x=128, width 866); later lines
    # span the full box width (974). Wrap line by line so nothing is clipped.
    f_dc = F(SANS, 10)
    widths = [1014 - 20 - 128, 1014 - 40, 1014 - 40]
    rest = DATE_CHECK_TEXT
    yy = 944
    for i, wdt in enumerate(widths):
        if not rest:
            break
        lns = wrap(d, rest, f_dc, wdt)
        ln = lns[0]
        d.text((128 if i == 0 else 20, yy), ln, font=f_dc, fill=(60, 50, 20))
        rest = rest[len(ln):].strip()
        yy += 13
    if rest:
        WARNINGS.append("DATE CHECK overflow: %r" % rest)

    # ---- footer
    f_f = F(SANS, 10)
    d.text((10, 996), "Compiled after Friday ended in UTC \u00b7 Pictures drawn "
           "in code, not photos", font=f_f, fill=GRAY)
    d.text((1014 - d.textlength("Sources: Reuters, AP, BBC, Al Jazeera, Guardian",
                                font=f_f), 996),
           "Sources: Reuters, AP, BBC, Al Jazeera, Guardian", font=f_f,
           fill=GRAY)

    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img.save(out, format="PNG")
    data = open(out, "rb").read()
    print("wrote %s %d bytes sha256 %s" % (out, len(data),
                                           hashlib.sha256(data).hexdigest()))
    for wmsg in WARNINGS:
        print("WARNING:", wmsg)
    print("warnings:", len(WARNINGS))


if __name__ == "__main__":
    main()
