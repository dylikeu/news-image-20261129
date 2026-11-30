#!/usr/bin/env python3
"""Render the 29 Nov 2026 front page: "One Day on the Clock".

A 1024x1024 PNG. Light paper, a 24-hour dial carrying 8 stories, 4 big
numbers in the hub, 24 more stories in the ALSO ON list, a world map
with 10 numbered dots on drawn land, a DATE CHECK box and Friday's
market closes (Sunday: markets closed).

Layout: masthead + numbers strip on top, the dial in the middle, the
ALSO ON list and the map in the bottom band, markets + footer on the
last line. The 8 dial cards sit on 3-hour slots (45 degrees apart) so
no two cards can touch; each card prints its story's TRUE time, and a
note under the dial says so. Everything is drawn with PIL; no network.
Fixed font sizes everywhere (no shrinking fits), truncate-to-fit with
an ellipsis as the safety net. Every drawn text box is recorded so
audit.py can re-measure it.
"""
import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (251, 247, 237)
INK = (25, 25, 25)
MUTED = (90, 86, 76)
RED = (179, 38, 30)
NAVY = (30, 58, 95)
TEAL = (15, 107, 92)
GOLD = (176, 128, 0)
CARD = (255, 255, 255)
BORDER = (206, 200, 186)
LIGHT_BLUE = (222, 232, 240)
LIGHT_GOLD = (246, 234, 200)
LIGHT_GREEN = (222, 238, 226)
LIGHT_RED = (246, 224, 220)

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False, serif=False):
    path = F_SERIF if serif else (F_SANSB if bold else F_SANS)
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- text help
TEXTBOXES = []  # (x0, y0, x1, y1, label) — every text drawn, for the audit


def text_width(s, f):
    return f.getbbox(s)[2]


def trunc(s, f, max_w):
    """Cut at a word boundary so the string fits max_w, with an ellipsis."""
    if text_width(s, f) <= max_w:
        return s
    ell = "\u2026"
    words = s.split(" ")
    out = ""
    for word in words:
        cand = (out + " " + word).strip()
        if text_width(cand + ell, f) <= max_w:
            out = cand
        else:
            break
    if not out:  # one very long word: hard-cut it
        out = s
        while out and text_width(out + ell, f) > max_w:
            out = out[:-1]
    return out + ell


def wrap(s, f, max_w, max_lines=None):
    """Greedy word wrap; never returns more than max_lines lines."""
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        cand = (cur + " " + word).strip()
        if text_width(cand, f) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = trunc(lines[-1], f, max_w)
    return lines


def draw_text(d, xy, s, f, fill=INK, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)
    bb = d.textbbox(xy, s, font=f, anchor=anchor)
    TEXTBOXES.append((bb[0], bb[1], bb[2], bb[3], s[:40]))


def draw_centered(d, cx, y, s, f, fill=INK):
    draw_text(d, (cx, y), s, f, fill=fill, anchor="ma")


# ------------------------------------------------------------------- scenes
# Each scene draws bold, simple shapes strictly inside
# (x0, y0, x0+w, y0+h) — PIL rectangle endpoints are inclusive, so the
# background rect ends at w-1/h-1. audit.py re-renders each scene on an
# oversized canvas and checks the alpha bbox.

def scene_ballot(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=LIGHT_BLUE)
    bx, by, bw, bh = x0 + w * 0.14, y0 + h * 0.30, w * 0.34, h * 0.55
    d.rectangle([bx, by, bx + bw, by + bh], fill=NAVY)
    d.rectangle([bx - 4, by - 6, bx + bw + 4, by + 2], fill=NAVY)
    d.rectangle([x0 + w * 0.22, y0 + h * 0.06, x0 + w * 0.40, y0 + h * 0.32],
                fill=(255, 255, 255), outline=INK, width=1)
    d.line([(x0 + w * 0.25, y0 + h * 0.22), (x0 + w * 0.30, y0 + h * 0.28),
            (x0 + w * 0.38, y0 + h * 0.12)], fill=TEAL, width=3)
    for i in range(3):  # parliament bars
        bh2 = h * (0.35 + 0.12 * i)
        d.rectangle([x0 + w * (0.56 + i * 0.13), y0 + h - bh2 - 4,
                     x0 + w * (0.65 + i * 0.13), y0 + h - 4], fill=RED)


def scene_quake(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=LIGHT_BLUE)
    d.polygon([(x0, y0 + h * 0.72), (x0 + w * 0.30, y0 + h * 0.45),
               (x0 + w * 0.55, y0 + h * 0.70), (x0 + w * 0.80, y0 + h * 0.42),
               (x0 + w - 1, y0 + h * 0.66), (x0 + w - 1, y0 + h - 1),
               (x0, y0 + h - 1)], fill=(120, 170, 210))
    d.polygon([(x0, y0 + h - 1), (x0 + w * 0.18, y0 + h * 0.78),
               (x0 + w * 0.34, y0 + h - 1), (x0 + w * 0.52, y0 + h * 0.82),
               (x0 + w * 0.70, y0 + h - 1), (x0 + w - 1, y0 + h * 0.86),
               (x0 + w - 1, y0 + h - 1), (x0, y0 + h - 1)],
              fill=(90, 80, 70))
    d.line([(x0 + w * 0.18, y0 + h * 0.78), (x0 + w * 0.30, y0 + h * 0.62),
            (x0 + w * 0.42, y0 + h * 0.80)], fill=INK, width=2)
    d.ellipse([x0 + w * 0.72, y0 + h * 0.10, x0 + w * 0.92, y0 + h * 0.38],
              fill=(255, 210, 80), outline=INK, width=1)


def scene_rocket(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=LIGHT_RED)
    d.rectangle([x0, y0 + h * 0.78, x0 + w - 1, y0 + h - 1],
                fill=(120, 170, 210))
    d.line([(x0 + w * 0.10, y0 + h * 0.70), (x0 + w * 0.42, y0 + h * 0.16),
            (x0 + w * 0.74, y0 + h * 0.30)], fill=INK, width=2)
    d.polygon([(x0 + w * 0.40, y0 + h * 0.10), (x0 + w * 0.50, y0 + h * 0.22),
               (x0 + w * 0.38, y0 + h * 0.26)], fill=RED)
    d.line([(x0 + w * 0.62, y0 + h * 0.78), (x0 + w * 0.62, y0 + h * 0.30)],
           fill=INK, width=3)
    d.line([(x0 + w * 0.62, y0 + h * 0.30), (x0 + w * 0.86, y0 + h * 0.52)],
           fill=INK, width=3)
    d.rectangle([x0 + w * 0.80, y0 + h * 0.52, x0 + w * 0.90, y0 + h * 0.62],
                fill=INK)
    d.rectangle([x0 + w * 0.08, y0 + h * 0.62, x0 + w * 0.20, y0 + h * 0.78],
                fill=NAVY)


def scene_plane(d, x0, y0, w, h):
    # plane silhouette over a broken roofline (abstract, no figures)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=LIGHT_GOLD)
    d.polygon([(x0 + w * 0.30, y0 + h * 0.28), (x0 + w * 0.52, y0 + h * 0.28),
               (x0 + w * 0.62, y0 + h * 0.36), (x0 + w * 0.52, y0 + h * 0.40),
               (x0 + w * 0.58, y0 + h * 0.52), (x0 + w * 0.46, y0 + h * 0.44),
               (x0 + w * 0.30, y0 + h * 0.44), (x0 + w * 0.36, y0 + h * 0.36)],
              fill=INK)
    d.polygon([(x0, y0 + h - 1), (x0, y0 + h * 0.72),
               (x0 + w * 0.30, y0 + h * 0.60), (x0 + w * 0.45, y0 + h * 0.78),
               (x0 + w * 0.62, y0 + h * 0.64), (x0 + w - 1, y0 + h * 0.74),
               (x0 + w - 1, y0 + h - 1)], fill=(150, 110, 80))
    d.line([(x0 + w * 0.30, y0 + h * 0.60), (x0 + w * 0.45, y0 + h * 0.78)],
           fill=RED, width=2)


def scene_cross(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(255, 255, 255))
    cx, cy = x0 + w * 0.30, y0 + h * 0.50
    d.rectangle([cx - w * 0.13, cy - h * 0.36, cx + w * 0.13, cy + h * 0.36],
                fill=RED)
    d.rectangle([cx - w * 0.24, cy - h * 0.18, cx + w * 0.24, cy + h * 0.18],
                fill=RED)
    d.rectangle([x0 + w * 0.62, y0 + h * 0.18, x0 + w * 0.90, y0 + h * 0.82],
                fill=LIGHT_BLUE, outline=NAVY, width=1)
    d.line([(x0 + w * 0.67, y0 + h * 0.60), (x0 + w * 0.72, y0 + h * 0.68),
            (x0 + w * 0.84, y0 + h * 0.34)], fill=TEAL, width=3)


def scene_tennis(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=LIGHT_GREEN)
    cx, cy = x0 + w * 0.30, y0 + h * 0.52
    d.polygon([(cx - w * 0.12, cy - h * 0.34), (cx + w * 0.12, cy - h * 0.34),
               (cx + w * 0.07, cy + h * 0.10), (cx - w * 0.07, cy + h * 0.10)],
              fill=GOLD, outline=INK, width=1)
    d.rectangle([cx - w * 0.05, cy + h * 0.10, cx + w * 0.05, cy + h * 0.30],
                fill=GOLD, outline=INK, width=1)
    d.rectangle([cx - w * 0.10, cy + h * 0.30, cx + w * 0.10, cy + h * 0.38],
                fill=GOLD, outline=INK, width=1)
    bx, by = x0 + w * 0.72, y0 + h * 0.50
    d.ellipse([bx - w * 0.13, by - h * 0.30, bx + w * 0.13, by + h * 0.30],
              fill=(190, 220, 90), outline=INK, width=1)
    d.arc([bx - w * 0.13, by - h * 0.30, bx + w * 0.13, by + h * 0.30],
          start=300, end=60, fill=(255, 255, 255), width=2)
    d.arc([bx - w * 0.13, by - h * 0.30, bx + w * 0.13, by + h * 0.30],
          start=120, end=240, fill=(255, 255, 255), width=2)


def scene_football(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=LIGHT_GREEN)
    d.rectangle([x0 + w * 0.08, y0 + h * 0.22, x0 + w * 0.58, y0 + h * 0.82],
                outline=(255, 255, 255), width=3)
    for i in range(1, 4):
        d.line([(x0 + w * (0.08 + i * 0.125), y0 + h * 0.22),
                (x0 + w * (0.08 + i * 0.125), y0 + h * 0.82)],
               fill=(255, 255, 255), width=1)
    d.line([(x0 + w * 0.08, y0 + h * 0.48), (x0 + w * 0.58, y0 + h * 0.48)],
           fill=(255, 255, 255), width=1)
    bx, by = x0 + w * 0.78, y0 + h * 0.58
    d.ellipse([bx - w * 0.11, by - h * 0.28, bx + w * 0.11, by + h * 0.28],
              fill=(255, 255, 255), outline=INK, width=1)
    d.polygon([(bx, by - h * 0.12), (bx + w * 0.05, by),
               (bx, by + h * 0.12), (bx - w * 0.05, by)], fill=INK)


def scene_drone(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=LIGHT_BLUE)
    d.polygon([(x0 + w * 0.62, y0 + h * 0.18), (x0 + w * 0.80, y0 + h * 0.18),
               (x0 + w * 0.88, y0 + h * 0.28), (x0 + w * 0.62, y0 + h * 0.28)],
              fill=INK)
    d.polygon([(x0 + w * 0.30, y0 + h * 0.62), (x0 + w * 0.62, y0 + h * 0.62),
               (x0 + w * 0.58, y0 + h * 0.80), (x0 + w * 0.34, y0 + h * 0.80)],
              fill=NAVY)
    d.rectangle([x0 + w * 0.40, y0 + h * 0.50, x0 + w * 0.52, y0 + h * 0.62],
                fill=RED)
    for i in range(3):
        yy = y0 + h * (0.84 + i * 0.05)
        d.line([(x0 + w * 0.06, yy), (x0 + w * 0.94, yy)],
               fill=(90, 140, 190), width=2)


SCENES = {
    "ballot": scene_ballot, "quake": scene_quake, "rocket": scene_rocket,
    "plane": scene_plane, "cross": scene_cross, "tennis": scene_tennis,
    "football": scene_football, "drone": scene_drone,
}
SCENE_BOXES = []  # (name, x0, y0, x1, y1) for the audit
HEAD_TRUNCATED = []  # dial headlines that had to be cut — audit fails
ALSO_TRUNCATED = []  # ALSO ON headlines that had to be cut — audit fails

# ------------------------------------------------------------------- data
# Dial cards. "slot" is the card's position on the ring (0, 3, 6, ... 21
# = every 3 hours, 45 degrees apart); "time" is the story's TRUE time,
# printed on the card. "hero" cards are the three biggest stories.
DIAL = [
    dict(slot=0, time="22:20", scene="ballot", hero=True,
         head="SPAIN TURNS RIGHT",
         deck="PP 132 + Vox 52 = 184 seats. "
              "Sánchez concedes after 8 years.",
         tag="CONFIRMED", src="BBC"),
    dict(slot=3, time="03:08", scene="quake", hero=True,
         head="7.4 ALASKA QUAKE",
         deck="Tsunami warning for the Aleutians, then all-clear. "
              "No damage.",
         tag="CONFIRMED", src="USGS"),
    dict(slot=6, time="07:00", scene="plane", hero=False,
         head="70+ KILLED IN STRIKES",
         deck="Wedding, school, market hit. "
              "Tolls not verified.",
         tag="REPORTED", src="Reuters"),
    dict(slot=9, time="10:00", scene="rocket", hero=True,
         head="HOUTHIS HIT JEDDAH",
         deck="Strikes claimed on Jeddah port and gas sites. "
              "Pakistan sends troops.",
         tag="REPORTED", src="BBC"),
    dict(slot=12, time="12:00", scene="cross", hero=False,
         head="SWISS EASE ARMS",
         deck="54.3% back arms exports. "
              "Ukraine stays barred.",
         tag="CONFIRMED", src="Reuters"),
    dict(slot=15, time="14:00", scene="drone", hero=False,
         head="US SINKS IRAN DRONE",
         deck="Mine-laying vessel hit before "
              "any mines were laid.",
         tag="CONFIRMED", src="CENTCOM"),
    dict(slot=18, time="18:20", scene="football", hero=False,
         head="ARSENAL 2–2 MAN CITY",
         deck="Timber's late header keeps Arsenal "
              "six clear at top.",
         tag="CONFIRMED", src="AFP"),
    dict(slot=21, time="19:50", scene="tennis", hero=False,
         head="ITALY WIN DAVIS CUP",
         deck="Musetti stars as Italy beat Spain "
              "2–1 in Bologna.",
         tag="CONFIRMED", src="BBC"),
]

ALSO = [
    (9, "Shenzhou-23 undocks, astronaut heads home", "Xinhua"),
    (10, "Beach Boys co-founder Mike Love dies at 85", "Rolling Stone"),
    (11, "About 2,000 migrants reach Crete since Friday", "BBC"),
    (12, "LA aftershocks pass 100 after Saturday's quake", "BBC"),
    (13, "Netanyahu–Eisenkot unity talks end, no deal", "Reuters"),
    (14, "Israel approves first Gaza stabilisation force", "Reuters"),
    (15, "Zelenskyy: pause fighting, no annexations", "Al Jazeera"),
    (16, "OPEC+ holds output; no new quotas agreed", "Reuters"),
    (17, "Ecuador votes in local elections; 13.8m voters", "EFE"),
    (18, "Neymar passes 500 career goals", "BBC"),
    (19, "Chile arrests 14 French athletes at Atacama", "BBC"),
    (20, "SpaceX denies Iran used Starlink vs US forces", "Reuters"),
    (21, "China: Taiwan vote won't stop reunification", "Boston Report"),
    (22, "Hackers breach US Air Force Cloud One", "Reuters"),
    (23, "Guinea-Bissau vote postponed to Nov 2028", "Boston Report"),
    (24, "Trump welcomes Sánchez's defeat in Spain", "Xinhua"),
    (25, "Ghana cuts withdrawal limits after cyberattacks", "BBC"),
    (26, "Bondi hero gets Australia's top bravery honour", "Guardian"),
    (27, "Coalition wins Victoria state election in Australia", "Reuters"),
    (28, "Pregnant inmate recaptured after 4 days on the run", "BBC"),
    (29, "Fijian ex-rugby player deported from the UK", "BBC Wales"),
    (30, "BBQ restaurants: new wealth on show in North Korea", "BBC"),
    (31, "Duterte's ICC trial opens tomorrow", "BBC"),
    (32, "Swiss ban loud fireworks, reject VAT rise", "swissinfo"),
]

NUMBERS = [
    ("7.4", "ALASKA QUAKE, MAGNITUDE"),
    ("184", "PP + VOX SEATS, SPAIN"),
    ("54.3%", "SWISS YES ON ARMS"),
    ("70+", "KILLED, MYANMAR STRIKES"),
    ("2,000", "MIGRANTS REACH CRETE"),
    ("500", "NEYMAR CAREER GOALS"),
]

# Map: (lon, lat) polygons, equirectangular over the map box.
MAP_POLYS = {
    "north_america": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
                      (-85, 80), (-80, 73), (-75, 70), (-65, 60), (-55, 52),
                      (-60, 46), (-70, 42), (-75, 35), (-80, 32), (-81, 26),
                      (-84, 30), (-90, 21), (-97, 26), (-105, 20), (-110, 23),
                      (-117, 33), (-125, 40), (-125, 49), (-135, 58),
                      (-150, 60), (-165, 60), (-168, 66)],
    "greenland": [(-58, 64), (-45, 60), (-40, 70), (-55, 76), (-68, 76),
                  (-65, 70), (-58, 64)],
    "south_america": [(-79, 9), (-75, 11), (-72, 12), (-64, 11), (-60, 8),
                      (-52, 5), (-50, 0), (-44, -3), (-35, -8), (-39, -15),
                      (-41, -23), (-48, -28), (-53, -33), (-58, -38),
                      (-65, -41), (-68, -50), (-70, -54), (-73, -50),
                      (-73, -40), (-72, -30), (-70, -20), (-75, -15),
                      (-79, -8), (-81, -4), (-80, 1), (-79, 9)],
    "africa": [(-17, 15), (-17, 12), (-16, 8), (-13, 8), (-8, 5), (-4, 6),
               (4, 6), (9, 4), (12, -10), (13, -18), (15, -27), (17, -32),
               (20, -35), (28, -33), (33, -26), (36, -18), (40, -10),
               (42, -2), (46, 5), (51, 12), (48, 11), (43, 12), (40, 15),
               (37, 22), (35, 28), (32, 31), (30, 31), (20, 32), (11, 34),
               (10, 37), (0, 36), (-5, 35), (-10, 31), (-15, 27), (-16, 20),
               (-17, 15)],
    "eurasia": [(-10, 36), (-9, 37), (-10, 43), (-2, 48), (-5, 50), (0, 51),
                (3, 53), (8, 57), (10, 59), (5, 60), (5, 62), (12, 65),
                (18, 69), (25, 71), (32, 70), (40, 68), (50, 69), (60, 70),
                (70, 72), (80, 73), (90, 75), (100, 76), (110, 74), (120, 73),
                (130, 72), (140, 72), (150, 70), (158, 69), (162, 66),
                (170, 67), (178, 65), (178, 62), (170, 60), (162, 58),
                (158, 52), (150, 59), (142, 55), (140, 50), (135, 43),
                (130, 42), (127, 40), (126, 38), (122, 38), (120, 32),
                (122, 28), (118, 25), (110, 20), (108, 12), (105, 9),
                (103, 2), (100, 6), (98, 10), (94, 16), (91, 22), (88, 22),
                (85, 19), (80, 15), (77, 8), (75, 12), (72, 20), (68, 23),
                (62, 25), (58, 25), (54, 26), (52, 28), (50, 29), (48, 30),
                (44, 29), (40, 32), (36, 36), (33, 36), (30, 36), (27, 37),
                (23, 36), (19, 40), (15, 44), (12, 45), (8, 44), (3, 43),
                (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    "arabia": [(35, 29), (39, 32), (43, 30), (48, 28), (50, 26), (52, 24),
               (55, 22), (58, 22), (59, 20), (57, 17), (55, 15), (52, 14),
               (48, 14), (45, 13), (43, 13), (41, 16), (39, 20), (37, 24),
               (35, 29)],
    "italy": [(7, 44), (9, 45), (12, 46), (14, 46), (16, 45), (18, 42),
              (17, 40), (16, 38), (15, 38), (13, 40), (10, 42), (8, 43),
              (7, 44)],
    "uk": [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
           (1, 51), (-3, 50), (-5, 50)],
    "japan": [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37),
              (141, 39), (141, 42), (143, 44), (141, 45), (139, 40),
              (137, 37), (133, 35), (130, 33), (130, 31)],
    "taiwan": [(120, 22), (121, 23), (121, 25), (120, 25), (120, 22)],
    "crete": [(22.5, 35.0), (26.5, 35.0), (26.5, 35.6), (22.5, 35.6)],
    "cuba": [(-84, 22), (-80, 23), (-76, 21), (-74, 20), (-77, 21),
             (-81, 22), (-84, 22)],
    "hispaniola": [(-74, 19), (-71, 19), (-68, 18), (-72, 18), (-74, 19)],
    "jamaica": [(-77, 18), (-76, 18), (-77, 17), (-78, 18), (-77, 18)],
    "puerto_rico": [(-67, 18), (-66, 18), (-65, 18), (-67, 18)],
    "borneo": [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3),
               (113, -3), (110, -1), (109, 1)],
    "sumatra": [(95, 5), (100, 0), (104, -3), (106, -6), (103, -5),
                (99, -1), (95, 5)],
    "java": [(105, -6), (110, -7), (114, -8), (114, -7), (108, -6),
             (105, -6)],
    "new_guinea": [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9),
                   (147, -9), (143, -8), (138, -8), (134, -4), (131, -1)],
    "philippines": [(120, 18), (122, 18), (122, 14), (121, 13), (120, 16),
                    (120, 18)],
    "madagascar": [(-49, -12), (-50, -16), (-47, -20), (-45, -25),
                   (-43, -22), (-44, -16), (-47, -13), (-49, -12)],
    "sri_lanka": [(80, 9), (81, 7), (80, 6), (79, 8), (80, 9)],
    "iceland": [(-22, 64), (-18, 63), (-14, 64), (-15, 66), (-20, 66),
                (-22, 64)],
    "australia": [(113, -22), (114, -30), (115, -35), (120, -34),
                  (124, -33), (129, -32), (132, -32), (135, -35),
                  (138, -35), (140, -38), (145, -38), (150, -37),
                  (153, -32), (153, -27), (150, -22), (146, -19),
                  (142, -15), (142, -11), (137, -12), (135, -15),
                  (132, -12), (130, -13), (126, -14), (122, -17),
                  (118, -20), (113, -22)],
    "new_zealand": [(167, -45), (170, -42), (173, -41), (175, -38),
                    (177, -38), (174, -41), (171, -44), (167, -46),
                    (167, -45)],
    "aleutians": [(168, 51), (180, 51), (180, 53), (168, 53)],
}

# Map dots: story number, lon, lat.
MAP_DOTS = [
    (1, -3.7, 40.4),    # Madrid — Spain election
    (5, 7.4, 46.9),     # Bern — Swiss votes
    (2, 176.8, 51.7),   # Aleutians — Alaska quake
    (3, 39.2, 21.5),    # Jeddah — Houthi strikes
    (4, 96.0, 20.0),    # Myanmar — air strikes
    (6, 11.3, 44.5),    # Bologna — Davis Cup
    (11, 25.0, 35.2),   # Crete — migrants
    (17, -78.5, -1.5),  # Ecuador — elections
    (23, -15.5, 12.0),  # Guinea-Bissau — vote postponed
    (25, -1.0, 7.8),    # Ghana — bank limits
]

# ------------------------------------------------------------------ layout
CX, CY = 512, 454          # dial centre
FACE_R = 152
CARD_R = 264
MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 612, 780, 1016, 918
MAP_LON_MAX = 185.0        # right edge cuts the empty Pacific

TAG_FILL = {"CONFIRMED": TEAL, "REPORTED": GOLD, "CLAIM": RED}


def project(lon, lat):
    x = MAP_X0 + (lon + 180.0) / (MAP_LON_MAX + 180.0) * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (84.0 - lat) / 144.0 * (MAP_Y1 - MAP_Y0)
    return x, y


def card_center(slot):
    ang = math.radians(slot * 15.0 - 90.0)
    return (CX + CARD_R * math.cos(ang), CY + CARD_R * math.sin(ang))


def draw_card(d, card):
    cx, cy = card_center(card["slot"])
    cw, ch = (184, 108) if card["hero"] else (172, 94)
    x0, y0 = int(cx - cw / 2), int(cy - ch / 2)
    x1, y1 = x0 + cw, y0 + ch
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=INK, width=2)
    # scene strip
    sh = 30 if card["hero"] else 24
    sx0, sy0, sx1, sy1 = x0, y0, x1, y0 + sh
    SCENES[card["scene"]](d, sx0, sy0, sx1 - sx0, sy1 - sy0)
    SCENE_BOXES.append((card["scene"], sx0, sy0, sx1, sy1))
    d.line([(sx0, sy1), (sx1, sy1)], fill=BORDER, width=1)
    # top row: true time + source (left), proof tag (right)
    fy = y0 + sh + 5
    tag = card["tag"]
    tf = font(9 if card["hero"] else 8, bold=True)
    tw = text_width(tag, tf) + 10
    tx0 = x1 - 7 - tw
    left = "%s · %s" % (card["time"], card["src"])
    lf = font(10 if card["hero"] else 8, bold=True)
    left = trunc(left, lf, tx0 - 8 - (x0 + 7))
    draw_text(d, (x0 + 7, fy), left, lf, fill=NAVY)
    d.rounded_rectangle([tx0, fy - 1, tx0 + tw, fy + 12], radius=6,
                        fill=TAG_FILL[tag])
    draw_text(d, (tx0 + 5, fy + 1), tag, tf, fill=(255, 255, 255))
    # headline: one line, fixed size, truncated
    hy = y0 + sh + 22
    hf = font(14 if card["hero"] else 11, bold=True)
    head = trunc(card["head"], hf, cw - 14)
    if head.endswith("\u2026"):
        HEAD_TRUNCATED.append(card["head"])
    draw_text(d, (x0 + 7, hy), head, hf)
    # deck: hero 3 lines, others 2, fixed size
    max_lines = 3 if card["hero"] else 2
    df = font(11 if card["hero"] else 10)
    lines = wrap(card["deck"], df, cw - 14, max_lines=max_lines)
    ly = y0 + sh + 40
    for i, ln in enumerate(lines):
        draw_text(d, (x0 + 7, ly + i * 12), ln, df, fill=(60, 60, 60))
    return (x0, y0, x1, y1)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    cards = []

    # ---- masthead
    draw_text(d, (24, 10), "SUNDAY, 29 NOVEMBER 2026", font(38, serif=True))
    draw_text(d, (1000, 14), "ONE DAY ON THE CLOCK", font(13, bold=True),
              fill=RED, anchor="ra")
    draw_text(d, (1000, 32), "v1", font(12, bold=True), fill=MUTED,
              anchor="ra")
    draw_centered(d, 512, 56,
                  "32 DATED, SOURCED STORIES  ·  10 REGIONS  ·  19 FIELDS  ·  "
                  "8 STORIES ON THE CLOCK  ·  CARDS ON 3-HOUR SLOTS",
                  font(12, bold=True), fill=NAVY)
    d.line([(24, 76), (1000, 76)], fill=INK, width=2)

    # ---- numbers strip
    strip_y0, strip_y1 = 82, 120
    cell_w = (1000 - 24) / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = 24 + cell_w * (i + 0.5)
        draw_centered(d, int(cx), strip_y0 + 2, num, font(22, bold=True),
                      fill=RED)
        draw_centered(d, int(cx), strip_y0 + 26, label, font(8, bold=True),
                      fill=MUTED)
        if i:
            d.line([(24 + cell_w * i, strip_y0 + 4),
                    (24 + cell_w * i, strip_y1 - 4)], fill=BORDER, width=1)
    d.line([(24, strip_y1), (1000, strip_y1)], fill=BORDER, width=1)

    # ---- dial face
    d.ellipse([CX - FACE_R, CY - FACE_R, CX + FACE_R, CY + FACE_R],
              fill=(255, 253, 246), outline=NAVY, width=3)
    for h in range(24):
        ang = math.radians(h * 15.0 - 90.0)
        big = h % 3 == 0
        r0 = FACE_R - (12 if big else 7)
        x0 = CX + r0 * math.cos(ang)
        y0 = CY - r0 * math.sin(ang)
        x1 = CX + FACE_R * math.cos(ang)
        y1 = CY - FACE_R * math.sin(ang)
        d.line([(x0, y0), (x1, y1)], fill=NAVY, width=2 if big else 1)
    for h, label in [(0, "00"), (6, "06"), (12, "12"), (18, "18")]:
        ang = math.radians(h * 15.0 - 90.0)
        x = CX + 133 * math.cos(ang)
        y = CY + 133 * math.sin(ang)
        draw_centered(d, int(x), int(y) - 6, label, font(11, bold=True),
                      fill=NAVY)
    # hub: four big numbers, 2x2
    hub = [("7.4", "ALASKA QUAKE"), ("184", "PP+VOX SEATS"),
           ("54.3%", "SWISS YES"), ("70+", "MYANMAR DEAD")]
    for i, (num, label) in enumerate(hub):
        hx = CX - 78 + (i % 2) * 82
        hy = CY - 46 + (i // 2) * 52
        draw_centered(d, hx + 38, hy, num, font(24, bold=True), fill=RED)
        draw_centered(d, hx + 38, hy + 27, label, font(8, bold=True),
                      fill=MUTED)

    # ---- leader lines + cards
    for card in DIAL:
        ang = math.radians(card["slot"] * 15.0 - 90.0)
        fx = CX + (FACE_R + 2) * math.cos(ang)
        fy = CY + (FACE_R + 2) * math.sin(ang)
        ccx, ccy = card_center(card["slot"])
        d.line([(fx, fy), (ccx, ccy)], fill=(150, 145, 130), width=1)
    for card in DIAL:
        cards.append(draw_card(d, card))

    # ---- ALSO ON list
    draw_text(d, (10, 768), "ALSO ON SUNDAY 29 NOVEMBER — 24 MORE",
              font(12, bold=True), fill=NAVY)
    for i, (num, head, src) in enumerate(ALSO):
        col, row = (0, i) if i < 12 else (1, i - 12)
        x = 10 + col * 300
        y = 790 + row * 17
        draw_text(d, (x, y), str(num), font(9, bold=True), fill=RED)
        nx = x + text_width(str(num), font(9, bold=True)) + 5
        tail = " · " + src
        tw = text_width(tail, font(9))
        htext = trunc(head, font(9), 292 - (nx - x) - tw)
        if htext.endswith("\u2026"):
            ALSO_TRUNCATED.append(head)
        draw_text(d, (nx, y), htext, font(9))
        tx = nx + text_width(htext, font(9))
        draw_text(d, (tx, y), tail, font(9), fill=MUTED)

    draw_text(d, (10, 992),
              "■ CONFIRMED = verified by source   ·   ■ REPORTED = as "
              "reported, not independently verified",
              font(9, bold=True), fill=MUTED)

    # ---- map
    draw_text(d, (MAP_X0, 768), "WHERE IT HAPPENED", font(12, bold=True),
              fill=NAVY)
    d.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=(214, 230, 240),
                outline=BORDER, width=1)
    land = (232, 226, 205)
    for name, poly in MAP_POLYS.items():
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=land, outline=(150, 145, 130))
    # dots: number inside the dot, except Bern #5 and Bologna #6, whose
    # dots are 4.5 px apart — their numbers ride in chips with leaders.
    chip_offsets = {5: (12, -24), 6: (14, 12), 2: (-32, -16)}
    chips = []
    for num, lon, lat in MAP_DOTS:
        px, py = project(lon, lat)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        if num in chip_offsets:
            ox, oy = chip_offsets[num]
            cx0, cy0 = int(px + ox), int(py + oy)
            d.line([(px, py), (cx0 + 8, cy0 + 8)], fill=RED, width=1)
            d.rounded_rectangle([cx0, cy0, cx0 + 17, cy0 + 17], radius=4,
                                fill=RED, outline=(255, 255, 255), width=1)
            draw_centered(d, cx0 + 8, cy0 + 2, str(num), font(10, bold=True),
                          fill=(255, 255, 255))
            chips.append((num, cx0, cy0, cx0 + 17, cy0 + 17))
        else:
            draw_centered(d, int(px), int(py) - 5, str(num),
                          font(8, bold=True), fill=(255, 255, 255))

    # ---- DATE CHECK box
    dx0, dy0, dx1, dy1 = MAP_X0, 926, 1016, 1004
    d.rectangle([dx0, dy0, dx1, dy1], fill=(255, 255, 255), outline=RED,
                width=1)
    draw_text(d, (dx0 + 8, dy0 + 6), "DATE CHECK — LEFT OUT ON PURPOSE",
              font(10, bold=True), fill=RED)
    dc = [
        "OLDER: LA quake · Taiwan vote · Iran rial · DWP hack",
        "tankers mined · Argentina PASO · inmate escape (Sat)",
        "Mike Love died Sat evening (first reported Sun — in)",
        "NOT YET: Duterte trial · Kim China visit · Estonia border",
        "Sánchez resigns as party leader · Poland jets · Swiss arrests",
    ]
    for i, ln in enumerate(dc):
        draw_text(d, (dx0 + 8, dy0 + 22 + i * 11), ln, font(9),
                  fill=(60, 60, 60))

    # ---- markets line + footer, one row at the very bottom
    draw_text(d, (10, 1010),
              "MARKETS — FRI 27 NOV (SUN: CLOSED): S&P 7,297 +5.6% wk · "
              "Dow 50,775 · Nasdaq 24,130 · FTSE 10,699 · Gold $3,652 · "
              "Brent $95.44 · BTC $59,294",
              font(9), fill=MUTED)
    draw_text(d, (1016, 1010),
              "Scenes are drawn illustrations, not photographs.",
              font(8), fill=MUTED, anchor="ra")

    out = os.path.join(HERE, "news.png")
    img.save(out)
    audit = {
        "size": [W, H],
        "cards": [{"slot": c["slot"], "box": list(b)}
                  for c, b in zip(DIAL, cards)],
        "scenes": [{"name": n, "box": list(b)} for n, b in
                   [(s[0], s[1:]) for s in SCENE_BOXES]],
        "textboxes": [[int(a), int(b), int(c), int(e), t]
                      for a, b, c, e, t in TEXTBOXES],
        "map_box": [MAP_X0, MAP_Y0, MAP_X1, MAP_Y1],
        "map_polys": {k: [[float(a), float(b)] for a, b in v]
                      for k, v in MAP_POLYS.items()},
        "map_dots": [[n, float(a), float(b)] for n, a, b in MAP_DOTS],
        "chips": [[n, a, b, c, e] for n, a, b, c, e in chips],
        "head_truncated": HEAD_TRUNCATED,
        "also_truncated": ALSO_TRUNCATED,
    }
    with open(os.path.join(HERE, "news-audit.json"), "w") as f:
        json.dump(audit, f, indent=1)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
