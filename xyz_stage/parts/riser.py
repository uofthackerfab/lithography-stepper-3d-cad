"""Part B1. Riser: holds the stage at the correct height on the optical axis.

It is a box tube that stands on the bench. Two ears at the rear bolt to the front face of bar A (M5).
The front end is open: it gives access to the bottom of the four stage holes.
Each stage hole has a pocket for an M3 nut below the top plate. The pocket also takes the head of
an M3 socket head screw. Thus the riser fits a stage with through holes and a stage with tapped holes.
The stage stands on three small pads, not on the full top face. Three supports define a plane: the
screws cannot bend the base of the stage when the top face of the print is not flat. Use three screws.
The right wall has a window beside the hole at the right rear. That hole is 44 mm from the open end:
without the window, the long arm of an L key can turn only 40 degrees there. Tweezers with a nut also
go through this window.
Finish (refer to cad/finish.py): round corners along the tube, fillets in the tube and above the ears, chamfers
on the two ends. The three pads do not change. The face on the bench keeps its full width: its long
corners stay sharp.
Frame: the stepper. x = right, y = rear, z = up. The optical axis is x = y = 0.
"""
from build123d import Pos, RegularPolygon, Rot, extrude

from cad import params as P
from cad.shapes import box, cyl, slot

from .. import params as Q
from ..finish import finish

PRINT_ROT = (-90, 0, 0)     # the rear plate is on the bed. No support.
W = 28.0                    # half width of the tube
EAR = 13.0                  # width of each ear. Bar A must be free from x = -41 to x = 41.
Y0 = -28.0                  # front end
TOP_T = 5.0
FLOOR_T = 4.0
SIDE_T = 5.0
NUT_AF = 5.6                # nut is 5.5: light press fit
NUT_T = 2.8                 # 2.2 mm of the top plate stays above the nut
PAD_D = 9.0
# Stage holes with a pad and a screw. The motors are at the right and at the front: the hole at the
# rear left has no pad.
PADS = ((1, -1), (1, 1), (-1, -1))
WINDOW = (28.0, 12.0)       # window in the right wall: length along y, height
M5_HEAD = 8.5               # socket head of the M5 screws
KEY_DROP = 15.0             # the long arm of a 2.5 mm L key is this far below the top plate (short arm 18, 2 in the screw)


def _nut_pocket(x, y, z0, z1):
    """Hexagon with two corners on the y axis: in the print, a corner points up (no support)."""
    prism = extrude(RegularPolygon(NUT_AF / 2, 6, major_radius=False), z1 - z0)
    if prism.bounding_box().size.Y < prism.bounding_box().size.X:
        prism = Rot(0, 0, 90) * prism
    return Pos(x, y, z0) * prism


def build():
    yf, top = P.AXIS_TO_FRAME, Q.RISER_TOP - Q.PAD_H
    part = box(-W, W, Y0, yf, 0, top)
    part -= box(-W + SIDE_T, W - SIDE_T, Y0, yf - P.FLANGE, FLOOR_T, top - TOP_T)       # the tube
    part += box(-W - EAR, W + EAR, yf - P.FLANGE, yf, 0, P.BAR)                         # ears
    h = Q.BASE_HOLES / 2
    for sx, sy in PADS:
        part += cyl("z", PAD_D, top, Q.RISER_TOP, sx * h, sy * h)
    for x in (-h, h):
        for y in (-h, h):
            part -= cyl("z", P.M3_HOLE, top - TOP_T, Q.RISER_TOP, x, y)
            part -= _nut_pocket(x, y, top - TOP_T, top - TOP_T + NUT_T)
    zk = top - TOP_T - KEY_DROP
    part -= box(W - SIDE_T, W, h - WINDOW[0] / 2, h + WINDOW[0] / 2, zk - WINDOW[1] / 2, zk + WINDOW[1] / 2)
    for x in (-W - EAR / 2, W + EAR / 2):
        part -= slot("y", "x", P.M5_HOLE, P.M5_TRAVEL, yf - P.FLANGE, yf, x, P.BAR / 2)
    # The long corners on the bench stay sharp: the face on the bench keeps its full width.
    keep = [(-W - EAR - 0.05, W + EAR + 0.05, Y0 + 1.5, yf - 1.5, -0.05, 0.05),         # the face on the bench
            (-h - PAD_D, h + PAD_D, -h - PAD_D, h + PAD_D, top - 0.05, Q.RISER_TOP)]    # the pads
    # No fillet below the ears: the head of the M5 screw is 0.25 from the tube when the slot is at its end.
    fillets = [(-W + SIDE_T - 0.1, W - SIDE_T + 0.1, Y0, yf - P.FLANGE + 0.1, FLOOR_T - 0.1, top - TOP_T + 0.1),   # in the tube
               (-W - 0.1, -W + 0.1, yf - P.FLANGE, yf, P.BAR - 0.1, P.BAR + 0.1),       # tube to the top of each ear
               (W - 0.1, W + 0.1, yf - P.FLANGE, yf, P.BAR - 0.1, P.BAR + 0.1)]
    return finish(part, "-y", keep, fillets)


def hardware():
    """Screws and nuts on B1 (not printed): [(name, solid)]. The check of the finish uses them."""
    yf, top, h = P.AXIS_TO_FRAME, Q.RISER_TOP - Q.PAD_H, Q.BASE_HOLES / 2
    out = [("head of an M5 screw", slot("y", "x", M5_HEAD, P.M5_TRAVEL, yf - P.FLANGE - 5.0, yf - P.FLANGE, x, P.BAR / 2))
           for x in (-W - EAR / 2, W + EAR / 2)]
    out += [("M3 nut", _nut_pocket(x, y, top - TOP_T, top - TOP_T + NUT_T)) for x in (-h, h) for y in (-h, h)]
    return out
