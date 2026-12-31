# Rod tools for a 0.2 mm nozzle and PETG

Replacements for the rod jigs, rod sharpener and ball press of the [Open Micro-Manipulator](https://github.com/0x23/MicroManipulatorStepper), plus a corrected rubber band collet. **Dec 31 2026: the fit gauge is printed and set the rod hole. The sharpener and press are not tested yet.** How to use them: [INSTRUCTIONS.md](INSTRUCTIONS.md).

| Problem with the first tools | Change |
|---|---|
| Rods slipped out of the bottom hole when the jig was turned over | A third guide in the middle, open troughs between the guides, funnels, and rubber bands that hold the rods. Hole 2.20 mm, chosen with the fit gauge |
| Sharpening angle set by eye | The blade sits against the cap and a sloped wall. Cutting edge at 32° and a 1.0 mm flat when the parts are flush. Shims for trimming |
| Blade slot 0.4 mm for a 0.5 mm blade | Open seat and a clamp plate, for blades of 0.4 to 0.6 mm |
| Ball press needed accurate 1 mm and 2 mm holes, glue and a caliper reading | Ball and rod share one stepped V groove. Steel screws back the balls, a vise presses, and a steel stop sets the length |
| Collet bore 2.00 mm with no allowance | Bores of 2.05, 2.10 and 2.15 to test, in the original outline |

## Print settings

In the plate files: P1S, 0.2 mm nozzle, 0.10 mm layers, Bambu's 0.2 nozzle process and PETG HF profile (230 °C first layer, 245 °C, 70 °C textured plate), brim, no raft. These come from a collet print that worked on this printer with ELEGOO PETG. Changes: outer wall 60 mm/s (was 120), more walls, less infill in the jigs.

| Plate | Time | PETG |
|---|---|---|
| `1_jigs_gauge_collets.3mf` | 6.9 h | 25 g |
| `2_sharpener_press.3mf` | 11.5 h | 47 g |

## Rebuild

Python with `build123d` and `trimesh`; Bambu Studio for the plates; `vtk` and `pillow` for the figures.

    python build.py              # checks, STL, STEP, plates
    python build.py --no-slice   # without Bambu Studio
    python figures.py

All allowances are in `fits.py`. To use another rod hole size from the fit gauge, set the environment variable `ROD_HOLE` (for example `2.25`) and run `build.py`.
