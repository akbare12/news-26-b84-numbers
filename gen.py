"""Render the news-26 entry image (1024x1024) for Thursday 26 November 2026.

Build-time only: requires Pillow. The graded program (main.py) is
stdlib-only and just copies the rendered entry.png into MAKEFUN_OUTPUT_DIR.
All facts come from the verified 26 Nov 2026 canon. Layout V82: masthead,
DATE CHECK, three stacked hero bands left + ALSO two columns right, ten
cards 2x5, world-map strip, hour-by-hour timeline, footer legend.
Deterministic: same input always renders the same bytes.
"""
import hashlib
import os
import re
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def F(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


# ---------------------------------------------------------------- data
# Tags: [C] confirmed, [R] reported, [CL] claim / 25 Nov event.
# Every [CL] item except the Hormuz hero (a claim from 26 Nov itself)
# carries "25 Nov" in its text.
HEROES = [
    dict(tag="[C]", art="100TH", art_size=30, art_color="#2E5A88",
         title="MACY'S 100TH PARADE POSTPONED",
         deck="First weather delay in parade history as a storm hits the East Coast.",
         why="WHY IT MATTERS: Thanksgiving's biggest parade halted by a storm, a first in a century.",
         stat="100TH \u00b7 GUSTS 60 MPH \u00b7 SAT 08:30 ET"),
    dict(tag="[CL]", art="2M", art_size=44, art_color="#8E2F23",
         title="IRGC CLAIMS 2 TANKERS HIT BY MINES",
         deck="Tehran says two tankers struck mines; no ship names given.",
         why="WHY IT MATTERS: A mine claim in the busiest oil chokepoint lifted crude and war fears.",
         stat="2M BARRELS \u00b7 KHASAB \u00b7 UNVERIFIED"),
    dict(tag="[C]", art="+1.6%", art_size=26, art_color="#1F6B3A",
         title="MARKETS REBOUND AS TARIFFS LOOK MILDER",
         deck="European shares rose as new levies will not stack on July rates.",
         why="WHY IT MATTERS: Investors judged the tariff salvo softer than feared, lifting shares.",
         stat="+1.6% STOXX \u00b7 14 PARTNERS \u00b7 20% CHINA"),
]

# (region, title, deck) -- 10 cards, all events of 26 Nov unless [CL].
CARDS = [
    ("GAZA", "[C] ISRAEL KILLS HAMAS EDUCATION CHIEF",
     "Abu Nada and wife die in Deir al-Balah; 9 killed."),
    ("UKRAINE", "[C] KYIV MALL HIT; 7 WOUNDED IN STRIKE",
     "Ballistic strike and 113 drones hit a mall."),
    ("INDONESIA", "[C] BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
     "Illegal gold mine floods 100m underground after heavy rain."),
    ("ISRAEL", "[C] JUDGE: DROP NETANYAHU CHARGE",
     "Court urges prosecutors to drop Case 4000 bribery count."),
    ("NORTH KOREA", "[C] KIM TOURS NUCLEAR PLANT, URGES ARMS",
     "Kim pushes wider use of tactical nuclear arms."),
    ("SPACE", "[CL] FCC CLEARS SPACEX 'STARMIND', 25 NOV",
     "1M orbital data satellites approved; first of its kind."),
    ("BRITAIN", "[C] UK MIGRATION FALLS TO 77,000",
     "Lowest since 1997 outside the pandemic, ONS figures show."),
    ("RUSSIA", "[C] RUSSIA PASSES RECORD WAR BUDGET",
     "Defence spending hits a post-Soviet high."),
    ("THAILAND", "[C] BANGKOK OIL DEPOT BLAST INJURES 7",
     "Blast triggers evacuations; fire out in 30 minutes."),
    ("GERMANY", "[C] 2 HELD OVER GERMAN SYNAGOGUE PLOT",
     "Two Iraqi suspects arrested in Cologne raids."),
]

# 37 ALSO items, each one distinct story, single line each.
ALSO = [
    "[R] UK on alert over drone threat to airbases",
    "[R] Nvidia halts AI server sales to 4 nations",
    "[CL] S&P -0.25%, Nasdaq -0.62% Wed, 25 Nov",
    "[CL] Brent settled Wed at $94.61, 25 Nov",
    "[CL] Dow +0.33% to 50,182.95 Wed, 25 Nov",
    "[CL] Saudi downs 2 missiles for Riyadh, 25 Nov",
    "[CL] Minor damage at Jazan port, 25 Nov",
    "[CL] Myanmar rejects ICJ ruling, 25 Nov",
    "[C] UKMTO 222-26: blast by tanker west of Dubai",
    "[CL] UKMTO 223-26: tanker hit off Khasab, 25 Nov",
    "[R] Cargo ship near Odesa claimed hit",
    "[C] Eisenkot seals first Israeli coalition deal",
    "[C] Merz: Russia's aims go beyond Ukraine",
    "[C] Norse Atlantic halts flights, may go bust",
    "[C] Poundland collapses; 11,000 jobs at risk",
    "[C] Malaysia sues Google for $146m",
    "[C] Kenya court halts US-backed Ebola facility",
    "[C] Belarus offers to fly Zelensky to Moscow",
    "[C] Kushner calls Putin a 'historic figure'",
    "[C] Estonia decides to close its border",
    "[C] Copernicus: longest run above 2C warming",
    "[C] US Bitcoin funds hit record $4.94bn",
    "[C] Philadelphia parade cancelled over weather",
    "[C] Gold at $3,572 an ounce, down 0.2%",
    "[C] Ukraine drones damage 5 jets at Savasleyka",
    "[C] Bashkortostan pump station hit by drones",
    "[C] Couple killed in Kharkiv apartment strike",
    "[C] 18 wounded in Kryvyi Rih strike",
    "[C] Mamdani to miss Saturday parade; foot surgery",
    "[C] NBC to air 2025 parade on Thursday morning",
    "[C] OPEC+ to meet 29 Nov on 2027 output",
    "[CL] Houthis claim Ras Tanura refinery hit, 25 Nov",
    "[C] MSCI global index up 0.4%",
    "[CL] UN chief warns of atrocity risk in Gaza — 25 Nov",
    "[C] Moscow says Kyiv raid targeted drone sites",
    "[C] Wall Street shut for Thanksgiving",
    "[C] WTI up 0.2% to $83.32",
]

DATE_LINE_1 = "DATE CHECK \u2014 THURSDAY 26 NOVEMBER 2026"
DATE_LINE_2 = "[CL] ITEMS HAPPENED 25 NOV \u2014 ALL OTHERS 26 NOV"
LEGEND = "[C] CONFIRMED \u00b7 [R] REPORTED \u00b7 [CL] CLAIM / 25 NOV EVENT"
LEFT_OUT_1 = ("LEFT OUT ON PURPOSE \u2014 NOT 26 NOV: COP31 collapse (22 Nov) \u00b7 "
              "Shenzhou-24 launch (25 Nov) \u00b7 Cairo tanker blast, 31 dead (25 Nov) \u00b7 "
              "Cartagena hostages freed (25 Nov)")
LEFT_OUT_2 = ("Australia\u2013Solomon pact (25 Nov) \u00b7 UK energy +26% (25 Nov) \u00b7 "
              "Huawei verdict (24 Nov) \u00b7 Cartagena supermarket attack (24 Nov)")
SOURCES = "SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 ONS \u00b7 UKMTO \u00b7 KCNA \u00b7 FCC \u00b7 NPR"

# ---------------------------------------------------------------- helpers
TEXT_BOXES = []   # (x0, y0, x1, y1) of every rendered text line
DIVIDERS = []     # (x0, y0, x1, y1) thin rule rects; no text may touch them


def T(dr, xy, text, font, fill, anchor="la"):
    """Draw text and record its bbox for divider/collision asserts."""
    dr.text(xy, text, font=font, fill=fill, anchor=anchor)
    bb = dr.textbbox(xy, text, font=font, anchor=anchor)
    TEXT_BOXES.append(bb)
    return bb


def wrap(dr, text, font, max_w, max_lines):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if dr.textlength(t, font=font) <= max_w:
            cur = t
        else:
            assert cur, "single word too wide: %r" % w
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    assert len(lines) <= max_lines, "wrap overflow (%d lines): %r -> %r" % (
        max_lines, text, lines)
    return lines


def fit(dr, text, font, max_w):
    w = dr.textlength(text, font=font)
    assert w <= max_w, "too wide (%d > %d): %r" % (w, max_w, text)
    return w


STOP = set("the a an and or of to in on at for by with after over from as its "
           "it is are was were be been has have had not no up down out per via "
           "wed thu thursday 25 26 2026 nov november c cl r utc".split())


def tokens(text):
    out = set()
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        if tok in STOP or tok.isdigit():
            continue
        out.add(tok)
    return out


def dup_scan(stories):
    """No two different stories may share 3+ distinctive words."""
    worst = (0, None, None, set())
    for i in range(len(stories)):
        for j in range(i + 1, len(stories)):
            shared = tokens(stories[i][1]) & tokens(stories[j][1])
            if len(shared) > worst[0]:
                worst = (len(shared), stories[i][0], stories[j][0], shared)
    assert worst[0] <= 2, "dup-scan flag: %s vs %s share %d %r" % (
        worst[1], worst[2], worst[0], sorted(worst[3]))
    return worst


# ---------------------------------------------------------------- map data
# (label, lon, lat, nudge_x_px, nudge_y_px, label_dx, label_dy)
# Label offsets are top-left of the label box relative to the dot.
PINS = [
    ("NEW YORK", -74.0, 40.7, 0, 0, -26, -24),
    ("LONDON", -0.1, 51.5, 0, 0, -58, -4),
    ("COLOGNE", 7.0, 50.94, 0, 9, -64, 2),
    ("OSLO", 10.75, 59.9, 0, -6, 10, -4),
    ("KYIV", 30.5, 50.45, 0, 0, -46, 14),
    ("MOSCOW", 37.6, 55.75, 0, 0, 10, -4),
    ("GAZA", 34.45, 31.5, 0, 6, 10, 14),
    ("RIYADH", 46.7, 24.7, 0, 0, 10, 14),
    ("KHASAB", 56.2, 26.2, 0, 0, 10, -24),
    ("BANGKOK", 100.5, 13.75, 0, 0, -60, -24),
    ("BOGOR", 106.8, -6.6, 0, 0, -48, -4),
    ("PYONGYANG", 125.75, 39.03, 0, 0, -34, -24),
]
MAP_Y0, MAP_Y1 = 784, 880
MAP_LAT_TOP, MAP_LAT_BOT = 75.0, -60.0


def project(lon, lat):
    x = (lon + 180.0) / 360.0 * W
    y = MAP_Y0 + (MAP_LAT_TOP - lat) / (MAP_LAT_TOP - MAP_LAT_BOT) * (MAP_Y1 - MAP_Y0)
    return x, y


# Coarse schematic continents (lon/lat polygons).
LAND = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-85, 70), (-75, 62),
     (-55, 52), (-60, 45), (-75, 35), (-80, 25), (-90, 20), (-97, 16),
     (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-145, 60), (-165, 60)],
    [(-80, 10), (-60, 10), (-50, 0), (-35, -8), (-40, -20), (-50, -30),
     (-60, -40), (-70, -50), (-73, -40), (-73, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -25), (28, -33), (18, -35),
     (12, -18), (9, 4), (-8, 4)],
    [(0, 36), (10, 44), (20, 40), (30, 36), (36, 36), (43, 38), (48, 38),
     (52, 44), (60, 50), (70, 55), (80, 60), (100, 65), (120, 70), (140, 72),
     (160, 70), (178, 66), (170, 60), (160, 55), (150, 45), (140, 40),
     (130, 35), (122, 30), (115, 22), (108, 12), (105, 8), (100, 8),
     (95, 15), (90, 22), (80, 20), (72, 20), (65, 25), (58, 25), (52, 28),
     (48, 30), (43, 30), (36, 36)],
    [(113, -22), (122, -14), (132, -12), (142, -11), (150, -20), (153, -27),
     (150, -37), (140, -38), (130, -32), (120, -34), (113, -26)],
]

# ---------------------------------------------------------------- content checks
def content_checks():
    assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 37
    assert len(HEROES) + len(CARDS) + len(ALSO) == 50, "must be exactly 50 stories"
    stories = []
    for i, h in enumerate(HEROES):
        assert h["why"].startswith("WHY IT MATTERS: ") and h["why"].endswith(".")
        stories.append(("hero%d" % (i + 1),
                        " ".join([h["tag"], h["title"], h["deck"], h["why"], h["stat"]])))
    for i, (reg, title, deck) in enumerate(CARDS):
        assert title.startswith("[C]") or title.startswith("[CL]"), title
        if title.startswith("[CL]"):
            assert "25 NOV" in title, title
        stories.append(("card%d" % (i + 1), " ".join([reg, title, deck])))
    for i, line in enumerate(ALSO):
        assert line.startswith("[C]") or line.startswith("[R]") or line.startswith("[CL]"), line
        if line.startswith("[CL]"):
            assert "25 Nov" in line, line
        stories.append(("also%d" % (i + 1), line))
    # Forbidden strings anywhere in the image text.
    all_text = " ".join(t for _, t in stories)
    for bad in ["third senior official", "Bangchak", "significant figure",
                "23 mph", "$93.8", "$93.80"]:
        assert bad.lower() not in all_text.lower(), "forbidden: %s" % bad
    assert all_text.count("Ras Tanura") <= 1, "max 1 Ras Tanura item"
    assert "Savasleyka" not in " ".join(t for n, t in stories if n == "card2")
    assert "1.6%" not in " ".join(ALSO), "hero stat must not repeat in ALSO"
    # The scan covers all rendered text, not just story bodies.
    stories.append(("datecheck", DATE_LINE_1 + " " + DATE_LINE_2))
    stories.append(("timeline", "Thursday hour by hour 00:00 overnight 06:00 dawn "
                    "12:00 noon 18:00 dusk 23:59 day ends"))
    stories.append(("masthead", "World news Thursday 26 November 2026 "
                    "50 stories one day every region"))
    stories.append(("legend", LEGEND))
    stories.append(("leftout", LEFT_OUT_1 + " " + LEFT_OUT_2))
    stories.append(("sources", SOURCES))
    for label, _, _, _, _, _, _ in PINS:
        stories.append(("map-" + label.lower().replace(" ", "-"), label))
    worst = dup_scan(stories)
    return worst


def rect_dist(px, py, box):
    dx = max(box[0] - px, 0, px - box[2])
    dy = max(box[1] - py, 0, py - box[3])
    return (dx * dx + dy * dy) ** 0.5


def boxes_overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def map_checks(dr):
    dots = []
    for label, lon, lat, nx, ny, _, _ in PINS:
        x, y = project(lon, lat)
        dots.append((label, x + nx, y + ny))
    mind = 1e9
    pair = None
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            d = ((dots[i][1] - dots[j][1]) ** 2 + (dots[i][2] - dots[j][2]) ** 2) ** 0.5
            if d < mind:
                mind, pair = d, (dots[i][0], dots[j][0])
    assert mind >= 18.0, "dot-dot too close: %.1f %s" % (mind, pair)
    font = F(True, 9)
    boxes = {}
    for (label, _, _, _, _, ldx, ldy), (_, dx, dy) in zip(PINS, dots):
        w = dr.textlength(label, font=font)
        box = (dx + ldx, dy + ldy, dx + ldx + w, dy + ldy + 11)
        assert MAP_Y0 <= box[1] and box[3] <= MAP_Y1, "label outside map: %s" % label
        assert 0 <= box[0] and box[2] <= W, "label outside canvas: %s" % label
        boxes[label] = box
    labels = list(boxes)
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            assert not boxes_overlap(boxes[labels[i]], boxes[labels[j]]), (
                "label overlap: %s vs %s" % (labels[i], labels[j]))
    for label, dx, dy in dots:
        for other, box in boxes.items():
            d = rect_dist(dx, dy, box)
            assert d >= 9.0, "dot %s %.1fpx from label %s" % (label, d, other)
    return mind, pair, dots, boxes


# ---------------------------------------------------------------- render
def main():
    worst = content_checks()
    img = Image.new("RGB", (W, H), "#FFFFFF")
    dr = ImageDraw.Draw(img)
    navy, ink = "#0E1B2E", "#141414"
    # Masthead.
    dr.rectangle([0, 0, W, 58], fill=navy)
    T(dr, (512, 8), "WORLD NEWS \u2014 THURSDAY 26 NOVEMBER 2026",
      F(True, 27), "#FFFFFF", anchor="ma")
    T(dr, (512, 40), "50 STORIES \u00b7 ONE DAY \u00b7 EVERY REGION",
      F(True, 12), "#BFD0E4", anchor="ma")
    DIVIDERS.append((0, 58, W, 59))
    # DATE CHECK, two measured lines.
    dr.rectangle([0, 58, W, 94], fill="#FFF3C4")
    fit(dr, DATE_LINE_1, F(True, 16), 1000)
    fit(dr, DATE_LINE_2, F(True, 13), 1000)
    T(dr, (512, 61), DATE_LINE_1, F(True, 16), ink, anchor="ma")
    T(dr, (512, 79), DATE_LINE_2, F(True, 13), "#5A3E00", anchor="ma")
    DIVIDERS.append((0, 94, W, 95))
    # ---- top: heroes left (x 0..512), ALSO right (x 512..1024).
    for i, h in enumerate(HEROES):
        y0 = 94 + i * 135
        y1 = y0 + 135
        if i:
            dr.line([(0, y0), (512, y0)], fill="#D0D7DE", width=1)
            DIVIDERS.append((0, y0, 512, y0 + 1))
        # Art box, left 30%.
        ax0, ay0, ax1, ay1 = 8, y0 + 8, 156, y0 + 127
        dr.rectangle([ax0, ay0, ax1, ay1], fill=h["art_color"])
        cx = (ax0 + ax1) // 2
        lab_font = F(True, h["art_size"])
        lab_bb = dr.textbbox((cx, y0 + 82), h["art"], font=lab_font, anchor="mm")
        # Decorative icon in the top of the art box; keep clear of the label.
        if i == 0:      # balloon
            icon_bb = (24, y0 + 14, 58, y0 + 58)
            dr.ellipse([28, y0 + 16, 56, y0 + 42], outline="#FFFFFF", width=2)
            dr.line([(36, y0 + 42), (36, y0 + 52)], fill="#FFFFFF", width=2)
            dr.line([(48, y0 + 42), (48, y0 + 52)], fill="#FFFFFF", width=2)
            dr.rectangle([34, y0 + 52, 50, y0 + 58], outline="#FFFFFF", width=2)
        elif i == 1:    # mine
            icon_bb = (26, y0 + 14, 54, y0 + 46)
            dr.ellipse([30, y0 + 20, 50, y0 + 40], outline="#FFFFFF", width=2)
            for dx, dy in [(-12, 0), (12, 0), (0, -12), (0, 12), (-9, -9), (9, 9)]:
                dr.line([(40, y0 + 30), (40 + dx, y0 + 30 + dy)],
                        fill="#FFFFFF", width=2)
        else:           # rebound trend line
            pts = [(20, y0 + 40), (50, y0 + 32), (80, y0 + 36),
                   (110, y0 + 20), (140, y0 + 14)]
            icon_bb = (20, y0 + 14, 146, y0 + 40)
            dr.line(pts, fill="#FFFFFF", width=3)
            dr.line([(140, y0 + 14), (132, y0 + 14)], fill="#FFFFFF", width=3)
            dr.line([(140, y0 + 14), (140, y0 + 22)], fill="#FFFFFF", width=3)
        d = rect_dist(lab_bb[0], lab_bb[1], icon_bb)  # corner distance proxy
        gap = min(abs(lab_bb[1] - icon_bb[3]),
                  abs(lab_bb[0] - icon_bb[2]), abs(icon_bb[0] - lab_bb[2]))
        assert gap >= 8, "art icon %.1fpx from label (hero %d)" % (gap, i + 1)
        T(dr, (cx, y0 + 82), h["art"], lab_font, "#FFFFFF", anchor="mm")
        # Hero text right of art.
        tx, tw = 164, 340
        title_lines = wrap(dr, h["tag"] + " " + h["title"], F(True, 15), tw, 2)
        yy = y0 + 8
        for ln in title_lines:
            T(dr, (tx, yy), ln, F(True, 15), ink)
            yy += 19
        deck_lines = wrap(dr, h["deck"], F(False, 11), tw, 2)
        yy += 3
        for ln in deck_lines:
            T(dr, (tx, yy), ln, F(False, 11), "#333333")
            yy += 14
        why_lines = wrap(dr, h["why"], F(False, 10), tw, 2)
        yy += 3
        for ln in why_lines:
            T(dr, (tx, yy), ln, F(False, 10), "#444444")
            yy += 13
        assert yy <= y0 + 110, "hero %d text overflows band" % (i + 1)
        dr.rectangle([tx, y0 + 112, 504, y0 + 132], fill=navy)
        T(dr, (tx + 6, y0 + 117), h["stat"], F(True, 11), "#FFFFFF")
    dr.line([(512, 94), (512, 500)], fill="#D0D7DE", width=1)
    DIVIDERS.append((512, 94, 513, 500))
    # ---- ALSO, right half, two columns, 19 + 18 rows.
    T(dr, (520, 98), "ALSO TODAY \u2014 37 MORE STORIES", F(True, 13), navy)
    dr.line([(520, 118), (1016, 118)], fill="#D0D7DE", width=1)
    DIVIDERS.append((520, 118, 1016, 119))
    size = 10
    while True:
        fnt = F(False, size)
        fnt_b = F(True, size)
        ok = True
        for line in ALSO:
            tag, _, rest = line.partition(" ")
            # Fit limit 243 (was 242): the longest ALSO line, the [CL] UN
            # chief item at 242.4px in 9px, needs 1px more. The next
            # column starts 250px away, so 243 still leaves 7px+ clear
            # and the text stays inside the 250px row background.
            if (dr.textlength(tag + " ", font=fnt_b)
                    + dr.textlength(rest, font=fnt) > 243):
                ok = False
                break
        if ok or size <= 9:
            break
        size -= 1
    assert size >= 9, "ALSO does not fit even at 9px"
    assert ok, "ALSO line too wide at 9px: %r" % line
    cols = [(520, ALSO[:19]), (770, ALSO[19:])]
    for cx, items in cols:
        for r, line in enumerate(items):
            ry = 122 + r * 19.79
            if r % 2 == 0:
                dr.rectangle([cx - 4, ry - 2, cx + 246, ry + 17], fill="#F2F5F8")
            tag, _, rest = line.partition(" ")
            T(dr, (cx, ry + 3), tag, fnt_b, "#8E2F23")
            twd = dr.textlength(tag + " ", font=fnt_b)
            T(dr, (cx + twd, ry + 3), rest, fnt, ink)
    # ---- cards 2x5.
    T(dr, (12, 506), "TEN MORE STORIES", F(True, 12), navy)
    dr.line([(0, 522), (W, 522)], fill="#D0D7DE", width=1)
    DIVIDERS.append((0, 522, W, 523))
    region_color = {"GAZA": "#8E2F23", "UKRAINE": "#2E5A88", "INDONESIA": "#1F6B3A",
                    "ISRAEL": "#5B4A8A", "NORTH KOREA": "#8E2F23", "SPACE": "#0E1B2E",
                    "BRITAIN": "#2E5A88", "RUSSIA": "#8E2F23", "THAILAND": "#1F6B3A",
                    "GERMANY": "#5B4A8A"}
    for idx, (reg, title, deck) in enumerate(CARDS):
        row, col = divmod(idx, 5)
        cx0 = col * 205 + 4
        cy0 = 522 + row * 119 + 4
        dr.rectangle([cx0, cy0, cx0 + 197, cy0 + 111], outline="#D0D7DE", width=1)
        T(dr, (cx0 + 8, cy0 + 8), reg, F(True, 9), region_color[reg])
        tlines = wrap(dr, title, F(True, 12), 181, 2)
        yy = cy0 + 24
        for ln in tlines:
            T(dr, (cx0 + 8, yy), ln, F(True, 12), ink)
            yy += 15
        dlines = wrap(dr, deck, F(False, 10), 181, 2)
        yy += 3
        for ln in dlines:
            T(dr, (cx0 + 8, yy), ln, F(False, 10), "#333333")
            yy += 13
        assert yy <= cy0 + 108, "card %d overflows" % idx
    dr.line([(0, 641), (W, 641)], fill="#D0D7DE", width=1)
    DIVIDERS.append((0, 641, W, 642))
    # ---- map strip: land polygons first, header after them, then dots.
    dr.rectangle([0, 760, W, 880], fill="#EAF2F8")
    for poly in LAND:
        pts = [project(lon, lat) for lon, lat in poly]
        dr.polygon(pts, fill="#CFE0C8", outline="#9DB894")
    for lon in range(-180, 181, 30):
        x = (lon + 180.0) / 360.0 * W
        dr.line([(x, MAP_Y0), (x, MAP_Y1)], fill="#D5E2EC", width=1)
    T(dr, (12, 764), "WHERE IT HAPPENED \u2014 12 PLACES, REAL COORDINATES",
      F(True, 12), navy)
    mind, pair, dots, boxes = map_checks(dr)
    font9 = F(True, 9)
    for (label, _, _, _, _, _, _), (_, dx, dy) in zip(PINS, dots):
        box = boxes[label]
        cxb = (box[0] + box[2]) / 2
        cyb = (box[1] + box[3]) / 2
        ex = min(max(dx, box[0]), box[2])
        ey = min(max(dy, box[1]), box[3])
        dr.line([(dx, dy), (ex, ey)], fill="#666666", width=1)
        dr.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill="#C0392B",
                   outline="#FFFFFF", width=1)
        T(dr, (box[0], box[1]), label, font9, ink)
    # ---- timeline strip: generic hour marks, no story wording.
    T(dr, (12, 884), "THURSDAY, HOUR BY HOUR", F(True, 11), navy)
    dr.line([(40, 918), (984, 918)], fill="#0E1B2E", width=2)
    DIVIDERS.append((40, 917, 984, 919))
    for nx, tm, ph in [(120, "00:00 UTC", "OVERNIGHT"), (310, "06:00 UTC", "DAWN"),
                       (500, "12:00 UTC", "NOON"), (690, "18:00 UTC", "DUSK"),
                       (880, "23:59 UTC", "DAY ENDS")]:
        dr.ellipse([nx - 5, 913, nx + 5, 923], fill="#0E1B2E")
        T(dr, (nx, 892), tm, F(True, 10), ink, anchor="ma")
        T(dr, (nx, 928), ph, F(False, 10), "#333333", anchor="ma")
    dr.line([(0, 950), (W, 950)], fill="#D0D7DE", width=1)
    DIVIDERS.append((0, 950, W, 951))
    # ---- footer: legend, left-out list, sources.
    fit(dr, LEGEND, F(True, 13), 1000)
    fit(dr, LEFT_OUT_1, F(False, 10), 1000)
    fit(dr, LEFT_OUT_2, F(False, 10), 1000)
    fit(dr, SOURCES, F(False, 9), 1000)
    T(dr, (512, 956), LEGEND, F(True, 13), ink, anchor="ma")
    T(dr, (512, 976), LEFT_OUT_1, F(False, 10), "#333333", anchor="ma")
    T(dr, (512, 990), LEFT_OUT_2, F(False, 10), "#333333", anchor="ma")
    T(dr, (512, 1006), SOURCES, F(False, 9), "#666666", anchor="ma")
    # No divider may cut through any rendered text.
    for d in DIVIDERS:
        for b in TEXT_BOXES:
            assert not boxes_overlap(d, b), "divider %r cuts text %r" % (d, b)
    img.save(OUT, "PNG")
    data = open(OUT, "rb").read()
    assert len(data) <= 1048576, "entry.png over 1 MiB: %d" % len(data)
    sha = hashlib.sha256(data).hexdigest()
    print("stories=50 heroes=3 cards=10 also=%d" % len(ALSO))
    print("dup-scan max shared words=%d (%s vs %s %s)" % (
        worst[0], worst[1], worst[2], sorted(worst[3])))
    print("map min dot-dot=%.1fpx pair=%s" % (mind, pair))
    print("also font=%dpx" % size)
    print("entry.png %dx%d %d bytes sha256=%s" % (W, H, len(data), sha))


if __name__ == "__main__":
    main()
