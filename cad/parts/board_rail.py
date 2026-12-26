"""Part 6. Main board rail: print two. Each rail holds two corner holes of the TI board (140 mm apart).

Finish, version 2 (refer to cad/finish.py): round corners on the strip.
The face on the uprights and the faces below the board do not change.
"""
from .. import params as P
from ..finish import finish, seats
from ..shapes import box, cyl, frame_slots, hexagon, slot

PRINT_ROT = (90, 0, 0)      # rail flat on the bed, standoffs up
T = 3.0                     # thin: an M5 x 8 screw is correct here


def build():
    y0 = P.FRAME_BACK
    top = y0 + T + P.BOARD_STANDOFF
    part = box(-P.BOARD_X / 2, P.BOARD_X / 2, y0, y0 + T, -7, 7)
    for x in (-P.BOARD_HOLE_X / 2, P.BOARD_HOLE_X / 2):
        part += cyl("y", 9, y0, top, x, 0)
        part -= cyl("y", P.M3_HOLE, y0, top, x, 0)
        part -= hexagon("y", y0, y0 + P.M3_NUT_T, x, 0)
    part -= frame_slots(y0, y0 + T, [0])
    keep = [(s * P.UPRIGHT_X - P.BAR / 2, s * P.UPRIGHT_X + P.BAR / 2, y0 - 0.05, y0 + 0.05, -99, 99) for s in (-1, 1)]   # on the uprights
    keep.append((-999, 999, top - 0.05, top + 0.05, -99, 99))                                                         # below the board
    # Each standoff is 0.5 mm from the end of the strip: no chamfer on the rim of the strip.
    keep += [(x - 4.5, x + 4.5, y0 + T - 0.05, y0 + T + 0.05, -4.5, 4.5) for x in (-P.BOARD_HOLE_X / 2, P.BOARD_HOLE_X / 2)]
    return finish(part, "y", keep + seats(hardware()))


def hardware():
    """Screws and nuts on the rail (not printed), in the frame of the part: [(name, solid)]."""
    (d, h), (af, t) = P.M5_SCREW_HEAD, P.M3_NUT_REAL
    y0 = P.FRAME_BACK
    out = [("head of an M5 screw", slot("y", "x", d, P.M5_TRAVEL, y0 + T, y0 + T + h, x, 0)) for x in (-P.UPRIGHT_X, P.UPRIGHT_X)]
    return out + [("nut of a board screw", hexagon("y", y0, y0 + t, x, 0, af=af)) for x in (-P.BOARD_HOLE_X / 2, P.BOARD_HOLE_X / 2)]
