"""Part B2. Chip frame for the 40 x 40 table.

The chip does not lie on plastic. It lies on three steel dowel pins (2 x 8), and the pins lie on the
machined table. Three supports define a plane: the chip cannot rock. The printed frame only keeps the
pins and the chip in position. The frame is a cap on the table: one set screw holds it. No screw goes
into the table, thus no screw head is below the chip.

Origin: centre of the table, z = 0 on the table. Frame of the stepper: the notch is at the front (-y).
"""
from cad import params as P
from cad.shapes import box, cyl

from .. import params as Q

PINS = ((-10.0, -8.0), (10.0, -8.0), (0.0, 6.0))   # pin centres. They are between the M3 holes of the table.
PIN_SLOT = (Q.PIN_LEN + 0.4, Q.PIN_D + 0.2)        # slot for a pin: length along x, width
OUT = 22.5                  # half width of the frame
FIT = 0.15                  # clearance to the table, each side
TOP = Q.PIN_D + Q.RIM       # 2.4: the chip surface is 0.125 above the rim
BOSS = (4.0, 5.0, 5.0)      # boss for the set screw at the left: thickness, half width, depth below the table top


def chip_frame():
    t = Q.TABLE / 2 + FIT
    c = (P.CHIP + 0.4) / 2
    part = box(-OUT, OUT, -OUT, OUT, -Q.SKIRT, TOP) - box(-t, t, -t, t, -Q.SKIRT, 0)
    part += box(-OUT - BOSS[0], -t, -BOSS[1], BOSS[1], -BOSS[2], TOP)
    part -= box(-c, c, -c, c, Q.FLOOR, TOP)                                    # pocket for the chip
    for x, y in PINS:
        part -= box(x - PIN_SLOT[0] / 2, x + PIN_SLOT[0] / 2, y - PIN_SLOT[1] / 2, y + PIN_SLOT[1] / 2, 0, Q.FLOOR)
    part -= cyl("z", 14, 0, TOP, 0, -OUT + 1.5)                                # finger notch
    part -= cyl("x", Q.SET_SCREW, -OUT - BOSS[0], -t, 0, -BOSS[2] / 2)         # M3 x 6 set screw on the side of the table
    return part


def pins():
    """The three dowel pins below the chip (steel, not printed)."""
    out = None
    for x, y in PINS:
        pin = cyl("x", Q.PIN_D, x - Q.PIN_LEN / 2, x + Q.PIN_LEN / 2, y, Q.PIN_D / 2)
        out = pin if out is None else out + pin
    return out
