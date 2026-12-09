#!/usr/bin/env python3
"""Fit-test pieces for the snap-fit barbs with the SL-1000 (2026-12-06).

v7's barbs (12 mm tip to tip in the 14.5 mm upper slot, so each one stands 1.25 mm into the slot)
latch the SL-300 well. With the SL-1000 the fit is very tight side to side. On the m21 saddle the
arms can't flex: the rails are thickened (RAIL_EXTRA) and tied together by the backbone behind the
flange channel, and the saddle prints at 100% infill. So every insert forces the light's tongue
past barbs that can't move out of its way, which the user thinks weakened the lip before it came
off on a hard bump. A standalone v7 receiver (1.6 mm walls, open back) flexes far more and would
not test this.

Each gauge is therefore cut from the real m21 saddle: the receiver's lip, slot, barbs, thickened
rails and the backbone behind the channel, down to the backbone's back face, over the receiver's
full length. Only the barb tip-to-tip gap changes; the slot, the ledge 5 mm below the top, the
1 mm tip flat and the sharp ledge corners stay v7's. The flange channel stays open at both ends,
as on the saddle.

Print them like the saddle: lip face down, 100% infill, same PETG. Snap an SL-1000 into each one,
the narrowest gap first. The right gap still clicks and holds the light until the release is
pressed, and the light goes in and out without forcing.

Writes out/barb_gauge/barb_gauge_<gap>.stl and out/barb_gauge/barb_gauges_all.stl (all on one
plate).

Usage:  .venv/bin/python barb_gauge.py
"""
from pathlib import Path

import numpy as np
from manifold3d import Manifold

import shredlight_mount as receiver
import truck_mount as t

GAPS = (12.5, 13.0, 13.5, 14.0)   # barb tip to tip, mm; v7 is 12.0, the upper slot 14.5
SPACING = 45.0                     # centre to centre on the combined plate
TEXT_H = 4.0                       # gap engraved on the backbone's back face
TEXT_D = 0.6
CUT_INSET = 0.05                   # back cut this far inside the backbone's back face
TEXT_Y = 14.0                      # its centre this far from the receiver's closed (tail) end


def receiver_section(saddle, rrot, roff):
    """The saddle in the receiver's frame, cut to the receiver's length and the backbone's depth."""
    inv = np.column_stack([rrot.T, -rrot.T @ roff])
    local = saddle.transform(inv)
    _, lo, hi, _, gap = t.receiver_dims()
    # The deepest flat of the backbone over the channel roof: everything from there to the face.
    roof = gap  # upper bound; find the real channel roof from the saddle itself, mid-length
    probe = Manifold.cube([0.2, 0.2, 100]).translate([-0.1, (lo[1] + hi[1]) / 2 - 0.1, -100 + gap])
    hit = (local ^ probe)
    zs = np.asarray(hit.to_mesh().vert_properties)[:, 2]
    roof = zs[zs < gap - 0.01].max()                  # top of the solid under the channel's centre
    # The backbone's own back face lies exactly on roof - BACKBONE_BRIDGE; cutting on that plane
    # leaves zero-area slivers a slicer then 'repairs', so cut CUT_INSET inside the solid.
    z0 = roof - t.BACKBONE_BRIDGE + CUT_INSET
    x0, x1 = lo[0] - t.RAIL_EXTRA - 0.01, hi[0] + t.RAIL_EXTRA + 0.01
    keep = Manifold.cube([x1 - x0, hi[1] - lo[1], hi[2] - z0 + 0.01]).translate([x0, lo[1], z0])
    return local ^ keep, z0


def engrave(m, text, z0, lo, hi):
    """Gap value cut into the back face (up as printed), clear of the screw driver's hole."""
    tc = receiver.label(text)   # sized for the lip; rescale to TEXT_H and move to the back
    b = np.array(tc.bounding_box()).reshape(2, 3)
    s = TEXT_H / (b[1, 1] - b[0, 1])
    tc = tc.translate(list(-(b[0] + b[1]) / 2)).scale([s, s, 1])
    tb = np.array(tc.bounding_box()).reshape(2, 3)
    return m - tc.translate([0, lo[1] + TEXT_Y, z0 + TEXT_D - tb[1, 2]])


def gauge(gap):
    # Gauges were cut from m21 (receiver v7); patch the base version's gap for each one.
    v7 = receiver.VERSIONS[receiver.CURRENT]
    saved = dict(v7)
    v7["barb_gap"] = gap
    # m23 moved the platform forward and added a tail support, m24 a floor; the gauges stay m21/m22 sections.
    layout = t.PLATFORM_FORWARD, t.TAIL_SUPPORT, t.CHANNEL_FLOOR, t.POCKET_REACH
    t.PLATFORM_FORWARD, t.TAIL_SUPPORT, t.CHANNEL_FLOOR, t.POCKET_REACH = 0.0, 0.0, False, 0.0
    try:
        parts, _, rrot, roff = t.right_parts()
        m, z0 = receiver_section(parts["saddle"], rrot, roff)
        _, lo, hi, _, _ = t.receiver_dims()
        m = engrave(m, f"{gap:g}", z0, lo, hi)
    finally:
        v7.clear()
        v7.update(saved)
        t.PLATFORM_FORWARD, t.TAIL_SUPPORT, t.CHANNEL_FLOOR, t.POCKET_REACH = layout
    # Lip face down on the bed, as the saddle prints.
    m = m.mirror([0, 0, 1])
    lo_ = np.array(m.bounding_box()).reshape(2, 3)[0]
    return m.translate([0, 0, -lo_[2]])


def main():
    out = Path("out/barb_gauge")
    out.mkdir(parents=True, exist_ok=True)
    plate = None
    for i, gap in enumerate(GAPS):
        m = gauge(gap)
        assert len(m.decompose()) == 1, f"gauge {gap} is not one piece"
        assert t.check_mesh(m, f"barb_gauge_{gap:g}") == (0, 0), "mesh a slicer would repair"
        receiver.write_stl(m, out / f"barb_gauge_{gap:g}.stl")
        lo, hi = np.array(m.bounding_box()).reshape(2, 3)
        each = (14.5 - gap) / 2
        print(f"barb_gauge_{gap:g}.stl  barb {each:.2f} mm per side (v7 1.25)  "
              f"{hi[0] - lo[0]:.1f} x {hi[1] - lo[1]:.1f} x {hi[2] - lo[2]:.1f} mm  {m.volume() / 1000:.2f} cm^3")
        m = m.translate([i * SPACING, 0, 0])
        plate = m if plate is None else plate + m
    receiver.write_stl(plate, out / "barb_gauges_all.stl")
    print("barb_gauges_all.stl")


if __name__ == "__main__":
    main()
