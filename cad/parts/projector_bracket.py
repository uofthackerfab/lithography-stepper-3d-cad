"""Part 3b. Projector bracket: carries the adapter plate from the rear and the right.

Two legs lie on the front faces of the uprights. A rear wall joins them above the
beamsplitter holder. The left side is open: the LED block of the projector hangs there.
The left leg is short: one heat sink of the LED block is above it.
Printed upside down (top face on the bed). The left leg needs support.
Finish, version 2 (refer to cad/finish.py): round corners at the front of the plate and on the left leg,
chamfers on the rims, and fillets where the legs and the rear wall join the plate and the gusset joins the leg.
The faces on the uprights and the face below the adapter plate do not change.
"""
from .. import params as P
from ..finish import finish, seats
from ..shapes import box, cyl, frame_slots, prism_x, slot

PRINT_ROT = (180, 0, 0)
OPENING = 52.0              # the SM1A53 flange (49.6 mm corner to corner) passes through
HALF_W = 48.0               # wider than the bars: the gusset clears the screw heads
Y_FRONT = -40.0
DROP = 47.0                 # leg length below the top face
X_OPEN = -22.0              # no bracket to the left of this line in front of the legs (LED block)
LEG_TOP = -21.0             # top of the left leg: 9 below the heat sink (measured, +/- 1)
WALL_DROP = 39.0            # the rear wall ends 1.8 above the beamsplitter holder
SLOTS = (-15, -37)          # M5 screws, below the top face


def build():
    t, y0, y1 = P.FLANGE, P.AXIS_TO_FRAME - P.FLANGE, P.AXIS_TO_FRAME
    g = P.UPRIGHT_GAP / 2 + 1                          # 1 mm clear of the beamsplitter holder
    part = box(X_OPEN, HALF_W, Y_FRONT, y1, -t, 0)     # top plate: right, front and rear of the tube
    part += box(g, HALF_W, y0, y1, -DROP, 0)           # right leg
    part += box(-HALF_W, -g, y0, y1, -DROP, LEG_TOP)   # left leg, below the heat sink
    part += box(-g, g, y0, y1, -WALL_DROP, 0)          # rear wall: joins the left leg to the plate
    tri = [(y0, -t), (y0, -DROP), (Y_FRONT + 10, -t)]
    part += prism_x(tri, HALF_W - t, HALF_W)           # one gusset, on the right
    part -= frame_slots(y0, y1, SLOTS, xs=(P.UPRIGHT_X,))
    part -= frame_slots(y0, y1, SLOTS[1:], xs=(-P.UPRIGHT_X,))
    part -= cyl("z", OPENING, -t, 0)
    for px, py in P.PLATE_BOLTS:                       # the plate is turned 90 degrees on the bracket
        part -= cyl("z", P.M3_HOLE, -t, 0, py, -px)
    h = P.PLATE / 2
    keep = [(-99, 99, y1 - 0.05, y1 + 0.05, -99, 99),                 # the faces on the uprights
            (P.LIP_Y, h, -h, h, -0.05, 0.05)] + seats(hardware())     # the adapter plate (turned 90 degrees), the screw heads
    fillets = [(X_OPEN, HALF_W - t + 0.1, y0 - 0.1, y0 + 0.1, -t - 0.1, -t + 0.1),            # legs and rear wall to the plate
               (HALF_W - t - 0.1, HALF_W - t + 0.1, y0 - 0.1, y0 + 0.1, -DROP, -t - 0.2)]     # gusset to the leg
    sharp = [(-g, -g, y0, y0, LEG_TOP, 0)]            # the end of the rear wall is 1 mm from the edge of the plate
    return finish(part, "-z", keep, fillets, sharp=sharp)


def hardware():
    """Screws on the bracket (not printed), in the frame of the part: [(name, solid)]."""
    (d5, h5), (d3, h3) = P.M5_SCREW_HEAD, P.M3_SCREW_HEAD
    y0 = P.AXIS_TO_FRAME - P.FLANGE
    at = [(P.UPRIGHT_X, z) for z in SLOTS] + [(-P.UPRIGHT_X, SLOTS[1])]
    out = [("head of an M5 screw", slot("y", "x", d5, P.M5_TRAVEL, y0 - h5, y0, x, z)) for x, z in at]
    return out + [("head of a plate screw", cyl("z", d3, -P.FLANGE - h3, -P.FLANGE, py, -px)) for px, py in P.PLATE_BOLTS]
