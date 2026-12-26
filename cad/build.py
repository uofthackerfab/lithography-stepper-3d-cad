"""Build every part, check each mesh, write the STL files.

Run from the repository root:
    uv run python -m cad.build [part ...]         version 2: writes stl/v2/ and step/
    uv run python -m cad.build --v1 [part ...]    version 1: builds each part again and compares it with its file
                                                  in stl/v1/ (the first printed set). It writes no file.
"""
import sys
import tempfile
from pathlib import Path

import trimesh
from build123d import Pos, Rot, export_step, export_stl

from . import finish
from .parts import (adapter_plate, baffle_ring, ball_joint_plate, beamsplitter_holder, board_rail,
                    camera_clamp, camera_sleeve, chip_holder, projector_bracket,
                    side_board_holder, stage_base, test_piece, tube_clamp)

ROOT = Path(__file__).resolve().parent.parent

# file name: (builder, rotation that puts the part in its print orientation)
PARTS = {
    "00_test_piece": (test_piece.build, test_piece.PRINT_ROT),
    "01_beamsplitter_holder_base": (beamsplitter_holder.base, (0, -90, 0)),
    "01_beamsplitter_holder_cover": (beamsplitter_holder.cover, (0, 90, 0)),
    "02_camera_clamp_block": (camera_clamp.block, (90, 0, 0)),
    "02_camera_clamp_cap": (camera_clamp.cap, (0, 0, 0)),
    "02_camera_sleeve": (camera_sleeve.build, camera_sleeve.PRINT_ROT),
    "03_adapter_plate": (adapter_plate.build, adapter_plate.PRINT_ROT),
    "03_projector_bracket": (projector_bracket.build, projector_bracket.PRINT_ROT),
    "04_tube_clamp": (tube_clamp.build, tube_clamp.PRINT_ROT),
    "05_baffle_ring": (baffle_ring.build, baffle_ring.PRINT_ROT),
    "06_board_rail": (board_rail.build, board_rail.PRINT_ROT),
    "07_chip_holder": (chip_holder.build, chip_holder.PRINT_ROT),
    "08_stage_base": (stage_base.build, stage_base.PRINT_ROT),
    "09_side_board_holder": (side_board_holder.build, side_board_holder.PRINT_ROT),
    "10_ball_joint_plate": (ball_joint_plate.plate, (0, 0, 0)),
    "10_ball_joint_plates_x8": (ball_joint_plate.plates_x8, (0, 0, 0)),
    "11_ball_alignment_disc": (ball_joint_plate.disc, (0, 0, 0)),
    "11_ball_alignment_discs_x4": (ball_joint_plate.discs_x4, (0, 0, 0)),
}
BODIES = {"10_ball_joint_plates_x8": 8, "11_ball_alignment_discs_x4": 4}   # batch files: more than one body


def on_bed(part, rot):
    part = Rot(*rot) * part
    bb = part.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * part


def write(part, path):
    """Write the STL file and return its mesh. Where three fillets meet, the mesh has triangles with no area: remove them."""
    export_stl(part, str(path), tolerance=0.01, angular_tolerance=0.1)
    mesh = trimesh.load(path)
    real = mesh.nondegenerate_faces()
    if not real.all():
        mesh.update_faces(real)
        mesh.remove_unreferenced_vertices()
        mesh.export(path)
    return mesh


def check_v1(names):
    """Build version 1 of each part and compare the file with stl/v1/. Return True if each file is the same."""
    ok = True
    with tempfile.TemporaryDirectory() as folder, finish.v1():
        for name in names or PARTS:
            builder, rot = PARTS[name]
            path = Path(folder) / f"{name}.stl"
            export_stl(on_bed(builder(), rot), str(path), tolerance=0.01, angular_tolerance=0.1)
            same = path.read_bytes() == (ROOT / "stl" / "v1" / f"{name}.stl").read_bytes()
            ok &= same
            print(f"{'OK  ' if same else 'FAIL'} {name:30s} {'the same file as stl/v1' if same else 'not the same as stl/v1'}")
    return ok


def main(names):
    if "--v1" in names:
        sys.exit(0 if check_v1([n for n in names if n != "--v1"]) else 1)
    (ROOT / "stl" / "v2").mkdir(parents=True, exist_ok=True)
    (ROOT / "step").mkdir(exist_ok=True)
    ok = True
    for name in names or PARTS:
        builder, rot = PARTS[name]
        part = on_bed(builder(), rot)
        path = ROOT / "stl" / "v2" / f"{name}.stl"
        mesh = write(part, path)
        export_step(part, str(ROOT / "step" / f"{name}.step"))
        good = mesh.is_watertight and mesh.is_winding_consistent and mesh.body_count == BODIES.get(name, 1) and max(mesh.extents) <= 200
        ok &= good
        x, y, z = mesh.extents
        same = path.read_bytes() == (ROOT / "stl" / "v1" / f"{name}.stl").read_bytes()
        print(f"{'OK  ' if good else 'FAIL'} {name:30s} {x:6.1f} x {y:6.1f} x {z:5.1f} mm  {mesh.volume / 1000:6.1f} cm3"
              f"{'   the same file as version 1' if same else ''}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
