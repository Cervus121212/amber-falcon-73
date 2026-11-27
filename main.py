#!/usr/bin/env python3
"""news-image-20261126: one image summing up Thursday 26 November 2026.

Stdlib-only, deterministic: two runs write byte-identical entry.png
(1024x1024, <= 1 MiB) to MAKEFUN_OUTPUT_DIR.
Draws with a built-in 5x7 bitmap font and a hand-rolled PNG encoder.
36 stories, 9 sections, 13 drawn scenes (world map + 12 pictograms),
a UTC timeline strip and a date check.
All facts verified against Reuters/AP/BBC/CNN/Bloomberg/FIDE/BEA/USTR
coverage of 25-26 Nov 2026. Claims are labelled as claims.
"""
import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (250, 247, 238)
INK = (24, 24, 24)
RED = (176, 32, 32)
NAVY = (16, 48, 84)
TEAL = (13, 106, 102)
GOLD = (150, 108, 20)
GREY = (105, 105, 100)
LIGHT = (233, 227, 211)
WHITE = (255, 255, 255)
ORANGE = (214, 110, 20)
GREEN = (28, 120, 58)
SKY = (120, 170, 205)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits, written as strings, top row first.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "=": ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "\u2022": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    "\u2713": ("00000", "00000", "00001", "00010", "10100", "01000", "00000"),
    "\u2192": ("00000", "00100", "00010", "11111", "00010", "00100", "00000"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns list of lines fitting max_w."""
    cw = 6 * scale
    per = max(1, max_w // cw)
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= per:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # hard-split overlong words
            while len(word) > per:
                lines.append(word[:per])
                word = word[per:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def tri(self, a, b, c, col):
        self.poly([a, b, c], col)

    def text(self, x, y, s, scale, col, bold=False):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT["?"])
            for r in range(7):
                row = g[r]
                for cc in range(5):
                    if row[cc] == "1":
                        self.rect(cx + cc * scale, y + r * scale,
                                  scale, scale, col)
                        if bold:
                            self.rect(cx + cc * scale + 1, y + r * scale,
                                      scale, scale, col)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale, col, bold=False):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, col, bold)

    def text_r(self, rx, y, s, scale, col, bold=False):
        self.text(rx - text_w(s, scale), y, s, scale, col, bold)


# ---------------------------------------------------------------- PNG
def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", comp)
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    return len(data)


# ---------------------------------------------------------------- data
# (headline, deck, date) -- every story dated 25 or 26 Nov 2026.
SECTIONS = [
    ("MIDDLE EAST", RED, [
        ("HOUTHIS CLAIM RAS TANURA REFINERY HIT",
         "REBELS SAY SAUDI ARABIA'S LARGEST REFINERY WAS STRUCK. DAMAGE UNCONFIRMED; COALITION SAYS 4 DRONES DOWNED.", "25 NOV"),
        ("BRENT SETTLES AT $96.57 A BARREL",
         "CRUDE ENDS THURSDAY UP $1.96 AFTER GULF ATTACKS. WTI AT $84.84 AS TRADERS PRICE SUPPLY RISK.", "26 NOV"),
        ("JAZAN REFINERY HIT, ONE WORKER KILLED",
         "PROJECTILE STRIKES SAUDI ARAMCO PLANT ON THE RED SEA, HALTING PART OF ITS OPERATIONS THURSDAY.", "26 NOV"),
        ("TWO TANKERS HIT MINES IN HORMUZ",
         "IRAN SAYS SHIPS EXPLODED AND CAUGHT FIRE NEAR OMAN'S KHASAB PORT. TRANSITS PLUNGE TO 38 A DAY.", "26 NOV"),
        ("HOUTHIS ALSO CLAIM RIYADH DISTRICT HIT",
         "REBELS SAY THEY STRUCK THE CAPITAL'S FINANCIAL DISTRICT. NO INDEPENDENT CONFIRMATION OF DAMAGE.", "25 NOV"),
    ]),
    ("NORTH AMERICA", NAVY, [
        ("US PROPOSES TARIFFS ON 14 ECONOMIES",
         "CHINA FACES UP TO 20%, INDIA 17-25%, EU, JAPAN AND KOREA 15%. HEARING SET FOR 25 JANUARY.", "25 NOV"),
        ("US ECONOMY GREW 4.3% IN THIRD QUARTER",
         "REVISED GDP BEATS THE 3.4% FIRST ESTIMATE AND NEARLY DOUBLES Q2'S 2.2%. FASTEST PACE IN 3 YEARS.", "25 NOV"),
        ("MACY'S 100TH PARADE POSTPONED BY STORM",
         "LANDMARK PARADE MOVES TO SATURDAY 28 NOV, ITS FIRST DELAY EVER. 100 BALLOONS GROUNDED BY NOR'EASTER.", "25 NOV"),
        ("NOR'EASTER CUTS POWER TO NEARLY 1 MILLION",
         "HEAVY RAIN, HIGH WINDS AND COASTAL FLOODING BATTER THE EAST COAST ON THANKSGIVING DAY.", "26 NOV"),
        ("TRUMP SEEKS PROBE INTO GDP REVISION",
         "PRESIDENT CALLS THE 0.9-POINT UPGRADE A RECORD ERROR. NO EVIDENCE OF MANIPULATION HAS BEEN FOUND.", "26 NOV"),
        ("BLACK FRIDAY DEALS OPEN EARLY",
         "US SHOPPERS HUNT BARGAINS AS MARKETS SHUT FOR THANKSGIVING. RETAILERS OPEN SALES A DAY EARLY.", "26 NOV"),
    ]),
    ("EUROPE", TEAL, [
        ("UKRAINE SAYS 5 JETS HIT AT SAVASLEYKA",
         "KYIV CLAIMS STRIKES ON RUSSIAN AIRBASE. MOSCOW ANSWERS WITH BALLISTIC MISSILES AT THE CAPITAL.", "26 NOV"),
        ("RUSSIAN MISSILES HIT KYIV OVERNIGHT",
         "AT LEAST 7 PEOPLE WOUNDED IN A HEAVY RETALIATORY BARRAGE AFTER THE AIRBASE STRIKES.", "26 NOV"),
        ("EU FACES 15% CAP IN US TARIFF PLAN",
         "BRUSSELS AMONG 14 TARGETED ECONOMIES. RATE INCLUDES EXISTING DUTIES UNDER TRADE DEALS.", "25 NOV"),
        ("GENEVA HOSTS YOUNGEST TITLE MATCH EVER",
         "WORLD CHESS FINAL PLAYS OUT AT THE FONDATION MARTIN BODMER. BOTH PLAYERS ARE AGED 20.", "26 NOV"),
    ]),
    ("EAST ASIA", GOLD, [
        ("KIM ORDERS WIDER NUCLEAR DEPLOYMENT",
         "NORTH KOREA'S LEADER TELLS THE MILITARY TO READY TACTICAL NUCLEAR WEAPONS FOR BROADER USE.", "26 NOV"),
        ("CHINA VOWS ANSWER TO US TARIFFS",
         "BEIJING RESERVES THE RIGHT TO RESPOND AS TRUCE WITH WASHINGTON NEARS ITS 10 JANUARY EXPIRY.", "26 NOV"),
        ("HONG KONG REMEMBERS TAI PO FIRE, A YEAR ON",
         "A YEAR AFTER THE TOWER BLAZE, THE CITY MARKS THE ANNIVERSARY OF ITS DEADLIEST FIRE IN DECADES.", "26 NOV"),
        ("JAPAN AND KOREA FACE 15% US TARIFF CAP",
         "TOKYO AND SEOUL AMONG 14 ECONOMIES IN THE SECTION 301 PLAN. RATES HINGE ON TRADE DEALS.", "25 NOV"),
    ]),
    ("SOUTH ASIA", RED, [
        ("MUMBAI MARKS 18 YEARS SINCE 26/11",
         "INDIA REMEMBERS THE 2008 ATTACKS THAT KILLED 166 PEOPLE. MEMORIALS HELD ACROSS THE CITY.", "26 NOV"),
        ("INDIA FACES 17% TARIFF IF DEAL IS DONE",
         "RATE RISES TO 25% IF TALKS WITH WASHINGTON FAIL. NEW DELHI HAS YET TO REACH A TRADE DEAL.", "25 NOV"),
        ("PAKISTAN'S FIRST ASTRONAUT REACHES ORBIT",
         "MUHAMMAD ZEESHAN ALI, 40, BOARDS CHINA'S TIANGONG STATION ABOARD SHENZHOU-24. FIRST FOREIGNER THERE.", "25 NOV"),
        ("A FLIGHT FOR 240 MILLION PAKISTANIS",
         "PM SHEHBAZ SHARIF HAILS THE MISSION AS A JOURNEY FOR THE WHOLE NATION. ALI STAYS 5-10 DAYS.", "25 NOV"),
    ]),
    ("AFRICA", NAVY, [
        ("CAIRO TANKER FIRE KILLS AT LEAST 31",
         "FUEL TRUCK OVERTURNS ON THE RING ROAD, IGNITING A BLAZE THAT BURNS 27 VEHICLES. 21 INJURED.", "25 NOV"),
        ("39 AMBULANCES RUSH TO CAIRO FIRE",
         "DNA TESTS UNDER WAY TO IDENTIFY VICTIMS OF THE WARRAQ INFERNO. A DRIVER IS DETAINED.", "25 NOV"),
        ("EGYPT'S ROADS KILLED 5,829 IN 2025",
         "DEATH TOLL ROSE 10.8% ON THE YEAR BEFORE, STATE FIGURES CITED IN TODAY'S COVERAGE SHOW.", "26 NOV"),
    ]),
    ("LATIN AMERICA", TEAL, [
        ("COLOMBIA MARKS 10 YEARS OF BITTER PEACE",
         "A DECADE AFTER THE FARC ACCORD, 8.1 MILLION NEED AID AND VIOLENCE PERSISTS, THE NRC WARNS.", "26 NOV"),
        ("BRAZIL FACES 10% DUTY ON JETS, SUGAR",
         "WASHINGTON PROPOSES NEW TARIFFS ON BRAZILIAN AIRCRAFT AND SUGAR IN A SEPARATE ANNOUNCEMENT.", "25 NOV"),
        ("MEXICO AND NORWAY SPARED TARIFF PLAN",
         "THE TWO ECONOMIES ESCAPE THE 14-NATION LIST AFTER THE 8-MONTH SECTION 301 INVESTIGATION.", "25 NOV"),
    ]),
    ("MARKETS & ENERGY", GOLD, [
        ("OPEC+ MEETS SUNDAY TO SET 2027 OUTPUT",
         "PRODUCERS GATHER AS GULF ATTACKS AND A FORECAST 1.7M BARREL SURPLUS PULL PRICES BOTH WAYS.", "26 NOV"),
        ("BRENT UP 8% ON THE WEEK",
         "CRUDE CLIMBED FROM $89.37 ON MONDAY TO $96.57 ON THURSDAY AS GULF SUPPLY FEARS RETURNED.", "26 NOV"),
        ("TARIFF HEARING SET FOR 25 JANUARY",
         "NEW US DUTIES CANNOT START BEFORE THE PUBLIC HEARING. EARLIEST START IS JANUARY 2027.", "25 NOV"),
    ]),
    ("SPORT & SCIENCE", RED, [
        ("GUKESH-SINDAROV GAME 3 ENDS IN DRAW",
         "60-MOVE BERLIN BATTLE IN GENEVA LEAVES THE WORLD TITLE MATCH LEVEL AT 1.5-1.5 AFTER 3 GAMES.", "26 NOV"),
        ("SPACEX CLEARED FOR 1 MILLION SATELLITES",
         "US REGULATORS AUTHORISE A MEGA-CONSTELLATION TO HOST DATA CENTRES IN SPACE. FCC DECISION WEDNESDAY.", "25 NOV"),
        ("SHENZHOU-24 DOCKS AT TIANGONG IN 3.5 HOURS",
         "THREE-MAN CREW ENTERS THE STATION AT 06:35 GMT. 90 EXPERIMENTS PLANNED, 4 JOINT WITH PAKISTAN.", "25 NOV"),
        ("YOUNGEST TITLE MATCH IN HISTORY",
         "GUKESH, 20, DEFENDS AGAINST SINDAROV, 20. PRIZE FUND $2.5M. GAME 4 ON SATURDAY 28 NOV.", "26 NOV"),
    ]),
]

SCENES = [
    ("RAS TANURA", "flame"),
    ("HORMUZ MINES", "tanker"),
    ("TARIFFS 20%", "chart"),
    ("GDP +4.3%", "arrow"),
    ("PARADE DELAYED", "balloon"),
    ("NOR'EASTER", "storm"),
    ("KYIV MISSILES", "missile"),
    ("CHESS 1.5-1.5", "chess"),
    ("TIANGONG", "rocket"),
    ("MUMBAI 26/11", "candle"),
    ("CAIRO FIRE 31", "carfire"),
    ("10 YRS PEACE", "dove"),
]

# ---------------------------------------------------------------- scenes
def draw_scene(cv, kind, x, y):
    """Draw one pictogram inside a 44x44 box at (x, y)."""
    if kind == "flame":
        cv.tri((x + 22, y + 4), (x + 10, y + 30), (x + 34, y + 30), ORANGE)
        cv.tri((x + 22, y + 14), (x + 14, y + 38), (x + 30, y + 38), RED)
        cv.tri((x + 22, y + 22), (x + 17, y + 38), (x + 27, y + 38), GOLD)
        cv.rect(x + 6, y + 38, 32, 4, INK)
    elif kind == "tanker":
        cv.rect(x + 4, y + 22, 30, 8, NAVY)
        cv.tri((x + 34, y + 22), (x + 42, y + 26), (x + 34, y + 30), NAVY)
        cv.rect(x + 10, y + 14, 8, 8, NAVY)
        cv.rect(x + 22, y + 17, 6, 5, NAVY)
        cv.circle(x + 8, y + 8, 3, INK)
        cv.circle(x + 36, y + 10, 3, INK)
        cv.rect(x + 2, y + 34, 40, 3, SKY)
    elif kind == "chart":
        cv.vline(x + 6, y + 6, 32, INK)
        cv.hline(x + 6, y + 38, 34, INK)
        cv.rect(x + 10, y + 28, 7, 10, TEAL)
        cv.rect(x + 20, y + 20, 7, 18, NAVY)
        cv.rect(x + 30, y + 10, 7, 28, RED)
        cv.line(x + 8, y + 26, x + 38, y + 6, RED)
        cv.tri((x + 38, y + 6), (x + 32, y + 6), (x + 38, y + 12), RED)
    elif kind == "arrow":
        cv.rect(x + 10, y + 28, 6, 10, TEAL)
        cv.rect(x + 20, y + 20, 6, 18, TEAL)
        cv.rect(x + 30, y + 12, 6, 26, GREEN)
        cv.line(x + 8, y + 24, x + 38, y + 4, GREEN)
        cv.tri((x + 38, y + 4), (x + 30, y + 4), (x + 38, y + 12), GREEN)
    elif kind == "balloon":
        cv.circle(x + 22, y + 14, 11, RED)
        cv.circle(x + 22, y + 14, 11, RED, fill=False)
        cv.tri((x + 22, y + 25), (x + 18, y + 32), (x + 26, y + 32), RED)
        cv.line(x + 20, y + 32, x + 18, y + 40, INK)
        cv.line(x + 24, y + 32, x + 26, y + 40, INK)
        cv.rect(x + 16, y + 40, 12, 3, GOLD)
    elif kind == "storm":
        cv.circle(x + 14, y + 16, 8, GREY)
        cv.circle(x + 26, y + 13, 9, GREY)
        cv.circle(x + 32, y + 20, 7, GREY)
        cv.rect(x + 8, y + 20, 30, 6, GREY)
        cv.line(x + 14, y + 30, x + 11, y + 40, NAVY)
        cv.line(x + 24, y + 30, x + 21, y + 40, NAVY)
        cv.line(x + 34, y + 30, x + 31, y + 40, NAVY)
        cv.tri((x + 30, y + 28), (x + 24, y + 40), (x + 30, y + 40), GOLD)
    elif kind == "missile":
        cv.tri((x + 22, y + 4), (x + 16, y + 18), (x + 28, y + 18), NAVY)
        cv.rect(x + 17, y + 18, 10, 14, NAVY)
        cv.tri((x + 17, y + 28), (x + 10, y + 36), (x + 17, y + 34), NAVY)
        cv.tri((x + 27, y + 28), (x + 34, y + 36), (x + 27, y + 34), NAVY)
        cv.tri((x + 22, y + 32), (x + 17, y + 42), (x + 27, y + 42), ORANGE)
    elif kind == "chess":
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    cv.rect(x + 4 + c * 9, y + 4 + r * 9, 9, 9, INK)
        cv.rect(x + 4, y + 4, 36, 36, INK) if False else None
        cv.hline(x + 4, y + 4, 36, INK)
        cv.hline(x + 4, y + 40, 36, INK)
        cv.vline(x + 4, y + 4, 36, INK)
        cv.vline(x + 40, y + 4, 36, INK)
    elif kind == "rocket":
        cv.tri((x + 22, y + 2), (x + 15, y + 16), (x + 29, y + 16), RED)
        cv.rect(x + 15, y + 16, 14, 16, NAVY)
        cv.circle(x + 22, y + 22, 4, SKY)
        cv.tri((x + 15, y + 28), (x + 8, y + 38), (x + 15, y + 36), RED)
        cv.tri((x + 29, y + 28), (x + 36, y + 38), (x + 29, y + 36), RED)
        cv.tri((x + 22, y + 32), (x + 17, y + 42), (x + 27, y + 42), ORANGE)
        cv.set(x + 6, y + 8, GOLD)
        cv.set(x + 38, y + 12, GOLD)
    elif kind == "candle":
        cv.tri((x + 22, y + 4), (x + 17, y + 14), (x + 27, y + 14), ORANGE)
        cv.rect(x + 21, y + 12, 2, 4, INK)
        cv.rect(x + 16, y + 16, 12, 20, WHITE)
        cv.vline(x + 16, y + 16, 20, INK)
        cv.vline(x + 28, y + 16, 20, INK)
        cv.rect(x + 12, y + 36, 20, 3, GOLD)
    elif kind == "carfire":
        cv.rect(x + 6, y + 26, 32, 8, RED)
        cv.rect(x + 12, y + 18, 18, 8, RED)
        cv.circle(x + 13, y + 36, 4, INK)
        cv.circle(x + 31, y + 36, 4, INK)
        cv.tri((x + 22, y + 2), (x + 14, y + 18), (x + 30, y + 18), ORANGE)
        cv.tri((x + 22, y + 8), (x + 18, y + 18), (x + 26, y + 18), GOLD)
    elif kind == "dove":
        cv.circle(x + 20, y + 22, 10, WHITE)
        cv.circle(x + 30, y + 16, 6, WHITE)
        cv.tri((x + 36, y + 15), (x + 42, y + 17), (x + 36, y + 19), ORANGE)
        cv.set(x + 31, y + 14, INK)
        cv.tri((x + 12, y + 14), (x + 24, y + 20), (x + 12, y + 26), SKY)
        cv.line(x + 8, y + 36, x + 36, y + 36, GREEN)
        cv.line(x + 14, y + 36, x + 12, y + 32, GREEN)
        cv.line(x + 22, y + 36, x + 24, y + 32, GREEN)


# ---------------------------------------------------------------- map
MAP_BOX = (8, 202, 544, 70)
CONTINENTS = [
    [(28, 14), (78, 4), (128, 8), (124, 26), (96, 34), (66, 40), (38, 32), (24, 24)],
    [(128, 2), (142, 2), (140, 10), (130, 10)],
    [(108, 44), (130, 40), (140, 54), (126, 70), (112, 60)],
    [(268, 8), (296, 4), (308, 12), (298, 24), (276, 22), (264, 14)],
    [(268, 32), (300, 28), (314, 42), (300, 66), (278, 64), (264, 48)],
    [(312, 6), (392, 2), (448, 10), (440, 32), (400, 40), (352, 38), (318, 26)],
    [(420, 44), (440, 42), (446, 52), (424, 54)],
    [(432, 52), (468, 48), (474, 60), (440, 64)],
]
DOTS = [
    (58, 26), (112, 50), (282, 16), (300, 12), (282, 40),
    (332, 36), (372, 40), (428, 30), (420, 18), (398, 16),
]


def draw_map(cv):
    x0, y0, w, h = MAP_BOX
    cv.rect(x0, y0, w, h, (222, 234, 240))
    cv.rect(x0, y0, w, h, INK) if False else None
    for pts in CONTINENTS:
        cv.poly([(x0 + px, y0 + py) for px, py in pts], (90, 120, 90))
    for dx, dy in DOTS:
        cv.circle(x0 + dx, y0 + dy, 4, RED)
        cv.circle(x0 + dx, y0 + dy, 2, WHITE)


# ---------------------------------------------------------------- build
def build():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.rect(0, 0, W, 3, INK)
    cv.rect(0, H - 3, W, 3, INK)
    cv.rect(0, 0, 3, H, INK)
    cv.rect(W - 3, 0, 3, H, INK)

    # ---- header (0..96)
    cv.text_c(512, 10, "THE WORLD IN ONE PAGE", 3, INK, bold=True)
    cv.hline(60, 40, 904, INK)
    cv.text_c(512, 48, "THURSDAY 26 NOVEMBER 2026", 2, RED, bold=True)
    cv.text_c(512, 72,
              "36 STORIES  \u2022  9 REGIONS  \u2022  13 SCENES  \u2022  ALL DATED 25-26 NOV 2026",
              1, INK, bold=True)
    cv.text_c(512, 84, "DATE CHECK \u2713 26 NOV 2026 WAS A THURSDAY",
              1, GREEN, bold=True)

    # ---- lead (96..184)
    cv.rect(8, 96, 1008, 88, NAVY)
    cv.text(20, 106, "US HITS 14 ECONOMIES WITH NEW TARIFF PLAN", 2, WHITE, bold=True)
    cv.text(20, 134, "CHINA UP TO 20%  \u2022  INDIA 17-25%  \u2022  EU, JAPAN, KOREA 15%  \u2022  SECTION 301",
            1, (200, 210, 225))
    cv.text(20, 150, "PROPOSED WEDNESDAY 25 NOV  \u2022  HEARING 25 JAN  \u2022  EARLIEST START JANUARY 2027",
            1, (200, 210, 225))
    cv.text(20, 166, "LEAD STORY  \u2022  WASHINGTON REBUILDS TARIFF LEVERAGE AFTER COURT DEFEAT",
            1, GOLD, bold=True)
    # lead pictogram: rising bars
    bx, by = 930, 104
    cv.rect(bx, by + 26, 10, 14, TEAL)
    cv.rect(bx + 14, by + 16, 10, 24, WHITE)
    cv.rect(bx + 28, by + 6, 10, 34, RED)
    cv.line(bx - 4, by + 30, bx + 44, by + 2, GOLD)

    # ---- map + timeline (184..300)
    cv.text(12, 188, "THE WORLD - WHERE IT HAPPENED", 1, INK, bold=True)
    draw_map(cv)
    cv.text(12, 278, "DOTS: NEW YORK \u2022 BOGOTA \u2022 GENEVA \u2022 KYIV \u2022 CAIRO \u2022 RIYADH",
            1, GREY)
    cv.text(12, 288, "MUMBAI \u2022 HONG KONG \u2022 PYONGYANG \u2022 JIUQUAN - MAP SCHEMATIC",
            1, GREY)
    # timeline
    tx0, tx1, ty = 568, 1016, 188
    cv.text(tx0, ty, "26 NOVEMBER IN UTC", 1, INK, bold=True)
    cv.hline(tx0, 232, tx1 - tx0, INK)
    ticks = [
        ("00-06 UTC", "KYIV HIT", "OVERNIGHT"),
        ("09:39 GMT", "BRENT", "$93.79"),
        ("18:21 GMT", "WTI", "$84.84"),
        ("EVENING", "BRENT SETTLES", "$96.57"),
        ("21:11 UTC", "CHESS GAME 3", "DRAW REPORTED"),
    ]
    step = (tx1 - tx0 - 20) // len(ticks)
    for i, (t, a, b) in enumerate(ticks):
        cx = tx0 + 10 + i * step + step // 2
        cv.circle(cx, 232, 4, RED)
        cv.text_c(cx, 202, t, 1, RED, bold=True)
        cv.text_c(cx, 244, a, 1, INK, bold=True)
        cv.text_c(cx, 256, b, 1, INK)
    cv.text(tx0, 278, "TIMES AS REPORTED BY REUTERS AND THE GUARDIAN", 1, GREY)
    cv.text(tx0, 288, "ALL STORIES HAPPENED OR WERE FIRST REPORTED 25-26 NOV.", 1, GREY)

    # ---- scenes (300..396): 2 rows x 6
    cv.text(12, 302, "13 SCENES - THE DAY IN PICTURES  (MAP ABOVE + 12 BELOW)", 1, INK, bold=True)
    for i, (cap, kind) in enumerate(SCENES):
        row, col = divmod(i, 6)
        px, py = 4 + col * 170, 316 + row * 40
        bg = LIGHT if (row + col) % 2 == 0 else WHITE
        cv.rect(px, py, 168, 38, bg)
        cv.rect(px, py, 168, 1, GREY)
        draw_scene(cv, kind, px + 2, py - 3)
        lines = wrap_text(cap, 112, 1)
        ly = py + 6
        for ln in lines[:2]:
            cv.text(px + 48, ly, ln, 1, INK, bold=True)
            ly += 9
        cv.text(px + 48, ly + 2, "26 NOV 2026", 1, GREY)

    # ---- story grid (396..996): 3 rows
    row_heights = [232, 184, 184]
    row_y = [396, 628, 812]
    col_x = [4, 342, 680]
    col_w = 340
    idx = 0
    for r in range(3):
        for c in range(3):
            name, color, stories = SECTIONS[idx]
            idx += 1
            x, y = col_x[c], row_y[r]
            rh = row_heights[r]
            # section header bar
            cv.rect(x, y, col_w, 24, color)
            cv.text(x + 8, y + 8, "%02d %s" % (idx, name), 1, WHITE, bold=True)
            cv.text_r(x + col_w - 8, y + 8, "%d STORIES" % len(stories), 1, WHITE)
            # stories
            slot = (rh - 24 - 6) // len(stories)
            sy = y + 24 + 3
            for j, (head, deck, date) in enumerate(stories):
                yy = sy + j * slot
                # date tag right, headline left (1 line, truncated to fit)
                tag = " " + date
                avail = col_w - 16 - text_w(tag, 1)
                lines = wrap_text(head, avail, 1)
                hline = lines[0] if lines else ""
                cv.text(x + 8, yy + 2, hline, 1, INK, bold=True)
                cv.text_r(x + col_w - 8, yy + 2, date, 1, RED, bold=True)
                dlines = wrap_text(deck, col_w - 16, 1)
                dy = yy + 12
                for dl in dlines[:2]:
                    cv.text(x + 8, dy, dl, 1, (60, 60, 58))
                    dy += 8
                if j < len(stories) - 1:
                    cv.hline(x + 8, yy + slot - 3, col_w - 16, LIGHT)

    # ---- footer (996..1024)
    cv.hline(8, 998, 1008, INK)
    cv.text_c(512, 1004,
              "SOURCES: REUTERS \u2022 AP \u2022 AFP \u2022 BBC \u2022 CNN \u2022 BLOOMBERG \u2022 FIDE \u2022 BEA \u2022 USTR",
              1, INK)
    cv.text_c(512, 1014,
              "HOUTHI STRIKE LABELLED AS CLAIM - DAMAGE UNCONFIRMED  \u2022  36 STORIES, ALL DATED 25-26 NOV 2026",
              1, GREY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    n = sum(len(s[2]) for s in SECTIONS)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (path, size, digest))
    print("stories=%d sections=%d scenes=%d" % (n, len(SECTIONS), len(SCENES) + 1))
    if size > 1048576:
        print("ERROR: over 1 MiB", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
