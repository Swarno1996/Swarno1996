"""The cover chart of Swarnadeep's atlas: every project as a territory on one night chart.

Drawn with inkkit (the same hand-ink kit as Design Atlas, Atlas Mapper and GTM-Atlas),
recoloured for night: midnight paper, gold ink, purple routes.
Run: python3 cover_map.py && rsvg-convert -w 2400 cover-map.svg | convert - -quality 88 ../cover-map.jpg
"""
import math
from inkkit import Rand, blob, grow, stroke, jitter_line, dashed, text, curved_text, path_d, fmt, svg, rect_pts

W, H = 2400, 1350
NIGHT, LAND, DEEP = "#111a33", "#1c2650", "#0a1024"
GOLD, PALE, PURPLE = "#d6b25e", "#e9dcb4", "#9b7be8"
out = []


def night_paper(seed=23):
    r = Rand(seed)
    dust = "".join('<circle cx="%s" cy="%s" r="%s" fill="%s" fill-opacity="%s"/>'
                   % (fmt(r.uni(0, W)), fmt(r.uni(0, H)), fmt(r.uni(0.6, 1.6)), GOLD, fmt(r.uni(0.05, 0.25)))
                   for _ in range(260))
    laid = "".join('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-opacity="0.035"/>' % (y, W, y, PALE)
                   for y in range(0, H, 7))
    return f"""
<defs>
  <filter id="fibre"><feTurbulence type="fractalNoise" baseFrequency="0.9 0.35" numOctaves="3" seed="{seed}"/>
    <feColorMatrix type="matrix" values="0 0 0 0 0.85  0 0 0 0 0.75  0 0 0 0 0.5  0 0 0 0.32 -0.1"/></filter>
  <filter id="soft"><feGaussianBlur stdDeviation="40"/></filter>
  <radialGradient id="edge" cx="50%" cy="50%" r="72%">
    <stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.45"/></radialGradient>
</defs>
<rect width="{W}" height="{H}" fill="{NIGHT}"/>{laid}
<rect width="{W}" height="{H}" filter="url(#fibre)" opacity="0.5"/>{dust}"""


def frame(m=34):
    o = [stroke(jitter_line(rect_pts(m, m, W - 2 * m, H - 2 * m), 0.8, "fa"), 3.2, "fa", color=GOLD, taper=0)]
    i = m + 14
    o.append(stroke(jitter_line(rect_pts(i, i, W - 2 * i, H - 2 * i), 0.6, "fb"), 1.4, "fb", color=GOLD, taper=0))
    step, k, x = 46, 0, m
    while x + step <= W - m:
        if k % 2 == 0:
            for yy in (m + 3, H - m - 11):
                o.append('<rect x="%s" y="%s" width="%d" height="8" fill="%s" fill-opacity="0.8"/>' % (fmt(x), fmt(yy), step, GOLD))
        x += step; k += 1
    k, y = 0, m
    while y + step <= H - m:
        if k % 2 == 0:
            for xx in (m + 3, W - m - 11):
                o.append('<rect x="%s" y="%s" width="8" height="%d" fill="%s" fill-opacity="0.8"/>' % (fmt(xx), fmt(y), step, GOLD))
        y += step; k += 1
    return "\n".join(o)


def land(name, cx, cy, rx, ry, rough=0.2, surveyed=True, harm=8):
    pts = blob(cx, cy, rx, ry, name, rough=rough, harm=harm)
    if surveyed:
        for i, d in enumerate((9, 19, 31, 46)):
            out.append(stroke(grow(pts, cx, cy, d), 1.0 - i * 0.12, name + "wl%d" % i, color=GOLD, taper=0,
                              pressure=0.5, opacity=0.42 - i * 0.09, closed=True))
        out.append('<path d="%s" fill="%s"/>' % (path_d(pts, True), LAND))
        rr = Rand(name + "st")
        for _ in range(int(rx * ry / 150)):
            t = rr.uni(-0.2, 1.9); k = rr.uni(0.78, 0.97)
            x, y = pts[int(((t % (2 * math.pi)) / (2 * math.pi)) * len(pts)) % len(pts)]
            out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" fill-opacity="0.5"/>'
                       % (fmt(cx + (x - cx) * k), fmt(cy + (y - cy) * k), fmt(rr.uni(0.7, 1.5)), GOLD))
        out.append(stroke(pts, 2.6, name + "c", color=GOLD, taper=0, pressure=0.45, closed=True))
    else:  # unsurveyed: a dotted guess at a coast
        for run in dashed(pts + [pts[0]], 9, 11):
            out.append(stroke(run, 2.0, name + str(run[0]), color=GOLD, taper=0.4, pressure=0.3, opacity=0.8))
    return pts


def label(x, y, title, sub=None, size=38, color=PALE, sub_size=22):
    out.append(text(x, y, title.upper(), "sc", size, color, "middle", spacing=size * 0.2))
    if sub:
        out.append(text(x, y + sub_size + 10, sub, "italic", sub_size, GOLD, "middle", opacity=0.95))


def hills(cx, cy, n, spread, seed):
    rr = Rand(seed)
    for i in range(n):
        x = cx + rr.uni(-spread, spread); y = cy + rr.uni(-spread * 0.3, spread * 0.3); s = rr.uni(12, 22)
        peak = [(x - s, y + s * 0.3), (x - s * 0.1, y - s * 0.6), (x + s, y + s * 0.3)]
        out.append(stroke(jitter_line(peak, 0.7, seed + str(i), 4), 1.8, seed + str(i), color=GOLD, taper=0.3))


def smooth(pts, n=16):
    res, P = [], [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n; t2, t3 = t * t, t * t * t
            res.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    res.append(pts[-1])
    return res


def route(pts, seed, on=22, off=14, width=3.4):
    line = jitter_line(smooth(pts), 1.4, seed, 5)
    for i, run in enumerate(dashed(line, on, off)):
        out.append(stroke(run, width, seed + str(i), color=PURPLE, taper=0.35, pressure=0.3))
    return line


def ship(x, y, ang, seed):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    P = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    hull = [P(-18, 0), P(-12, 7), P(12, 7), P(19, 0)]
    out.append(stroke(hull, 2.6, seed + "h", color=PALE, taper=0))
    out.append(stroke([P(0, 6), P(0, -22)], 1.8, seed + "m", color=PALE, taper=0))
    out.append('<path d="%s" fill="%s" fill-opacity="0.9"/>' % (path_d([P(2, -20), P(16, -6), P(2, -4)], True), PURPLE))


def lighthouse(x, y):
    out.append(stroke([(x - 9, y), (x - 5, y - 40), (x + 5, y - 40), (x + 9, y)], 2.4, "lh", color=PALE, taper=0))
    out.append('<circle cx="%s" cy="%s" r="5" fill="%s"/>' % (fmt(x), fmt(y - 46), GOLD))
    for k, ang in enumerate((-20, -5, 10, 160, 175, 190)):
        a = math.radians(ang)
        out.append(stroke([(x + 12 * math.cos(a), y - 46 + 12 * math.sin(a)), (x + 70 * math.cos(a), y - 46 + 70 * math.sin(a))],
                          1.3, "ray%d" % k, color=GOLD, taper=0.5, opacity=0.6))


def tower(x, y, eye=True):
    out.append(stroke([(x - 8, y), (x - 6, y - 32), (x + 6, y - 32), (x + 8, y)], 2.2, "tw%d" % x, color=PALE, taper=0))
    if eye:
        out.append(stroke([(x - 12, y - 42), (x, y - 49), (x + 12, y - 42), (x, y - 35), (x - 12, y - 42)], 1.6, "eye", color=GOLD, taper=0))
        out.append('<circle cx="%s" cy="%s" r="3" fill="%s"/>' % (fmt(x), fmt(y - 42), PURPLE))


def anchor(x, y, seed):
    out.append(stroke([(x, y - 16), (x, y + 12)], 2.2, seed + "s", color=PALE, taper=0))
    out.append(stroke([(x - 12, y + 3), (x - 9, y + 11), (x, y + 14), (x + 9, y + 11), (x + 12, y + 3)], 2.0, seed + "a", color=PALE, taper=0.3))
    out.append('<circle cx="%s" cy="%s" r="4" fill="none" stroke="%s" stroke-width="2"/>' % (fmt(x), fmt(y - 20), PALE))


def rose(cx, cy, R):
    for k in range(32):
        a = 2 * math.pi * k / 32
        col, op = (PURPLE, 0.28) if k % 8 == 0 else (GOLD, 0.12 if k % 4 == 0 else 0.06)
        out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-opacity="%s" stroke-width="1.1"/>'
                   % (fmt(cx), fmt(cy), fmt(cx + 2800 * math.cos(a)), fmt(cy + 2800 * math.sin(a)), col, op))


def compass(cx, cy, R):
    out.append(stroke(jitter_line([(cx + R * math.cos(t / 40 * 2 * math.pi), cy + R * math.sin(t / 40 * 2 * math.pi)) for t in range(41)], 0.5, "cr"), 1.6, "cr", color=GOLD, taper=0))
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4; L = R * (0.95 if k % 2 == 0 else 0.55); w = R * 0.13
        tip = (cx + L * math.cos(a), cy + L * math.sin(a))
        l = (cx + w * math.cos(a - math.pi / 2), cy + w * math.sin(a - math.pi / 2))
        r = (cx + w * math.cos(a + math.pi / 2), cy + w * math.sin(a + math.pi / 2))
        out.append('<path d="%s" fill="%s"/>' % (path_d([(cx, cy), l, tip], True), PURPLE if k == 0 else GOLD))
        out.append('<path d="%s" fill="%s"/>' % (path_d([(cx, cy), r, tip], True), DEEP))
        out.append(stroke([l, tip, r], 1.2, "cp%d" % k, color=GOLD, taper=0))
    out.append(text(cx, cy - R - 14, "N", "sc", 30, PALE, "middle"))


def houses(x, y):
    """CreafyAI's AI residents: a small settlement."""
    for i, (dx, h) in enumerate(((-26, 20), (0, 26), (26, 18))):
        bx = x + dx
        out.append(stroke([(bx - 10, y), (bx - 10, y - h), (bx, y - h - 11), (bx + 10, y - h), (bx + 10, y)], 2.0, "hs%d" % i, color=PALE, taper=0))
        out.append('<rect x="%s" y="%s" width="5" height="6" fill="%s"/>' % (fmt(bx - 2.5), fmt(y - h + 6), GOLD))


def beacon(x, y):
    """AI-Observer's lighthouse: one beam onto the rocks of past mistakes, each with its buoy."""
    out.append('<defs><linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="%s" stop-opacity="0.34"/>'
               '<stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient></defs>' % (GOLD, GOLD))
    edge_a = jitter_line([(x + 4, y - 48), (x + 200, y - 118)], 1.2, "be1", 6)
    edge_b = jitter_line([(x + 200, y + 34), (x + 4, y - 44)], 1.2, "be2", 6)
    out.append('<path d="%s" fill="url(#beam)"/>' % path_d(edge_a + edge_b, True))
    out.append(stroke([(x - 9, y), (x - 5, y - 40), (x + 5, y - 40), (x + 9, y)], 2.4, "bl", color=PALE, taper=0))
    out.append('<circle cx="%s" cy="%s" r="5" fill="%s"/>' % (fmt(x), fmt(y - 46), GOLD))
    for i, (rx, ry) in enumerate(((x + 120, y - 75), (x + 150, y - 25), (x + 125, y + 20))):
        rock = [(rx - 12, ry + 4), (rx - 6, ry - 8), (rx + 3, ry - 11), (rx + 12, ry + 4)]
        out.append(stroke(rock, 2.2, "rk%d" % i, color=PALE, taper=0))
        out.append('<circle cx="%s" cy="%s" r="4.5" fill="%s"/>' % (fmt(rx + 22), fmt(ry - 2), PURPLE))


def bamboo(x, y):
    """Personality: Bao's bamboo, a leaf for each tier."""
    for i, (dx, h) in enumerate(((-14, 46), (0, 58), (14, 40))):
        bx = x + dx
        out.append(stroke([(bx, y), (bx + 1, y - h)], 2.2, "bb%d" % i, color=PALE, taper=0.15))
        for k in range(1, h // 14 + 1):
            out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="1.6"/>' % (fmt(bx - 3), fmt(y - k * 14), fmt(bx + 4), fmt(y - k * 14), GOLD))
        side = 1 if i % 2 == 0 else -1
        out.append(stroke([(bx, y - h + 8), (bx + side * 14, y - h - 2), (bx + side * 22, y - h + 4)], 2.0, "lf%d" % i, color=GOLD, taper=0.5))


# ---------------------------------------------------------------- the plate
out.append(night_paper())
rose(1420, 1120, 0)
rose(560, 330, 0)

# deep water: research, unsurveyed
deep = blob(1990, 1010, 420, 290, "deep", rough=0.12)
out.append('<path d="%s" fill="%s" fill-opacity="0.75"/>' % (path_d(deep, True), DEEP))
for i, d in enumerate((0, 16, 34)):
    for run in dashed(grow(deep, 1990, 1010, d) + [grow(deep, 1990, 1010, d)[0]], 6, 9):
        out.append(stroke(run, 1.1, "dp%d%s" % (i, run[0]), color=GOLD, taper=0, opacity=0.35 - i * 0.09))

# the Atlas waters: one region inside a purple depth line
aw = blob(995, 660, 555, 330, "atlas-waters", rough=0.1, harm=5)
for run in dashed(aw + [aw[0]], 14, 10):
    out.append(stroke(run, 2.2, "aw" + str(run[0]), color=PURPLE, taper=0.3, opacity=0.9))

land("gtm-atlas", 1250, 610, 205, 120)
hills(1215, 585, 6, 105, "gtmh")
land("design-atlas", 760, 500, 140, 95)
hills(760, 470, 4, 65, "dah")
land("atlas-mapper", 960, 885, 132, 52)
land("templates", 1080, 418, 150, 44)
land("video-atlas", 1300, 892, 128, 44)
land("harness-atlas", 615, 700, 150, 44)
land("gtm-coast", 1830, 470, 175, 105)
land("creafyai", 470, 960, 135, 85)
land("prediction", 250, 1150, 78, 46)
land("forge", 640, 1175, 82, 44)
land("wayline", 200, 860, 66, 42)
land("ai-observer", 240, 450, 132, 64)
land("personality", 300, 610, 112, 48)
land("infi", 1990, 950, 160, 100)
land("observer", 2210, 760, 70, 46)
land("aios", 2240, 1150, 55, 36)
land("axon", 1690, 1150, 58, 36)
land("axon2", 1785, 1195, 46, 30)
land("new-arch", 2020, 1180, 135, 50, rough=0.2, surveyed=False)

# routes: the handoff tools carry knowledge between territories
hp = route([(560, 880), (690, 790), (880, 740), (1060, 770), (1330, 790), (1520, 700), (1660, 640), (1780, 740), (1860, 830)], "hp")
ah = route([(760, 300), (1000, 230), (1300, 190), (1650, 185), (2050, 230), (2330, 270)], "ah", on=30, off=12, width=3.8)
ship(1430, 748, -24, "s1")
ship(1880, 212, 6, "s2")
out.append(curved_text([(660, 860), (880, 790), (1080, 815)], "Handoff Pill, chat to chat", "italic", 25, PURPLE, 3))
out.append(curved_text([(1250, 160), (1650, 150), (2050, 195)], "AI Account Handoff, account to any AI", "italic", 27, PURPLE, 4))

# marks
houses(500, 932)
beacon(352, 432)
tower(2215, 745)
anchor(1700, 410, "a1")
anchor(1960, 520, "a2")
compass(1420, 1120, 70)

# lettering
out.append(curved_text([(560, 420), (760, 345), (1000, 330)], "The Atlas Waters", "italic", 32, PURPLE, 9))
out.append(curved_text([(700, 1010), (1000, 1050), (1300, 990)], "Atlas Workflow Sea", "italic", 32, PALE, 9))
label(1250, 625, "GTM-Atlas", "method and rules for GTM flows")
label(760, 515, "Design Atlas", "one design brain", 29)
label(960, 895, "Atlas Mapper", None, 23)
label(1080, 426, "Design Templates", None, 18)
label(1300, 900, "Video Atlas", None, 20)
label(615, 708, "Harness Atlas", None, 20)
label(1835, 485, "The GTM Coast", None, 30)
out.append(text(1700, 368, "prospecting engine", "italic", 22, GOLD, "middle"))
out.append(text(1975, 592, "actions practice", "italic", 22, GOLD, "middle"))
label(455, 985, "CreafyAI", "a living place for AI", 30)
label(250, 1230, "Prediction Engine", None, 22)
label(640, 1255, "Agent Forge", None, 22)
label(200, 938, "Wayline", None, 22)
label(1990, 960, "Infi OS", "an AI-native OS on its own kernel", 34, sub_size=19)
label(2210, 840, "Observer", None, 22)
label(2220, 1215, "aios", None, 22)
label(1650, 1100, "Axon", None, 22)
out.append(text(1800, 1250, "Axon 2.0", "sc", 22, PALE, "middle", spacing=4))
out.append(text(2020, 1177, "terra incognita", "italic", 22, GOLD, "middle"))
out.append(text(2020, 1202, "private research", "italic", 20, GOLD, "middle"))
out.append(curved_text([(1560, 830), (1700, 760), (1880, 735)], "Here be research", "italic", 28, PALE, 6, 0.85))
out.append(curved_text([(320, 808), (510, 768), (690, 820)], "The Founders' Isles", "italic", 28, PALE, 7))

bamboo(300, 630)
label(232, 470, "AI-Observer", None, 22)
label(300, 702, "Personality", None, 22)
out.append(curved_text([(110, 380), (260, 345), (420, 355)], "The Watch", "italic", 30, PURPLE, 10))

# cartouche
cx0, cy0, cw, ch = 90, 90, 640, 200
out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" fill-opacity="0.92"/>' % (cx0, cy0, cw, ch, DEEP))
out.append(stroke(jitter_line(rect_pts(cx0, cy0, cw, ch), 0.7, "ct"), 2.4, "ct", color=GOLD, taper=0))
out.append(stroke(jitter_line(rect_pts(cx0 + 10, cy0 + 10, cw - 20, ch - 20), 0.5, "ct2"), 1.1, "ct2", color=GOLD, taper=0))
out.append(text(cx0 + cw / 2, cy0 + 58, "THE ATLAS OF", "sc", 24, GOLD, "middle", spacing=8))
out.append(text(cx0 + cw / 2, cy0 + 108, "SWARNADEEP BHATTACHARYA", "sc", 34, PALE, "middle", spacing=3))
out.append(text(cx0 + cw / 2, cy0 + 148, "GTM engineer, solutions architect,", "italic", 23, GOLD, "middle"))
out.append(text(cx0 + cw / 2, cy0 + 176, "builder of AI-native systems", "italic", 23, GOLD, "middle"))

# scale of one long chat
sx, sy, seg = 880, 1250, 70
for i in range(6):
    out.append('<rect x="%d" y="%d" width="%d" height="9" fill="%s" %s/>' % (sx + i * seg, sy, seg, GOLD if i % 2 == 0 else "none",
               'stroke="%s" stroke-width="1.4"' % GOLD))
for i, n in enumerate((0, 10, 20, 30, 40, 50, 60)):
    out.append(text(sx + i * seg, sy - 10, str(n), "roman", 18, GOLD, "middle"))
out.append(text(sx + 3 * seg, sy + 40, "Scale of one long chat, in exchanges", "italic", 21, PALE, "middle"))

out.append(frame())
out.append('<rect width="%d" height="%d" fill="url(#edge)"/>' % (W, H))
open("cover-map.svg", "w").write(svg(W, H, "\n".join(out)))
print("wrote cover-map.svg")
