"""Part 1. Beamsplitter holder: two halves that close around the cube and three tubes.

The split plane contains both tube axes. Base half: x < 0, bolts to the inner
face of the left upright. Cover half: x > 0.
Top and bottom holes: projector tube and objective tube. Back hole (+y): camera sleeve.
Front (-y): closed light trap with an angled back wall.
Finish, version 2 (refer to cad/finish.py): a chamfer on the rim of the outer face of the cover.
The base has no finish: each of its outer edges is on the upright, on the cover or on the camera clamp.
"""
from .. import params as P
from ..finish import finish
from ..shapes import box, cyl, hexagon, prism_x, slot

HX = P.UPRIGHT_GAP / 2      # 22: thickness of each half
HZ = 30.0                   # half height
LIP = 2.0                   # wall between the cube and each tube end
Y_FRONT = -44.0
Y_COVER = 50.0
SCREWS = [(y, z) for y in (-39.5, -21.5, 21.5, 42.0) for z in (-23.0, 23.0)]   # M3 x 20
M5_Z = (-22.5, 22.5)
M5_Y = P.AXIS_TO_FRAME + P.BAR / 2
GRIP = 8.0                  # plastic under each M3 head and nut
CUBE_Z = P.CUBE / 2 + 0.1   # ledge below the cube
FELT_X = P.CUBE / 2 + 0.5   # pocket depth in each half: cube plus compressed felt


def _ribs(x0, x1):
    """Four thin ribs on the pocket walls. They centre the cube and crush if it is large."""
    y = P.CUBE_POCKET / 2 + 0.6 - P.CUBE_RIB
    out = None
    for sy in (-y, y):
        for z in (-13.2, 13.2):          # outside the light opening
            r = cyl("x", 1.2, x0, x1, sy, z)
            out = r if out is None else out + r
    return out


def _cavity():
    c = P.CUBE_POCKET / 2
    seat = CUBE_Z + LIP
    cut = box(-FELT_X, FELT_X, -c, c, -CUBE_Z, CUBE_Z + 0.5)  # cube rests on the bottom ledge
    cut += cyl("z", P.CLEAR_APERTURE, -seat, seat)
    cut += cyl("z", P.TUBE_BORE, seat, HZ) + cyl("z", P.TUBE_BORE, -HZ, -seat)
    cut += cyl("y", P.CLEAR_APERTURE, -seat, seat)
    cut += cyl("y", P.TUBE_BORE, seat, P.FRAME_BACK)
    cut += prism_x([(-seat, -13), (-seat, 13), (-40, 13), (-32, -13)], -13, 13)   # light trap
    return cut


def base():
    part = box(-HX, 0, Y_FRONT, P.FRAME_BACK, -HZ, HZ) - _cavity() + _ribs(-FELT_X, 0)
    for y, z in SCREWS:
        part -= cyl("x", P.M3_HOLE, -HX, 0, y, z)
        part -= hexagon("x", -HX, -GRIP, y, z)
    for z in M5_Z:                                            # M5 x 12 into the upright
        part -= slot("x", "y", P.M5_HOLE, P.M5_TRAVEL, -HX, 0, M5_Y, z)
        part -= slot("x", "y", P.M5_HEAD, P.M5_TRAVEL, -HX + P.FLANGE, 0, M5_Y, z)
    return part


def cover():
    part = box(0, HX, Y_FRONT, Y_COVER, -HZ, HZ) - _cavity() + _ribs(0, FELT_X)
    for y, z in SCREWS:
        part -= cyl("x", P.M3_HOLE, 0, HX, y, z)
        part -= cyl("x", P.M3_HEAD, GRIP, HX, y, z)
    return finish(part, "-x", [(-0.05, 0.05, -99, 99, -99, 99)])              # keep: the face on the base


def base_hardware():
    """Screws and nuts on the base (not printed), in the frame of the part: [(name, solid)]."""
    (d5, h5), (af, t) = P.M5_SCREW_HEAD, P.M3_NUT_REAL
    out = [("head of an M5 screw", slot("x", "y", d5, P.M5_TRAVEL, -HX + P.FLANGE, -HX + P.FLANGE + h5, M5_Y, z)) for z in M5_Z]
    return out + [("nut of an M3 screw", hexagon("x", -GRIP - t, -GRIP, y, z, af=af)) for y, z in SCREWS]


def cover_hardware():
    """Screws on the cover (not printed): [(name, solid)]."""
    d, h = P.M3_SCREW_HEAD
    return [("head of an M3 screw", cyl("x", d, GRIP, GRIP + h, y, z)) for y, z in SCREWS]
