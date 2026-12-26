"""Ball indentation press: seats a 1 mm steel ball into both ends of a rod in one squeeze of a vise.

Two identical heads slide in a tray. Each head holds one M3x10 (its tip backs the ball) and a stepped
90 degree V: a shallow land for the ball, a groove for the rod. The rod is trapped along its length by
the tray's V and a swing lid, because a free 72 mm brass rod buckles below the seating force.
A stop screw in head B sets the closed length, so every rod gets the same ball-to-ball distance.

Axis x = rod axis, x = 0 at the tip of screw A. Head z = 0 is its bottom; it sits on the tray floor.
"""
import math
import sys
import tempfile
from pathlib import Path

from build123d import (Axis, Box, Cylinder, Plane, Polygon, Polyline, Pos, Rot, Sphere, chamfer, export_stl,
                       extrude, make_face, revolve)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fits as f

# --- targets
ROD_L = 72.0               # before the seats are pressed
EMBOSS = 0.25              # permanent shortening, both ends together
FLAT = 1.0                 # flat left on the sharpened tip
SCREW_L = 10.0             # M3x10 under the head
M3_PITCH = 0.5

# --- head
HEAD_W = 16.0
INNER = 16.0               # inner face of a head
VERTEX = 10.6              # rod groove vertex, head frame
STEP = 0.7                 # ball groove vertex sits this much higher: (1.0 - 0.5) * sqrt 2 = 0.707
AXIS = VERTEX + math.sqrt(2) * f.ROD / 2
HEAD_TOP = 12.4            # beside the rod groove
WALL_TOP = 17.0            # round the backing screw
LAND = (0.2, 0.65)         # ball land along x; ball centre at 0.5
STOP_Z = 4.6
STOP_ENG = 5.5             # thread length of the stop screw
STOP_OUT = 3.0             # nominal stop screw tip past the inner face

# --- tray and lid
FLOOR = 3.0
SIDE = 3.0                 # side walls
TRAY_DROP = 0.2            # tray groove sits lower, so only the heads locate the rod
LID_GAP = 0.1              # over the rod
LID_T = 4.0
PIVOT, LOCK = (26.0, -6.0), (48.0, 6.0)
TIP_B = 2 * f.BALL + ROD_L - EMBOSS      # tip of screw B when closed
SEAT_Z = round(FLOOR + AXIS + 1.0 + LID_GAP, 1)
PAD_H = 2.5                # head of the M2.5x10 set into the post as a steel stop pad
POST = (INNER, round(TIP_B - INNER - STOP_OUT - PAD_H, 2))


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def xcyl(d, x0, x1, z, y=0):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0)


def vee(x0, x1, vertex, top):
    """90 degree groove, open upward."""
    h = top - vertex
    return extrude(Plane((x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) *
                   Polygon((0, vertex), (h, top), (-h, top), align=None), x1 - x0)


def teardrop(d, x0, x1, z):
    """Horizontal hole with a 45 degree roof, cut flat 0.6 above the circle."""
    r = d / 2
    a = r * math.sqrt(0.5)
    t = r + 0.6
    w = r * math.sqrt(2) - t
    roof = Polygon((-a, z + a), (a, z + a), (w, z + t), (-w, z + t), align=None)
    return xcyl(d, x0, x1, z) + extrude(Plane((x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * roof, x1 - x0)


def head():
    w = HEAD_W / 2
    p = box(-SCREW_L, INNER, -w, w, 0, HEAD_TOP) + box(-SCREW_L, -1.5, -w, w, HEAD_TOP - 1, WALL_TOP)
    p -= xcyl(f.M3_PILOT, -SCREW_L - 1, 0, 12.0)
    p -= box(-1.5, LAND[0], -5, 5, 10.0, 20)                                # window: see the ball, brush it clean
    p -= vee(LAND[0] - .01, LAND[1], VERTEX + STEP, HEAD_TOP + 1)
    p -= vee(LAND[1], INNER + 1, VERTEX, HEAD_TOP + 1)
    p -= xcyl(f.M3_PILOT, INNER - STOP_ENG - 1, INNER + 1, STOP_Z)
    p -= teardrop(f.M3_HEAD_D, -SCREW_L - 1, INNER - STOP_ENG, STOP_Z)     # driver access to the stop screw
    return _ch(p)


def _ch(p):
    return chamfer(p.edges().filter_by(Axis.X).group_by(Axis.Z)[0], 0.5)


def tray():
    inner = f.slot(HEAD_W, 0.25) / 2
    out = inner + SIDE
    x0, x1 = -SCREW_L + 1, TIP_B + SCREW_L - 1
    p = box(x0, x1, -out, out, 0, FLOOR)
    for s in (-1, 1):
        a, b = sorted((s * inner, s * out))
        p += box(x0, x1, a, b, FLOOR - 1, FLOOR + 5)
    p += box(*POST, -out, out, FLOOR - 1, SEAT_Z)
    v = FLOOR + VERTEX - TRAY_DROP
    p -= vee(POST[0] - 1, POST[1] + 1, v, SEAT_Z + 1)
    p -= xcyl(f.M25_PILOT, POST[1] - 10.5, POST[1] + 1, FLOOR + STOP_Z)    # steel stop pad
    for x, y in (PIVOT, LOCK):
        p -= Pos(x, y, SEAT_Z - 4) * Cylinder(f.M3_PILOT / 2, 8.01)
    return p


def lid():
    """Lid in place (bottom at SEAT_Z). Swings clockwise about PIVOT once LOCK is loosened."""
    z0, z1 = SEAT_Z, SEAT_Z + LID_T
    p = box(3, TIP_B - 3, -4, 4, z0, z1) + box(18, 53, -11, 11, z0, z1)
    p -= Pos(*PIVOT, z0) * Cylinder(f.M3_CLEAR / 2, 20)
    p -= Pos(*LOCK, z0) * Cylinder(f.M3_CLEAR / 2, 20)
    dx, dy = LOCK[0] - PIVOT[0], LOCK[1] - PIVOT[1]
    ang = math.degrees(math.atan2(dx, -dy))                                # path of the screw through the lid
    r = f.M3_CLEAR / 2
    p -= Pos(*LOCK, z0) * Rot(0, 0, ang) * box(0, 16, -r - 0.3, r + 0.3, -10, 10)
    return p


def to_b(p):
    return Pos(TIP_B, 0, 0) * Rot(0, 0, 180) * p


def parts():
    h = head()
    return {"press_head_x2": h, "press_tray": tray(), "press_lid": Pos(0, 0, -SEAT_Z) * lid()}


def _screw(length=SCREW_L):
    """M3, tip at x = 0, head toward -x."""
    return xcyl(3.0, -length, 0, 0) + xcyl(5.5, -length - 3, -length, 0)


def _rod():
    a, lo, hi = 0.5 / math.tan(math.radians(30)), f.BALL - EMBOSS / 2, TIP_B - f.BALL + EMBOSS / 2
    pts = [(lo, 0), (lo, FLAT / 2), (lo + a, 1), (hi - a, 1), (hi, FLAT / 2), (hi, 0)]
    return revolve(make_face(Polyline(*pts, close=True)), Axis.X)


def assembly():
    up = Pos(0, 0, FLOOR)
    h = head()
    ax = Pos(0, 0, FLOOR + AXIS)
    stop = Pos(INNER + STOP_OUT, 0, STOP_Z) * _screw()
    ball = Sphere(0.5)
    vs = Rot(0, 90, 0) * _screw()                                          # head up, tip at z = 0
    return {
        "tray": tray(), "head_a": up * h, "head_b": to_b(up * h), "lid": lid(),
        "screw_a": Pos(0, 0, FLOOR + 12) * _screw(), "screw_b": to_b(Pos(0, 0, FLOOR + 12) * _screw()),
        "stop_pad": Pos(POST[1], 0, FLOOR + STOP_Z) * (xcyl(2.5, -10, 0, 0) + xcyl(4.5, 0, PAD_H, 0)),
        "stop_screw": to_b(up * stop), "ball_a": ax * Pos(0.5, 0, 0) * ball, "ball_b": ax * Pos(TIP_B - .5, 0, 0) * ball,
        "rod": ax * _rod(),
        "lid_screw_1": Pos(*PIVOT, SEAT_Z + LID_T - SCREW_L) * vs, "lid_screw_2": Pos(*LOCK, SEAT_Z + LID_T - SCREW_L) * vs,
    }


def seat(depth, hb):
    """Contact radius and force for a 1 mm ball sunk by depth into metal of hardness hb (MPa)."""
    a = math.sqrt(2 * 0.5 * depth - depth ** 2)
    return a, hb * math.pi * a * a


def _vol(c):
    if not c:
        return 0.0
    return sum(s.volume for q in (c if isinstance(c, (list, tuple)) else [c]) for s in q.solids())


def checks():
    out = []
    assert _vol(Box(2, 2, 2) & (Pos(1, 0, 0) * Box(2, 2, 2))) > 3.9        # the overlap test does see overlaps
    add = lambda d, v, ok: out.append((d, v if isinstance(v, str) else round(v, 3), bool(ok)))
    A = assembly()
    allow = {frozenset(p) for p in (("head_a", "screw_a"), ("head_b", "screw_b"), ("head_b", "stop_screw"),
                                    ("tray", "lid_screw_1"), ("tray", "stop_pad"), ("tray", "lid_screw_2"))}   # screws cut their threads
    allow |= {frozenset(("ball_a", "rod")), frozenset(("ball_b", "rod"))}                 # the seats themselves
    n, worst = list(A), (0, "")
    for i, a in enumerate(n):
        for b in n[i + 1:]:
            if frozenset((a, b)) in allow:
                continue
            c = A[a] & A[b]
            vol = _vol(c)
            if vol > worst[0]:
                worst = (vol, f"{a}/{b}")
    add(f"largest unwanted overlap, mm3 {worst[1]}", worst[0], worst[0] < 0.02)
    r2 = math.sqrt(2)
    depth = EMBOSS / 2
    a, f_hi = seat(depth, 1500)
    f_lo = seat(depth, 1000)[1]
    room = FLAT / 2 - a
    for e in (0, .1, -.1):                                                  # every wall grows by e
        rod_c, ball_c = VERTEX + e * r2 + r2, VERTEX + STEP + e * r2 + r2 / 2
        add(f"ball off the rod axis, both grooves {e:+.1f} mm", abs(rod_c - ball_c), abs(rod_c - ball_c) < room)
    lone = abs(1 * r2 - STEP - r2 / 2) + .1 * r2
    add(f"same, only the ball land 0.1 off (room on the flat {room:.2f})", lone, lone < room)
    add("seat diameter", 2 * a, 2 * a < FLAT)
    add("force for hardness 1.0 / 1.5 GPa, N", f"{f_lo:.0f} / {f_hi:.0f}", True)
    add("M3 screw stress, MPa (allow 300)", f_hi / 5.03, f_hi / 5.03 < 300)
    EI = 100e3 * math.pi / 4
    free = math.pi ** 2 * EI / ROD_L ** 2
    add("free rod buckles at, N (so it must be trapped)", free, True)
    side = math.pi ** 2 * 0.3 * f_hi / (POST[1] - POST[0])                                # bow of 0.3 mm in the clearance
    add("side push on lid from a bowed rod, N (two M3 in PETG hold > 300)", side, side < 300)
    spring = f_hi * ROD_L / (100e3 * math.pi) + 2 * f_hi * SCREW_L / (205e3 * 5.03)
    add("elastic give at full force, mm", spring, True)
    turns = (EMBOSS + spring) / M3_PITCH
    add("stop screw turns from touch to full seat", turns, 0.6 < turns < 0.9)
    s50 = 50 * (POST[1] - POST[0]) / (1500 * 20 * 13)
    add("tray give at 50 N on the stop, mm", s50, s50 < 0.01)
    excess = 45 * math.pi / 4 * (4.5 ** 2 - 2.5 ** 2)
    add("vise force the stop pad takes before the PETG behind it yields, N", excess, excess > 300)
    add("stop screw adjustment, mm outward / inward", f"{STOP_OUT - .5} / {SCREW_L - STOP_ENG - STOP_OUT}", True)
    add("thread length: backing, stop, lid, mm", f"{SCREW_L - 1.5} / {STOP_ENG} / {SCREW_L - LID_T}", STOP_ENG >= 4.5)
    add("rod face clears the ball land with a screw 0.2 short/long, mm", 1 - depth - .2 - LAND[1], 1 - depth - .2 > LAND[1])
    add("clamp opening needed, mm", TIP_B + 2 * (SCREW_L + 3) + 2, True)
    # lid swings clear of the walls and lock screw
    L, hit = lid(), 0
    others = [A["head_a"], A["head_b"], A["lid_screw_2"]]
    for g in (-2, -5, -10, -20, -40):
        m = Pos(*PIVOT, 0) * Rot(0, 0, g) * Pos(-PIVOT[0], -PIVOT[1], 0) * L
        for o in others[:2]:
            c = m & o
            hit = max(hit, _vol(c))
        shank = Pos(*LOCK, SEAT_Z) * Cylinder(1.5, 30)
        c = m & shank
        hit = max(hit, _vol(c))
    add("lid swing overlap, mm3", hit, hit < 0.01)
    import trimesh
    tot = 0
    for name, p in parts().items():
        with tempfile.TemporaryDirectory() as t:
            fn = str(Path(t) / "p.stl")
            export_stl(p, fn, tolerance=0.01, angular_tolerance=0.1)
            m = trimesh.load(fn)
        tot += m.volume * (2 if name.endswith("x2") else 1)
        add(f"{name}: watertight, one solid, z min 0, size", str(m.extents.round(1).tolist()),
            m.is_watertight and len(p.solids()) == 1 and abs(m.bounds[0][2]) < 1e-3)
    add("solid volume of the set, cm3", tot / 1000, True)
    return out


if __name__ == "__main__":
    for d, v, ok in checks():
        print("ok  " if ok else "FAIL", d, "=", v)
