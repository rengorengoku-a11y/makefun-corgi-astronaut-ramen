#!/usr/bin/env python3
"""Zero-G Slurp — a cheerful corgi astronaut slurping ramen by an Earth window.

Everything is drawn procedurally with PIL at 2048x2048 (supersampled) and
downscaled to the required 1024x1024. No external assets, deterministic seed.
Output: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png.
"""
import io
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

S = 2048                      # supersample canvas
RNG = random.Random(20261223)  # deterministic


# ---------------------------------------------------------------- helpers
def C(hexstr):
    h = hexstr.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


def vgrad(img, top, bottom):
    """Vertical gradient background via a 1xS strip resized up."""
    strip = Image.new("RGB", (1, S))
    px = strip.load()
    for y in range(S):
        px[0, y] = mix(top, bottom, y / (S - 1))
    img.paste(strip.resize((S, S)), (0, 0))


def bez(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def thick(d, pts, fill, width):
    """Polyline with round joints/caps."""
    if len(pts) > 1:
        d.line(pts, fill=fill, width=width, joint="curve")
    r = width / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def blob_pts(cx, cy, r, seed, irr=0.32, squash=0.78, n=26):
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rad = r * (1 + irr * 0.55 * math.sin(3 * a + ph[0])
                   + irr * 0.35 * math.sin(5 * a + ph[1])
                   + irr * 0.22 * math.sin(8 * a + ph[2]))
        pts.append((cx + rad * math.cos(a), cy + rad * squash * math.sin(a)))
    return pts


def shaded_ellipse(img, box, edge, center, light=(0.38, 0.34), steps=42):
    """Ellipse shaded from edge colour to a lit centre (fake volume)."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    lx = x0 + (x1 - x0) * light[0]
    ly = y0 + (y1 - y0) * light[1]
    for i in range(steps, -1, -1):
        t = i / steps                      # 1 at rim -> 0 at centre
        w = (x1 - x0) / 2 * t
        h = (y1 - y0) / 2 * t
        px = cx + (lx - cx) * (1 - t)
        py = cy + (ly - cy) * (1 - t)
        d.ellipse([px - w, py - h, px + w, py + h], fill=mix(center, edge, t ** 1.25))


def glow(img, cx, cy, r, color, alpha=90):
    """Soft radial glow, rendered on a cropped tile for speed."""
    x0, y0 = max(0, cx - r), max(0, cy - r)
    x1, y1 = min(S, cx + r), min(S, cy + r)
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(24, 0, -1):
        t = i / 24
        d.ellipse([cx - x0 - r * t, cy - y0 - r * t, cx - x0 + r * t, cy - y0 + r * t],
                  fill=color + (round(alpha * (1 - t) ** 2),))
    img.paste(Image.alpha_composite(img.crop((x0, y0, x1, y1)).convert("RGBA"),
                                    lay).convert("RGB"), (x0, y0))


def overlay(img, fn, blur=0):
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay))
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")


# ---------------------------------------------------------------- scene
def render():
    img = Image.new("RGB", (S, S), C("#16283f"))
    vgrad(img, C("#274b63"), C("#101d30"))
    d = ImageDraw.Draw(img)

    # ---- cabin wall panels, rivets, vents, lights --------------------
    for x in range(0, S, 512):
        d.line([(x, 0), (x, S)], fill=C("#1b3449"), width=6)
        d.line([(x + 8, 0), (x + 8, S)], fill=C("#35607c"), width=3)
    for y in (430, 1620):
        d.line([(0, y), (S, y)], fill=C("#1b3449"), width=6)
        d.line([(0, y + 8), (S, y + 8)], fill=C("#35607c"), width=3)
    for x in range(70, S, 170):
        for y in (70, 1978):
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=C("#476b82"),
                      outline=C("#14293c"), width=4)
            d.ellipse([x - 5, y - 6, x + 3, y + 2], fill=C("#9fc3d6"))
    # vent top-left
    d.rounded_rectangle([70, 120, 470, 330], 28, fill=C("#1d3a50"),
                        outline=C("#3d6580"), width=6)
    for i in range(6):
        y = 155 + i * 30
        d.line([(105, y), (435, y)], fill=C("#0f2233"), width=13)
        d.line([(105, y + 8), (435, y + 8)], fill=C("#4a7694"), width=4)
    # blinking panel lights left + right
    for i, col in enumerate(("#ffcf5c", "#7fe3a0", "#ff8a7a", "#7ac7ff")):
        x, y = 120 + i * 92, 470
        d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=C(col), outline=C("#0e1e2e"), width=5)
        d.ellipse([x - 12, y - 14, x + 2, y - 2], fill=(255, 255, 255))
    d.rounded_rectangle([1660, 150, 1985, 330], 24, fill=C("#1d3a50"),
                        outline=C("#3d6580"), width=6)
    for i in range(4):  # little gauge bars
        y = 185 + i * 38
        d.rounded_rectangle([1695, y, 1950, y + 20], 10, fill=C("#0f2233"))
        d.rounded_rectangle([1695, y, 1695 + 60 + i * 48, y + 20], 10,
                            fill=C(("#7fe3a0", "#ffcf5c", "#7ac7ff", "#ff9ecb")[i]))
    # hazard stripe along the floor
    for i in range(-2, 18):
        x = i * 150
        d.polygon([(x, 2048), (x + 75, 1968), (x + 150, 1968), (x + 75, 2048)],
                  fill=C("#e8b23a") if i % 2 else C("#22384c"))

    # ---- round window with Earth -------------------------------------
    wx, wy, wr = 1360, 800, 665
    glow(img, wx, wy, 900, C("#3f8fd2"), 70)
    d = ImageDraw.Draw(img)
    # space inside window (clipped layer)
    space = Image.new("RGB", (S, S), C("#050b1d"))
    sd = ImageDraw.Draw(space)
    for y in range(0, S, 4):  # deep-space gradient
        sd.line([(0, y), (S, y)], fill=mix(C("#0a1a3d"), C("#02040e"), y / S), width=4)
    for _ in range(900):  # starfield
        x, y = RNG.uniform(wx - wr, wx + wr), RNG.uniform(wy - wr, wy + wr)
        if (x - wx) ** 2 + (y - wy) ** 2 > (wr - 14) ** 2:
            continue
        r = RNG.choice((2, 2, 3, 3, 4, 6))
        col = RNG.choice(((255, 255, 255), (255, 244, 200), (190, 220, 255), (255, 210, 220)))
        sd.ellipse([x - r, y - r, x + r, y + r], fill=col)
        if r >= 6:
            sd.line([(x - 20, y), (x + 20, y)], fill=col, width=3)
            sd.line([(x, y - 20), (x, y + 20)], fill=col, width=3)
    # Earth: big blue limb filling the lower window
    ex, ey, er = 1520, 1330, 640
    shaded_ellipse(space, [ex - er, ey - er, ex + er, ey + er],
                   C("#0d3d75"), C("#4db3f2"), light=(0.36, 0.28), steps=56)
    sd = ImageDraw.Draw(space)
    for cx, cy, r, seed, col in ((1750, 1020, 215, 11, "#3fae6a"), (1620, 950, 150, 23, "#57bb74"),
                                 (1850, 1330, 190, 37, "#2f9e5f"), (1520, 1180, 170, 41, "#c9b06a"),
                                 (1330, 1450, 180, 53, "#47b06b"), (1720, 1580, 210, 67, "#37995c"),
                                 (1980, 1080, 120, 71, "#57bb74")):
        sd.polygon(blob_pts(cx, cy, r, seed), fill=C(col))
        sd.polygon(blob_pts(cx - r * 0.18, cy - r * 0.2, r * 0.62, seed + 5),
                   fill=mix(C(col), (255, 255, 240), 0.22))
    # translucent cloud streaks (kept thin so the blue ocean reads first)
    clouds = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clouds)
    for i in range(40):
        a = RNG.uniform(0, 6.28)
        rad = RNG.uniform(60, er - 110)
        cx, cy = ex + rad * math.cos(a), ey + rad * 0.92 * math.sin(a)
        if cy > ey + er - 60:
            continue
        w = RNG.uniform(60, 180)
        pts = bez((cx - w, cy), (cx - w * 0.3, cy - RNG.uniform(14, 40)),
                  (cx + w * 0.3, cy + RNG.uniform(8, 30)), (cx + w, cy - 8), 24)
        thick(cd, pts, (255, 255, 255, RNG.randint(120, 200)), RNG.randint(11, 22))
    space = Image.alpha_composite(space.convert("RGBA"), clouds).convert("RGB")
    sd = ImageDraw.Draw(space)
    # icy rim light along the top limb + terminator shading + atmosphere rim
    sd.arc([ex - er + 14, ey - er + 14, ex + er - 14, ey + er - 14], 215, 300,
           fill=(235, 248, 255), width=26)
    for i in range(30):
        t = i / 30
        sd.arc([ex - er + i * 3, ey - er + i * 3, ex + er - i * 3, ey + er - i * 3],
               18, 128, fill=mix(C("#061d42"), C("#2c6db3"), t), width=7)
    sd.arc([ex - er, ey - er, ex + er, ey + er], 150, 345, fill=C("#9fdcff"), width=16)
    sd.arc([ex - er + 22, ey - er + 22, ex + er - 22, ey + er - 22], 160, 330,
           fill=C("#d8f4ff"), width=7)
    # tiny satellite drifting past
    sx, sy = 1010, 330
    sd.rounded_rectangle([sx - 26, sy - 18, sx + 26, sy + 18], 8, fill=C("#d7dee8"))
    sd.rectangle([sx - 118, sy - 26, sx - 34, sy + 26], fill=C("#2c5f9e"), outline=C("#9fc3e8"), width=4)
    sd.rectangle([sx + 34, sy - 26, sx + 118, sy + 26], fill=C("#2c5f9e"), outline=C("#9fc3e8"), width=4)
    for i in range(3):
        sd.line([(sx - 118 + i * 28, sy - 26), (sx - 118 + i * 28, sy + 26)], fill=C("#9fc3e8"), width=3)
        sd.line([(sx + 62 + i * 28, sy - 26), (sx + 62 + i * 28, sy + 26)], fill=C("#9fc3e8"), width=3)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill=255)
    img.paste(space, (0, 0), mask)
    d = ImageDraw.Draw(img)
    # window frame: metallic rings + rivets + glass sheen
    for r_off, col, wdt in ((58, "#5b7d94", 64), (30, "#8fb0c4", 34), (6, "#3c5a70", 22)):
        d.ellipse([wx - wr - r_off, wy - wr - r_off, wx + wr + r_off, wy + wr + r_off],
                  outline=C(col), width=wdt)
    d.arc([wx - wr - 78, wy - wr - 78, wx + wr + 78, wy + wr + 78], 130, 300,
          fill=C("#cfe4f0"), width=10)
    for i in range(28):
        a = 2 * math.pi * i / 28
        x, y = wx + (wr + 44) * math.cos(a), wy + (wr + 44) * math.sin(a)
        d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=C("#a9c6d8"),
                  outline=C("#2c465c"), width=4)
        d.ellipse([x - 6, y - 7, x + 2, y + 1], fill=(255, 255, 255))
    img = overlay(img, lambda od: od.polygon(
        [(wx - 430, wy + 470), (wx - 60, wy - 560), (wx + 210, wy - 560), (wx - 170, wy + 470)],
        fill=(255, 255, 255, 34)))
    # re-clip sheen to window is unnecessary (soft), but redraw frame inner edge
    d = ImageDraw.Draw(img)
    d.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], outline=C("#2c465c"), width=10)

    # warm cabin light from the left, cool Earth light from the right
    glow(img, 260, 520, 780, C("#ffb45c"), 66)
    d = ImageDraw.Draw(img)

    # soft shadow blob behind the floating corgi
    img = overlay(img, lambda od: od.ellipse([180, 330, 1420, 1930], fill=(4, 10, 22, 88)), blur=70)
    d = ImageDraw.Draw(img)

    # ---- suit legs (short, kicked out, floating) ---------------------
    def limb(pts, wdt, fill="#f4f6f8", edge="#9db2c2"):
        thick(d, pts, C(edge), wdt + 22)
        thick(d, pts, C(fill), wdt)
        # fabric creases
        for t in (0.3, 0.55, 0.8):
            i = min(len(pts) - 2, int(t * (len(pts) - 1)))
            x, y = pts[i]
            d.arc([x - wdt * 0.42, y - wdt * 0.42, x + wdt * 0.42, y + wdt * 0.42],
                  20, 160, fill=C("#c3d2de"), width=7)

    limb(bez((620, 1620), (470, 1760), (400, 1830), (330, 1905)), 215)   # left leg
    limb(bez((950, 1640), (1080, 1780), (1160, 1830), (1270, 1865)), 215)  # right leg
    for bx, by, ang in ((300, 1935, -0.5), (1310, 1885, 0.35)):  # boots
        pts = []
        for i in range(28):
            a = 2 * math.pi * i / 28
            x, y = 150 * math.cos(a), 92 * math.sin(a)
            pts.append((bx + x * math.cos(ang) - y * math.sin(ang),
                        by + x * math.sin(ang) + y * math.cos(ang)))
        d.polygon(pts, fill=C("#e4573d"), outline=C("#8f2f1e"), width=8)
        d.polygon([(x, y - 26) for x, y in pts[14:26]], fill=C("#ff8a66"))
        for i in range(4):
            x = bx - 90 + i * 58
            d.line([(x, by + 52), (x + 26, by + 82)], fill=C("#8f2f1e"), width=10)

    # ---- suit torso ---------------------------------------------------
    shaded_ellipse(img, [330, 1120, 1240, 1800], C("#a9bfce"), C("#ffffff"),
                   light=(0.36, 0.3), steps=48)
    d = ImageDraw.Draw(img)
    d.ellipse([330, 1120, 1240, 1800], outline=C("#7e97a9"), width=10)
    # belly shading + seams + zipper
    d.arc([430, 1220, 1140, 1740], 25, 155, fill=C("#c9d8e4"), width=14)
    for x in (520, 1050):
        d.line(bez((x, 1200), (x - 40, 1420), (x - 30, 1600), (x + 10, 1720)),
               fill=C("#b7c9d6"), width=7)
    d.line([(785, 1180), (785, 1560)], fill=C("#8fa9bc"), width=9)
    for y in range(1200, 1550, 34):
        d.line([(768, y), (802, y)], fill=C("#6d879c"), width=7)
    # chest control panel
    d.rounded_rectangle([560, 1300, 1010, 1565], 42, fill=C("#2e4a63"),
                        outline=C("#16283a"), width=9)
    d.rounded_rectangle([592, 1332, 800, 1432], 18, fill=C("#0d2b26"))
    for i in range(5):  # heart-rate-ish trace on the little screen
        x0 = 606 + i * 38
        d.line([(x0, 1388), (x0 + 14, 1388), (x0 + 20, 1358), (x0 + 27, 1406), (x0 + 34, 1388)],
               fill=C("#5df2a8"), width=6)
    for i, col in enumerate(("#ff5d4d", "#ffcf5c", "#4dc3ff", "#7fe3a0", "#ff9ecb", "#ffa14d")):
        x, y = 855 + (i % 3) * 62, 1352 + (i // 3) * 78
        d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=C(col), outline=C("#101e2c"), width=5)
        d.ellipse([x - 11, y - 13, x + 1, y - 2], fill=(255, 255, 255))
    for i in range(3):
        d.rounded_rectangle([600 + i * 128, 1470, 700 + i * 128, 1528], 14,
                            fill=C(("#e4573d", "#3f8fd2", "#f2b63c")[i]), outline=C("#101e2c"), width=5)
    # mission patch (bone planet) + name tag + flag stripes
    d.ellipse([400, 1245, 575, 1420], fill=C("#1d4e89"), outline=C("#f2b63c"), width=10)
    d.ellipse([448, 1308, 527, 1372], fill=C("#fff3d6"))          # bone bar
    for bx, by in ((448, 1308), (448, 1352), (527, 1308), (527, 1352)):
        d.ellipse([bx - 24, by - 24, bx + 24, by + 24], fill=C("#fff3d6"))
    for i in range(7):
        a = RNG.uniform(0, 6.28)
        x, y = 487 + 62 * math.cos(a), 1332 + 62 * math.sin(a)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 255, 255))
    d.rounded_rectangle([880, 1185, 1130, 1262], 20, fill=C("#e4573d"), outline=C("#8f2f1e"), width=6)
    d.text((1005, 1224), "MOCHI", font=font(52), fill=(255, 255, 255), anchor="mm")
    for i, col in enumerate(("#e4573d", "#ffffff", "#2c5f9e")):
        d.rectangle([405, 1460 + i * 30, 545, 1488 + i * 30], fill=C(col))
    d.rectangle([405, 1460, 545, 1550], outline=C("#7e97a9"), width=6)
    # belt + hose curling off to the side
    d.arc([360, 1500, 1210, 1830], 18, 162, fill=C("#e4573d"), width=46)
    d.arc([360, 1500, 1210, 1830], 18, 162, fill=C("#ff8a66"), width=14)
    hose = bez((1120, 1400), (1420, 1330), (1500, 1620), (1300, 1810), 60)
    thick(d, hose, C("#7e97a9"), 64)
    thick(d, hose, C("#d7e4ee"), 46)
    for i in range(4, len(hose) - 4, 6):
        x, y = hose[i]
        d.line([(x - 20, y - 20), (x + 20, y + 20)], fill=C("#93aebf"), width=8)

    # ---- arms: left cradles the cup, right works the chopsticks ------
    limb(bez((430, 1330), (300, 1500), (430, 1660), (760, 1640)), 200)
    limb(bez((1130, 1300), (1330, 1220), (1380, 1080), (1265, 985)), 195)

    # ---- corgi head ---------------------------------------------------
    hx, hy = 740, 800
    # ears (tall corgi triangles, one tipped with a stray noodle later)
    for sgn, tipx in ((-1, 395), (1, 1095)):
        base_x = hx + sgn * 255
        ear = (bez((base_x - sgn * 150, hy - 190), (base_x - sgn * 170, hy - 430),
                   (tipx - sgn * 40, hy - 560), (tipx, hy - 585), 22)
               + bez((tipx, hy - 585), (tipx + sgn * 95, hy - 470),
                     (base_x + sgn * 150, hy - 300), (base_x + sgn * 165, hy - 150), 22))
        d.polygon(ear, fill=C("#d97a2b"), outline=C("#9c4f14"), width=9)
        inner = [(hx + (x - hx) * 0.62, hy - 130 + (y - (hy - 130)) * 0.68) for x, y in ear]
        d.polygon(inner, fill=C("#ffb3a0"))
        inner2 = [(hx + (x - hx) * 0.44, hy - 120 + (y - (hy - 120)) * 0.5) for x, y in ear]
        d.polygon(inner2, fill=C("#ff8f7d"))
    shaded_ellipse(img, [hx - 445, hy - 400, hx + 445, hy + 420],
                   C("#c96a1e"), C("#f7a94b"), light=(0.4, 0.32), steps=52)
    d = ImageDraw.Draw(img)
    d.ellipse([hx - 445, hy - 400, hx + 445, hy + 420], outline=C("#9c4f14"), width=9)
    # white blaze + muzzle + cheeks
    blaze = (bez((hx - 95, hy - 395), (hx - 120, hy - 160), (hx - 210, hy + 60), (hx - 300, hy + 210), 26)
             + bez((hx - 300, hy + 210), (hx - 180, hy + 400), (hx + 180, hy + 400), (hx + 300, hy + 210), 26)
             + bez((hx + 300, hy + 210), (hx + 210, hy + 60), (hx + 120, hy - 160), (hx + 95, hy - 395), 26)
             + bez((hx + 95, hy - 395), (hx, hy - 340), (hx, hy - 340), (hx - 95, hy - 395), 12))
    d.polygon(blaze, fill=C("#fff7ea"))
    shaded_ellipse(img, [hx - 300, hy + 90, hx + 300, hy + 415],
                   C("#f0dcc2"), C("#ffffff"), light=(0.42, 0.3), steps=30)
    d = ImageDraw.Draw(img)
    # fur texture strokes over the orange parts
    fur = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fur)
    for _ in range(2600):
        a, rad = RNG.uniform(0, 6.28), math.sqrt(RNG.uniform(0, 1))
        x, y = hx + 430 * rad * math.cos(a), hy + 405 * rad * math.sin(a)
        if abs(x - hx) < 300 and y > hy + 60:
            continue  # keep the white muzzle clean
        if abs(x - hx) < 145:
            continue  # keep the white forehead blaze clean
        ln = RNG.uniform(16, 42)
        ang = a + RNG.uniform(-0.5, 0.5) + 1.2
        col = RNG.choice(((255, 190, 110), (217, 122, 43), (184, 92, 26), (255, 214, 150)))
        fd.line([(x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang))],
                fill=col + (RNG.randint(50, 120),), width=RNG.randint(3, 6))
    img = Image.alpha_composite(img.convert("RGBA"), fur).convert("RGB")
    d = ImageDraw.Draw(img)
    # cheek fluff tufts
    for sgn in (-1, 1):
        for i in range(4):
            y = hy + 120 + i * 62
            pts = [(hx + sgn * 400, y), (hx + sgn * (505 - i * 18), y + 42), (hx + sgn * 395, y + 78)]
            d.polygon(pts, fill=C("#e8892f"), outline=C("#b45f16"), width=5)
    # rosy cheeks
    img = overlay(img, lambda od: (od.ellipse([hx - 395, hy + 95, hx - 225, hy + 215], fill=(255, 120, 120, 105)),
                                   od.ellipse([hx + 225, hy + 95, hx + 395, hy + 215], fill=(255, 120, 120, 105))),
                  blur=26)
    d = ImageDraw.Draw(img)
    # happy raised brows + glossy eyes looking at the noodles
    for sgn in (-1, 1):
        exx = hx + sgn * 205
        d.arc([exx - 95, hy - 205, exx + 95, hy - 95], 195, 340, fill=C("#8a4a12"), width=17)
        shaded_ellipse(img, [exx - 72, hy - 130, exx + 72, hy + 55],
                       C("#1c0f08"), C("#4a2a16"), light=(0.38, 0.3), steps=24)
        d = ImageDraw.Draw(img)
        d.ellipse([exx - 72, hy - 130, exx + 72, hy + 55], outline=C("#5c3410"), width=7)
        d.ellipse([exx + 6, hy - 108, exx + 46, hy - 62], fill=(255, 255, 255))
        d.ellipse([exx - 38, hy - 30, exx - 14, hy - 6], fill=(255, 235, 210))
        d.arc([exx - 80, hy - 138, exx + 80, hy + 62], 180, 330, fill=C("#7a3f0e"), width=13)
    # nose + open slurping mouth + tongue
    shaded_ellipse(img, [hx - 88, hy + 105, hx + 88, hy + 225],
                   C("#241016"), C("#5a2c38"), light=(0.38, 0.28), steps=26)
    d = ImageDraw.Draw(img)
    d.ellipse([hx - 88, hy + 105, hx + 88, hy + 225], outline=C("#180a0e"), width=7)
    d.ellipse([hx - 48, hy + 122, hx + 6, hy + 160], fill=(255, 220, 225))
    d.line([(hx, hy + 225), (hx, hy + 262)], fill=C("#8a5a44"), width=10)
    mouth = (bez((hx - 185, hy + 250), (hx - 120, hy + 395), (hx + 130, hy + 400), (hx + 195, hy + 245), 30)
             + bez((hx + 195, hy + 245), (hx + 90, hy + 300), (hx - 90, hy + 300), (hx - 185, hy + 250), 20))
    d.polygon(mouth, fill=C("#7a2430"), outline=C("#5c3410"), width=8)
    tongue = (bez((hx - 95, hy + 345), (hx - 60, hy + 440), (hx + 95, hy + 445), (hx + 110, hy + 340), 24)
              + bez((hx + 110, hy + 340), (hx + 30, hy + 385), (hx - 40, hy + 385), (hx - 95, hy + 345), 16))
    d.polygon(tongue, fill=C("#ff8fa5"), outline=C("#d95f7c"), width=6)
    d.line(bez((hx + 5, hy + 375), (hx + 8, hy + 405), (hx + 8, hy + 420), (hx + 6, hy + 438)),
           fill=C("#e56b88"), width=7)
    for sgn in (-1, 1):  # little fangs
        d.polygon([(hx + sgn * 150, hy + 272), (hx + sgn * 108, hy + 278), (hx + sgn * 132, hy + 330)],
                  fill=(255, 255, 255))

    # ---- helmet bubble (sheen over the head, rim at the neck) --------
    hcx, hcy, hr = hx, hy - 55, 585
    img = overlay(img, lambda od: od.ellipse([hcx - hr, hcy - hr, hcx + hr, hcy + hr],
                                              fill=(170, 220, 255, 26)))
    d = ImageDraw.Draw(img)
    d.ellipse([hcx - hr, hcy - hr, hcx + hr, hcy + hr], outline=C("#cfe9f7"), width=13)
    d.arc([hcx - hr + 26, hcy - hr + 26, hcx + hr - 26, hcy + hr - 26], 118, 232,
          fill=(255, 255, 255), width=26)
    d.arc([hcx - hr + 78, hcy - hr + 78, hcx + hr - 78, hcy + hr - 78], 128, 205,
          fill=C("#e8f6ff"), width=13)
    d.arc([hcx - hr + 20, hcy - hr + 20, hcx + hr - 20, hcy + hr - 20], -38, 42,
          fill=C("#8fd0f5"), width=12)
    # neck ring
    d.rounded_rectangle([hx - 330, hy + 400, hx + 330, hy + 505], 52,
                        fill=C("#b9ccd9"), outline=C("#6d879c"), width=9)
    d.rounded_rectangle([hx - 330, hy + 400, hx + 330, hy + 448], 24, fill=C("#e8f1f7"))
    for i in range(7):
        x = hx - 270 + i * 90
        d.ellipse([x - 14, hy + 452 - 14, x + 14, hy + 452 + 14], fill=C("#7e97a9"),
                  outline=C("#4c6478"), width=4)

    # ---- ramen cup (big, lower right of the mouth) -------------------
    cup_x, cup_y = 1305, 1455   # centre of cup mouth
    # cup shadow / glow of hot broth
    glow(img, cup_x, cup_y - 60, 430, C("#ffb45c"), 60)
    d = ImageDraw.Draw(img)
    cup = [(cup_x - 330, cup_y - 40), (cup_x + 330, cup_y - 40),
           (cup_x + 245, cup_y + 430), (cup_x - 245, cup_y + 430)]
    d.polygon(cup, fill=C("#fff4e0"), outline=C("#a34a24"), width=10)
    # red label band with shading stripes
    band = [(cup_x - 306, cup_y + 95), (cup_x + 306, cup_y + 95),
            (cup_x + 272, cup_y + 300), (cup_x - 272, cup_y + 300)]
    d.polygon(band, fill=C("#e03a2b"))
    for i in range(9):
        x = cup_x - 280 + i * 70
        d.line([(x, cup_y + 95), (x - 14, cup_y + 300)], fill=C("#c22e20"), width=16)
    d.polygon([(cup_x - 306, cup_y + 95), (cup_x - 130, cup_y + 95),
               (cup_x - 150, cup_y + 300), (cup_x - 272, cup_y + 300)], fill=C("#f0563f"))
    d.text((cup_x, cup_y + 198), "RAMEN", font=font(118), fill=(255, 255, 255), anchor="mm",
           stroke_width=3, stroke_fill=C("#8f1d12"))
    d.text((cup_x, cup_y + 368), "ZERO-G  ★  HOT!", font=font(52), fill=C("#a34a24"), anchor="mm")
    # paw print on the cup, tucked left of the ZERO-G line
    d.ellipse([cup_x - 292, cup_y + 338, cup_x - 238, cup_y + 390], fill=C("#e8892f"))
    for dx, dy in ((-36, -22), (-12, -33), (13, -33), (36, -20)):
        d.ellipse([cup_x - 265 + dx - 13, cup_y + 350 + dy - 13,
                   cup_x - 265 + dx + 13, cup_y + 350 + dy + 13], fill=C("#e8892f"))
    # broth surface + noodle mound + toppings in the cup
    shaded_ellipse(img, [cup_x - 335, cup_y - 135, cup_x + 335, cup_y + 55],
                   C("#b35a16"), C("#f7b733"), light=(0.4, 0.35), steps=36)
    d = ImageDraw.Draw(img)
    d.ellipse([cup_x - 335, cup_y - 135, cup_x + 335, cup_y + 55],
              outline=C("#8a3d10"), width=10)
    for _ in range(90):  # noodle squiggles in the broth
        a, rad = RNG.uniform(0, 6.28), math.sqrt(RNG.uniform(0, 1))
        x, y = cup_x + 295 * rad * math.cos(a), cup_y - 40 + 78 * rad * math.sin(a)
        w = RNG.uniform(34, 86)
        pts = [(x - w + i * w / 4, y + 13 * math.sin(i * 2.4 + RNG.uniform(0, 3))) for i in range(9)]
        thick(d, pts, RNG.choice((C("#ffe9a8"), C("#ffd76e"), C("#fff6cf"))), RNG.randint(9, 15))
    for _ in range(60):  # broth sparkle / oil droplets
        a, rad = RNG.uniform(0, 6.28), math.sqrt(RNG.uniform(0, 1))
        x, y = cup_x + 300 * rad * math.cos(a), cup_y - 40 + 80 * rad * math.sin(a)
        r = RNG.uniform(4, 11)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=C("#fff0b8"))
    # green onion rings + chili slices in cup
    for _ in range(26):
        a, rad = RNG.uniform(0, 6.28), math.sqrt(RNG.uniform(0, 1))
        x, y = cup_x + 285 * rad * math.cos(a), cup_y - 40 + 74 * rad * math.sin(a)
        d.ellipse([x - 15, y - 10, x + 15, y + 10], outline=C("#3fae4a"), width=7)
    for _ in range(10):
        a, rad = RNG.uniform(0, 6.28), math.sqrt(RNG.uniform(0, 1))
        x, y = cup_x + 270 * rad * math.cos(a), cup_y - 40 + 70 * rad * math.sin(a)
        d.ellipse([x - 16, y - 12, x + 16, y + 12], outline=C("#e03a2b"), width=8)

    # paws: left under cup, right gripping chopsticks
    def paw(cx, cy, ang=0.0):
        pts = []
        for i in range(30):
            a = 2 * math.pi * i / 30
            x, y = 118 * math.cos(a), 92 * math.sin(a)
            pts.append((cx + x * math.cos(ang) - y * math.sin(ang),
                        cy + x * math.sin(ang) + y * math.cos(ang)))
        d.polygon(pts, fill=C("#f7a94b"), outline=C("#9c4f14"), width=8)
        for i in range(3):
            x = cx - 62 + i * 62
            d.line(bez((x, cy - 62), (x - 6, cy - 20), (x - 4, cy + 8), (x, cy + 34)),
                   fill=C("#c96a1e"), width=8)
        d.ellipse([cx - 42, cy + 18, cx + 42, cy + 78], fill=C("#ffb3a0"))  # pad

    paw(925, 1745, 0.25)       # left paw tucked under the cup, clear of the label

    # ---- chopsticks + lifted noodle bundle + slurp strand ------------
    tip = (1195, 1085)          # where sticks pinch the noodles
    for off in (-34, 34):
        d.line([(tip[0] + off * 0.4, tip[1]), (1565 + off, 700 + off * 2)],
               fill=C("#7a3f16"), width=30)
        d.line([(tip[0] + off * 0.4, tip[1]), (1565 + off, 700 + off * 2)],
               fill=C("#b06a2e"), width=17)
        d.ellipse([1565 + off - 17, 700 + off * 2 - 17, 1565 + off + 17, 700 + off * 2 + 17],
                  fill=C("#e03a2b"))
    paw(1352, 918, -0.5)       # right paw gripping the sticks, drawn over them
    # hanging noodle strands from the pinch down into the cup
    for i in range(15):
        dx = (i - 7) * 17
        sway = RNG.uniform(-46, 46)
        pts = bez((tip[0] + dx * 0.5, tip[1] + 6),
                  (tip[0] + dx + sway, tip[1] + 150),
                  (cup_x + dx * 2.1 - sway, cup_y - 190),
                  (cup_x + dx * 2.4, cup_y - 55), 36)
        thick(d, pts, C("#e8b84b"), 17)
        thick(d, [(x - 4, y) for x, y in pts], C("#ffe9a8"), 10)
    # the heroic slurp strands: bundle -> mouth, with a wobble
    for dy in (0, 34, -30):
        for k, (col, wdt) in enumerate(((C("#e8b84b"), 27), (C("#ffe9a8"), 17))):
            pts = bez((tip[0] - 30, tip[1] - 20 + dy), (1085, 905 + dy - k * 8),
                      (1010, 1085 + dy - k * 8), (hx + 150, hy + 300 + dy // 3), 44)
            thick(d, pts, col, wdt)
    # a second escaped strand looping around the helmet (the comedy)
    loop = bez((hx + 430, hy - 330), (hx + 640, hy - 120), (hx + 560, hy + 190), (hx + 330, hy + 120), 44)
    thick(d, loop, C("#e8b84b"), 19)
    thick(d, [(x - 4, y - 3) for x, y in loop], C("#ffe9a8"), 11)
    ear_noodle = bez((1095, hy - 585), (1215, hy - 470), (1150, hy - 300), (1245, hy - 210), 36)
    thick(d, ear_noodle, C("#e8b84b"), 18)
    thick(d, [(x - 4, y) for x, y in ear_noodle], C("#ffe9a8"), 10)

    # ---- floating zero-g extras ---------------------------------------
    def egg(cx, cy, r, ang):
        pts = []
        for i in range(30):
            a = 2 * math.pi * i / 30
            x, y = r * math.cos(a), r * 0.8 * math.sin(a)
            pts.append((cx + x * math.cos(ang) - y * math.sin(ang),
                        cy + x * math.sin(ang) + y * math.cos(ang)))
        d.polygon(pts, fill=C("#fff7ea"), outline=C("#d9b98a"), width=7)
        d.ellipse([cx - r * 0.46, cy - r * 0.4, cx + r * 0.46, cy + r * 0.4], fill=C("#f79c1d"))
        d.ellipse([cx - r * 0.3, cy - r * 0.32, cx - r * 0.02, cy - r * 0.08], fill=C("#ffc95c"))

    def naruto(cx, cy, r):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C("#ffffff"), outline=C("#e8a0b4"), width=8)
        pts = []
        for i in range(70):
            t = i / 70
            a = t * 4.6 * math.pi
            rad = r * 0.82 * t
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        thick(d, pts, C("#ff7d9c"), max(8, r // 6))

    egg(1715, 1185, 105, 0.5)
    naruto(320, 1010, 82)
    naruto(1835, 1560, 64)
    egg(255, 620, 62, -0.7)
    # broth droplets (shiny spheres) + crumbs + onion rings adrift
    for _ in range(34):
        x, y = RNG.uniform(150, 1960), RNG.uniform(220, 1900)
        if (x - hx) ** 2 + (y - hy) ** 2 < 560 ** 2:
            continue
        r = RNG.uniform(9, 30)
        shaded_ellipse(img, [x - r, y - r, x + r, y + r], C("#c97a16"), C("#ffd76e"),
                       light=(0.36, 0.3), steps=12)
        d = ImageDraw.Draw(img)
        d.ellipse([x - r * 0.42, y - r * 0.5, x - r * 0.08, y - r * 0.16], fill=(255, 255, 255))
    for _ in range(40):
        x, y = RNG.uniform(120, 1980), RNG.uniform(180, 1960)
        if (x - hx) ** 2 + (y - hy) ** 2 < 540 ** 2:
            continue
        r = RNG.uniform(6, 17)
        d.polygon(blob_pts(x, y, r, RNG.randint(0, 9999), irr=0.5, squash=0.9, n=9),
                  fill=RNG.choice((C("#e8b84b"), C("#c97a16"), C("#f7d774"))))
    for cx, cy in ((1680, 760), (420, 1560), (1880, 1010), (180, 1330)):
        d.ellipse([cx - 34, cy - 24, cx + 34, cy + 24], outline=C("#3fae4a"), width=13)
    # steam curls rising (sideways, weightless) from the cup
    img = overlay(img, lambda od: [thick(od, bez((cup_x + dx, cup_y - 150),
                                                 (cup_x + dx - 90, cup_y - 320),
                                                 (cup_x + dx + 110, cup_y - 470),
                                                 (cup_x + dx - 30, cup_y - 650), 40),
                                         (255, 255, 255, 175), 34)
                                   for dx in (-190, -40, 130)], blur=14)
    d = ImageDraw.Draw(img)
    # motion arcs showing the slow tumble
    for box, a0, a1 in (((90, 240, 1490, 1640), 96, 140), ((90, 240, 1490, 1640), -38, 6),
                        ((150, 1590, 1750, 2050), 196, 238)):
        d.arc(box, a0, a1, fill=C("#9fd4f2"), width=10)

    # ---- light, vignette, grain ---------------------------------------
    glow(img, 420, 430, 900, C("#ffcf8a"), 46)          # warm key light
    img = overlay(img, lambda od: od.ellipse([-520, -520, S + 520, S + 520],
                                              outline=(3, 8, 18, 150), width=560), blur=80)
    out = img.resize((1024, 1024), Image.LANCZOS)
    return out


def add_grain(img, amp):
    """Deterministic fine grain; amplitude tuned so the PNG stays dense
    (real texture, several hundred KB) yet under the 1 MiB gate."""
    if amp == 0:
        return img
    rng = random.Random(987654321)
    noise = Image.frombytes("L", img.size,
                            bytes(rng.randint(128 - amp, 128 + amp)
                                  for _ in range(img.size[0] * img.size[1])))
    return ImageChops.add(img, Image.merge("RGB", (noise, noise, noise)),
                          scale=1.0, offset=-128)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = render()
    # pick the richest grain that still fits the 1 MiB gate
    best = None
    for amp in (13, 10, 8, 6, 4, 2, 0):
        buf = io.BytesIO()
        add_grain(img, amp).save(buf, "PNG", optimize=True)
        data = buf.getvalue()
        if len(data) <= 1_000_000:
            best = data
            break
        best = data
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(best)
    print(f"wrote {path}: {len(best)} bytes, 1024x1024")


if __name__ == "__main__":
    main()
