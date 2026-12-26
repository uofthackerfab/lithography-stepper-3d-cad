"""Part 7. Chip holder: plate on the top face of the end effector. The chip stands 0.1 mm above the plate.

Finish, version 2 (refer to cad/finish.py): a chamfer on the outer rim of the top face.
The face on the end effector and the chip pocket do not change.
"""
from .. import params as P
from ..finish import finish
from ..shapes import box, cone, cyl

PRINT_ROT = (0, 0, 0)
T = 4.0
SIZE = 40.0
DEPTH = 0.4                 # pocket depth; chip is 0.525


def build():
    h, c = SIZE / 2, (P.CHIP + 0.4) / 2
    floor = T - DEPTH
    part = box(-h, h, -h, h, 0, T) - box(-c, c, -c, c, floor, T)
    part -= cyl("z", 12, 0, T, 0, -h)                  # finger notch
    # The upper rod of motor 1 is 0.5 below this plate. The rod tilts up when the end effector goes down.
    part -= box(-h, -4, -h, -5.5, 0, T)                # open corner above the rod and its band collet
    part -= box(-4, 8.8, -17, -5.5, 0, 2.5)            # pocket above the rod end and the cord
    for x, y in P.EE_HOLES:                            # M3 countersunk, heads under the chip
        part -= cyl("z", P.M3_HOLE, 0, T, x, y)
        part -= cone("z", P.M3_HOLE, 6.6, floor - 1.6, floor, x, y)
    keep = [(-99, 99, -99, 99, -0.05, 0.05),                           # the face on the end effector
            (-c, c, -c, c, floor, T)]                                  # the chip pocket
    return finish(part, "z", keep)
