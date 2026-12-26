"""Part 4. Tube clamp: split ring with one M3 pinch screw. Bolts across both uprights.

Version 1: the arm is 60 mm wide at the flange. It is in front of each M5 slot by 2.75 mm, and the head of
the M5 screw cannot lie flat on the flange. Version 2: the arm is 46 mm wide at the flange.
Finish, version 2 (refer to cad/finish.py): round corners at the ends of the flange, chamfers on the rims of
the ring, the arm and the ears. The face on the uprights, the seats of the screw heads and the bore do not change.
"""
from build123d import Circle, extrude

from .. import params as P
from ..finish import finish, seats, version
from ..shapes import box, cyl, frame_slots, hexagon, prism_z, slot

PRINT_ROT = (0, 0, 0)
H = 10.0                    # the objective tube has 12 mm free below the holder
ARM = {1: 30.0, 2: 23.0}    # half width of the arm at the flange. The heads of the M5 screws start at 25.25


def build():
    ro = P.TUBE_BORE / 2 + 5
    y0, y1 = P.AXIS_TO_FRAME - P.FLANGE, P.AXIS_TO_FRAME
    arm = ARM[version()]
    part = extrude(Circle(ro), H)
    part += box(-8, 8, -ro - 9, -ro + 3, 0, H)                       # ears
    part += prism_z([(-14, 10), (14, 10), (arm, y0), (-arm, y0)], 0, H)
    part += box(-P.UPRIGHT_X - 10, P.UPRIGHT_X + 10, y0, y1, 0, H)   # flange
    part -= cyl("z", P.TUBE_BORE, 0, H)
    part -= box(-1, 1, -ro - 9, 0, 0, H)                             # slit
    yp = -ro - 4.5
    part -= cyl("x", P.M3_HOLE, -8, 8, yp, H / 2)
    part -= hexagon("x", -8, -8 + P.M3_NUT_T, yp, H / 2)
    part -= frame_slots(y0, y1, [H / 2])
    keep = [(-99, 99, y1 - 0.05, y1 + 0.05, -9, 99)] + seats(hardware())     # the face on the uprights, the screw heads
    # The ears: the wall around the nut is 1.2 mm, and the head of the pinch screw is 1.2 mm from the end.
    sharp = [(-8, 8, -ro - 9, -ro - 9, 0, H)]
    return finish(part, "z", keep, sharp=sharp)


def hardware():
    """Screws and nuts on the part (not printed), in the frame of the part: [(name, solid)]."""
    ro = P.TUBE_BORE / 2 + 5
    y0, yp = P.AXIS_TO_FRAME - P.FLANGE, -ro - 4.5
    (d5, h5), (d3, h3), (af, t) = P.M5_SCREW_HEAD, P.M3_SCREW_HEAD, P.M3_NUT_REAL
    out = [("head of an M5 screw", slot("y", "x", d5, P.M5_TRAVEL, y0 - h5, y0, x, H / 2)) for x in (-P.UPRIGHT_X, P.UPRIGHT_X)]
    out.append(("head of the pinch screw", cyl("x", d3, 8, 8 + h3, yp, H / 2)))
    out.append(("nut of the pinch screw", hexagon("x", -8, -8 + t, yp, H / 2, af=af)))
    return out
