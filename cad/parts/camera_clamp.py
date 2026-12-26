"""Part 2. Camera clamp: block on the back faces of the uprights, and a cap.

Along y: sleeve hole, then a full ring around the camera nose (blocks light),
then an open saddle. The camera slides in the saddle to set focus. The cap locks it.
Finish of the block, version 2 (refer to cad/finish.py): round corners along the body, chamfers on the rims,
and a fillet where the flange joins the body. The face on the uprights and the two bores do not change.
The cap has no finish: its bore is the face that holds the camera.

Changes in version 2:
  - Block: each nut slot is 0.4 mm longer at its inner end. In version 1 a nut that is 6.35 mm across its
    corners stops 0.28 mm before the axis of its screw.
  - Cap: the ring has a recess of 6.5 mm at each screw head. In version 1 the head (5.5 mm) is 0.3 mm in the ring.
"""
from build123d import Circle, Pos, extrude

from .. import params as P
from ..finish import finish, seats, version
from ..shapes import box, cyl, frame_slots, hexagon, slot

BORE = P.CAMERA_OD + 0.5
Y0 = P.FRAME_BACK
Y_RING = 106.0              # camera nose can start here: 5.7 in front of the focus position
Y_SADDLE = Y_RING + 12
Y_END = Y_SADDLE + 40
HALF_W = 42.0
Z_BOT, Z_TOP = -37.0, 36.0
CAP_W = 10.0                # narrow: the cap stays in front of the camera ports
CAP_Y = Y_SADDLE + 1        # front edge of the cap
SCREW_X = 37.0              # M3 x 16
# Inner end of each nut slot, from the screw. Version 1: 2.9, and the corner of a 6.35 mm nut stops 0.28 mm
# before the screw axis. Version 2: 3.3.
NUT_END = {1: P.M3_NUT / 2, 2: 3.3}


def block():
    part = box(-HALF_W, HALF_W, Y0, Y_END, Z_BOT, Z_TOP)
    part += box(-HALF_W, HALF_W, Y0, Y0 + P.FLANGE, Z_BOT - 20, Z_TOP + 20)   # flange
    part -= box(-HALF_W, HALF_W, Y_SADDLE, Y_END, 0, Z_TOP)                   # open the saddle
    part -= cyl("y", P.SLEEVE_BORE, Y0, Y_RING)
    part -= cyl("y", BORE, Y_RING, Y_END)
    part -= frame_slots(Y0, Y0 + P.FLANGE, [Z_BOT - 10, Z_TOP + 10])
    yc = CAP_Y + CAP_W / 2
    for s in (-1, 1):
        part -= cyl("z", P.M3_HOLE, -12, 0, s * SCREW_X, yc)
        x0, x1 = sorted((s * (SCREW_X - NUT_END[version()]), s * HALF_W))
        part -= box(x0, x1, yc - P.M3_NUT / 2, yc + P.M3_NUT / 2, -5 - P.M3_NUT_T, -5)   # nut slot
    yf = Y0 + P.FLANGE
    keep = [(-99, 99, Y0 - 0.05, Y0 + 0.05, -99, 99)] + seats(block_hardware())     # the face on the uprights and on the holder
    keep += [(*sorted((s * 30, s * HALF_W)), yc - P.M3_NUT / 2, yc + P.M3_NUT / 2, -5 - P.M3_NUT_T, -5) for s in (-1, 1)]   # the nut slots
    fillets = [(-HALF_W, HALF_W, yf - 0.1, yf + 0.1, z - 0.1, z + 0.1) for z in (Z_BOT, Z_TOP)]   # flange to body
    return finish(part, "y", keep, fillets)


def block_hardware():
    """Screws and nuts on the block (not printed), in the frame of the part: [(name, solid)]."""
    (d5, h5), (af, t) = P.M5_SCREW_HEAD, P.M3_NUT_REAL
    yf, yc = Y0 + P.FLANGE, CAP_Y + CAP_W / 2
    out = [("head of an M5 screw", slot("y", "x", d5, P.M5_TRAVEL, yf, yf + h5, x, z))
           for x in (-P.UPRIGHT_X, P.UPRIGHT_X) for z in (Z_BOT - 10, Z_TOP + 10)]
    out += [("nut of a cap screw", hexagon("z", -5 - t, -5, s * SCREW_X, yc, af=af)) for s in (-1, 1)]
    return out


def cap():
    r = BORE / 2
    part = Pos(0, 0, 0) * extrude(Circle(r + 4), CAP_W)
    part += box(-HALF_W, HALF_W, 1, 7, 0, CAP_W)            # ears; local y is machine z
    part -= box(-HALF_W - 1, HALF_W + 1, -r - 5, 1, 0, CAP_W)
    part -= extrude(Circle(r), CAP_W)
    for s in (-1, 1):
        part -= cyl("y", P.M3_HOLE, 1, 7, s * SCREW_X, CAP_W / 2)
        if version() == 2:                                  # space for the screw head: refer to the top of this file
            part -= cyl("y", P.M3_HEAD, 7, 11, s * SCREW_X, CAP_W / 2)
    return part


def cap_hardware():
    """Screws on the cap (not printed), in the frame of the part: [(name, solid)]."""
    d, h = P.M3_SCREW_HEAD
    return [("head of a cap screw", cyl("y", d, 7, 7 + h, s * SCREW_X, CAP_W / 2)) for s in (-1, 1)]
