#!/usr/bin/env python3
"""Laser-cut DXFs for the plant chandelier, ready to upload to SendCutSend.

    .venv/bin/python tools/halo_dxf.py        # writes cad/halo_plate.dxf, cad/crown_plate.dxf + PNG previews

Units: millimetres ($INSUNITS = 4). Order both in 0.125" (3.18 mm) 5052 aluminium
with black powder coat. Layout convention: hexagon corners at 30 + 60k degrees,
crown cable holes at the same angles, so every cable lies in a vertical plane
through the chandelier's axis.

Halo plate (one per chandelier)
  - regular hexagonal band, 29" (737 mm) across corners, 50 mm wide
  - per corner: cable-gripper hole (top) and a pot carabiner hole (pot hangs below)
  - per side: an LED channel runs along the band centre line on the UNDERSIDE;
    two clip/screw holes for it, and a wire hole just past each channel end so
    the jumpers between channels run over the top, out of sight
Crown plate
  - 130 mm disc: 6 cable-gripper holes, centre hole for the power cord (1/8IP
    cord grip), two slots that fit a standard ceiling box's 3.5"-spaced #8-32
    screws (or two #10 wood screws into a joist, slots along the joist)
"""
import math
import pathlib

import ezdxf
from ezdxf.addons.drawing import matplotlib as dxfplot

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAD = ROOT / "cad"

# --- parameters (mm) -------------------------------------------------------
R_OUT = 368.3          # outer corner radius: 29" across corners (SendCutSend powder coat max is 30x36")
BAND = 50.0            # band width, measured perpendicular to a side
FILLET = 6.0           # corner fillet radius, outer and inner
GRIPPER_D = 6.8        # clearance for the cable gripper's 1/4-20 stud
GRIPPER_INSET = 16.0   # from the outer apex, along the corner bisector
POT_HOLE_D = 8.0       # mini carabiner / S-hook for the pot hanger
POT_INSET = 14.0       # from the inner apex, along the bisector
CHANNEL_LEN = 310.0    # LED channel per side, holds 12" (6 x 2" cuts) of each strip
CLIP_D = 3.4           # M3 clearance for channel mounting clips
CLIP_OFFSET = 90.0     # clip holes at +/- this from the side midpoint
WIRE_D = 6.0           # jumper wire pass-through
WIRE_GAP = 8.0         # wire hole centre this far past the channel end

CROWN_D = 130.0
CROWN_CABLE_R = 38.0   # gripper nuts sit inside a 4" ceiling box opening
CORD_D = 10.5          # 1/8IP threaded cord grip
BOX_SCREW_SPACING = 88.9   # 3.5" ceiling box ears
SLOT_W, SLOT_LEN = 4.6, 8.0

COS30 = math.cos(math.radians(30))
CORNER_ANGLES = [math.radians(30 + 60 * k) for k in range(6)]


def polar(r, a):
    return (r * math.cos(a), r * math.sin(a))


def rounded_hexagon(msp, r_apex, fillet, layer):
    """Closed polyline: regular hexagon (corners at CORNER_ANGLES) with filleted corners."""
    # Interior angle 120 deg: tangent points sit fillet*tan(30) from the apex
    # along each edge; the arc sweeps 60 deg, bulge = tan(60/4).
    t = fillet * math.tan(math.radians(30))
    bulge = math.tan(math.radians(15))
    pts = []
    for a in CORNER_ANGLES:
        apex = polar(r_apex, a)
        prev_apex = polar(r_apex, a - math.radians(60))
        next_apex = polar(r_apex, a + math.radians(60))

        def toward(p, q, dist):
            dx, dy = q[0] - p[0], q[1] - p[1]
            n = math.hypot(dx, dy)
            return (p[0] + dx / n * dist, p[1] + dy / n * dist)

        p_in = toward(apex, prev_apex, t)
        p_out = toward(apex, next_apex, t)
        pts.append((p_in[0], p_in[1], 0, 0, bulge))    # arc from p_in to p_out (CCW)
        pts.append((p_out[0], p_out[1], 0, 0, 0))
    msp.add_lwpolyline(pts, format="xyseb", close=True, dxfattribs={"layer": layer})


def slot(msp, cx, cy, length, width, angle, layer):
    """Obround slot centred at (cx, cy), long axis at `angle` radians."""
    h, r = length / 2, width / 2
    ux, uy = math.cos(angle), math.sin(angle)
    nx, ny = -uy, ux
    p = [(cx + ux * h + nx * r, cy + uy * h + ny * r),
         (cx - ux * h + nx * r, cy - uy * h + ny * r),
         (cx - ux * h - nx * r, cy - uy * h - ny * r),
         (cx + ux * h - nx * r, cy + uy * h - ny * r)]
    msp.add_lwpolyline([(*p[0], 0, 0, 0), (*p[1], 0, 0, 1), (*p[2], 0, 0, 0), (*p[3], 0, 0, 1)],
                       format="xyseb", close=True, dxfattribs={"layer": layer})


def new_doc():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.header["$INSUNITS"] = 4
    doc.layers.add("CUT", color=7)
    return doc


def halo():
    doc = new_doc()
    msp = doc.modelspace()
    r_in = R_OUT - BAND / COS30
    rounded_hexagon(msp, R_OUT, FILLET, "CUT")
    rounded_hexagon(msp, r_in, FILLET, "CUT")

    r_center = R_OUT - (BAND / 2) / COS30           # band centre-line corner radius
    side = r_center                                  # hexagon side = circumradius
    assert CHANNEL_LEN + 2 * (WIRE_GAP + WIRE_D) < side, "channel too long for the side"
    for k, a in enumerate(CORNER_ANGLES):
        msp.add_circle(polar(R_OUT - GRIPPER_INSET, a), GRIPPER_D / 2, dxfattribs={"layer": "CUT"})
        msp.add_circle(polar(r_in + POT_INSET, a), POT_HOLE_D / 2, dxfattribs={"layer": "CUT"})
        # side k runs from corner k to corner k+1 along the band centre line
        p0 = polar(r_center, a)
        p1 = polar(r_center, a + math.radians(60))
        ux, uy = (p1[0] - p0[0]) / side, (p1[1] - p0[1]) / side
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        for s in (-1, 1):
            msp.add_circle((mid[0] + s * CLIP_OFFSET * ux, mid[1] + s * CLIP_OFFSET * uy), CLIP_D / 2,
                           dxfattribs={"layer": "CUT"})
            d = CHANNEL_LEN / 2 + WIRE_GAP
            msp.add_circle((mid[0] + s * d * ux, mid[1] + s * d * uy), WIRE_D / 2,
                           dxfattribs={"layer": "CUT"})
    return doc


def crown():
    doc = new_doc()
    msp = doc.modelspace()
    msp.add_circle((0, 0), CROWN_D / 2, dxfattribs={"layer": "CUT"})
    msp.add_circle((0, 0), CORD_D / 2, dxfattribs={"layer": "CUT"})
    for a in CORNER_ANGLES:
        msp.add_circle(polar(CROWN_CABLE_R, a), GRIPPER_D / 2, dxfattribs={"layer": "CUT"})
    for s in (-1, 1):
        slot(msp, s * BOX_SCREW_SPACING / 2, 0, SLOT_LEN, SLOT_W, 0.0, "CUT")
    return doc


def save(doc, name):
    CAD.mkdir(exist_ok=True)
    doc.saveas(CAD / f"{name}.dxf")
    dxfplot.qsave(doc.modelspace(), str(CAD / f"{name}.png"), bg="#FFFFFF", fg="#000000", dpi=150)
    print("wrote", CAD / f"{name}.dxf")


if __name__ == "__main__":
    r_in = R_OUT - BAND / COS30
    area = 3 * math.sqrt(3) / 2 * (R_OUT ** 2 - r_in ** 2) / 1e6
    print(f"halo: {2 * R_OUT:.0f} mm across corners, {2 * R_OUT * COS30:.0f} mm across flats, "
          f"band area {area:.3f} m^2 -> {area * 3.175e-3 * 2680:.2f} kg in 1/8\" aluminium")
    save(halo(), "halo_plate")
    save(crown(), "crown_plate")
