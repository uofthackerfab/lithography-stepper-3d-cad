"""Build the printed parts of design B, check each mesh, write STL files to xyz_stage/stl/.

Run from the repository root:  uv run python -m xyz_stage.build [part ...]
No part needs the file of the stage: the dimensions of the stage are numbers in the part files.
"""
import sys
from pathlib import Path

import trimesh
from build123d import export_step, export_stl

from cad.build import on_bed

from .parts import couplers, mounts, riser, small

ROOT = Path(__file__).resolve().parent

# file name: (builder, rotation that puts the part in its print orientation)
PARTS = {
    "B1_riser": (riser.build, riser.PRINT_ROT),
    "B2_chip_frame": (small.chip_frame, (0, 0, 0)),
    "B3_x_motor_mount": (mounts.x_mount, mounts.X_PRINT),
    "B4_saddle": (mounts.saddle, mounts.S_PRINT),
    "B5_coupling_thimble_half": (couplers.thimble_half, (0, 0, 0)),          # two files if X and Y are not the same
    "B6_coupling_shaft_half": (couplers.shaft_half, (0, 0, 0)),
    "B7_lock_ring": (couplers.lock_ring, (0, 0, 0)),
    "B8_z_tube": (couplers.z_tube, (0, 0, 0)),
    "B9_z_cup": (couplers.z_cup, (0, 0, 0)),
    "B10_gauge": (couplers.gauge, (0, 0, 0)),
    "B11_y_motor_plate": (mounts.y_plate, mounts.Y_PRINT),
}
BED = 250                   # the largest part (B4) is 186 mm long: it needs a bed of 256 mm (Bambu P1S, X1C)
B5 = "B5_coupling_thimble_half"
if not couplers.same_thimble_half():
    # The X thimble and the Y thimble are not at the same distance from their slides: one file for each.
    del PARTS[B5]
    PARTS[f"{B5}_x"] = (lambda: couplers.thimble_half("x"), (0, 0, 0))
    PARTS[f"{B5}_y"] = (lambda: couplers.thimble_half("y"), (0, 0, 0))


def main(names):
    (ROOT / "stl").mkdir(exist_ok=True)
    (ROOT / "step").mkdir(exist_ok=True)
    ok = True
    for folder, ext in (("stl", "stl"), ("step", "step")):                 # remove B5 files of an earlier build
        for old in (ROOT / folder).glob(f"{B5}*.{ext}"):
            if old.stem not in PARTS:
                old.unlink()
    for name in names or PARTS:
        builder, rot = PARTS[name]
        part = on_bed(builder(), rot)
        path = ROOT / "stl" / f"{name}.stl"
        export_stl(part, str(path), tolerance=0.01, angular_tolerance=0.1)
        export_step(part, str(ROOT / "step" / f"{name}.step"))
        mesh = trimesh.load(path)
        good = mesh.is_watertight and mesh.is_winding_consistent and mesh.body_count == 1 and max(mesh.extents) <= BED
        ok &= good
        x, y, z = mesh.extents
        print(f"{'OK  ' if good else 'FAIL'} {name:22s} {x:6.1f} x {y:6.1f} x {z:5.1f} mm  {mesh.volume / 1000:6.1f} cm3")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
