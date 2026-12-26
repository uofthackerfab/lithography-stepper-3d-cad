"""Compare design B with the factory model of the stage: SELN LD40-LM, thin type. This is source [F].

    uv run python -m xyz_stage.factory

The file is not in git (licence CC BY-ND 4.0, CADENAS). To get it:
  1. Open the catalogue of SELN on 3Dfindit, LD series:
     https://www.3dfindit.com/en/digitaltwin/ld-series?path=seln%2Fmanual_stages%2Fcross_roller_series%2Fld_asmtab.prj
  2. Select the row LD40-LM, 40 x 40, XYZ, "M: Thin type" (height 65). The standard type LD40-L is 71 high: not that one.
  3. Download the format STEP AP214. The download needs an account.
  4. Save the file as xyz_stage/vendor/seln_ld40_lm.stp.

Frame of the file: y is up. The origin is on the bottom face, at the centre. All slides are at the middle of
their travel and Z is at its low end. The lock plates, their screws and the lock knobs are part of the slide solids.
Design B removes them: this check cuts them off.

Frame H (hf.py): H x = -z, H y = -x, H z = y. Then each slide goes to its centre as drawn in the Hacker Fab file.
"""
import sys
from pathlib import Path

from build123d import GeomType, Pos, Rot, import_step
from OCP.BRepAdaptor import BRepAdaptor_Surface

from cad.shapes import box

from . import hf
from . import layout as L
from . import params as Q
from .parts import mounts

STEP = Path(__file__).resolve().parent / "vendor" / "seln_ld40_lm.stp"
# Solids of the file, in its order.
BOTTOM, MIDDLE, TOP, Z_FRAME, Z_TABLE, Z_MIC, Z_LEVER, Y_MIC, X_MIC = range(9)
HALF = Q.TABLE / 2
FLOOR = -17.01                              # bottom face of the stage in frame H [H]
C_BOTTOM = (-0.68, 2.60)                    # centre of each slide in frame H, as drawn [H]
C_MIDDLE = (hf.X_SLIDE + HALF, 2.69)
C_TOP = (hf.X_SLIDE + HALF, hf.Y_SLIDE - HALF)
FACE = mounts.FACE                          # the lock plates are on this face: z = +20 in the file
# Lock parts, frame H: x0, x1, y0, y1, z0, z1. They are outside the face.
OUT = FACE - 0.001
Y_PLATE = (-25.0, OUT, -10.0, 15.3, -4.2, 12.6)      # on the middle slide, with its two screws
Y_KNOB = (-36.0, OUT, -1.3, 9.0, 2.3, 12.6)          # on the top slide
Z_PLATE = (-25.0, OUT, -7.8, 9.0, 16.3, 41.7)        # on the Z wall, with its two screws
Z_KNOB = (-36.0, OUT, -7.8, 3.0, 19.0, 29.6)         # on the Z slide, at the low end of Z
LIMIT = 0.5                                 # mm3: two faces in one plane give a small volume
# Smallest distance to a part that moves in relation to the mount. None: the two parts touch.
GAPS = {"middle slide": None, "top slide (it moves above the foot)": 0.2, "X micrometer": 1.0,
        "top slide": None, "Z frame": None, "Z micrometer": 1.0, "Z lever": 1.0, "Y micrometer": 1.0, "Z slide": 0.5}
TOL = 0.3                                   # axes of the micrometers, end of the Z thimble
HOLE_TOL = 0.1                              # holes for the screws of the mounts


def to_h(solid, centre, dz=0.0):
    return Pos(centre[0], centre[1], FLOOR + dz) * Rot(0, 0, -90) * Rot(90, 0, 0) * solid


def without(solid, *boxes):
    for b in boxes:
        solid = solid - box(*b)
    return solid


def cylinders(solid, axis, radius):
    """Each cylinder face of this radius along this axis of the file: (point on its axis, bounding box)."""
    for f in solid.faces():
        if f.geom_type != GeomType.CYLINDER:
            continue
        c = BRepAdaptor_Surface(f.wrapped).Cylinder()
        d, p = c.Axis().Direction(), c.Axis().Location()
        if abs(abs((d.X(), d.Y(), d.Z())["xyz".index(axis)]) - 1) < 1e-6 and abs(c.Radius() - radius) < 0.01:
            yield p, f.bounding_box()


def screws(solid, radius, centre):
    """(y, z) in frame H of the screws that go into the lock face: cylinders of this radius that start at the face."""
    out = {(round(centre[1] - p.X(), 2), round(p.Y() + FLOOR, 2))
           for p, b in cylinders(solid, "z", radius) if HALF - 0.1 <= b.min.Z <= HALF + 0.6}
    return sorted(out, reverse=True)


def volume(a, b):
    common = a & b
    return 0.0 if common is None else sum(s.volume for s in common.solids())


def distance(part, other):
    """Distance from the part to the faces of the other solid. The distance between two solids is not
    reliable here: for the micrometers it gives 0 where the faces are 1.9 away."""
    return min(part.distance_to(f) for f in other.faces())


def main():
    if not STEP.exists():
        print(f"{STEP} is missing. Refer to the top of xyz_stage/factory.py.")
        return 2
    s = import_step(str(STEP)).solids()
    if len(s) != 9:
        print(f"The file has {len(s)} solids, expected 9: it is not the LD40-LM model.")
        return 2
    ok = True

    def line(good, text):
        nonlocal ok
        ok &= good
        print(f"   {'OK  ' if good else 'FAIL'}  {text}")

    print("1. Dimensions of the factory model, and the values of the design")
    box_of = [k.bounding_box() for k in s]
    height = box_of[Z_TABLE].max.Y
    line(abs(height - Q.STAGE_LOW) < 0.05, f"height at the low end of Z: {height:.2f} (design {Q.STAGE_LOW:.1f})")
    lo, hi = Q.THIMBLE_OUT_RANGE
    holes = sorted({(round(abs(p.X()), 2), round(abs(p.Z()), 2)) for p, _ in cylinders(s[BOTTOM], "y", 1.75)})
    line(holes == [(Q.BASE_HOLES / 2, Q.BASE_HOLES / 2)],
         f"base holes, 3.5 mm: {holes} from the centre in x and y (design {Q.BASE_HOLES / 2:.1f})")
    for name, out, used in (("X", box_of[X_MIC].max.Z - HALF, Q.THIMBLE_OUT[0]), ("Y", -box_of[Y_MIC].min.X - HALF, Q.THIMBLE_OUT[1])):
        line(lo <= out <= hi, f"end of the {name} thimble from its slide: {out:.2f} (design {used:.2f}, range {lo} to {hi})")
    z_out, z_used = box_of[Z_MIC].max.Z - HALF, FACE - L.Z_END_LOW
    line(abs(z_out - z_used) <= TOL, f"end of the Z thimble from the top slide, low end of Z: {z_out:.2f} (design {z_used:.2f})")
    for name, i, centre, used in (("X", X_MIC, (C_MIDDLE[0], C_BOTTOM[1]), hf.X_AXIS), ("Z", Z_MIC, C_TOP, hf.Z_AXIS)):
        b = to_h(s[i], centre).bounding_box()
        y, z = (b.min.Y + b.max.Y) / 2, (b.min.Z + b.max.Z) / 2
        line(abs(y - used[0]) <= TOL and abs(z - used[1]) <= TOL,
             f"axis of the {name} micrometer: y {y:.2f}, z {z:.2f} (design {used[0]:.2f}, {used[1]:.2f})")
    b = to_h(s[Y_MIC], C_TOP).bounding_box()
    x, z = (b.min.X + b.max.X) / 2, (b.min.Z + b.max.Z) / 2
    line(abs(x - hf.Y_AXIS[0]) <= TOL and abs(z - hf.Y_AXIS[1]) <= TOL,
         f"axis of the Y micrometer: x {x:.2f}, z {z:.2f} (design {hf.Y_AXIS[0]:.2f}, {hf.Y_AXIS[1]:.2f})")

    print("2. Screws of the locks in the factory model, and the holes of the mounts (y, z)")

    def near(found, holes, tol):
        return len(found) == len(holes) and all(abs(a - c) <= tol and abs(b - d) <= tol for (a, b), (c, d) in zip(found, holes))

    found = screws(s[MIDDLE], 2.25, C_MIDDLE)
    line(near(found, mounts.X_HOLES, HOLE_TOL), f"Y lock plate, 2 screws: {found}. B3: {mounts.X_HOLES}")
    found = screws(s[TOP], 1.5, C_TOP)
    line(near(found, [mounts.S_M3], HOLE_TOL), f"Y lock knob: {found}. B4: {mounts.S_M3}")
    found = sorted(screws(s[Z_FRAME], 2.5, C_TOP), key=lambda p: p[1])
    line(near(found, mounts.Z_HOLES_F, 0.02), f"Z lock plate, 2 screws: {found}. B4, [F] end of the slots: {mounts.Z_HOLES_F}")
    print(f"         Hacker Fab model: {mounts.Z_HOLES_H}. This is the other end of the slots.")

    print("3. B3 and B4 on the factory model, locks removed")
    b3, b4 = mounts.x_mount(), mounts.saddle()
    middle = without(to_h(s[MIDDLE], C_MIDDLE), Y_PLATE)
    top = without(to_h(s[TOP], C_TOP), Y_KNOB)
    frame = without(to_h(s[Z_FRAME], C_TOP), Z_PLATE)
    pairs = [(b3, "B3", "middle slide", middle), (b3, "B3", "top slide (it moves above the foot)", top),
             (b3, "B3", "X micrometer", to_h(s[X_MIC], (C_MIDDLE[0], C_BOTTOM[1]))),
             (b4, "B4", "top slide", top), (b4, "B4", "Z frame", frame), (b4, "B4", "Z micrometer", to_h(s[Z_MIC], C_TOP)),
             (b4, "B4", "Z lever", to_h(s[Z_LEVER], C_TOP)), (b4, "B4", "Y micrometer", to_h(s[Y_MIC], C_TOP))]
    for z in (0.0, Q.Z_TRAVEL):
        knob = tuple(v + (z if i > 3 else 0.0) for i, v in enumerate(Z_KNOB))
        pairs.append((b4, "B4", f"Z slide at Z = {z:.0f}", without(to_h(s[Z_TABLE], C_TOP, z), knob)))
    for part, name, label, other in pairs:
        v, gap = volume(part, other), GAPS[label.partition(" at ")[0]]
        if gap is None:
            line(v <= LIMIT, f"{name} on the {label}: {v:.2f} mm3 in common")
        else:
            d = distance(part, other)
            line(v <= LIMIT and d >= gap, f"{name} and the {label}: {v:.2f} mm3 in common, distance {d:.2f} (limit {gap})")

    print("\nAll checks OK" if ok else "\nA CHECK FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
