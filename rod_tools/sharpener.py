"""Rod sharpener: body, end cap, blade clamp, stop shims.

Frame: the rod axis is Z and the rod enters at z = 0 and moves up. The cutting face of the blade lies on y = 0,
the plane that holds the rod axis. The blade body is on the +x, -y side.

Kept from the original (FreeCAD sketches of BladeCarrier and RodGuide): cutting face through the rod axis,
cutting edge 32 deg from the axis (58 deg from the end plane), 1.0 mm flat.
Changed: the blade is located by its old edge, which is parallel to the new cutting edge and 18 mm from it.
The cone angle then comes from the body and not from the snap angle, and sliding the blade along its edge changes nothing.
The cap sets the blade corner and carries the metal depth stop.
"""
import math

from build123d import (Align, Axis, Box, Cone, Cylinder, Plane, Polygon, Pos, Rot, extrude)

import fits as F

HALF = 32.0                     # cone half angle, deg
FLAT = 1.0                      # flat on the rod end
EDGE_LOSS = 0.3                 # assumed steel lost from the 18 mm width: dull the old edge + grind the new one
W = F.BLADE_W - EDGE_LOSS       # blade width in use
PITCH = 10.0                    # segment length along its edge; 8 to 12 fits
COMP = F.HOLE_BIAS / 2          # an outside wall prints this much proud
C, S, T = math.cos(math.radians(HALF)), math.sin(math.radians(HALF)), math.tan(math.radians(HALF))

TOP = 30.0                      # body top = cap face = blade corner
STOP = TOP - 0.4                # rod end at the default setting
COL_TOP = TOP - 4.0             # top of the full bore
LEDGE = 8.0
X0, X1, Y0, Y1 = -12.0, 36.0, -8.0, 12.0
COL_X = 2.5
SCREW_L = 10.0
SHIM = 0.5
CAP_T = SCREW_L - (TOP - STOP) - SHIM      # 9.1
CAP_FLANGE = 4.5
CAP_X1 = 7.0
STOP_XY = (-1.4, 0.2)
CLAMP_T = 4.0
CLAMP_SCREWS = [(9.0, 17.0), (22.0, 17.0)]          # x, z
CAP_SCREWS = [(-8.0, 7.5), (3.5, 8.0)]              # x, y
MIN3 = (Align.MIN,) * 3
CCMIN = (Align.CENTER, Align.CENTER, Align.MIN)


def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=MIN3)


def cyl(d, x, y, z0, z1):
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=CCMIN)


def ycyl(d, x, z, y0, y1):
    return Pos(x, y1, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0, align=CCMIN)


def edge_x(z, off=0.0):
    """x of the line parallel to the cutting edge at height z, `off` mm away from it (square to it), into the blade."""
    return FLAT / 2 + (STOP - z) * T + off / C


def prism(pts, y0, y1):
    """Extrude an (x, z) polygon from y0 to y1."""
    p = Plane.XZ * Polygon(*pts, align=None)            # XZ normal is -y
    return Pos(0, y1, 0) * extrude(p, y1 - y0, dir=(0, -1, 0))


def body():
    b = box(X0, X1, 0 + COMP, Y1, 0, TOP) + box(X0, X1, Y0, COMP, 0, LEDGE) + box(X0, COL_X, Y0, COMP, 0, COL_TOP)
    # datum wall for the old edge, 32 deg overhang from vertical
    o = W + COMP
    b += prism([(edge_x(TOP, o), TOP), (X1, TOP), (X1, STOP - (X1 - FLAT / 2 - o / C) / T)], Y0, COMP)
    b -= prism([(edge_x(TOP, o) - 0.6, TOP + 1), (edge_x(TOP, o) + 0.1, TOP + 1), (edge_x(LEDGE, o) + 0.1, LEDGE),
                (edge_x(LEDGE, o) - 0.6, LEDGE)], 0, COMP + 0.5)      # clears burrs in the corner
    # bore: two bearing lands, relief between, funnel at the drill side, open chip pocket at the tip
    b -= cyl(F.ROD_HOLE, 0, 0, -1, TOP + 1)
    b -= cyl(F.ROD_HOLE + 0.6, 0, 0, 10, 17.0)
    b -= Pos(0, 0, 17.0) * Cone((F.ROD_HOLE + 0.6) / 2, F.ROD_HOLE / 2, 0.6, align=CCMIN)
    b -= Cone(2.8, F.ROD_HOLE / 2, 2.4, align=CCMIN)
    b -= cyl(6.4, 0, 0, COL_TOP, TOP + 1)
    b -= box(X0 - 1, 0, 0, 3.2, COL_TOP, TOP + 1)                     # chips leave to the left and the front
    for x, z in CLAMP_SCREWS:
        b -= ycyl(F.M3_PILOT, x, z, -1, 8.5)
    for x, y in CAP_SCREWS:
        b -= cyl(F.M3_PILOT, x, y, TOP - 8.0, TOP + 1)
    for e in (Axis.Z,):
        v = [x for x in b.edges().filter_by(e) if abs(x.center().X - X0) < .01 or abs(x.center().X - X1) < .01]
        b = b.chamfer(1.0, None, v)
    return b


def cap():
    """Assembled: z from TOP up."""
    c = box(X0, CAP_X1, -5, Y1, TOP, TOP + CAP_FLANGE) + cyl(10.0, *STOP_XY, TOP, TOP + CAP_T)
    c -= cyl(F.M3_PILOT, *STOP_XY, TOP - 1, TOP + 20)
    for x, y in CAP_SCREWS:
        c -= cyl(F.hole(3.0, 0.15), x, y, TOP - 1, TOP + 20)
    v = [e for e in c.edges().filter_by(Axis.Z) if abs(e.center().X - X0) < .01]
    return c.chamfer(1.0, None, v)


def clamp():
    """Assembled: inner face on y = -BLADE_T, heel down to the seat."""
    y1, y0, gap, zt, zb = -F.BLADE_T, -F.BLADE_T - CLAMP_T, 0.4, TOP - 0.3, LEDGE + 0.3
    xl = COL_X + 0.5
    zk = STOP - (xl - FLAT / 2 - 1.2 / C) / T            # where the slope 1.2 behind the edge meets the vertical side
    xr = edge_x(zb, W - gap)
    c = prism([(xl, zb), (xr, zb), (edge_x(zt, W - gap), zt), (edge_x(zt, 1.2), zt), (xl, zk)], y0, y1)
    c += box(xl, xr - 2.0, y1, 0, zb, zb + 2.5)
    for x, z in CLAMP_SCREWS:
        c -= ycyl(F.M3_CLEAR, x, z, y0 - 1, 1)
    return c


def shim(t):
    """1, 2 or 3 notches on the rim: 0.2, 0.5, 0.8 mm."""
    s = Cylinder(5.0, t, align=CCMIN) - cyl(F.M3_CLEAR, 0, 0, -1, 2)
    for i in range({0.2: 1, 0.5: 2, 0.8: 3}[t]):
        a = math.radians(50 * i)
        s -= cyl(1.8, 5 * math.cos(a), 5 * math.sin(a), -1, 2)
    return s


def blade(t=F.BLADE_T, w=W, snap=90 - HALF, pitch=PITCH):
    """Segment with its old edge on the datum and its corner on the cap; bevel on the back (-y) side."""
    # shift the edge if the width differs from W: old edge stays put
    d = W - w
    p0 = (edge_x(TOP, d), TOP)
    a = math.radians(snap - (90 - HALF))                 # tilt of the snapped side from horizontal
    L = w / math.sin(math.radians(snap))
    u = (math.cos(a), math.sin(a))
    q = (p0[0] + L * u[0], p0[1] + L * u[1])
    dn = (S * pitch, -C * pitch)
    b = prism([p0, q, (q[0] + dn[0], q[1] + dn[1]), (p0[0] + dn[0], p0[1] + dn[1])], -t, 0)
    # 60 deg bevel: cut a wedge running along the edge
    k = t / math.tan(math.radians(60)) / C
    from build123d import loft
    f0 = Plane((0, 0, TOP + 2)) * Polygon(*[(x + p0[0] - 2 * T, y) for x, y in ((-3, 0), (0, 0), (k, -t), (k, -t - 1), (-3, -t - 1))], align=None)
    n = pitch * C + 4
    f1 = Plane((0, 0, TOP + 2 - n)) * Polygon(*[(x + p0[0] - 2 * T + n * T, y) for x, y in ((-3, 0), (0, 0), (k, -t), (k, -t - 1), (-3, -t - 1))], align=None)
    return b - loft([f0.face(), f1.face()])


def rod(stop=STOP):
    h = (F.ROD / 2 - FLAT / 2) / T
    return cyl(F.ROD, 0, 0, stop - 60, stop - h) + Pos(0, 0, stop - h) * Cone(F.ROD / 2, FLAT / 2, h, align=CCMIN)


def screw(L=SCREW_L):
    """M3, tip at z = 0 with a 0.3 chamfer, head on top."""
    s = Cone(1.2, 1.5, 0.3, align=CCMIN) + cyl(3.0, 0, 0, 0.3, L) + cyl(5.5, 0, 0, L, L + 3)
    return s


def parts():
    b = body()
    c = Pos(0, 0, -TOP) * cap()
    k = Rot(90, 0, 0) * clamp()                          # outer face on the bed, heel up
    out = {"sharpener_body": b, "sharpener_cap": c, "sharpener_clamp": k}
    for t in (0.2, 0.5, 0.8):
        out[f"sharpener_shim_{t:.1f}"] = shim(t)
    r = {}
    for n, p in out.items():
        bb = p.bounding_box()
        r[n] = Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * p
    return r


def assembly():
    a = {"body": body(), "cap": cap(), "clamp": clamp(), "blade": blade(), "rod": rod(),
         "shim": Pos(*STOP_XY, TOP + CAP_T) * shim(SHIM), "stop_screw": Pos(*STOP_XY, STOP) * screw()}
    for i, (x, z) in enumerate(CLAMP_SCREWS):
        a[f"clamp_screw{i}"] = Pos(x, -F.BLADE_T - CLAMP_T + SCREW_L, z) * Rot(90, 0, 0) * screw()
    for i, (x, y) in enumerate(CAP_SCREWS):
        a[f"cap_screw{i}"] = Pos(x, y, TOP + CAP_FLANGE - SCREW_L) * screw()
    return a


def flat_for(width=W, stop=STOP):
    return FLAT + 2 * (W - width) / C - 2 * (stop - STOP) * T


def checks():
    a, out = assembly(), []

    def vol(p, q):
        r = p & q
        return 0.0 if r is None else sum(s.volume for s in r.solids()) if hasattr(r, "solids") else 0.0

    def add(d, v, ok):
        out.append((d, v, bool(ok)))
    pairs = [("body", "cap"), ("body", "clamp"), ("body", "blade"), ("body", "rod"), ("cap", "clamp"), ("cap", "blade"),
             ("clamp", "blade"), ("clamp", "rod"), ("cap", "rod"), ("rod", "blade"), ("rod", "stop_screw"),
             ("blade", "stop_screw"), ("clamp", "stop_screw"), ("shim", "cap"),
             ("clamp_screw0", "blade"), ("clamp_screw1", "blade"), ("cap_screw0", "stop_screw"), ("cap_screw1", "stop_screw"),
             ("cap_screw0", "shim"), ("cap_screw1", "shim"), ("cap_screw0", "cap"), ("cap_screw1", "cap"),
             ("clamp_screw0", "clamp"), ("clamp_screw1", "clamp")]
    for p, q in pairs:
        v = vol(a[p], a[q])
        add(f"overlap {p} / {q} (mm3)", round(v, 3), v < 0.02)
    # blade edge measured from the solid: the longest edges on the cutting face
    e = min((x for x in blade().edges() if abs(x.center().Y) < 1e-6 and abs((x @ 1 - x @ 0).Z) > 1), key=lambda x: x.center().X)
    d = e @ 1 - e @ 0
    ang = math.degrees(math.atan2(abs(d.X), abs(d.Z)))
    add("cutting edge to rod axis (deg, want 32)", round(ang, 2), abs(ang - HALF) < 0.1)
    p = e @ 0
    x_stop = p.X + (STOP - p.Z) * d.X / d.Z
    add("flat at default stop (mm, want 1.0)", round(2 * x_stop, 3), abs(2 * x_stop - FLAT) < 0.02)
    seat = [f for f in body().faces().filter_by(Axis.Y) if f.normal_at().Y < 0 and abs(f.center().Y - COMP) < 1e-6]
    add("blade seat behind the axis in CAD (mm); prints proud by the same", round(seat[0].center().Y, 3) if seat else None, seat)
    add("flat change per 0.1 mm of blade width (mm)", round(flat_for(W - .1) - FLAT, 3), True)
    add("flat change per 0.1 mm of rod depth (mm)", round(FLAT - flat_for(stop=STOP + .1), 3), True)
    add("flat change per 1/4 turn of the stop screw (mm)", round(FLAT - flat_for(stop=STOP + .125), 3), True)
    y = 0.15
    add("flat error if the cutting face is 0.15 off the axis (mm)", round(2 * math.hypot(.5, y) - 1, 3), 2 * math.hypot(.5, y) - 1 < .1)
    err = math.sqrt((.1 * 2 / C) ** 2 + (.15 * 2 * T) ** 2 + (.1 * 2 * T) ** 2 + .07 ** 2)
    add("flat spread first try, width +-0.1, screw +-0.15, print +-0.1, play (mm)", round(err, 2), err < 0.4)
    # blade variation: thickness 0.4 and 0.6, snap angle, segment length
    for t in (.4, .6):
        v = vol(a["body"], blade(t=t)); add(f"blade {t} thick: face still on the seat, overlap body", round(v, 3), v < .02)
    for sn, pi in ((60, 12), (56, 8), (60, 8), (58, 12)):
        bl = blade(snap=sn, pitch=pi)
        v = sum(vol(bl, a[k]) for k in ("clamp_screw0", "clamp_screw1")) + vol(bl, a["body"])
        add(f"snap {sn} deg, segment {pi} mm: hits screws or body (mm3)", round(v, 3), v < .05)
    eng = SCREW_L - F.BLADE_T - CLAMP_T
    add("clamp screw thread in body (mm)", eng, eng >= 5)
    add("cap screw thread in body (mm)", SCREW_L - CAP_FLANGE, SCREW_L - CAP_FLANGE >= 5)
    add("stop screw thread in cap (mm)", round(CAP_T, 2), CAP_T >= 5)
    add("rod bearing length (mm), of which lands", (round(COL_TOP - 2.4, 1), round(COL_TOP - 2.4 - 7.6, 1)), True)
    walls = {"bore to blade side": COL_X - F.ROD_HOLE / 2, "cap flange": CAP_FLANGE, "clamp": CLAMP_T,
             "stop boss": 5 - F.M3_PILOT / 2, "behind clamp screws": Y1 - 8.5,
             "cap screw to edge": min(Y1 - y for _, y in CAP_SCREWS) - F.M3_PILOT / 2,
             "cap screw to chip pocket": min(math.hypot(*q) for q in CAP_SCREWS) - 3.2 - F.M3_PILOT / 2}
    k = min(walls, key=walls.get)
    add(f"thinnest wall: {k} (mm)", round(walls[k], 2), walls[k] >= F.MIN_WALL)
    import tempfile, os, trimesh
    from build123d import export_stl
    for n, p in parts().items():
        f = os.path.join(tempfile.gettempdir(), f"_{n}.stl"); export_stl(p, f, 0.01, 0.1)
        m = trimesh.load(f); os.remove(f)
        nz, ce = m.face_normals[:, 2], m.triangles_center[:, 2]
        bad = m.area_faces[(nz < -math.cos(math.radians(44))) & (ce > 0.05)].sum()
        add(f"{n}: watertight, one solid", (m.is_watertight, len(p.solids())), m.is_watertight and len(p.solids()) == 1)
        add(f"{n}: area flatter than 45 deg above the bed (mm2, holes only)", round(float(bad), 1), bad < 40)
    return out


if __name__ == "__main__":
    for d, v, ok in checks():
        print("ok  " if ok else "FAIL", d, "=", v)
