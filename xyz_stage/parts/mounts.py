"""Parts B3, B4 and B11. Motor mounts for NEMA 17 motors. All geometry is new: no Hacker Fab shapes.

The stage stays as the maker assembled it. Remove only the three lock plates with their knobs.
The mounts use the threaded holes that the locks leave free:
  B3 X mount   on the -x face of the middle slide: 2 x M2.5 (holes of the Y lock plate)
  B4 saddle    on the -x face of the top slide: 1 x M3 (hole of the Y lock knob)
               and on the end face of the Z wall: 2 x M2.5 (holes of the Z lock plate)
The saddle holds the Y motor and the Z motor. No printed part is between a micrometer and its slide.

Hole positions: [H] = Hacker Fab model, [F] = factory model SELN LD40-LM (refer to params.py).
The two sources agree on the holes of B3 (0.05) and on the M3 hole of B4 (0.00).
They do not agree on the two holes in the Z wall: 18.0 apart [F], 16.0 apart [H]. B4 has slots there: it fits the two.

Screw access. A hex key must go straight into each screw:
  X motor   Attach it to B3 on the bench. One key hole goes through the second web. Then put B3 on the stage.
  Y motor   Attach it to its plate B11 on the bench. Then attach B11 to the saddle with three screws from the front.
  Z motor   Attach it to the saddle on the stage: the path from the plate to the back wall is free.

Coordinates: frame H (refer to hf.py), as drawn in the file. B3 moves with group "x", B4 with group "y".
Each motor plate has a large centre hole and 3.8 mm screw holes: the motor can move 0.4 mm in its plate.

Finish (refer to cad/finish.py): B3 and B4 have round outer corners, chamfers on their rims, and fillets at the
inner corners that carry the weight of a motor. No edge changes at a face that touches the stage, a motor or B11,
at the slot of a nut, or at the path of a screw head.
B11 has no finish: its two large faces touch B4 and the motor.
"""
import math

from build123d import Pos, Rot

from cad.shapes import box, cone, cyl, prism_z

from .. import hf
from .. import layout as L
from .. import params as Q
from ..finish import finish

K = Q.MOTOR_HOLES / 2
H2 = Q.MOTOR / 2
FACE = -22.02                # -x face of the middle slide and of the top slide [H]
SINK = (Q.M25_HEAD - Q.M25_HOLE) / 2         # depth of a 90 degree countersink

# --- B3 ---
X_PRINT = (0, 0, 0)          # the shelf is on the bed. No support: the slicer makes one bridge of 26 mm below the foot.
# (y, z) of the two M2.5 holes, 7 deep. [H] (11.64, -1.06) and (-6.26, -1.06): 17.9 apart.
# [F] (11.69, -1.01) and (-6.31, -1.01): 18.0 apart. These are the mean values: each source is 0.03 away.
X_HOLES = ((11.66, -1.03), (-6.29, -1.03))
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
ALL = (-200.0, 200.0)        # a range that includes the full part

# --- B4 ---
S_PRINT = (180, 0, 0)        # upside down: the top face is on the bed. No support.
S_M3 = (3.82, 7.49)          # (y, z) of the M3 hole in the top slide, 5 deep [H]. [F]: the same, at the centre of the slide.
# (y, z) of the two M2.5 holes in the end face of the Z wall: lower, upper. The sources do not agree.
Z_HOLES_F = ((5.82, 19.99), (5.82, 37.99))   # [F] 18.0 apart, 37.0 and 55.0 above the bottom face of the stage
Z_HOLES_H = ((6.57, 22.04), (6.57, 38.04))   # [H] 16.0 apart, 3 deep, 39.05 and 55.05 above the bottom face
BASE_TOP = 17.5              # below this height the back wall touches the top slide and the base of the Z stage.
                             # The Z slide comes down to 18.29 [F], 18.49 [H].
PAD = (4.0, 9.2, 41.0)       # the strip touches the end face of the Z wall here: y range, top.
                             # The wall face is y 3.82 to 9.32 [F], 4.32 to 8.82 [H], up to z 41.5.
                             # The Z slide moves at y < 3.32 and the edge of the table moves above z 42.0: no contact.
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
HEAD = (5.6, 3.0)            # M3 socket head: diameter, height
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


def _m25_slot(x_head, x_end, p, q, back):
    """Slot for an M2.5 countersunk screw along x. The screw can be at p, at q, or between them: (y, z).

    The head is at x_head. The slot for the head and the key goes on to x = back.
    The cone of the head touches the two long sides of the slot: the screw holds the part across the slot.
    """
    (y0, z0), (y1, z1) = p, q
    n = math.hypot(y1 - y0, z1 - z0)
    r, big = Q.M25_HOLE / 2, Q.M25_HEAD / 2

    def obround(d, a0, a1):
        return cyl("x", d, a0, a1) + cyl("x", d, a0, a1, n, 0) + box(a0, a1, 0, n, -d / 2, d / 2)

    cut = obround(Q.M25_HOLE, x_head, x_end) + obround(5.6, back, x_head)
    cut += cone("x", Q.M25_HEAD, Q.M25_HOLE, x_head, x_head + SINK) + cone("x", Q.M25_HEAD, Q.M25_HOLE, x_head, x_head + SINK, n, 0)
    cut += prism_y([(x_head, -big), (x_head, big), (x_head + SINK, r), (x_head + SINK, -r)], 0, n)
    return Pos(0, y0, z0) * Rot(math.degrees(math.atan2(z1 - z0, y1 - y0)), 0, 0) * cut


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
    keep = [(FACE - 0.05, FACE + 0.05, *ALL, *ALL),                    # the face on the middle slide
            (xf - 0.05, xf + 0.05, y - H2, y + H2, z - H2, z + H2)]    # the face of the motor
    top = X_LOW + SHELF_T
    fillets = [(xp - 0.1, -37.9, X_Y0 + WEB_T - 0.1, y_end + 0.1, top - 0.05, top + 0.05),          # walls on the shelf
               (xf, xp + 0.1, X_Y0 + WEB_T - 0.1, X_Y0 + WEB_T + 0.1, top, -7.9),                   # first web to the plate
               # Second web to the foot. The first web gets no fillet there: the head of a foot screw is 0.3 from it.
               (xb - 0.1, xb + 0.1, X_Y1 - WEB_T - 0.1, X_Y1 - WEB_T + 0.1, -4.1, X_TOP + 0.1)]
    return finish(part, "z", keep, fillets)


def saddle():
    """B4. One part on the top slide: it holds the Y motor and the Z motor."""
    zy, zz = hf.Z_AXIS
    yx, yz = hf.Y_AXIS
    zf, zp = L.Z_FACE, L.Z_FACE + Q.PLATE_T
    yf, yp = L.Y_FACE, L.Y_FACE - Q.PLATE_T
    y0, y1 = Y_BEAM
    # Back wall, with the faces that touch the stage.
    part = box(BACK, FACE - 1.0, -16.2, 9.2, LOW, TOP)                 # 1 mm away from the Z table, which moves
    part += box(FACE - 1.0, FACE, -16.2, 9.2, LOW, BASE_TOP)           # on the top slide and on the Z base
    part += box(FACE - 1.0, FACE, PAD[0], PAD[1], BASE_TOP, PAD[2])    # strip on the end face of the Z wall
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
    # 2 x M2.5 x 6 countersunk into the Z wall, through the strip. Each hole is a slot from its [F] position
    # to its [H] position. The upper slot is 0.75 long and almost level: it sets the height of the saddle.
    # The lower slot is 2.2 long and almost upright: it sets the position to the left and right.
    for p, q in zip(Z_HOLES_F, Z_HOLES_H):
        part -= _m25_slot(-25.52, FACE, p, q, -40.0)
    keep = [(FACE - 0.05, FACE + 0.05, *ALL, *ALL),                            # the faces on the stage
            (zf - 0.05, zf + 0.05, zy - H2, zy + H2, zz - H2, zz + H2),        # the face of the Z motor
            (*ALL, yp - 0.05, yp + 0.05, *ALL)]                                # the faces that B11 goes on
    # The nuts of the B11 screws: the corners at the open end of a slot stay sharp.
    keep += [(sx - NUT / 2, sx + NUT / 2, yp - 5.6, yp - 2.8, sz - NUT / 2, sz + NUT / 2) for sx, sz in Y_SCREWS]
    # The path of the head and of the key to each screw of the Z wall: no round goes into it.
    keep += [(-40.05, -25.5, min(p[0], q[0]) - 2.8, max(p[0], q[0]) + 2.8, min(p[1], q[1]) - 2.8, max(p[1], q[1]) + 2.8)
             for p, q in zip(Z_HOLES_F, Z_HOLES_H)]
    roof = TOP - ROOF_T
    fillets = [(BACK - 0.1, BACK + 0.1, Z_BEAM[1] - 0.1, Z_BEAM[1] + 0.1, LOW, TOP),       # Z beam to the back wall
               (zp - 0.1, zp + 0.1, Z_BEAM[1] - 0.1, Z_BEAM[1] + 0.1, LOW, TOP),           # Z beam to its motor plate
               (LEG[0] - 0.1, LEG[0] + 0.1, y1 - 0.1, y1 + 0.1, Y_BEAM_LOW, TOP),          # hood wall to the Y beam
               (LEG[0] - 0.1, LEG[0] + 0.1, yp - END - 0.1, yp - END + 0.1, Y_BEAM_LOW, TOP),      # hood wall to the frame
               (LEG[1] - 0.1, yx + H2, y1 - 0.1, yp - END - 0.5, roof - 0.05, roof + 0.05)]        # roof to its walls
    return finish(part, "-z", keep, fillets)


def x_hardware():
    """Screws on B3 (not printed), in the frame of the part: [(name, solid)]. The check of the finish uses them."""
    y, z = hf.X_AXIS
    xp, xb = L.X_FACE + Q.PLATE_T, FACE - FOOT_T
    out = [("head of a motor screw", cyl("x", HEAD[0], xp, xp + HEAD[1], y + du, z + dv)) for du in (-K, K) for dv in (-K, K)]
    for hy, hz in X_HOLES:      # the head in its countersink, and 3 mm of space for the head in front of the hole
        out.append(("foot screw", cyl("x", Q.M25_HEAD, xb - 3.0, xb, hy, hz) + cone("x", Q.M25_HEAD, Q.M25_HOLE, xb, xb + SINK, hy, hz)))
    return out


def saddle_hardware():
    """Screws and nuts on B4 (not printed), in the frame of the part: [(name, solid)]."""
    zy, zz = hf.Z_AXIS
    zp, yp = L.Z_FACE + Q.PLATE_T, L.Y_FACE - Q.PLATE_T
    out = [("head of a motor screw", cyl("x", HEAD[0], zp, zp + HEAD[1], zy + du, zz + dv)) for du in (-K, K) for dv in (-K, K)]
    out.append(("head of the screw of the top slide", cyl("x", HEAD[0], FACE - 4.0 - HEAD[1], FACE - 4.0, *S_M3)))
    # The nut of each B11 screw pulls on the wall between its slot and B11. 6.4: the nut across its corners.
    out += [("nut of a B11 screw", cyl("y", 6.4, yp - 5.2, yp - 2.8, sx, sz)) for sx, sz in Y_SCREWS]
    return out


def y_plate():
    """B11. Plate of the Y motor. Attach the motor to it on the bench. Then attach it to the saddle with 3 x M3 x 12."""
    yx, yz = hf.Y_AXIS
    yf, yp = L.Y_FACE, L.Y_FACE - Q.PLATE_T
    part = box(Y_PLATE_X, yx + H2, yp, yf, yz - H2, TOP)
    part -= _plate_holes("y", yp, yf, yx, yz, Q.PLATE_HOLE)
    for sx, sz in Y_SCREWS:
        part -= cyl("y", Q.MOTOR_SCREW, yp, yf, sx, sz)
    return part
