"""Rubber band collet (machine part, 12 per stage) with room for print error.

Same 4 x 6 x 3 mm envelope as the original. The original models the rod bore at exactly 2.00 and leaves
0.5 mm (two lines) between it and the cord hole. Here the cord holes move out 0.1 and both bores carry an
allowance. Three bores are exported because the grip has to be found by test: 0, 1 or 2 nicks on one side
mark 2.05, 2.10 and 2.15.
"""
from build123d import Align, Axis, Box, Circle, Cylinder, Pos, Rectangle, chamfer, extrude

import fits as F

BORES = (2.05, 2.10, 2.15)
CORD_Y, CORD_D, CORD_SLOT, H = 2.10, round(1.0 + F.HOLE_BIAS, 2), 0.76, 3.0
LOW = (Align.CENTER, Align.CENTER, Align.MIN)


def collet(bore, nicks=0):
    sk = Pos(0, 1) * Circle(2) + Pos(0, -1) * Circle(2) + Rectangle(4, 2)
    b = extrude(sk, H)
    b = chamfer(b.faces().filter_by(Axis.Z).edges(), 0.4)
    b -= Pos(0, 0, -1) * Cylinder(bore / 2, H + 2, align=LOW)
    for s in (1, -1):
        b -= Pos(0, s * CORD_Y, -1) * Cylinder(CORD_D / 2, H + 2, align=LOW)
        b -= Pos(0, s * (CORD_Y + 1), -1) * Box(CORD_SLOT, 2, H + 2, align=LOW)
    for k in range(nicks):
        b -= Pos(2.0, (k - (nicks - 1) / 2) * 1.2, -1) * Box(0.5, 0.4, H + 2, align=LOW)
    return b


def parts():
    return {f"collet_bore_{d:.2f}".replace(".", "p"): collet(d, i) for i, d in enumerate(BORES)}


def checks():
    out = []
    for d in BORES:
        w = CORD_Y - CORD_D / 2 - d / 2
        out.append((f"collet {d:.2f}: wall between bore and cord hole, mm (0.44 is two lines)", round(w, 3), w >= 0.44))
    for n, p in parts().items():
        s = p.bounding_box().size
        out.append((f"{n}: 4 x 6 x 3 envelope, one solid", [round(v, 2) for v in s],
                    s.X <= 4.001 and s.Y <= 6.001 and s.Z <= 3.001 and len(p.solids()) == 1 and p.is_valid))
    return out


if __name__ == "__main__":
    for c in checks():
        print("ok  " if c[2] else "FAIL", *c[:2])
