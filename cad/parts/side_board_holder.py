"""Part 9. Side board holder: holds the TI front-end (HDMI) board above the main board.

A strip on the back faces of the uprights. The board hangs down from two M3 screws.
These are two of its four corner holes (68.58 mm apart). The slots give +/- 3 mm.
Finish, version 2 (refer to cad/finish.py): round corners and a chamfer on the rim of the strip.
The face on the uprights and the faces below the board do not change.
"""
from .. import params as P
from ..finish import finish, seats
from ..shapes import box, frame_slots, slot

PRINT_ROT = (90, 0, 0)      # strip flat on the bed, standoffs up
T = 3.0                     # thin: an M5 x 8 screw is correct here
HOLE_X = 68.58              # distance of the board holes [V], TI drill file DLP048B (2.700 inch)
TRAVEL = 3.0                # each slot: +/- 3
Z_M5 = -16.0                # frame screws, below the board screws


def build():
    y0 = P.FRAME_BACK
    top = y0 + T + P.BOARD_STANDOFF
    part = box(-45, 45, y0, y0 + T, -23, 7)
    for side in (-1, 1):
        x = side * HOLE_X / 2
        part += box(x - TRAVEL - 4.5, x + TRAVEL + 4.5, y0, top, -4.5, 4.5)
        part -= slot("y", "x", P.M3_HOLE, TRAVEL, y0, top, x, 0)
        # The nut lies between the strip and the upright. The slot walls stop it from turning.
        part -= box(x - TRAVEL - 3.5, x + TRAVEL + 3.5, y0, y0 + P.M3_NUT_T, -P.M3_NUT / 2, P.M3_NUT / 2)
    part -= frame_slots(y0, y0 + T, [Z_M5])
    keep = [(s * P.UPRIGHT_X - P.BAR / 2, s * P.UPRIGHT_X + P.BAR / 2, y0 - 0.05, y0 + 0.05, -99, 99) for s in (-1, 1)]   # on the uprights
    keep.append((-999, 999, top - 0.05, top + 0.05, -99, 99))                                                         # below the board
    return finish(part, "y", keep + seats(hardware()))


def hardware():
    """Screws and nuts on the holder (not printed), in the frame of the part: [(name, solid)]."""
    (d, h), (af, t) = P.M5_SCREW_HEAD, P.M3_NUT_REAL
    y0 = P.FRAME_BACK
    out = [("head of an M5 screw", slot("y", "x", d, P.M5_TRAVEL, y0 + T, y0 + T + h, x, Z_M5)) for x in (-P.UPRIGHT_X, P.UPRIGHT_X)]
    for side in (-1, 1):                                    # the nut can be at each position of its slot
        x = side * HOLE_X / 2
        out.append(("nut of a board screw", box(x - TRAVEL - af / 2, x + TRAVEL + af / 2, y0, y0 + t, -af / 2, af / 2)))
    return out
