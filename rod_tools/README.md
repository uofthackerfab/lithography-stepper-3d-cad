# Rod tools for a 0.2 mm nozzle and PETG

Replacements for the rod jigs, rod sharpener and ball press of the [Open Micro-Manipulator](https://github.com/0x23/MicroManipulatorStepper), plus a corrected rubber band collet. **Dec 31 2026: the fit gauge is printed and set the rod hole. The sharpener and press are not tested yet.**

Files: [USER_GUIDE.md](USER_GUIDE.md) for a normal batch, [INSTRUCTIONS.md](INSTRUCTIONS.md) for the full build and setup.

## How this improves rod making

The first tools left three things to the person making the rods: holding the rods in the jig, finding the blade angle by eye, and centring the ball. The new tools set all three with fixed surfaces and screws.

| Step | Problem with the first tools | New tools | What it should change |
|---|---|---|---|
| Fit | Holes had no allowance for how the printer prints | One file, `fits.py`, sets every hole and slot from a printed fit gauge | The parts fit without guessing |
| Cut and sand | Rods slipped out of the bottom hole when the jig was turned over, and had to be lined up again | A third guide in the middle, open troughs between the guides, funnels, and rubber bands that hold the rods | Turn the jig over once, with no lining up again |
| Sharpen | The angle was set by eye | The blade sits against the cap and a sloped wall. The parts set 32° and a 1.0 mm flat when they are flush. Shims trim the flat | Every rod gets the same cone |
| Blade | The slot was 0.4 mm for a 0.5 mm blade | An open seat and a clamp plate, for blades of 0.4 to 0.6 mm | The blade goes in and lies flat |
| Press the seats | The press needed accurate 1 mm and 2 mm holes, glue and a caliper reading | Ball and rod share one stepped V groove. Steel screws back the balls, a vise presses, and a steel stop sets the length | Both seats form in one squeeze, and every rod gets the same ball-to-ball length |
| Collet | The 2.00 mm bore had no allowance | Bores of 2.05, 2.10 and 2.15 to test, in the original outline | The collet can be matched to the rod |

**Measured so far:** the fit gauge. A 2 mm rod would not enter the 2.15 hole, and it slides with some friction in 2.20. The first design used an estimate of 2.15, so the gauge caught a hole that was too tight before the sharpener was printed.

**Not measured yet:** the last column. It states what the design is for. No rods have been made with these tools, so there is no figure yet for time saved, rejects or length spread. Add those after the first batch.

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
