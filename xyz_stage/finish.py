"""Check of the finish of the printed parts B1 to B4: round corners, fillets and chamfers.

Run from the repository root:  uv run python -m xyz_stage.finish

The tool that makes the finish is cad/finish.py: it describes the rounds, the fillets, the chamfers and the
keep boxes. The stepper parts use the same tool. The finish of B1 to B4 changes no hole, no slot, no face
that touches the stage or a motor, and no seat of a screw head or a nut.

The check compares each part with its shape before the finish:
  - A round or a chamfer must be 0.3 mm or more from the stage, the motors, the chip and the plate B11.
    Thus no face that touches one of them is smaller than before.
  - A fillet must be 1.0 mm or more from each other part, at all positions of the stage.
  - A round, a chamfer or a fillet must be 0.3 mm or more from each screw head and each nut on the part.
    The screws and nuts are not parts of the assembly: each part file gives them ("hardware").
  - The parts B5 to B11 have no finish: no face changes.
The collision check (xyz_stage.assembly) and the access check (xyz_stage.access) use the parts with their finish.
"""
import sys

from cad.finish import ADDED, CLEAR, Others, changed, finish, raw      # noqa: F401  (the part files import `finish` from here)


def main():
    from . import assembly as B
    from . import params as Q
    from .parts import mounts, riser, small

    e = Q.TRAVEL
    cases = [(0, 0, Q.FOCUS_Z)] + [(dx, dy, Q.FOCUS_Z) for dx in (-e, 0, e) for dy in (-e, 0, e) if dx or dy]
    cases += [(dx, dy, z) for z in (0.0, Q.Z_TRAVEL) for dx, dy in ((0, 0), (e, e), (-e, -e), (e, -e), (-e, e))]
    builders = {"B1 riser": riser.build, "B2 chip frame": small.chip_frame,
                "B3 X mount": mounts.x_mount, "B4 saddle": mounts.saddle}
    # Screw heads and nuts on these parts. They are not parts of the assembly. They move with their part.
    hardware = {"B1 riser": riser.hardware, "B3 X mount": mounts.x_hardware, "B4 saddle": mounts.saddle_hardware}
    ok, faces, facts, screws = True, {}, {}, {}
    print(f"Finish of the printed parts, at {len(cases)} positions of the stage")
    for name, build in builders.items():
        with raw():
            old = build()
        new = build()
        faces[name] = changed(old, new)
        facts[name] = (old.volume, new.volume, new.is_valid and len(new.solids()) == 1)
        if name in hardware:
            mine = new.faces()
            screws[name] = Others(hardware[name]()).gap([mine[k] for k, _ in faces[name]], CLEAR + 1.0)
    with raw():
        before = {name: solid for name, _, solid in B.parts(stepper=[])}
    worst = {}
    for i, (dx, dy, z) in enumerate(cases):
        after = {name: solid for name, _, solid in B.parts(dx, dy, z, stepper=[])}
        if i == 0:
            for n in after:
                if n.startswith("B") and n not in builders:
                    same = not changed(before[n], after[n])
                    ok &= same
                    print(f"   {'OK  ' if same else 'FAIL'} {n:18s} no finish: no face changed")
        for name in builders:
            mine = after[name].faces()
            cut, add = [mine[k] for k, outside in faces[name] if not outside], [mine[k] for k, outside in faces[name] if outside]
            others = Others([(n, s) for n, s in after.items() if n != name])
            # Parts that touch this part: the stage, the motors, the chip with its pins, and the plate B11.
            found = {"removed": others.gap(cut, CLEAR + 1.0, lambda n: n.startswith(("stage: ", "motor ", "chip", "B11"))),
                     "added": others.gap(add, ADDED + 1.0)}
            for kind, value in found.items():
                if value[0] < worst.get((kind, name), (99.0, ""))[0]:
                    worst[kind, name] = value
    for name in builders:
        v0, v1, valid = facts[name]
        cut, add = sum(1 for _, o in faces[name] if not o), sum(1 for _, o in faces[name] if o)
        (d_cut, n_cut), (d_add, n_add) = worst.get(("removed", name), (99.0, "")), worst.get(("added", name), (99.0, ""))
        d_screw, n_screw = screws.get(name, (99.0, ""))
        good = valid and cut > 0 and d_cut >= CLEAR - 0.005 and d_add >= ADDED - 0.005 and d_screw >= CLEAR - 0.005
        ok &= good
        print(f"   {'OK  ' if good else 'FAIL'} {name:18s} {v0 / 1000:6.2f} -> {v1 / 1000:6.2f} cm3   {cut:3d} faces of rounds and chamfers,"
              f" {add:2d} faces of fillets")
        print("        rounds and chamfers to the nearest contact face: "
              + (f"{d_cut:.2f} mm ({n_cut})" if n_cut else f"more than {CLEAR + 1.0:.1f} mm") + f"   limit {CLEAR}")
        print("        fillets to the nearest other part: "
              + (f"{d_add:.2f} mm ({n_add})" if n_add else f"more than {ADDED + 1.0:.1f} mm") + f"   limit {ADDED}")
        if name in hardware:
            print("        all of them to the nearest screw head or nut: "
                  + (f"{d_screw:.2f} mm ({n_screw})" if n_screw else f"more than {CLEAR + 1.0:.1f} mm") + f"   limit {CLEAR}")
    print("\nAll checks OK" if ok else "\nFAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    from xyz_stage import finish as module          # the copy of this file that the part files use

    module.main()
