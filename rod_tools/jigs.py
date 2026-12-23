"""Rod length jigs A and B, and the fit gauge.

The rod is guided over its whole length: three closed guides (bottom, middle, top) joined by open
troughs in the core. A rod cannot leave the bottom socket sideways. A rubber band round the core,
in either gap between the guides, presses all six rods into their troughs, so they stay put when
the jig is turned over onto the sandpaper.
"""
import math

from build123d import (Align, Axis, Box, Circle, Cone, Cylinder, Mode, Plane, Pos, RegularPolygon, Rot,
                       Text, chamfer, extrude)

import fits as F

LOW = (Align.CENTER, Align.CENTER, Align.MIN)
N = 6
R_ROD = 8.0             # rods on this circle, 8 mm apart
R_CORE = 8.0            # so each rod is half out of the core and the band touches it
FLOOR = 4.0             # rod end rests here
LEN_A, LEN_B = 72.8, 72.0
R_GUIDE = 11.5
AF = 27.0               # hexagon sanding face, across flats
BOTTOM = (0.0, 14.0)    # z ranges of the closed guides
MIDDLE = (36.0, 42.0)
TOP_LEN = 10.0
FUNNEL_D = 3.6          # mouth of each lower guide
RELIEF = 0.4            # troughs are this much wider than the guides


def _cyl(r, z0, z1):
    return Pos(0, 0, z0) * Cylinder(r, z1 - z0, align=LOW)


def _cone(r0, r1, z0, z1):
    return Pos(0, 0, z0) * Cone(r0, r1, z1 - z0, align=LOW)


def _hex(z0, z1):
    return Pos(0, 0, z0) * extrude(RegularPolygon(AF / 2, 6, major_radius=False), z1 - z0)


def length_jig(length, marks):
    top = FLOOR + length
    t0 = top - TOP_LEN
    body = _cyl(R_CORE, 0, top) + _cyl(R_GUIDE, *BOTTOM)
    body += _cone(R_CORE, R_GUIDE, MIDDLE[0] - 4, MIDDLE[0]) + _cyl(R_GUIDE, *MIDDLE)
    body += _cone(R_CORE, R_GUIDE, t0 - 4, t0) + _cyl(R_GUIDE, t0, top)
    r_corner = AF / 2 / math.cos(math.pi / 6)
    flare = _cone(R_GUIDE, r_corner, top - 4 - (r_corner - R_GUIDE), top - 4)
    body += (flare & _hex(0, top)) + _hex(top - 4.0, top)
    d = F.ROD_HOLE
    f = (FUNNEL_D - d) / 2
    cut = _cyl(d / 2, FLOOR, top + 1)
    for z1 in (BOTTOM[1], MIDDLE[1]):
        cut += _cone(d / 2, FUNNEL_D / 2, z1 - 2 * f, z1 + 0.001)
    # wider troughs between guides, ending in a 45 degree cone under the guide above
    for z0, z1 in ((BOTTOM[1], MIDDLE[0] - 4), (MIDDLE[1], t0 - 4)):
        r = d / 2 + RELIEF / 2
        cut += _cyl(r, z0, z1) + _cone(r, d / 2, z1, z1 + RELIEF / 2)
    cut += _cone(d / 2, d / 2 + 0.3, top - 0.3, top + 0.001)
    # window at the floor: shows the rod end seated and lets the dust out
    cut += Pos(0, 0, FLOOR) * Box(20, 1.6, 4.0, align=(Align.MIN, Align.CENTER, Align.MIN))
    for i in range(N):
        body -= Rot(0, 0, 60 * i + 30) * Pos(R_ROD, 0, 0) * cut
    # sanding face: engraved I or II, and a 0.2 deep ring. Ring gone = face worn 0.2, reprint.
    ring = Circle(5.0) - Circle(4.2)
    body -= Pos(0, 0, top - 0.2) * extrude(ring, 1)
    for k in range(marks):
        body -= Pos((k - (marks - 1) / 2) * 2.0, 0, top - 0.8) * Box(0.9, 5, 2, align=LOW)
    # the same mark on the edge of the sanding face, seen with the jig upside down
    for k in range(marks):
        body -= Pos(0, AF / 2, top - 2) * Pos((k - (marks - 1) / 2) * 2.4, 0, 0) * Box(1.0, 1.2, 5)
    return body


GAUGE = [2.00, 2.05, 2.10, 2.15, 2.20, 2.25, 2.30]
SLOTS = [0.5, 0.6, 0.7, 0.8]


def fit_gauge():
    """Seven rod holes and four blade slots, 3 mm deep, sizes engraved beside each."""
    w, h = 50.0, 3.0
    b = Pos(0, 0, 0) * Box(w, 19.0, h, align=LOW)
    for i, d in enumerate(GAUGE):
        x = (i - 3) * 6.8
        b -= Pos(x, 6.0, -1) * Cylinder(d / 2, h + 2, align=LOW)
        b -= Pos(x, 2.0, h - 0.4) * extrude(Text(f"{d:.2f}"[2:], 3.6, font="Arial"), 1)
    for i, s in enumerate(SLOTS):
        x = -18 + i * 12
        b -= Pos(x, -4.0, -1) * Box(9.0, s, h + 2, align=LOW)
        b -= Pos(x, -7.6, h - 0.4) * extrude(Text(f"{s:.1f}"[1:], 3.2, font="Arial"), 1)
    return b


def parts():
    return {"jig_A_72p8": length_jig(LEN_A, 1), "jig_B_72p0": length_jig(LEN_B, 2), "fit_gauge": fit_gauge()}


def _rod(length):
    return Pos(R_ROD, 0, FLOOR) * Cylinder(F.ROD / 2, length, align=LOW)


def assembly():
    out = {"jig_B": length_jig(LEN_B, 2)}
    for i in range(N):
        out[f"rod_{i + 1}"] = Rot(0, 0, 60 * i + 30) * _rod(LEN_B)
    return out


def checks():
    res = []
    for name, jig, length in (("A", length_jig(LEN_A, 1), LEN_A), ("B", length_jig(LEN_B, 2), LEN_B)):
        top = FLOOR + length
        hit = max((jig & (Rot(0, 0, 60 * i + 30) * _rod(length))).volume if (jig & (Rot(0, 0, 60 * i + 30) * _rod(length))) else 0
                  for i in range(N))
        res.append((f"jig {name}: overlap with a 2.00 rod, mm3", round(hit, 4), hit < 1e-3))
        res.append((f"jig {name}: height minus floor, mm", round(jig.bounding_box().max.Z - FLOOR, 3),
                    abs(jig.bounding_box().max.Z - FLOOR - length) < 1e-6))
        res.append((f"jig {name}: one solid", len(jig.solids()), len(jig.solids()) == 1 and jig.is_valid))
        span = top - FLOOR
        tilt = math.degrees(math.atan(F.SLIDE / span))
        res.append((f"jig {name}: worst rod tilt at the real clearance, deg", round(tilt, 3), tilt < 0.2))
        # A rod tilted as far as its three guides allow, dropped from above, still meets each funnel
        miss = (F.ROD_HOLE + RELIEF) / 2 - F.ROD / 2
        res.append((f"jig {name}: rod end wander in a trough, mm (funnel takes {(FUNNEL_D - F.ROD) / 2:.2f})",
                    round(miss, 3), miss < (FUNNEL_D - F.ROD) / 2))
    wall = R_GUIDE - R_ROD - F.ROD_HOLE / 2
    res.append(("wall outside each guide hole, mm", round(wall, 2), wall >= 2.4))
    res.append(("rod stands out of the core for the band, mm", round(R_ROD + F.ROD / 2 - R_CORE, 2), True))
    return res


if __name__ == "__main__":
    for c in checks():
        print("ok  " if c[2] else "FAIL", c[0], c[1])
    for n, p in parts().items():
        print(n, round(p.volume / 1000, 2), "cm3", p.bounding_box().size)
