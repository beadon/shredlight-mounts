#!/usr/bin/env python3
"""Dummy of the Radium Mach One S charging-port cover, for fitting the rear light bar around it.

The real cover is a rubber plug that fills the recess around the charging port, behind hole A.
Seen from above, its front (nose-side) edge is the long one, curved in slightly (a flat middle and
a curve up to each corner); its sides bow outward and narrow to a short flat back edge. Two finger
recesses in its top, near the front edge, are how it's pulled out, and the r5 light bar covers
them. This dummy is printed to check the fit in the recess, and placed in rear_mount.py's assembly
to plan a way out from under the light bar.

Measured with calipers (photos, 2026-11-21): see the constants. It sits flush with the surface
around it; the port hole underneath is blind, under a 4.00 mm top skin. The real cover's two front
curves differ slightly (likely a moulding quirk); the dummy makes them mirror images.

Frame: x across the board, y along the board, z up; the cover's top face at z = 0, its front
corners on y = 0, and the cover running back toward -y. rear_mount.py places it.

Usage:  .venv/bin/python charge_cover.py [outdir]
"""
import sys
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold, OpType
from matplotlib.path import Path as MplPath

import shredlight_mount as receiver

VERSION = 6

# Width across the cover at distances back from its front corners (calipers, 2026-11-21)
WIDTHS = [(0.0, 51.70), (10.0, 47.83), (20.0, 43.6), (25.0, 37.0), (30.0, 22.0)]
BACK_FLAT = 14.0     # flat back edge (user, ~14)
DEPTH = 31.65        # front corners to the back edge (calipers)
FRONT_DIP = 3.2      # the front edge's flat middle sits this far behind its corners (user)
FRONT_FLAT = 24.0    # width of that flat middle (ESTIMATE from photos)
CORNER_R = 2.0       # outer corner rounding (user: 3 looked too chunky, 2026-11-21)
THICK = 12.4         # thickness at the front (calipers, read from the photo as ~12.4)
TAIL_THICK = 9.0     # thickness at the back: the top curves down toward it (user, approximate)
SKIN = 4.0           # the top skin, and the finger holes' floors (user)
# Underside: a "butterfly" stands down to the bottom, set well in from the outside edge (a moat
# round it, hollow up to the top skin, no rim): the outline inset by MOAT_SIDE at the sides and
# MOAT_END at the front and back, corners rounded, with a notch at the back between the two wings,
# NOTCH_W across where they meet the ring round the port hole. The wings are thin shells: below the
# top skin each finger hole widens out to within WING_WALL of the butterfly's edge, the notch and
# the port hole (the user, 2026-11-22: thick inner walls were what made v3-v4 look like a blob).
# (photos and calipers, 2026-11-22. v1-v2: separate oval wings and a free-standing ring, 13.08
# apart where the real one measures 11.23; v3 filled the underside to 2.5 from the edge and v4's
# first try grew the wings out from the finger holes: both "a blob", the wings lost.)
MOAT_SIDE = 6.0      # outside edge to the butterfly, sides (ESTIMATE from photos: ~35 across)
MOAT_END = 3.5       # outside edge to the butterfly, front and back (ESTIMATE: ~21.5 long)
WING_CORNER_R = 3.0  # the wings' rounded outer corners, seen from below (ESTIMATE)
WING_WALL = 1.5      # the wings' shell (ESTIMATE)
NOTCH_W = 11.23      # between the wings, where they meet the ring (calipers)
NOTCH_R = 2.0        # the notch's rounded inside corners (ESTIMATE)
RING_T = 1.5         # wall round the port hole, seen where the notch exposes it (calipers, 2026-11-22)
EDGE_R = 1.0         # the top face's outside edge is rounded (ESTIMATE)

# v5 on the board (photos, 2026-11-29): it sat 1-2 mm proud of the recess, held up by the walls
# round the port hole standing too deep, and its front (long) edge overhung the recess's front edge
# by ~1 mm. v6 trims the dummy only: outline() stays the measured cover, which rear_mount.py uses
# for the recess and the light bar's clearance.
BOTTOM_TRIM = 1.5    # off the underside's walls (butterfly and port ring): v5 floated 1-2 mm
FRONT_TRIM = 1.0     # off the front edge, all along it: v5 overhung ~1 mm

# Finger recesses, mirror images, one each side. The outer wall follows the side FINGER_EDGE in
# from the cover's edge, the front wall follows the front edge FINGER_FROM in, and the inner walls
# run straight along the board, FINGER_GAP apart (user). Flat floors SKIN above the bottom (user),
# so they're ~8 deep at the front and shallower toward the back, following the top's curve.
FINGER_EDGE = 4.0    # outer wall in from the cover's side (user, 2026-11-21)
FINGER_FROM = 3.33   # front wall in from the front edge: the thinnest wall there (calipers, 2026-11-21)
FINGER_GAP = 17.0    # between the two recesses' inner walls (user, 2026-11-21)
FINGER_L = 18.12     # front to back (calipers, 2026-11-21; its rounded corners make it approximate)
FINGER_FLOOR_R = 1.5  # the walls round into the floor (user, 2026-11-29: '1mm ? 2mm ?')
FLOOR_ANGLE = 60.0    # ... and the round's last part is straight at this, to print unsupported
FLARE_ANGLE = 60.0    # chamfer under the top skin's overhang, from the bed, to print top face up
                      # (45: supports along it, the bent skin tilts it; 55: supports at the front
                      # corners, where the two faces meet in a ridge shallower than either)
FINGER_MESH = 0.15   # the recess walls' mesh size (a level set)
FINGER_CORNER_R = 1.5  # rounded corners of the recess, seen from above (v1-v2's 3.0 made them
                       # slots; the real one's front end is 11.77 across, user 2026-11-22)

# Hole in the underside that the charging port fits into, on the centreline (calipers, 2026-11-21):
# 13.18 across, its centre 12.00 behind the front edge (taken as the edge's flat middle, straight
# in front of it). It is blind: the top skin over it is 4.00 thick. The rubber stretches over the
# port; the rigid print at 13.18 didn't go over it (v1, 2026-11-22), so the dummy's hole is opened
# up by CUP_CLEAR. The dummy is located by its outline, so a loose fit on the port is fine.
CUP_D_MEASURED = 13.18
CUP_CLEAR = 1.6    # v2-v4: 1.8 fitted the port but a fraction loose (user, 2026-11-22)
CUP_D = CUP_D_MEASURED + CUP_CLEAR
CUP_Y = FRONT_DIP + 12.0   # centre, behind the front corners


def half_width(d, front_extra=0.0):
    """Half the cover's width at d mm behind its front corners. The sides are straight edges
    through every measured width (front corner to the 20 mm width is all but one straight line),
    then to the flat back edge, BACK_FLAT wide, at DEPTH. front_extra widens the sharp front corner
    so that, rounded, it still measures WIDTHS[0] across."""
    pts = [(0.0, WIDTHS[0][1] + front_extra)] + WIDTHS[1:] + [(DEPTH, BACK_FLAT)]
    return np.interp(np.asarray(d, float), [p[0] for p in pts], [p[1] / 2 for p in pts])


def front_edge(x):
    """How far the front edge is behind the corners' line at x: FRONT_DIP across the flat middle,
    easing up to 0 at the corners along a half-cosine."""
    w, f = WIDTHS[0][1] / 2 + 0.5, FRONT_FLAT / 2
    t = np.clip((np.abs(x) - f) / (w - f), 0, 1)
    return FRONT_DIP * (1 + np.cos(np.pi * t)) / 2


def outline():
    """Top-view outline, corners rounded; the front is drawn wider until the rounded outline
    measures WIDTHS[0] across, as the calipers did."""
    extra = 0.0
    for _ in range(12):
        cs = sharp_outline(extra)
        lo, hi = np.array(cs.bounds()).reshape(2, 2)
        extra += WIDTHS[0][1] - (hi[0] - lo[0])
    return cs.simplify(0.01)          # drops the near-duplicate points rounding leaves (slivers in the mesh)


def sharp_outline(extra):
    ds = np.linspace(0, DEPTH, 60)
    right = [(float(half_width(d, extra)), -d) for d in ds]
    w = (WIDTHS[0][1] + extra) / 2
    xs = np.linspace(w, -w, 61)[1:-1]
    front = [(float(x), -float(front_edge(x))) for x in xs]
    # walk: front-right corner -> down the right side -> back edge -> up the left side -> front edge
    pts = right + [(-x, y) for x, y in right[::-1]] + front[::-1]
    p = np.array(pts)
    signed = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) / 2
    cs = CrossSection([pts if signed > 0 else pts[::-1]])
    return cs.offset(-CORNER_R, circular_segments=32).offset(CORNER_R, circular_segments=32)


def top_drop(y):
    """How far the top face is below its long-edge height at y (y = 0 to -DEPTH): a convex curve,
    flat at the long edge and falling to TAIL_THICK at the short edge."""
    return (THICK - TAIL_THICK) * (-y / DEPTH) ** 2


def above_top():
    """Everything above the curved top face, across the whole cover."""
    ys = np.linspace(1, -DEPTH - 1, 60)
    pts = [(y, -top_drop(min(0.0, max(y, -DEPTH - 1)))) for y in ys] + [(-DEPTH - 1, 5.0), (1, 5.0)]
    p = np.array(pts)
    signed = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) / 2
    prof = CrossSection([pts if signed > 0 else pts[::-1]])   # counter-clockwise, or it's empty
    # profile axes (y, z), extruded along x
    m = prof.extrude(100).transform(np.array([[0, 0, 1.0, -50], [1, 0, 0, 0], [0, 1, 0, 0]]))
    return m


def floor_inset(h):
    """How far the finger holes' walls stand in at h above their floor: a FINGER_FLOOR_R round,
    down to where it slopes FLOOR_ANGLE from the floor, then straight at that to the floor. The
    cover prints top face down, so the floor is a ceiling: a full round runs nearly flat into it and
    the slicer supports it from the bed, inside the finger holes. bend_top squashes this zone toward
    the back (to ~0.7 of its height), so 60 deg drawn is ~50 printed, above the 40 deg threshold."""
    r, a = FINGER_FLOOR_R, np.radians(FLOOR_ANGLE)
    h1, in1 = r * (1 - np.cos(a)), r * (1 - np.sin(a))     # where the round slopes FLOOR_ANGLE
    h = min(max(h, 0.0), r)
    if h < h1:
        return in1 + (h1 - h) / np.tan(a)
    return r - np.sqrt(r * r - (r - h) ** 2)


class SdfGrid:
    """A CrossSection's signed distance (positive inside) sampled on a grid, read back bilinearly."""
    H = 0.1

    def __init__(self, cs, lo, hi):
        self.x0, self.y0 = lo
        xs = np.arange(lo[0], hi[0] + self.H, self.H)
        ys = np.arange(lo[1], hi[1] + self.H, self.H)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        P = np.column_stack([X.ravel(), Y.ravel()])
        dist = np.full(len(P), np.inf)
        inside = np.zeros(len(P), bool)
        for poly in cs.to_polygons():
            p = np.asarray(poly)
            inside ^= MplPath(p).contains_points(P)
            for a, b in zip(p, np.roll(p, -1, 0)):
                ab = b - a
                t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0.0, 1.0)
                dist = np.minimum(dist, np.linalg.norm(P - (a + t[:, None] * ab), axis=1))
        self.g = np.where(inside, dist, -dist).reshape(X.shape)
        self.nx, self.ny = self.g.shape

    def __call__(self, x, y):
        fx, fy = (x - self.x0) / self.H, (y - self.y0) / self.H
        i, j = min(max(int(fx), 0), self.nx - 2), min(max(int(fy), 0), self.ny - 2)
        u, v = fx - i, fy - j
        g = self.g
        return (g[i, j] * (1 - u) * (1 - v) + g[i + 1, j] * u * (1 - v)
                + g[i, j + 1] * (1 - u) * v + g[i + 1, j + 1] * u * v)


def finger_recess(sign):
    """The recess on the +x side (sign 1) or the -x side (-1)."""
    if sign < 0:
        return finger_recess(1).mirror([1, 0, 0])    # an exact mirror image
    o = outline()
    # Within FINGER_EDGE of the sides is solid; within FINGER_FROM of the front edge is solid.
    near_front = CrossSection([list(map(tuple, np.array(
        [(float(x), -float(front_edge(x)) - FINGER_EDGE - 0.5) for x in np.linspace(40, -40, 161)]
        + [(-40.0, 10.0), (40.0, 10.0)])))])
    if near_front.area() == 0:
        near_front = CrossSection([[(float(x), -float(front_edge(x)) - FINGER_EDGE - 0.5) for x in np.linspace(-40, 40, 161)]
                                   + [(40.0, 10.0), (-40.0, 10.0)]])
    side_band = (o - o.offset(-FINGER_EDGE, circular_segments=48)) - near_front
    inside = o.offset(-FINGER_FROM, circular_segments=48) - side_band
    # the front wall follows the front edge FINGER_FROM in (thinner than the sides' FINGER_EDGE)
    xs = np.linspace(-40, 40, 161)
    front = [(float(x), -float(front_edge(x)) - FINGER_FROM) for x in xs]
    p = np.array(front + [(40.0, -60.0), (-40.0, -60.0)])
    signed = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) / 2
    behind = CrossSection([list(map(tuple, p)) if signed > 0 else list(map(tuple, p[::-1]))])
    x0 = FINGER_GAP / 2
    back = -(front_edge(x0) + FINGER_FROM + FINGER_L)     # FINGER_L measured along the inner wall
    rows = CrossSection.square([60, -back]).translate([x0, back])
    c = FINGER_CORNER_R
    shape = ((inside ^ behind) ^ rows).offset(-c, circular_segments=32).offset(c, circular_segments=32).simplify(0.01)
    if sign < 0:
        shape = shape.mirror([1, 0])
    # Below the skin the hole fills its wing, leaving WING_WALL to the butterfly's edge. Its inner
    # wall carries straight on down from the opening's, FINGER_GAP / 2 from the centreline (v6; v1-v5
    # stood it WING_WALL off the port hole, which bowed the inner walls round the port: the real
    # cover's don't). Through the top skin it morphs from the opening to that along one smooth wall
    # (below).
    inner = FINGER_GAP / 2
    assert inner - CUP_D / 2 >= 1.0, "the wall between the port hole and the finger hole is too thin"
    side = CrossSection.square([40, 60]).translate([inner, -50])
    if sign < 0:
        side = side.mirror([1, 0])
    wing = body().offset(-WING_WALL, circular_segments=32) ^ side
    # One smooth wall from the top face to the floor (v6, 2026-11-29; v1-v5 stacked 0.4 mm layers,
    # which left terraces, a vertical drop at the opening and a ledge where the slope met the wing):
    # each depth's section blends the opening's and the wing's signed distances. The blend runs
    # 1 - (1 - depth / SKIN)^2: it leaves the top face at once and meets the wing's walls
    # tangentially at the skin's underside, below which the section is the wing, its walls rounding
    # into the floor (floor_inset; the wing's distance is exact there, below the skin).
    floor = -THICK + SKIN
    lo = np.minimum(shape.bounds()[:2], wing.bounds()[:2]) - 1.0
    hi = np.maximum(shape.bounds()[2:], wing.bounds()[2:]) + 1.0
    da, db = SdfGrid(shape, lo, hi), SdfGrid(wing, lo, hi)

    def sdf(x, y, z):
        d = min(max(-z / SKIN, 0.0), 1.0)
        b = 1.0 - (1.0 - d) ** 2
        return (1.0 - b) * da(x, y) + b * db(x, y) - floor_inset(z - floor)

    m = Manifold.level_set(sdf, [lo[0], lo[1], floor - 0.5, hi[0], hi[1], 1.5], FINGER_MESH)
    m = m ^ Manifold.cube([100, 100, 1.0 - floor]).translate([-50, -50, floor])
    return m.simplify(0.01)      # (unsimplified, the cover picks up pinched edges)


def body(with_notch=True):
    """The butterfly seen from below: the outline inset by the moat, its corners rounded, minus the
    notch between the wings behind the port ring (rounded where it meets the ring); with_notch=False
    leaves the notch filled."""
    o = outline()
    ds = np.linspace(-10, DEPTH + 10, 90)
    right = [(float(half_width(np.clip(d, 0, DEPTH))) - MOAT_SIDE, -float(d)) for d in ds]
    sides = CrossSection([right + [(-x, y) for x, y in right[::-1]]])
    if sides.area() == 0:
        sides = CrossSection([(right + [(-x, y) for x, y in right[::-1]])[::-1]])
    b = o.offset(-MOAT_END, circular_segments=48) ^ sides
    ring = CrossSection.circle(CUP_D / 2 + RING_T, 64).translate([0, -CUP_Y])
    notch = CrossSection.square([NOTCH_W, DEPTH]).translate([-NOTCH_W / 2, -CUP_Y - DEPTH])
    if with_notch:
        b = b - (notch - ring)
    r = WING_CORNER_R
    b = b.offset(-r, circular_segments=32).offset(r, circular_segments=32)       # round the corners
    b = b.offset(NOTCH_R, circular_segments=32).offset(-NOTCH_R, circular_segments=32)  # and inside ones
    return b.simplify(0.01)


def underside_cavity():
    """The hollow underside: everything round the body, out past the outside edge, up to SKIN under
    the top (flat here; cover() bends it down with the top). v6 fills the notch between the wings
    (user, 2026-11-29: printed top face up its ceiling needed supports, and the fit doesn't need it)."""
    region = outline().offset(1.0, circular_segments=48) - body(with_notch=False)
    return region.simplify(0.01).extrude(THICK + 1 - SKIN).translate([0, 0, -THICK - 1])


def trimmed_outline():
    """outline() with its front edge FRONT_TRIM further back (the sides taper toward the back, so
    the outline moved back only cuts the front)."""
    o = outline()
    return (o ^ o.translate([0, -FRONT_TRIM])).offset(-CORNER_R, circular_segments=32) \
        .offset(CORNER_R, circular_segments=32).simplify(0.01)


def moat_flare():
    """A FLARE_ANGLE chamfer under the top skin's overhang: from the cover's edge, where it meets the
    skin's underside, down and in until it meets the butterfly's outside wall (or the bed), so the
    cover prints top face up without supports under the skin (user, 2026-11-29). Below it the moat
    stays open. Built after bend_top, on the bent skin, so the slope stays FLARE_ANGLE."""
    o = trimmed_outline()
    filled = body(with_notch=False)
    bot = -THICK + BOTTOM_TRIM
    lo, hi = np.array(o.bounds()[:2]) - 1.0, np.array(o.bounds()[2:]) + 1.0
    so = SdfGrid(o, lo, hi)                    # distance in from the cover's edge
    k = np.tan(np.radians(FLARE_ANGLE))

    def sdf(x, y, z):
        zs = -SKIN - top_drop(min(max(y, -DEPTH), 0.0))      # the skin's underside, bent
        return min(z - zs + k * so(x, y), zs + 0.5 - z)

    m = Manifold.level_set(sdf, [lo[0], lo[1], bot - 0.5, hi[0], hi[1], 0.0], FINGER_MESH * 2)
    m = m ^ o.offset(-0.05).extrude(THICK).translate([0, 0, bot])    # (0.05 in: flush with the
    # cover's side it leaves slivers)
    # the moat only: inside the butterfly are the finger holes and the port hole. 0.1 into its
    # walls, so the two join.
    m = m - filled.offset(-0.1).extrude(THICK + 2).translate([0, 0, bot - 1])
    return m.simplify(0.01)


def top_plate():
    """The cover as a flat-topped prism with the top face's outside edge rounded by EDGE_R (in
    steps, each inset by the round at its height). Its front edge is FRONT_TRIM behind outline()'s
    (the sides taper toward the back, so the outline moved back only cuts the front)."""
    o = trimmed_outline()
    parts = [o.extrude(THICK - EDGE_R).translate([0, 0, -THICK])]
    n = 6
    for i in range(n):
        z0, z1 = -EDGE_R + EDGE_R * i / n, -EDGE_R + EDGE_R * (i + 1) / n
        dz = z1 + EDGE_R              # height above the start of the round, 0..EDGE_R
        inset = EDGE_R - np.sqrt(EDGE_R ** 2 - dz ** 2)
        parts.append(o.offset(-inset, circular_segments=32).simplify(0.01).extrude(z1 - z0 + 0.001).translate([0, 0, z0]))
    return Manifold.batch_boolean(parts, OpType.Add)


def bend_top(xyz):
    """Warp: bring the flat-topped cover's top face, and the top skin under it, down by top_drop(y),
    so the top curves toward the back. The finger holes' floors (and everything below them) stay
    flat; between the floors and the skin the drop eases in."""
    xyz = np.array(xyz, dtype=float)
    floor, skin = -THICK + SKIN, -SKIN
    w = np.clip((xyz[:, 2] - floor) / (skin - floor), 0.0, 1.0)
    xyz[:, 2] -= top_drop(np.clip(xyz[:, 1], -DEPTH, 0.0)) * w
    return xyz


def cover():
    """Built flat-topped, refined, then bent (a boolean cut with a curved surface left slivers that
    slicers had to repair)."""
    c = top_plate()
    for s in (1, -1):
        c -= finger_recess(s)
    c -= underside_cavity()
    c -= Manifold.cylinder(THICK - SKIN + 1, CUP_D / 2, circular_segments=48).translate([0, -CUP_Y, -THICK - 1])
    c -= Manifold.cube([100, 100, BOTTOM_TRIM + 1]).translate([-50, -80, -THICK - 1])    # v6
    c = c.simplify(0.01).refine_to_length(1.0).warp_batch(bend_top).simplify(0.001)
    return (c + moat_flare()).simplify(0.001)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out") / "rear"
    out.mkdir(parents=True, exist_ok=True)
    c = cover()
    # Prints top face up (v6, 2026-11-29: the top is what shows, and top face down left it marred;
    # v1-v5 printed top face down). moat_flare() keeps the top skin from overhanging the moat.
    lo = np.array(c.bounding_box())[:3]
    receiver.write_stl(c.translate(list(-lo)), out / f"dummy_charge_cover_v{VERSION}.stl")
    lo, hi = np.array(c.bounding_box()).reshape(2, 3)
    print(f"dummy cover v{VERSION}: {hi[0] - lo[0]:.1f} x {hi[1] - lo[1]:.1f} x {hi[2] - lo[2]:.1f} mm, "
          f"{c.volume() / 1000:.1f} cm^3")


if __name__ == "__main__":
    main()
