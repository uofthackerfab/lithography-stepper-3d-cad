"""Design B in the stepper: the bought XYZ stage with its motors, below the objective.

Run from the repository root:  uv run --with pyvista python -m xyz_stage.assembly [--no-check] [--no-render]

It does these checks:
  1. heights: the chip surface is at the focus of the objective
  2. couplings: length, and the estimated stiffness of the webs
  3. collisions at nine X-Y positions, and at the two ends of Z
  4. Z drive: the pins stay in the slots of the cup for the full Z travel
  5. load on the slides: weight and tilt moment of the motors, mounts and couplings
Output: xyz_stage/img/*.png and xyz_stage/step/design_b.glb (for the 3D viewer: /viewer/#b)

The frame, the optics and the projector come from cad/assembly.py and are not changed.
Not used from design A: the micro-manipulator, part 07 (chip holder), part 08 (stage base).
"""
import sys
from pathlib import Path

from build123d import Color, Compound, Pos, Rot, export_gltf, import_step

from cad import assembly as A
from cad import params as P
from cad import purchased as B
from cad.shapes import box, cyl

from . import hf
from . import layout as L
from . import params as Q
from .parts import couplers, mounts, riser, small

ROOT = Path(__file__).resolve().parent
NOT_USED = ("stage:", "stage base", "chip holder", "chip")
NEW, MOUNT, COUPLER, RING, METAL, MOTOR = "#2f6fb5", "#d9822b", "#e8c547", "#b23a48", "#c9ccd1", "#26282b"
G = 9.81
ISO = 35.264                                # degrees: elevation of an isometric view
PETG = 1.27e-3                              # g/mm3
# Parts that each guide carries. X guide: bottom slide to middle slide. Y guide: middle slide to top slide.
ON_Y = ("motor Y", "motor Z", "B4 saddle", "B11 Y motor plate", "B5 thimble half Y", "B6 shaft half Y", "B7 lock ring Y",
        "B8 Z tube", "B7 lock ring Z", "B9 Z cup", "B2 chip frame")
ON_X = ON_Y + ("motor X", "B3 X mount", "B5 thimble half X", "B6 shaft half X", "B7 lock ring X")


def motor():
    """Motor with the shaft on +z and the front face at z = 0. The flat of the shaft is at +y."""
    path = B.VENDOR_DIR / Q.MOTOR_STEP
    if path.exists():
        return Pos(0, 0, -10) * import_step(str(path))       # in the file, the front face is at z = 10
    h = Q.MOTOR / 2
    return (box(-h, h, -h, h, -Q.MOTOR_LEN, 0) + cyl("z", Q.PILOT, 0, Q.BOSS_H)
            + cyl("z", 5, 0, Q.SHAFT) - box(-3, 3, 2.0, 3, Q.SHAFT - Q.FLAT_LEN, Q.SHAFT))


def along(axis, solid, spin=0):
    """Turn a z-axis solid so that its +z points along `axis` ("+x" or "-y"), after a spin about z."""
    return {"+x": Rot(0, 90, 0), "-y": Rot(90, 0, 0)}[axis] * Rot(0, 0, spin) * solid


def parts(dx=0.0, dy=0.0, z=Q.FOCUS_Z, stepper=None):
    """Return [(name, colour, solid)] in the stepper frame. dx, dy, z: refer to hf.group_move()."""
    T = hf.to_stepper()
    out = [i for i in (stepper if stepper is not None else A.parts(real=True))
           if not i[0].startswith(NOT_USED)]
    out.append(("B1 riser", NEW, riser.build()))
    out += [(f"stage: {name}", METAL, solid) for name, _, solid in hf.reference(dx, dy, z)]

    c, m = couplers, motor()
    gx, gy, gz = T * hf.group_move("x", dx, dy), T * hf.group_move("y", dx, dy), T * hf.group_move("z thimble", dx, dy, z)
    out.append(("B3 X mount", MOUNT, gx * mounts.x_mount()))
    out.append(("B4 saddle", MOUNT, gy * mounts.saddle()))
    out.append(("B11 Y motor plate", NEW, gy * mounts.y_plate()))

    # X: the motor points to +x. Positions along x, from the motor to the stage.
    (u, v), n = hf.X_AXIS, c.HUB_A_LEN
    web_b, web_a = L.X_FACE + Q.HUB_START, hf.X_END - Q.WEB_A
    for name, colour, x, solid in (("motor X", MOTOR, L.X_FACE, m), ("B6 shaft half X", COUPLER, web_b, c.shaft_half()),
                                   ("B5 thimble half X", COUPLER, web_a, c.thimble_half()),
                                   ("B7 lock ring X", RING, web_a + c.ring_start(n), c.lock_ring())):
        out.append((name, colour, gx * Pos(x, u, v) * along("+x", solid, 180)))

    # Y: the motor points to -y.
    u, v = hf.Y_AXIS
    web_b, web_a = L.Y_FACE - Q.HUB_START, hf.Y_END + Q.WEB_A
    for name, colour, y, solid in (("motor Y", MOTOR, L.Y_FACE, m), ("B6 shaft half Y", COUPLER, web_b, c.shaft_half()),
                                   ("B5 thimble half Y", COUPLER, web_a, c.thimble_half()),
                                   ("B7 lock ring Y", RING, web_a - c.ring_start(n), c.lock_ring())):
        out.append((name, colour, gy * Pos(u, y, v) * along("-y", solid, 90)))

    # Z: the motor and the cup stay on the saddle. The tube moves with the thimble.
    u, v = hf.Z_AXIS
    tube = hf.Z_END + L.DISC - Q.DISC_T                      # motor end of the tube, as drawn
    for name, colour, move, x, solid in (
            ("motor Z", MOTOR, gy, L.Z_FACE, m), ("B9 Z cup", COUPLER, gy, L.CUP_WEB, c.z_cup()),
            ("B8 Z tube", COUPLER, gz, tube, c.z_tube()), ("Z pins", METAL, gz, tube, c.z_pins()),
            ("B7 lock ring Z", RING, gz, tube + c.ring_start_z(L.TUBE_LEN), c.lock_ring_z())):
        out.append((name, colour, move * Pos(x, u, v) * along("+x", solid, 180)))

    # Chip frame, pins and chip: on the table. The stage is turned 180 degrees: the table moves by (-dx, -dy).
    top = Q.RISER_TOP + Q.STAGE_LOW + z
    c0, chip_top = P.CHIP / 2, top + Q.PIN_D + P.CHIP_T
    out.append(("B2 chip frame", NEW, Pos(-dx, -dy, top) * small.chip_frame()))
    out.append(("chip pins", METAL, Pos(-dx, -dy, top) * small.pins()))
    out.append(("chip", A.GLASS, Pos(-dx, -dy, 0) * box(-c0, c0, -c0, c0, chip_top - P.CHIP_T, chip_top)))
    return out


# Pairs that touch by design. The drawing has small overlaps there.
FITS = [
    {"B5 thimble half X", "B7 lock ring X"}, {"B5 thimble half Y", "B7 lock ring Y"}, {"B8 Z tube", "B7 lock ring Z"},
    {"B6 shaft half X", "motor X"}, {"B6 shaft half Y", "motor Y"}, {"B9 Z cup", "motor Z"},   # press fit on the flat
    {"B8 Z tube", "Z pins"},                                                                # press fit
]


def check(stepper):
    ok = True
    c = couplers

    print("\n1. Heights (mm above the bench)")
    top = Q.RISER_TOP + Q.STAGE_LOW + Q.FOCUS_Z
    chip = top + Q.PIN_D + P.CHIP_T
    print(f"   riser pads {Q.RISER_TOP:.2f}   table {top:.2f} (Z at {Q.FOCUS_Z:.0f} of {Q.Z_TRAVEL:.0f})"
          f"   chip surface {chip:.3f}   focus {A.CHIP_TOP:.3f}   objective tip {A.OBJ_TIP:.2f}")
    ok &= abs(chip - A.CHIP_TOP) < 0.01
    print(f"   Z range of the chip surface: {chip - Q.FOCUS_Z:.2f} to {chip - Q.FOCUS_Z + Q.Z_TRAVEL:.2f}."
          f" The chip touches the objective at Z = {Q.FOCUS_Z + A.OBJ_TIP - A.CHIP_TOP:.1f}.")

    print("\n2. Couplings (stiffness values are estimates, PETG 2000 MPa)")
    sep = c.RIM_B                                             # distance between the two webs
    (ta, ka), (tb, kb) = c.web_stiffness(c.HUB_A, Q.RIM_IN), c.web_stiffness(c.HUB_B, Q.RIM_IN)
    twist = 1 / (1 / ta + 1 / tb)
    side = (ka + kb) / (sep / 1000) ** 2 / 1000               # N/mm
    tip = Q.COUPLING_LEN - Q.SHAFT - 1.0                      # longest shaft (21) to the end of the thimble
    print(f"   X, Y: thimble end to motor face {Q.COUPLING_LEN:.1f}   webs {sep:.1f} apart   longest shaft to the thimble end {tip:.1f}")
    print(f"         twist {twist:.0f} N m/rad   side force {side:.1f} N for 1 mm between the axes")
    ok &= tip >= 0.99 and Q.RIM_OUT + 1.5 <= Q.PLATE_HOLE / 2 and Q.LUG + Q.LUG_D / 2 < Q.PLATE_HOLE / 2
    tc, kc = c.web_stiffness(c.HUB_B, Q.CUP_IN)
    for z in (0.0, Q.FOCUS_Z, Q.Z_TRAVEL):
        arm = L.pins(z) - L.CUP_WEB - Q.WEB_T / 2
        print(f"   Z at {z:4.1f}: pins to web {arm:.1f}   twist {tc:.0f} N m/rad   side force {kc / (arm / 1000) ** 2 / 1000:.1f} N for 1 mm")

    print("\n3. Collisions")
    e = Q.TRAVEL
    cases = [(dx, dy, Q.FOCUS_Z) for dx in (-e, 0, e) for dy in (-e, 0, e)]
    cases += [(dx, dy, z) for z in (0.0, Q.Z_TRAVEL) for dx, dy in ((0, 0), (e, e), (-e, -e), (e, -e), (-e, e))]
    touch = Q.FOCUS_Z + A.OBJ_TIP - A.CHIP_TOP                # above this Z position the chip is in the objective
    seen = {}
    for dx, dy, z in cases:
        for a, b, vol in A.collisions(parts(dx, dy, z, stepper), skip=A.THREADS + FITS):
            if z > touch and "objective 10X" in (a, b):
                continue                                      # known limit: refer to the README, section 8
            seen.setdefault((a, b), []).append((dx, dy, z, vol))
    for (a, b), hits in seen.items():
        dx, dy, z, vol = max(hits, key=lambda h: h[3])
        print(f"   COLLISION  {a}  /  {b}   {vol:.1f} mm3 at X {dx:+.1f} Y {dy:+.1f} Z {z:.0f}  ({len(hits)} of {len(cases)} positions)")
    print(f"   {len(cases)} positions: " + ("no collisions" if not seen else f"{len(seen)} pairs collide"))
    print(f"   Not counted: above Z = {touch:.1f} the chip is in the objective. The Z travel goes to {Q.Z_TRAVEL:.0f}.")
    ok &= not seen

    print("\n4. Z drive (the thimble moves 10 mm along its axis, the motor does not)")
    r = Q.PIN_D / 2
    for z in (0.0, Q.FOCUS_Z, Q.Z_TRAVEL):
        x = L.pins(z)
        gaps = {"pin to slot end": x - r - L.SLOT_END, "pin inside the cup": L.CUP_MOUTH - x - r,
                "disc to X motor": L.X_REAR - (x + Q.DISC_T / 2),
                "disc to hub": x - Q.DISC_T / 2 - (L.CUP_WEB + Q.SHAFT_HUB_LEN)}
        print(f"   Z at {z:4.1f}: " + "   ".join(f"{k} {g:.1f}" for k, g in gaps.items()))
        ok &= all(g >= 1.0 for g in gaps.values())

    # The maker gives one limit: STAGE_LOAD at the centre of the table. Limit used here for the tilt moment:
    # the moment of that load at the edge of the table. This limit is an assumption, not a value of the maker.
    edge = Q.TABLE / 2
    print(f"\n5. Load on the slides: motors ({Q.MOTOR_MASS:.0f} g each), mounts, couplings, chip frame."
          f" Catalogue load: {Q.STAGE_LOAD} N at the table centre")
    for guide, (w, mom) in loads().items():
        arm = 1000 * mom / Q.STAGE_LOAD
        good = w <= Q.STAGE_LOAD and arm <= edge
        ok &= good
        print(f"   {guide} guide: {w:4.1f} N = {100 * w / Q.STAGE_LOAD:2.0f} % of the catalogue load.  Tilt moment {mom:.2f} N m"
              f" = that load {arm:.0f} mm from the centre (table edge: {edge:.0f})  {'OK' if good else 'TOO LARGE'}")
    return ok


def loads():
    """Weight (N) and tilt moment (N m) that the added parts put on each guide: {"X": (w, m), "Y": (w, m)}.

    The moment is about the stage axis. It comes from the weight of the parts that are off centre.
    Printed parts are calculated as solid PETG: the result is an upper limit.
    """
    items = {n: s for n, _, s in parts(stepper=[])}
    out = {}
    for guide, names in (("X", ON_X), ("Y", ON_Y)):
        w = mx = my = 0.0
        for n in names:
            f = (Q.MOTOR_MASS if n.startswith("motor") else items[n].volume * PETG) / 1000 * G
            c = items[n].center()
            w, mx, my = w + f, mx - c.Y * f / 1000, my + c.X * f / 1000
        out[guide] = (w, (mx * mx + my * my) ** 0.5)
    return out


def render(items, out):
    import numpy as np
    import pyvista as pv
    out.mkdir(exist_ok=True)
    meshes = {}
    for name, colour, solid in items:
        b = solid.bounding_box()
        if b.min.Z > 215 or name.startswith(("main board", "side board", "board rail", "projector")):
            continue                                        # only the lower part of the stepper
        import tempfile
        from build123d import export_stl
        with tempfile.TemporaryDirectory() as d:
            export_stl(solid, f"{d}/a.stl", tolerance=0.05, angular_tolerance=0.3)
            mesh = pv.read(f"{d}/a.stl")
        if name.startswith(("upright", "bar ")):
            mesh = mesh.clip_box((-200, 200, -200, 120, -1, 215), invert=False)
        meshes[name] = (colour, mesh)
    labels = {"B1 riser": "B1 riser", "B3 X mount": "B3 X mount", "B4 saddle": "B4 saddle",
              "motor X": "X motor", "motor Y": "Y motor", "motor Z": "Z motor", "B8 Z tube": "B8 Z tube",
              "B9 Z cup": "B9 Z cup", "B6 shaft half X": "B5 + B6 coupling", "B6 shaft half Y": "B5 + B6 coupling",
              "B2 chip frame": "B2 chip frame", "objective 10X": "objective", "stage: Z stage frame": "stage LD40-LM",
              "B11 Y motor plate": "B11 plate"}
    centre = {n: s.bounding_box().center() for n, _, s in items if n in labels}
    close = (-110, 160, -125, 90, 0, 200)
    # name: (azimuth, elevation, bounds, labels). Azimuth 0 = camera in front; 90 = at the right.
    # The angle views are isometric: the camera is 45 degrees to the side and 35.3 degrees above the horizon.
    views = {"stage_angle": (45, ISO, close, True), "stage_left_angle": (-45, ISO, close, True),
             "stage_rear_right": (135, ISO, close, False), "stage_rear_left": (-135, ISO, close, False),
             "stage_front": (0, 0, close, False), "stage_right": (90, 0, close, False),
             "stage_top": (None, None, close, False)}
    low = {n for n, _, s in items if s.bounding_box().max.Z < A.OBJ_TIP + 1 or n.startswith(("upright", "bar "))}
    for view, (az, el, bounds, labelled) in views.items():
        p = pv.Plotter(off_screen=True, window_size=(1600, 1300), lighting="three lights")
        p.set_background("white")
        for name, (colour, mesh) in meshes.items():
            if not mesh.n_points or (view == "stage_top" and name not in low):
                continue                                    # top view: without the optics above the chip
            surf = mesh.extract_surface(algorithm=None)
            edges = surf.extract_feature_edges(feature_angle=35, boundary_edges=False,
                                               non_manifold_edges=False, manifold_edges=False)
            p.add_mesh(surf.compute_normals(split_vertices=True, feature_angle=35), color=colour,
                       smooth_shading=True, specular=0.2, ambient=0.25, diffuse=0.8)
            if edges.n_points:
                p.add_mesh(edges, color="#15191f", line_width=1.0)
        if labelled:
            p.add_point_labels(np.array([(centre[n].X, centre[n].Y, centre[n].Z) for n in centre]),
                               [labels[n] for n in centre], always_visible=True, font_size=22,
                               shape_color="white", shape_opacity=0.9, text_color="black",
                               show_points=False, margin=5)
        p.enable_anti_aliasing("ssaa")
        p.enable_parallel_projection()
        if az is None:
            p.view_xy()
        else:
            p.view_xz()
            p.camera.azimuth, p.camera.elevation = az, el
        p.reset_camera(bounds=bounds)
        p.camera.zoom(1.2)
        p.screenshot(out / f"{view}.png")
        p.close()


def write(items, out):
    """Write the model for the 3D viewer. It has the stage maker's shapes: the file is not in the repository."""
    solids = []
    for name, colour, s in items:
        s.label, s.color = name, Color(colour)
        solids.append(s)
    out.parent.mkdir(parents=True, exist_ok=True)
    asm = Compound(label="lithography stepper, design B", children=solids)
    export_gltf(asm, str(out), binary=True, linear_deflection=0.1, angular_deflection=0.5)
    print(out.relative_to(ROOT.parent))


def main(args):
    stepper = A.parts(real=True)
    skip = "--no-check" in args
    ok = skip or check(stepper)
    items = parts(stepper=stepper)
    if "--no-render" not in args:
        render(items, ROOT / "img")
    write(items, ROOT / "step" / "design_b.glb")
    print("\nchecks skipped" if skip else "\nall checks OK" if ok else "\nA CHECK FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
