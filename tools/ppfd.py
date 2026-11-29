#!/usr/bin/env python3
"""Estimate plant light (PPFD, DLI) and table illuminance under the halo.

Model: each of the six 310 mm channels is a Lambertian line source facing
straight down. For a plane parallel to the emitter at depth h, a length
element dl at distance r gives dE = (Phi'/pi) * (h/r) * (h/r) / r^2 dl.
Numerically integrated, so corners and the hexagon's other sides are included.

    .venv/bin/python tools/ppfd.py     # prints the table and writes images/ppfd_map.png

Inputs to check against the strips you actually buy:
  LM_PER_M     Waveform CENTRIC HOME 2700K datasheet: 450 lm/ft = 1476 lm/m;
               the 5000K is assumed the same.
  UMOL_PER_LM  ~0.014 umol/s per lumen for 95-CRI white at 2700-5000K
               (rule of thumb, +/-10%; warmer is a bit higher per lumen
               than the photopic number suggests, cooler a bit lower).
  DIFFUSER     opal diffuser transmission.
"""
import math
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent

R_OUT = 0.3683                    # keep in sync with tools/halo_dxf.py
BAND = 0.050
CHANNEL_LEN = 0.305
LM_PER_M = 1476.0                 # per strip, full power
STRIPS = 2                        # 2700 K + 5000 K side by side
DIFFUSER = 0.75                   # SuperLightingLED opal is quoted 60-65%; frosted ~80-85%
UMOL_PER_LM = 0.014
PHOTOPERIOD_H = 13            # ESPHome default day 07:00-20:00

R_C = R_OUT - (BAND / 2) / math.cos(math.radians(30))   # band centre-line corner radius
CORNERS = [(R_C * math.cos(math.radians(30 + 60 * k)), R_C * math.sin(math.radians(30 + 60 * k)))
           for k in range(6)]


def segments(n=200):
    """Points (x, y) and element length along all six channels."""
    pts = []
    for k in range(6):
        (x0, y0), (x1, y1) = CORNERS[k], CORNERS[(k + 1) % 6]
        side = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / side, (y1 - y0) / side
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        for s in np.linspace(-CHANNEL_LEN / 2, CHANNEL_LEN / 2, n):
            pts.append((mx + s * ux, my + s * uy))
    return np.array(pts), CHANNEL_LEN / n


def lux(x, y, h, level=1.0):
    """Illuminance (lx) at points (x, y) on a plane h metres below the strips."""
    src, dl = segments()
    phi = LM_PER_M * STRIPS * DIFFUSER * level           # lm per metre of channel
    dx = x[..., None] - src[:, 0]
    dy = y[..., None] - src[:, 1]
    r2 = dx * dx + dy * dy + h * h
    return (phi / math.pi * h * h / r2 ** 2 * dl).sum(-1)


def main():
    total_lm = LM_PER_M * STRIPS * DIFFUSER * CHANNEL_LEN * 6
    print(f"halo output at full power: {total_lm:.0f} lm, PPF ~{total_lm * UMOL_PER_LM:.0f} umol/s")
    print(f"{'depth below LEDs':>18} | {'PPFD under a corner pot':>24} | {'PPFD under mid-side':>20} | DLI corner ({PHOTOPERIOD_H} h)")
    for h in (0.10, 0.15, 0.25, 0.35):
        cx, cy = CORNERS[0]
        mid = ((CORNERS[0][0] + CORNERS[1][0]) / 2, (CORNERS[0][1] + CORNERS[1][1]) / 2)
        # average over a 15 cm-radius foliage disc centred under the corner
        a = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        rr = np.array([0.0, 0.07, 0.15])
        X = cx + (rr[:, None] * np.cos(a)).ravel()
        Y = cy + (rr[:, None] * np.sin(a)).ravel()
        p_corner = lux(X, Y, h).mean() * UMOL_PER_LM
        p_mid = lux(np.array(mid[0]), np.array(mid[1]), h) * UMOL_PER_LM
        dli = p_corner * PHOTOPERIOD_H * 3600 / 1e6
        print(f"{h * 100:>15.0f} cm | {p_corner:>18.0f} umol | {float(p_mid):>14.0f} umol | {dli:.1f} mol/m2/d")
    table_h = 1.98 - 0.45                                # halo underside to coffee-table top
    centre = float(lux(np.array(0.0), np.array(0.0), table_h))
    print(f"coffee table ({table_h:.2f} m below), centre: {centre:.0f} lx at full, "
          f"{centre * 0.35:.0f} lx at evening 35% (ignoring shading by pots)")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    h = 0.25
    g = np.linspace(-0.55, 0.55, 221)
    X, Y = np.meshgrid(g, g)
    P = lux(X, Y, h) * UMOL_PER_LM
    fig, ax = plt.subplots(figsize=(6.4, 5.4), dpi=130)
    im = ax.imshow(P, extent=[g[0] * 100, g[-1] * 100, g[0] * 100, g[-1] * 100], origin="lower",
                   cmap="Greens", vmin=0)
    cs = ax.contour(X * 100, Y * 100, P, levels=[25, 50, 100, 150], colors="#33333380", linewidths=0.8)
    ax.clabel(cs, fmt="%d", fontsize=8)
    for (x0, y0), (x1, y1) in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
        ax.plot([x0 * 100, x1 * 100], [y0 * 100, y1 * 100], color="#222222", lw=1)
    for (x, y) in CORNERS:
        ax.add_patch(plt.Circle((x * 100, y * 100), 7.5, fill=False, ls="--", lw=1, color="#555555"))
    ax.set_title(f"PPFD 25 cm below the halo, full power (µmol/m²/s)", fontsize=11, loc="left")
    ax.set_xlabel("cm")
    ax.set_ylabel("cm")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    cb = fig.colorbar(im, ax=ax, shrink=0.85)
    cb.outline.set_visible(False)
    fig.text(0.01, 0.01, "Line = halo channels; dashed circles = 6\" pots under the corners. "
             "Model, not a measurement.", fontsize=7.5, color="#555555")
    fig.tight_layout()
    out = ROOT / "images" / "ppfd_map.png"
    fig.savefig(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
