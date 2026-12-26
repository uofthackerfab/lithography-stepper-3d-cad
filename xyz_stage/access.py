"""Assembly checks for design B. Can each part go to its position? Can a hex key go into each screw and turn?

    uv run python -m xyz_stage.access

1. Paths. Each part moves back from its position, along the direction in which it is installed.
   It must not touch a part that is installed before it. The order is that of the README, section 6.
2. Keys. An L key (ISO 2936) must go into each screw, and its handle must turn 70 degrees or more.
   A hex key needs 60 degrees. The arm in the screw is the long arm, but for two cases: the short arm.
3. Stage to riser. The three screws go down through the base of the stage: the slides must be at an end
   of their travel. If the base has threaded holes, the screws go up from inside the riser.
4. Set screws of the two couplings, and fingers on the three lock rings.

X and Y are at the middle of their travel. Z is at its low end.
"""
import sys

from build123d import Pos, Rot

from cad.shapes import cyl

from . import assembly as B
from . import hf
from . import layout as L
from . import params as Q
from .parts import couplers, mounts, riser

LIMIT = 0.5                   # mm3
M3_KEY, M25_KEY = (3.0, 58.0), (2.0, 46.0)      # diameter of the test cylinder, length
HEAD = (5.6, 3.0)             # M3 socket head
X_GROUP = ("B3 X mount", "motor X", "B5 thimble half X", "B6 shaft half X", "B7 lock ring X")
Y_COUPLING = ("B5 thimble half Y", "B6 shaft half Y", "B7 lock ring Y")
RING_WAIT = 8.0               # the Z ring waits this far from its tight position, nearer to the stage
KEYS = {1.5: (45.0, 14.0), 2.0: (50.0, 16.0), 2.5: (56.0, 18.0)}     # L keys, ISO 2936: long arm, short arm
IN = 2.0                      # the key goes this far into the socket
SWING = 70                    # degrees that the handle must turn. A hex key needs 60.
BASE_FLANGE = 6.0             # the corner holes of the stage base go through a flange of this thickness [H]
BASE_STEP = 2.5               # factory model [F]: 3.5 mm hole, then a flat step of 6.5 mm at this height, for a socket head
BOXES = {}                    # bounding boxes of the fixed parts: they are slow to calculate


def volume(a, b):
    ba, bb = a.bounding_box(), b.bounding_box()
    if (ba.max.X < bb.min.X or bb.max.X < ba.min.X or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y
            or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z):
        return 0.0
    common = a & b
    return 0.0 if common is None else sum(s.volume for s in common.solids())


def hits(moving, fixed, skip=()):
    out = []
    for na, a in moving:
        for nb, b in fixed:
            if {na, nb} in skip:
                continue
            v = volume(a, b)
            if v > LIMIT:
                out.append(f"{na} / {nb} {v:.1f} mm3")
    return out


def box_of(name, solid):
    if name not in BOXES:
        b = solid.bounding_box()
        BOXES[name] = (b.min.X, b.max.X, b.min.Y, b.max.Y, b.min.Z, b.max.Z)
    return BOXES[name]


def touch(solid, fixed):
    """Names of the fixed parts that the solid goes into. The same as hits(), but with stored boxes."""
    out, s = [], solid.bounding_box()
    for name, other in fixed:
        b = box_of(name, other)
        if s.max.X < b[0] or s.min.X > b[1] or s.max.Y < b[2] or s.min.Y > b[3] or s.max.Z < b[4] or s.min.Z > b[5]:
            continue
        common = solid & other
        if common is not None and sum(k.volume for k in common.solids()) > LIMIT:
            out.append(name)
    return out


def turn(axis, angle):
    return Rot(angle, 0, 0) if axis == "x" else Rot(0, angle, 0) if axis == "y" else Rot(0, 0, angle)


def l_key(g, axis, sign, head, size, fixed, short=False, step=10):
    """An L key in a screw. head = centre of the top of the screw head, in the frame of g. sign = direction
    from the head to the hand, along the axis. Return (parts that the arm in the screw touches, largest
    angle that the handle can turn)."""
    long_arm, short_arm = KEYS[size]
    arm, handle = (short_arm, long_arm) if short else (long_arm, short_arm)
    d, i = size + 0.5, "xyz".index(axis)
    lo, hi = sorted((head[i], head[i] + sign * (arm - IN)))
    blocked = touch(g * cyl(axis, d, lo, hi, *[head[j] for j in range(3) if j != i]), fixed)
    bend = list(head)
    bend[i] += sign * (arm - IN - d / 2)
    bar = cyl("y", d, 0, handle, 0, 0) if axis == "x" else cyl("x", d, 0, handle, 0, 0)
    free = [not touch(g * (Pos(*bend) * turn(axis, a) * bar), fixed) for a in range(0, 360, step)]
    if all(free):
        return blocked, 360
    best = 0
    for k in range(len(free)):
        n = 0
        while free[(k + n) % len(free)]:
            n += 1
        best = max(best, n)
    return blocked, max(0, best - 1) * step


def main():
    items = {n: s for n, _, s in B.parts(0, 0, 0.0, stepper=[])}
    T = hf.to_stepper()
    gx, gy = T * hf.group_move("x", 0, 0), T * hf.group_move("y", 0, 0)

    def pick(*names):
        return [(n, items[n]) for n in names]

    stage = [(n, s) for n, s in items.items() if n.startswith("stage:") or n == "B1 riser"]
    xg, saddle = pick(*X_GROUP), pick("B4 saddle")
    ring = [("B7 lock ring Z", Pos(-RING_WAIT, 0, 0) * items["B7 lock ring Z"])]
    tube, zmotor = pick("B8 Z tube", "Z pins"), pick("motor Z", "B9 Z cup")
    ycoupling, yplate = pick(*Y_COUPLING), pick("B11 Y motor plate", "motor Y")
    ok = True

    # Stepper frame: +x is away from the stage on the side of the X and Z micrometers. -y is to the front.
    back = [(d, 0, 0) for d in (1, 3, 6, 10, 15, 20, 30, 50, 70)]
    front = [(0, -d, 0) for d in (2, 6, 12, 20, 30)]
    paths = (
        ("B3 with the X motor and the X coupling: to the stage", xg, stage, back[:6]),
        ("B4 saddle: 5 mm from the stage, down, then to the stage", saddle, stage + xg,
         [(5, 0, h) for h in (60, 30, 15, 8, 3, 0.5, 0)] + [(3, 0, 0), (1, 0, 0)]),
        ("Z ring: on the thimble to its waiting position", pick("B7 lock ring Z"), stage + saddle + xg,
         [(-d, 0, 0) for d in (2, 4, 6, RING_WAIT)]),
        ("Z tube with pins: through the Z plate", tube, stage + saddle + xg + ring, back),
        ("Z motor with the cup: from the rear", zmotor, stage + saddle + xg + tube + ring, back[:7]),
        ("Y coupling: through the open end of the hood", ycoupling, stage + saddle + xg, front),
        ("Y motor on its plate B11: from the front", yplate, stage + saddle + xg + ycoupling, front),
    )
    print("1. Paths")
    for title, moving, fixed, moves in paths:
        bad = []
        for m in moves:
            found = hits([(n, Pos(*m) * s) for n, s in moving], fixed, skip=B.FITS)
            bad += [f"at {m}: {h}" for h in found]
        ok &= not bad
        print(f"   {'OK  ' if not bad else 'FAIL'}  {title}")
        for line in bad[:4]:
            print(f"         {line}")

    print(f"2. Keys (L key in the screw; the handle must turn {SWING} degrees or more)")
    k = Q.MOTOR_HOLES / 2

    def key(title, g, axis, sign, head, size, fixed, short=False):
        nonlocal ok
        blocked, angle = l_key(g, axis, sign, head, size, fixed, short)
        good = not blocked and angle >= SWING
        ok &= good
        arm = "short arm in the screw" if short else "long arm in the screw"
        print(f"   {'OK  ' if good else 'FAIL'}  {title}: {size} mm key, {arm}, handle turns {angle} degrees"
              + (f". The key touches: {', '.join(blocked[:3])}" if blocked else ""))

    corners = ((-k, -k), (-k, k), (k, -k), (k, k))
    # X motor: on the bench. Only B3 and the coupling are there. One screw is behind a web: the key goes through a hole.
    (y, z), x0 = hf.X_AXIS, L.X_FACE + Q.PLATE_T + HEAD[1]
    for (u, v), name in zip(corners, ("lower left, through the key hole", "upper left", "lower right", "upper right")):
        key(f"X motor screw, {name} (on the bench)", gx, "x", 1, (x0, y + u, z + v), 2.5, xg)
    # Foot of B3: the X motor is on.
    for hy, hz in mounts.X_HOLES:
        key(f"B3 foot screw at y {hy:.1f}", gx, "x", -1, (mounts.FACE - mounts.FOOT_T, hy, hz), 1.5, stage + xg)
    # Saddle: the X group is on.
    key("Saddle, M3 screw", gy, "x", -1, (mounts.FACE - 4.0 - HEAD[1], *mounts.S_M3), 2.5, stage + xg + saddle)
    for source, holes in (("F", mounts.Z_HOLES_F), ("H", mounts.Z_HOLES_H)):     # the two ends of each slot
        for hy, hz in holes:
            key(f"Saddle, M2.5 screw at z {hz:.1f} [{source}]", gy, "x", -1, (-25.6, hy, hz), 1.5, stage + xg + saddle)
    # Z motor: the tube and the cup are there. The X motor is in front of one screw: the short arm goes in there.
    (y, z), x0 = hf.Z_AXIS, L.Z_FACE + Q.PLATE_T + HEAD[1]
    there = stage + xg + saddle + tube + pick("B9 Z cup", "B7 lock ring Z", "motor Z")
    for (u, v), name in zip(corners, ("lower rear", "upper rear", "lower front", "upper front")):
        key(f"Z motor screw, {name}", gy, "x", 1, (x0, y + u, z + v), 2.5, there, short=(u, v) == (k, -k))
    # Y motor: its four screws go in on the bench. Their heads must have space in the hood.
    (x, z), y0 = hf.Y_AXIS, L.Y_FACE - Q.PLATE_T
    for u, v in corners:
        found = touch(gy * cyl("y", HEAD[0], y0 - HEAD[1], y0, x + u, z + v), saddle + ycoupling)
        ok &= not found
        print(f"   {'OK  ' if not found else 'FAIL'}  Y motor screw head at x {x + u:.1f}, z {z + v:.1f}: space in the hood")
    # B11: three screws from the front, beside the motor.
    for sx, sz in mounts.Y_SCREWS:
        key(f"B11 screw at x {sx:.1f}, z {sz:.1f}", gy, "y", 1, (sx, L.Y_FACE + HEAD[1], sz), 2.5,
            stage + xg + saddle + ycoupling + yplate)

    print("3. Stage to riser")
    h, top = Q.BASE_HOLES / 2, Q.RISER_TOP + BASE_FLANGE
    here = Pos(0, 0, 0)
    # From above (the catalogue: holes for M3 countersunk screws). Slides: (dx, dy) in frame H. The stage is
    # turned 180 degrees: dx = +6.5 is the left end, dy = -6.5 is the rear end.
    for (sx, sy), (dx, dy), where in (((1, -1), (6.5, -6.5), "left and rear"), ((1, 1), (6.5, -6.5), "left and rear"),
                                      ((-1, -1), (-6.5, -6.5), "right and rear")):
        BOXES.clear()
        upper = [(n, s) for n, _, s in B.parts(dx, dy, 0.0, stepper=[]) if n.startswith("stage:") and "bottom slide" not in n]
        key(f"From above, hole x {sx * h:+.0f} y {sy * h:+.0f}, upper slides at the {where} end", here, "z", 1,
            (sx * h, sy * h, top), 2.0, upper)
        key(f"From above, hole x {sx * h:+.0f} y {sy * h:+.0f}, socket head on a flat step", here, "z", 1,
            (sx * h, sy * h, Q.RISER_TOP + BASE_STEP + HEAD[1]), 2.5, upper)
        tight = touch(cyl("z", 5.5, top, top + 60.0, sx * h, sy * h), upper)
        print(f"         a 5.5 mm screw head goes straight down: {'yes' if not tight else 'no, tilt the screw (' + tight[0] + ')'}")
    BOXES.clear()
    # From below (a base with threaded holes): socket head screws in the nut pockets, the key is in the tube.
    socket = Q.RISER_TOP - Q.PAD_H - riser.TOP_T - 0.2
    for sx, sy in riser.PADS:
        key(f"From below, hole x {sx * h:+.0f} y {sy * h:+.0f}", here, "z", -1, (sx * h, sy * h, socket), 2.5,
            pick("B1 riser"), short=True)

    print("4. Set screws and lock rings")
    # The 1.5 mm key goes through the hole in the rim of B6, into the set screw in the hub.
    for title, g, axis, centre, angle, fixed, b6 in (
            ("X set screw, hole to the front (step 6)", gx, "x", (L.X_FACE + Q.HUB_START + couplers.SET_Z, *hf.X_AXIS), 0,
             stage + xg, "B6 shaft half X"),
            ("Y set screw, hole to the left (step 11)", gy, "y", (hf.Y_AXIS[0], L.Y_FACE - Q.HUB_START - couplers.SET_Z, hf.Y_AXIS[1]), 0,
             stage + xg + saddle + tube + zmotor + ycoupling + yplate, "B6 shaft half Y")):
        r0, (long_arm, short_arm) = Q.SHAFT_HUB / 2, KEYS[1.5]
        bar = cyl("y", 2.0, r0, r0 + long_arm - IN, 0, 0) if axis == "x" else cyl("x", 2.0, r0, r0 + long_arm - IN, 0, 0)
        found = touch(g * (Pos(*centre) * turn(axis, angle) * bar), [f for f in fixed if f[0] != b6])
        ok &= not found
        print(f"   {'OK  ' if not found else 'FAIL'}  {title}" + (f": the key touches {', '.join(found[:3])}" if found else ""))
    # A finger (12 mm) must get to each ring from two directions that are 90 degrees or more apart.
    for title, ring, axis, fixed in (("X ring (step 6)", "B7 lock ring X", "x", stage + xg),
                                     ("Z ring (step 8)", "B7 lock ring Z", "x", stage + xg + saddle + tube),
                                     ("Y ring (step 10)", "B7 lock ring Y", "y", stage + xg + saddle + tube + zmotor + ycoupling)):
        b = items[ring].bounding_box()
        c = ((b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2, (b.min.Z + b.max.Z) / 2)
        r0 = Q.RING_D / 2 + 0.7
        bar = cyl("y", 12.0, r0, r0 + 45.0, 0, 0) if axis == "x" else cyl("x", 12.0, r0, r0 + 45.0, 0, 0)
        free = [a for a in range(0, 360, 15) if not touch(Pos(*c) * turn(axis, a) * bar, [f for f in fixed if f[0] != ring])]
        good = len(free) >= 2 and max((a - b + 180) % 360 - 180 for a in free for b in free) >= 90
        ok &= good
        print(f"   {'OK  ' if good else 'FAIL'}  {title}: a finger gets to the ring at {len(free) * 15} of 360 degrees")

    print("\nAll checks OK" if ok else "\nA CHECK FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
