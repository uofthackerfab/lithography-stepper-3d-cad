"""Part B2. Chip frame for the 40 x 40 table.

The chip does not lie on plastic. It lies on three steel dowel pins (2 x 8), and the pins lie on the
machined table. Three supports define a plane: the chip cannot rock. The printed frame only keeps the
pins and the chip in position. The frame is a cap on the table: one set screw holds it. No screw goes
into the table, thus no screw head is below the chip.

Print: upside down, the top face on the bed. No support. The face that lies on the table is then a top
face of the print: it is flat. The floor below the chip is a bridge of 32 mm, 1.4 mm above the bed.
A bridge sags. The floor is thus 1.0 mm below the chip: it cannot touch the chip. The top of the floor is
at the centre line of the pins: the slots hold the pins.
A printer makes the rim of a hole in a bridge in air: the rim is rough. A rough rim can hold a pin above
the table. Thus each row of slots has a channel in the top of the floor, 0.2 mm deep, from wall to wall
of the pocket. The first layer of the bridge is then straight strips from wall to wall, and the long
sides of each slot are the straight edges of these strips. The second layer closes the channel between
the slots.
The rim of the chip pocket has a chamfer. The first layer of a print is wider than the model: without
the chamfer the chip does not go in. The chamfer starts at the bottom face of the chip: the pocket holds
the chip there with 0.2 mm on each side, as before.
Finish (refer to cad/finish.py): round corners and chamfers on the outer rims.

Origin: centre of the table, z = 0 on the table. Frame of the stepper: the notch is at the front (-y).
"""
from build123d import Pos, Rectangle, extrude

from cad import params as P
from cad.shapes import box, cyl

from .. import params as Q
from ..finish import finish

PRINT_ROT = (180, 0, 0)     # upside down: the top face is on the bed

PINS = ((-10.0, -8.0), (10.0, -8.0), (0.0, 6.0))   # pin centres. They are between the M3 holes of the table.
PIN_SLOT = (Q.PIN_LEN + 0.4, Q.PIN_D + 0.2)        # slot for a pin: length along x, width
OUT = 22.5                  # half width of the frame
FIT = 0.15                  # clearance to the table, each side
TOP = Q.PIN_D + Q.RIM       # 2.4: the chip surface is 0.125 above the rim
BOSS = (4.0, 5.0, 5.0)      # boss for the set screw at the left: thickness, half width, depth below the table top
LEAD = Q.RIM                # chamfer at the rim of the chip pocket: from the bottom face of the chip to the top face
CHANNEL = 0.2               # depth of the channel through each row of slots: the first layer of the floor bridge


def chip_frame():
    t = Q.TABLE / 2 + FIT
    c = (P.CHIP + 0.4) / 2
    part = box(-OUT, OUT, -OUT, OUT, -Q.SKIRT, TOP) - box(-t, t, -t, t, -Q.SKIRT, 0)
    part += box(-OUT - BOSS[0], -t, -BOSS[1], BOSS[1], -BOSS[2], TOP)
    part -= box(-c, c, -c, c, Q.FLOOR, TOP)                                    # pocket for the chip
    part -= Pos(0, 0, TOP - LEAD) * extrude(Rectangle(2 * c, 2 * c), LEAD, taper=-45)      # chamfer at its rim
    for x, y in PINS:
        part -= box(x - PIN_SLOT[0] / 2, x + PIN_SLOT[0] / 2, y - PIN_SLOT[1] / 2, y + PIN_SLOT[1] / 2, 0, Q.FLOOR)
    for y in sorted({y for _, y in PINS}):                                     # channels: refer to "Print"
        part -= box(-c, c, y - PIN_SLOT[1] / 2, y + PIN_SLOT[1] / 2, Q.FLOOR - CHANNEL, Q.FLOOR)
    part -= cyl("z", 14, 0, TOP, 0, -OUT + 1.5)                                # finger notch
    part -= cyl("x", Q.SET_SCREW, -OUT - BOSS[0], -t, 0, -BOSS[2] / 2)         # M3 x 6 set screw on the side of the table
    keep = [(-t + 1.0, t - 1.0, -t + 1.0, t - 1.0, -0.05, 0.05),                           # the face on the table
            (-t - 0.05, -t + 0.05, -BOSS[1], BOSS[1], -BOSS[2], 0),                        # the face of the boss at the table
            (-c - 0.5, c + 0.5, -c - 0.5, c + 0.5, Q.FLOOR, TOP)]                          # the pocket of the chip
    return finish(part, "-z", keep)


def pins():
    """The three dowel pins below the chip (steel, not printed)."""
    out = None
    for x, y in PINS:
        pin = cyl("x", Q.PIN_D, x - Q.PIN_LEN / 2, x + Q.PIN_LEN / 2, y, Q.PIN_D / 2)
        out = pin if out is None else out + pin
    return out
