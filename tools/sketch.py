#!/usr/bin/env python3
"""Perspective line sketch of the plant chandelier, used as the ControlNet
guide for the photoreal render (render.py), plus a dimensioned side view.

Design: a flat hexagonal halo (laser-cut aluminium plate, LED channels under
each side, light facing down) hung by six cables to a ceiling crown; one
self-watering pot hangs from each corner at staggered drops.

All dimensions in metres. z is up, floor at 0.

    python tools/sketch.py      # writes images/guide.png, images/side_view.png
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path(__file__).resolve().parent.parent / "images"

# --- geometry (keep in sync with docs/DESIGN.md and tools/halo_dxf.py) -----
CEILING_Z = 2.59            # 8'6" ceiling
HALO_Z = 1.98               # underside of halo
HALO_R = 0.3683             # corner radius: 29" across corners
HALO_T = 0.025              # plate + channel thickness as drawn
CROWN_R = 0.04
POT_R, POT_H = 0.075, 0.13  # ~6" hanging pot
POT_DROPS = [0.16, 0.23, 0.18, 0.25, 0.17, 0.21]   # halo underside -> pot rim
TABLE_Z = 0.45              # coffee table

# --- camera ---------------------------------------------------------------
CAM = (0.30, -2.5, 1.45)
LOOK = (0.0, 0.0, 1.88)
F = 1450.0                  # focal length in px
W = H = 1024


def _norm(v):
    m = math.sqrt(sum(c * c for c in v))
    return tuple(c / m for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


FWD = _norm(tuple(l - c for l, c in zip(LOOK, CAM)))
RIGHT = _norm(_cross(FWD, (0, 0, 1)))
UP = _cross(RIGHT, FWD)


def proj(p):
    d = tuple(a - b for a, b in zip(p, CAM))
    x = sum(a * b for a, b in zip(d, RIGHT))
    y = sum(a * b for a, b in zip(d, UP))
    z = sum(a * b for a, b in zip(d, FWD))
    return (W / 2 + F * x / z, H / 2 - F * y / z)


def circle(r, z, n=60, cx=0.0, cy=0.0):
    return [proj((cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z))
            for i in range(n + 1)]


def corners(r=HALO_R, phase=0.0):
    return [(r * math.cos(phase + k * math.pi / 3), r * math.sin(phase + k * math.pi / 3)) for k in range(6)]


def guide():
    img = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(img)
    wh = (255, 255, 255)

    d.line([proj((-3, 1.6, CEILING_Z)), proj((3, 1.6, CEILING_Z))], fill=wh, width=2)
    d.line(circle(CROWN_R, CEILING_Z - 0.03), fill=wh, width=3)
    d.line(circle(CROWN_R, CEILING_Z - 0.005), fill=wh, width=2)

    cs = corners()
    # suspension cables, crown -> each halo corner
    for (x, y) in cs:
        a = math.atan2(y, x)
        d.line([proj((CROWN_R * .7 * math.cos(a), CROWN_R * .7 * math.sin(a), CEILING_Z - 0.03)),
                proj((x, y, HALO_Z + HALO_T))], fill=wh, width=2)

    # hexagonal halo: top outline, bottom outline, inner edge of the band
    for z in (HALO_Z, HALO_Z + HALO_T):
        d.line([proj((x, y, z)) for (x, y) in cs + cs[:1]], fill=wh, width=4)
    inner = corners(HALO_R - 0.05)
    d.line([proj((x, y, HALO_Z)) for (x, y) in inner + inner[:1]], fill=wh, width=3)

    # pots, back to front so nearer pots occlude farther ones
    order = sorted(range(6), key=lambda k: -cs[k][1])
    for k in order:
        x, y = cs[k]
        rim = HALO_Z - POT_DROPS[k]
        hook = rim + 0.10
        d.line([proj((x, y, HALO_Z)), proj((x, y, hook))], fill=wh, width=2)
        for j in range(3):
            a = 2 * math.pi * j / 3 + 0.4
            d.line([proj((x, y, hook)), proj((x + POT_R * math.cos(a), y + POT_R * math.sin(a), rim))],
                   fill=wh, width=1)
        top = circle(POT_R, rim, 40, x, y)
        bot = circle(POT_R * 0.8, rim - POT_H, 40, x, y)
        l, r_ = proj((x - POT_R, y, rim)), proj((x + POT_R, y, rim))
        lb, rb = proj((x - POT_R * .8, y, rim - POT_H)), proj((x + POT_R * .8, y, rim - POT_H))
        d.polygon([l, r_, rb, lb], fill="black")
        d.polygon(bot, fill="black")
        d.line(top, fill=wh, width=3)
        d.line([l, lb], fill=wh, width=3)
        d.line([r_, rb], fill=wh, width=3)
        d.line(bot[len(bot) // 2:], fill=wh, width=3)
        # a few trailing vines from the front pots only
        if y < 0.1:
            for j, dx in enumerate((-0.05, 0.0, 0.055)):
                L = 0.28 + 0.12 * ((j + k) % 3)
                pts = [proj((x + dx + 0.018 * math.sin(t * 10 + j + k), y - POT_R, rim - t))
                       for t in [i * L / 30 for i in range(31)]]
                d.line(pts, fill=wh, width=2)

    img.save(OUT / "guide.png")


def mockup():
    """Crude colour painting from the same camera: the img2img starting point
    for render.py, so SDXL keeps the black hexagon, white pots and green vines."""
    import random
    from PIL import ImageChops, ImageFilter
    rnd = random.Random(7)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    horizon = proj((0, 1.6, CEILING_Z))[1]
    for yy in range(H):                      # warm dusk wall, lighter near the halo
        t = yy / H
        d.line([(0, yy), (W, yy)], fill=(int(150 - 60 * t), int(125 - 55 * t), int(100 - 50 * t)))
    d.rectangle([0, 0, W, horizon], fill=(225, 220, 210))          # ceiling
    glow = Image.new("RGB", (W, H), "black")
    gd = ImageDraw.Draw(glow)
    cx, cy = proj((0, 0, HALO_Z - 0.5))
    gd.ellipse([cx - 380, cy - 330, cx + 380, cy + 420], fill=(120, 95, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = ImageChops.add(img, glow)
    d = ImageDraw.Draw(img)
    cs = corners()
    d.polygon(circle(CROWN_R, CEILING_Z - 0.02, 40), fill=(20, 20, 20))
    for (x, y) in cs:
        a = math.atan2(y, x)
        d.line([proj((CROWN_R * .7 * math.cos(a), CROWN_R * .7 * math.sin(a), CEILING_Z - 0.03)),
                proj((x, y, HALO_Z + HALO_T))], fill=(90, 90, 90), width=2)
    d.polygon([proj((x, y, HALO_Z + HALO_T)) for (x, y) in cs], fill=(18, 18, 18))
    inner = corners(HALO_R - 0.05)
    d.polygon([proj((x, y, HALO_Z + HALO_T)) for (x, y) in inner], fill=(225, 220, 210))
    # glowing diffuser strip on the underside (visible on the near sides)
    mid = corners(HALO_R - 0.025)
    for k in range(6):
        p0, p1 = mid[k], mid[(k + 1) % 6]
        if (p0[1] + p1[1]) / 2 < 0.05:
            d.line([proj((*p0, HALO_Z)), proj((*p1, HALO_Z))], fill=(255, 236, 200), width=7)
    greens = [(46, 110, 40), (70, 140, 50), (35, 90, 45), (95, 150, 60), (60, 120, 35)]
    order = sorted(range(6), key=lambda k: -cs[k][1])
    for k in order:
        x, y = cs[k]
        rim = HALO_Z - POT_DROPS[k]
        hook = rim + 0.10
        d.line([proj((x, y, HALO_Z)), proj((x, y, hook))], fill=(70, 70, 70), width=2)
        # trailing vines: chains of leaves
        for j in range(5):
            ang = 2 * math.pi * j / 5 + k
            vx, vy = x + POT_R * 0.9 * math.cos(ang), y + POT_R * 0.9 * math.sin(ang)
            L = 0.25 + 0.25 * rnd.random()
            for i in range(14):
                t = i * L / 14
                px, py = proj((vx + 0.02 * math.sin(t * 12 + j), vy, rim - 0.02 - t))
                r = 9 - i * 0.35
                d.ellipse([px - r, py - r * 0.7, px + r, py + r * 0.7], fill=rnd.choice(greens))
        l, r_ = proj((x - POT_R, y, rim)), proj((x + POT_R, y, rim))
        lb, rb = proj((x - POT_R * .8, y, rim - POT_H)), proj((x + POT_R * .8, y, rim - POT_H))
        d.polygon([l, r_, rb, lb], fill=(236, 233, 226))
        d.polygon(circle(POT_R * 0.8, rim - POT_H, 40, x, y), fill=(225, 222, 214))
        # foliage mound spilling over the rim
        for i in range(26):
            a = rnd.random() * 2 * math.pi
            rr = POT_R * (0.3 + 0.9 * rnd.random())
            px, py = proj((x + rr * math.cos(a), y + rr * math.sin(a), rim + 0.01 + 0.07 * rnd.random()))
            r = 10 + 8 * rnd.random()
            d.ellipse([px - r, py - r * 0.75, px + r, py + r * 0.75], fill=rnd.choice(greens))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    img.save(OUT / "mockup.png")


def side_view():
    """Dimensioned front elevation (orthographic, looking at a flat side)."""
    s = 360  # px per metre
    w, h = 1000, 1100
    img = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    cx = 430

    def X(x):
        return cx + x * s

    def Y(z):
        return 60 + (CEILING_Z - z) * s

    k = (60, 60, 60)
    grey = (120, 120, 120)
    blue = (0, 90, 200)
    d.line([(30, Y(CEILING_Z)), (w - 30, Y(CEILING_Z))], fill=k, width=3)
    d.text((34, Y(CEILING_Z) - 26), "ceiling (8'6\")", fill=k, font=font)
    d.rectangle([X(-CROWN_R), Y(CEILING_Z), X(CROWN_R), Y(CEILING_Z - 0.03)], outline=k, width=2)
    d.text((X(0.06), Y(CEILING_Z) + 4), "crown plate + hook into joist", fill=k, font=font)
    xs = [-HALO_R, -HALO_R / 2, HALO_R / 2, HALO_R]       # corners seen from a flat side
    for x in xs:
        d.line([(X(x * 0.1), Y(CEILING_Z - 0.03)), (X(x), Y(HALO_Z + HALO_T))], fill=grey, width=1)
    d.rectangle([X(-HALO_R), Y(HALO_Z + HALO_T), X(HALO_R), Y(HALO_Z)], fill=(30, 30, 30))
    for i in range(16):
        x = -HALO_R + 0.02 + i * (2 * HALO_R - 0.04) / 15
        d.line([(X(x), Y(HALO_Z)), (X(x * 1.15), Y(HALO_Z - 0.55))], fill=(255, 200, 110), width=1)
    d.text((X(HALO_R) + 10, Y(HALO_Z + HALO_T) - 8),
           "hex halo, 29\" across corners\nhigh-CRI LED channels face down", fill=k, font=font)
    drops = [POT_DROPS[3], POT_DROPS[2], POT_DROPS[1], POT_DROPS[0]]
    for x, drop in zip(xs, drops):
        rim = HALO_Z - drop
        d.line([(X(x), Y(HALO_Z)), (X(x), Y(rim + 0.10))], fill=grey, width=2)
        d.line([(X(x), Y(rim + 0.10)), (X(x - POT_R), Y(rim))], fill=grey, width=1)
        d.line([(X(x), Y(rim + 0.10)), (X(x + POT_R), Y(rim))], fill=grey, width=1)
        d.polygon([(X(x - POT_R), Y(rim)), (X(x + POT_R), Y(rim)), (X(x + POT_R * .8), Y(rim - POT_H)),
                   (X(x - POT_R * .8), Y(rim - POT_H))], outline=(150, 95, 60), width=3)
        for j, dx in enumerate((-0.045, 0.0, 0.05)):
            L = 0.25 + 0.12 * ((j + int(x * 20)) % 3)
            d.line([(X(x + dx), Y(rim - POT_H * 0.5)), (X(x + dx + 0.02), Y(rim - POT_H - L))],
                   fill=(40, 140, 60), width=3)
        for j in (-1, 1):   # foliage mound
            d.ellipse([X(x + j * 0.04 - 0.05), Y(rim + 0.07), X(x + j * 0.04 + 0.05), Y(rim - 0.01)],
                      outline=(40, 140, 60), width=2)
    d.text((X(HALO_R) + 40, Y(HALO_Z - 0.42)), "6 self-watering pots, one per corner,\n"
           "staggered 6-10\" below the halo,\nclip off to water", fill=k, font=font)

    def dim(z1, z2, x, label):
        d.line([(X(x), Y(z1)), (X(x), Y(z2))], fill=blue, width=2)
        for z in (z1, z2):
            d.line([(X(x) - 8, Y(z)), (X(x) + 8, Y(z))], fill=blue, width=2)
        d.text((X(x) + 10, (Y(z1) + Y(z2)) / 2 - 10), label, fill=blue, font=font)

    dim(CEILING_Z, HALO_Z, -1.0, f"{(CEILING_Z - HALO_Z) / 0.0254:.0f}\" (adjustable)")
    dim(HALO_Z, HALO_Z - max(POT_DROPS), -1.0, f"{max(POT_DROPS) / 0.0254:.0f}\" max")
    dim(HALO_Z - max(POT_DROPS) - POT_H, 0, -1.0,
        f"{(HALO_Z - max(POT_DROPS) - POT_H) / 0.0254:.0f}\" pot bottom\nto floor")
    d.line([(30, Y(0)), (w - 30, Y(0))], fill=k, width=3)
    d.text((34, Y(0) + 6), "floor", fill=k, font=font)
    d.rectangle([X(-0.6), Y(TABLE_Z), X(0.6), Y(TABLE_Z - 0.04)], fill=(170, 130, 90))
    for x in (-0.55, 0.55):
        d.line([(X(x), Y(TABLE_Z - 0.04)), (X(x), Y(0))], fill=(170, 130, 90), width=6)
    d.text((X(-0.6), Y(TABLE_Z) - 26), "coffee table", fill=k, font=font)
    img.save(OUT / "side_view.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    guide()
    mockup()
    side_view()
    print("wrote", OUT / "guide.png", OUT / "side_view.png")
