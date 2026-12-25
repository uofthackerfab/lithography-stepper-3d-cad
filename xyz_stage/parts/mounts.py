"""Parts B3, B4 and B11. Motor mounts for NEMA 17 motors. All geometry is new: no Hacker Fab shapes.

The stage stays as the maker assembled it. Remove only the three lock plates with their knobs.
The mounts use the threaded holes that the locks leave free:
  B3 X mount   on the -x face of the middle slide: 2 x M2.5 (holes of the Y lock plate)
  B4 saddle    on the -x face of the top slide: 1 x M3 (hole of the Y lock knob)
               and on the end face of the Z wall: 2 x M2.5 (holes of the Z lock plate)
The saddle holds the Y motor and the Z motor. No printed part is between a micrometer and its slide.

Screw access. A hex key must go straight into each screw:
  X motor   Attach it to B3 on the bench. One key hole goes through the second web. Then put B3 on the stage.
  Y motor   Attach it to its plate B11 on the bench. Then attach B11 to the saddle with three screws from the front.
  Z motor   Attach it to the saddle on the stage: the path from the plate to the back wall is free.

Coordinates: frame H (refer to hf.py), as drawn in the file. B3 moves with group "x", B4 with group "y".
Each motor plate has a large centre hole and 3.8 mm screw holes: the motor can move 0.4 mm in its plate.
"""
from build123d import Rot

from cad.shapes import box, cone, cyl, prism_z

from .. import hf
from .. import layout as L
from .. import params as Q

K = Q.MOTOR_HOLES / 2
H2 = Q.MOTOR / 2
FACE = -22.02                # -x face of the middle slide and of the top slide [H]
SINK = (Q.M25_HEAD - Q.M25_HOLE) / 2         # depth of a 90 degree countersink

# --- B3 ---
X_PRINT = (0, 0, 0)          # the shelf is on the bed. No support: the slicer makes one bridge of 26 mm below the foot.
X_HOLES = ((11.64, -1.06), (-6.26, -1.06))   # (y, z) of the two M2.5 holes, 7 deep [H]
FOOT_T = 6.0                 # an M2.5 x 10 countersunk screw then enters the slide by 4
X_Y0, X_Y1 = -13.3, 21.1     # the foot. The X micrometer holder is at y = 22.6.
WEB_T = 4.0                  # two webs, one at each end of the foot
X_TOP = 2.6                  # the saddle moves above this height
X_LOW = -31.5                # the shelf is below the motor
SHELF_T = 3.0
RIB = (-60.0, -46.0, -24.0)  # rib on the shelf, from the plate to the second web: x range, top. It is below the coupling.
X_PLATE_TOP = 12.6           # the lock ring of the Z tube moves 1 mm above the plate
X_PLATE_Y = 12.6             # the motor starts at 12.95. Left of this the plate is low: the key for the foot screw goes above it.
KEY = 4.5                    # hole for a 2.5 mm hex key

# --- B4 ---
S_PRINT = (180, 0, 0)        # upside down: the top face is on the bed. No support.
S_M3 = (3.82, 7.49)          # (y, z) of the M3 hole in the top slide, 5 deep [H]
S_M25 = ((6.57, 22.04), (6.57, 38.04))       # (y, z) of the two M2.5 holes in the Z wall, 3 deep [H]
TOP = 44.6                   # top face. The chip frame is 1.0 above it when Z is at its low end.
LOW = 4.0                    # the X mount moves below this height
LOW_X = 5.7                  # above the lock ring of the X coupling
BACK = -32.0                 # -x face of the back wall
WALL = 2.0                   # wall of the hollow beams
Z_BEAM = (-26.0, -6.0)       # y range of the beam to the Z motor
Y_BEAM = (25.0, 40.0)        # y range of the beam along the +y face of the stage
Y_BEAM_LOW = 8.2             # the screws at the rail ends of the middle slide move below this height
LEG = (3.0, 7.5)             # x range of the wall beside the Y coupling
ROOF_T = 3.5
END = 8.0                    # depth of the frame at the open end of the hood. The Y motor plate B11 goes on it.
Y_PLATE_X = -0.5             # -x edge of B11
Y_SCREWS = ((7.5, 36.5), (45.0, 36.5), (3.75, -2.0))   # (x, z) of the three M3 x 12 screws of B11 [H]
Y_PRINT = (90, 0, 0)         # B11 flat on the bed
NUT = 5.7                    # slot for an M3 nut (5.5 across flats)
SLOT = 16.0                  # slot for the Z thimble (13.25)


def prism_y(points_xz, y0, y1):
    """Polygon given in (x, z), from y0 to y1."""
    return Rot(90, 0, 0) * prism_z(points_xz, -y1, -y0)


def _plate_holes(axis, a0, a1, u, v, centre):
    cut = cyl(axis, centre, a0, a1, u, v)
    for du in (-K, K):
        for dv in (-K, K):
            cut += cyl(axis, Q.MOTOR_SCREW, a0, a1, u + du, v + dv)
    return cut


def _m25(x_head, x_end, y, z):
    """Hole for an M2.5 countersunk screw along x. The head is at x_head."""
    return cyl("x", Q.M25_HOLE, x_head, x_end, y, z) + cone("x", Q.M25_HEAD, Q.M25_HOLE, x_head, x_head + SINK, y, z)


def x_mount():
    """B3. A foot on the slide, two webs, a shelf below the motor and the motor plate.

    The two webs hold the foot at its two ends. Thus the weight of the motor does not twist the mount.
    """
    y, z = hf.X_AXIS
    xf, xp, xb = L.X_FACE, L.X_FACE + Q.PLATE_T, FACE - FOOT_T
    y_end = y + H2 + 3.0
    part = box(xb, FACE, X_Y0, X_Y1, -4.0, X_TOP)                      # foot: above the rails of the bottom slide
    part += box(xb, FACE, 18.5, X_Y1, -8.5, -4.0)                      # on the skirt of the slide
    part -= box(FACE - 0.5, FACE, X_Y0, X_Y1, 1.2, X_TOP)              # the top slide moves at this face
    # Lower edge of the webs: above the bottom slide (x > -29.5) and beside the riser (x > -38).
    low = [(xb, -8.5), (-29.5, -8.5), (-38.0, -16.5), (-38.0, X_LOW)]
    part += prism_y([(xf, X_LOW), (xf, X_TOP), (xb, X_TOP)] + low, X_Y0, X_Y0 + WEB_T)
    # The second web starts behind the coupling. A rib on the shelf joins it to the plate.
    part += prism_y([(RIB[1], X_LOW), (RIB[1], X_TOP), (xb, X_TOP)] + low, X_Y1 - WEB_T, X_Y1)
    part += box(RIB[0], RIB[1], X_Y1 - WEB_T, X_Y1, X_LOW, RIB[2])
    part += box(RIB[1], -38.0, X_Y1 - 2 * WEB_T, X_Y1 - WEB_T, X_LOW, -16.5)   # thicker column: a key hole goes through it
    part += box(xf, -38.0, X_Y0, y_end, X_LOW, X_LOW + SHELF_T)        # shelf
    part += box(xf, xp, X_PLATE_Y, y_end, X_LOW, X_PLATE_TOP)          # motor plate
    part += box(xf, xp, X_Y0, X_PLATE_Y, X_LOW, -8.0)                  # lower at the left: the screwdriver goes above it
    part -= _plate_holes("x", xf, xp, y, z, Q.PLATE_HOLE)
    for hy, hz in X_HOLES:
        part -= _m25(xb, FACE, hy, hz)
    part -= cyl("x", 6.0, xf, xp, *X_HOLES[0])                         # notch in the plate edge for the key of the foot screw
    part -= cyl("x", KEY, RIB[1], -38.0, y - K, z - K)                 # key hole to the motor screw at the lower left
    return part


def saddle():
    """B4. One part on the top slide: it holds the Y motor and the Z motor."""
    zy, zz = hf.Z_AXIS
    yx, yz = hf.Y_AXIS
    zf, zp = L.Z_FACE, L.Z_FACE + Q.PLATE_T
    yf, yp = L.Y_FACE, L.Y_FACE - Q.PLATE_T
    y0, y1 = Y_BEAM
    # Back wall, with the faces that touch the stage.
    part = box(BACK, FACE - 1.0, -16.2, 9.2, LOW, TOP)                 # 1 mm away from the Z table, which moves
    part += box(FACE - 1.0, FACE, -16.2, 9.2, LOW, 17.9)               # on the top slide and on the Z base
    part += box(-25.52, FACE, 4.0, 9.2, 17.9, TOP)                     # strip on the end face of the Z wall
    # Block around the Z micrometer, to the +y face of the stage.
    part += box(-40.0, -26.4, 9.2, y1, LOW_X, TOP)
    part += box(BACK, -26.4, 9.2, y0, LOW, LOW_X)
    # Beam to the Z motor, and its plate.
    part += box(zp, FACE - 1.0, Z_BEAM[0], Z_BEAM[1], LOW, TOP)
    part += box(zf, zp, Z_BEAM[0], zy + H2, 2.0, TOP)
    # Beam along the +y face, then a hood above the Y coupling, and the Y motor plate.
    part += box(-26.4, 16.5, y0, y1, Y_BEAM_LOW, TOP)
    part += box(LEG[0], yx + H2, y1, yp, TOP - ROOF_T, TOP)            # roof
    part += box(LEG[0], LEG[1], y1, yp, Y_BEAM_LOW, TOP)               # wall beside the coupling
    part += box(yx + H2 - 3.5, yx + H2, y1, yp, 26.0, TOP)             # short wall at the far side, above the motor screws
    # Frame at the open end of the hood. The Y motor plate B11 goes on it.
    part += box(Y_PLATE_X, 8.0, yp - END, yp, -7.0, TOP)               # column at the left, down to the lowest screw
    part += box(Y_PLATE_X, 12.0, yp - END, yp, 29.0, TOP)              # boss, top left
    part += box(40.5, yx + H2, yp - END, yp, 29.0, TOP)                # boss, top right

    # Hollow beams. Each has one small hole in a side wall: the mesh is then one body.
    part -= box(zf + WALL, -35.0, Z_BEAM[0] + WALL, Z_BEAM[1] - WALL, LOW + WALL, TOP - WALL)
    part -= cyl("y", 4.0, Z_BEAM[0], Z_BEAM[0] + WALL, (zp - 35.0) / 2, (LOW + TOP) / 2)
    part -= box(-26.4 + WALL, LEG[0] - WALL, y0 + WALL, y1 - WALL, Y_BEAM_LOW + WALL, TOP - WALL)
    part -= cyl("y", 4.0, y1 - WALL, y1, -12.0, (Y_BEAM_LOW + TOP) / 2)
    # Motor plates.
    part -= _plate_holes("x", zf, zp, zy, zz, Q.PLATE_HOLE)
    # Screws of B11: a hole and a slot for an M3 nut. Two slots are open at the top, one at the left.
    for sx, sz in Y_SCREWS:
        part -= cyl("y", 3.4, yp - END, yp, sx, sz)
        if sz > yz:
            part -= box(sx - NUT / 2, sx + NUT / 2, yp - 5.6, yp - 2.8, sz - 3.2, TOP)
        else:
            part -= box(Y_PLATE_X, sx + 3.2, yp - 5.6, yp - 2.8, sz - NUT / 2, sz + NUT / 2)
    # Z micrometer: a slot, open at the bottom. Put the saddle on from above, 5 mm away from the stage.
    # Then push it against the stage. No part of the saddle is below the Z micrometer.
    part -= cyl("x", SLOT, -40.0, -26.4, zy, zz) + box(-40.0, -26.4, zy - SLOT / 2, zy + SLOT / 2, LOW - 1.0, zz)
    # M3 x 8 into the top slide: 4 mm of plastic below the head.
    part -= cyl("x", Q.MOTOR_SCREW - 0.4, FACE - 4.0, FACE, *S_M3) + cyl("x", 6.5, BACK, FACE - 4.0, *S_M3)
    # 2 x M2.5 x 6 countersunk into the Z wall, through the strip.
    for hy, hz in S_M25:
        part -= _m25(-25.52, FACE, hy, hz) + cyl("x", 5.6, -40.0, -25.52, hy, hz)
    return part


def y_plate():
    """B11. Plate of the Y motor. Attach the motor to it on the bench. Then attach it to the saddle with 3 x M3 x 12."""
    yx, yz = hf.Y_AXIS
    yf, yp = L.Y_FACE, L.Y_FACE - Q.PLATE_T
    part = box(Y_PLATE_X, yx + H2, yp, yf, yz - H2, TOP)
    part -= _plate_holes("y", yp, yf, yx, yz, Q.PLATE_HOLE)
    for sx, sz in Y_SCREWS:
        part -= cyl("y", Q.MOTOR_SCREW, yp, yf, sx, sz)
    return part
