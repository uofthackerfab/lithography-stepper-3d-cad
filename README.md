# Lithography stepper

A maskless lithography stepper: projector, optics, camera, chip stage, and the frame that holds them together.

![Complete stepper assembly](docs/img/gallery/stepper-front-left.jpg)

The goal is to expose patterns with **<1 µm features** on a photoresist-coated chip. A DLP projector supplies the pattern, a microscope objective reduces it, and a stage positions the chip below the objective. The mounts and brackets are generated in Python, so changing a dimension means editing a parameter and rebuilding the parts.

This repo contains the full mechanical assembly, the printable parts, optical simulations, assembly guides, and small programs for the projector and the camera. It has two designs for the chip stage. Design A is a micro-manipulator from a separate project; its source files and attribution are linked in [RESOURCES.md](RESOURCES.md). Design B is a bought XYZ stage with three motors: see [xyz_stage/README.md](xyz_stage/README.md).

## Where it stands

Status on 2026-12-25. There are no exposure results yet.

| Area | State | Where |
| --- | --- | --- |
| Frame, optics mounts, projector mounts | CAD complete. The parts are printed. | [What to print](#what-to-print) |
| Assembly | Two guides with a picture for each step. The machine is in assembly. | [Assembly guides](#assembly-guides) |
| Projector | Tested on 2026-12-10: the LED current is set from the Mac. | [procedures.md](docs/procedures.md), section 6 |
| Light path | First test on 2026-12-17: the camera sees the light of the projector. Nothing is in focus yet. | [procedures.md](docs/procedures.md), section 7 |
| Stage, design A (micro-manipulator) | In the main model. The build is in work. | [Two designs for the chip stage](#two-designs-for-the-chip-stage) |
| Stage, design B (bought XYZ stage) | Complete and checked in CAD. Nothing is bought or printed. | [xyz_stage/README.md](xyz_stage/README.md) |
| Optics | Ray model and image simulations. No measured line widths. | [optics.md](docs/optics.md) |

The distinction between pixel size and printable feature size matters here. With 10× reduction, one projector pixel covers **0.54 µm** at the chip. The present 400 nm, NA 0.25 optical model puts reliable line widths closer to **1.1 µm**. Submicron features are the target; they still need to be demonstrated in resist. [The optics notes](docs/optics.md) show the assumptions and simulations behind those numbers.

## How it works

Light travels down from the projector's digital micromirror device (DMD), through a beamsplitter cube and a 10× objective, to the chip. The chip sits on the stage below the objective. Moving the stage lets the machine expose another part of the chip.

The camera looks back through the same objective. Light from the chip travels up to the cube, then turns toward the camera at the rear of the frame. Matching the camera and projector optical distances gives a common starting point for focus. UV exposure focus still needs its own calibration.

![Projector and camera light paths](docs/img/optics_3d_field.png)

| Item | Current design |
| --- | --- |
| Projector | DLP471TP, 1920 × 1080 mirrors, 5.4 µm pitch |
| Exposure wavelength | 400 nm |
| Objective | Edmund Optics #43-907, 10×, NA 0.25 |
| Projected pixel pitch | 0.54 µm |
| Projected field | About 1.04 × 0.58 mm |
| Camera | ZWO ASI174MM; about 1.14 × 0.71 mm at the chip |
| Depth of focus | About ±3.2 µm in the ideal-lens model |
| Frame footprint | 500 × 520 mm |
| Frame height | 520 mm |

Focus is one of the tighter constraints: a few micrometres of chip-height error reduces the contrast of narrow lines. Dose matters too. The simulations cover diffraction, defocus, line contrast, and a simple resist threshold; they do not model the actual resist chemistry or the objective's unpublished lens prescription.

See [optics.md](docs/optics.md) for the calculations and [procedures.md](docs/procedures.md) for the focus and exposure checks.

## Start the optics visualizer

The visualizer is a web page. It shows the machine in 3D with the light rays from the projector to the chip and from the chip to the camera. It needs only Python 3 and a browser.

![The visualizer with the public model and the rays of two mirrors](docs/img/viewer.png)

1. Open a terminal in the repository folder.
2. Start a local web server:

   ```sh
   python3 -m http.server 8765
   ```

3. Open [localhost:8765/viewer/#public](http://localhost:8765/viewer/#public) in a browser.
4. Select **Optics only** to see the light path without the frame and the stage.
5. To stop, press Ctrl+C in the terminal.

| Control | Function |
| --- | --- |
| Drag | Turn the model |
| Mouse wheel | Zoom |
| Right drag | Move the model |
| **Full machine**, **Optics only**, **Chip close-up** | Change the view |
| **Transparent parts** | Show the parts as glass, so that the rays inside are visible |
| **Rays** list and its check boxes | Select the ray set, and show or hide each light path |
| **Public model**, **Private model**, **Design B** | Change the model. The private model and the model of design B are not in the repository. For design B, see [xyz_stage/README.md](xyz_stage/README.md). |

- The page must come from the web server. It does not work if `viewer/index.html` is opened directly.
- If the terminal shows "Address already in use", a server is already running: go to step 3. Or use a different number in step 2 and in the address.
- Without `#public` in the address, the page tries the private model first. Then select **Public model**.
- The rays come from `viewer/rays.json`. To calculate them again, see [Run the optics checks](#run-the-optics-checks).

## Look around the assembly

All views are isometric: the camera is 45° to the side and 35.3° above the horizon. The model has stage design A.

<p><img src="docs/img/gallery/stepper-front-left.jpg" alt="Stepper from the front left" width="49%"> <img src="docs/img/gallery/stepper-front-right.jpg" alt="Stepper from the front right" width="49%"></p>
<p><img src="docs/img/gallery/stepper-rear-left.jpg" alt="Stepper from the rear left" width="49%"> <img src="docs/img/gallery/stepper-rear-right.jpg" alt="Stepper from the rear right" width="49%"></p>

The complete model is checked in as [STEP](assembly/public/stepper.step) and [GLB](assembly/public/stepper.glb). Open the STEP file in a CAD tool to inspect dimensions, or use the browser viewer: see [Start the optics visualizer](#start-the-optics-visualizer).

The shared models use a simplified projector body. Manufacturer CAD belongs in the ignored `vendor/` directory; assemblies built from it go in `assembly/private/`. Keep those files local. [assembly.md](docs/assembly.md) lists the sources and dimensions of the purchased parts.

## Two designs for the chip stage

The stage holds the chip below the objective and moves it in X, Y and Z. The frame, the optics and the projector are the same for the two designs. The chip surface is at the same position.

| | Design A | Design B |
| --- | --- | --- |
| | ![Stage of design A below the objective](docs/img/gallery/stepper-detail.jpg) | ![Stage of design B below the objective](xyz_stage/img/stage_left_angle.png) |
| Stage | [Open Micro-Manipulator](https://github.com/0x23/MicroManipulatorStepper): three motors move one platform through six rods | Bought manual XYZ stage (LD40-LM). Three motors turn its micrometers. |
| Made by hand | Rods, ball joints, magnets, cords | Nothing. Printed mounts and couplings only. |
| Travel | Refer to the project | X and Y ± 6.5 mm, Z 10 mm |
| Files here | Chip holder, stage base, ball joint plates and discs ([parts.md](docs/parts.md)); order files for circuit boards ([pcb/](pcb/README.md)) | All of it: [xyz_stage/](xyz_stage/README.md) |
| Guide | [stage_assembly_guide.pdf](docs/stage_assembly_guide.pdf) | [xyz_stage/README.md](xyz_stage/README.md), section 6 |
| State | In the main model. The build is in work. | Complete and checked in CAD. Not tested on hardware. |

The full stepper with design B, from the four upper corners:

<p><img src="xyz_stage/img/build_front_left.jpg" alt="Design B from the front left" width="49%"> <img src="xyz_stage/img/build_front_right.jpg" alt="Design B from the front right" width="49%"></p>
<p><img src="xyz_stage/img/build_rear_left.jpg" alt="Design B from the rear left" width="49%"> <img src="xyz_stage/img/build_rear_right.jpg" alt="Design B from the rear right" width="49%"></p>

The small parts of design A that are in this repository:

| Picture | Part | File | Qty |
|---|---|---|---|
| <img src="docs/img/10_ball_joint_plate.png" alt="Ball joint plate" width="160"> | Ball joint plate. Holds two 1 mm balls. | [`stl/10_ball_joint_plate.stl`](stl/10_ball_joint_plate.stl) | 6 |
| <img src="docs/img/11_ball_alignment_disc.png" alt="Ball alignment disc" width="160"> | Ball alignment disc. A tool for the rods. | [`stl/11_ball_alignment_disc.stl`](stl/11_ball_alignment_disc.stl) | 2 |

The original project makes these two parts as circuit boards. [pcb/README.md](pcb/README.md) has the order files and the order settings.

## Build the parts

Install [uv](https://docs.astral.sh/uv/), clone the repo, and run:

```sh
git clone https://github.com/uofthackerfab/lithography-stepper-3d-cad.git
cd lithography-stepper-3d-cad
uv run python -m cad.build
```

The project uses Python 3.11 or 3.12. The build writes STL files to `stl/`, STEP files to `step/`, and checks that each printed part is a single closed mesh with consistent winding and no dimension over 200 mm. A passing part prints `OK`.

To rebuild one part:

```sh
uv run python -m cad.build 04_tube_clamp
```

Edit shared dimensions in [`cad/params.py`](cad/params.py). Individual part geometry lives in [`cad/parts/`](cad/parts/). To regenerate the full assembly and check for collisions:

```sh
uv run --with pyvista python -m cad.assembly
```

For printing, start with [parts.md](docs/parts.md): it lists quantities, materials, screws, and orientation. The current recommendation is a 0.4 mm nozzle, 0.2 mm layers, four walls, 40% infill, and no supports, except for `03_projector_bracket`, which needs support from the build plate. Those settings still need a physical test. The small stage parts (`stl/10_*`, `stl/11_*`) and the tools of the micro-manipulator use a 0.2 mm nozzle and 0.1 mm layers instead. Light-path parts need opaque black material; the projector mounts use PETG or ASA because they sit near a heat source.

## What to print

This table lists the parts of the stepper itself. It does not list the parts of the micro-manipulator stage; those are in [parts.md](docs/parts.md).

| # | Picture | Part | File | Qty |
|---|---|---|---|---|
| 1 | <img src="docs/img/00_test_piece.png" alt="Test piece" width="160"> | Test piece (optional, print first) | [`stl/00_test_piece.stl`](stl/00_test_piece.stl) | 1 |
| 2 | <img src="docs/img/01_beamsplitter_holder_base.png" alt="Beamsplitter holder, base" width="160"> | Beamsplitter holder, base | [`stl/01_beamsplitter_holder_base.stl`](stl/01_beamsplitter_holder_base.stl) | 1 |
| 3 | <img src="docs/img/01_beamsplitter_holder_cover.png" alt="Beamsplitter holder, cover" width="160"> | Beamsplitter holder, cover | [`stl/01_beamsplitter_holder_cover.stl`](stl/01_beamsplitter_holder_cover.stl) | 1 |
| 4 | <img src="docs/img/02_camera_clamp_block.png" alt="Camera clamp, block" width="160"> | Camera clamp, block | [`stl/02_camera_clamp_block.stl`](stl/02_camera_clamp_block.stl) | 1 |
| 5 | <img src="docs/img/02_camera_clamp_cap.png" alt="Camera clamp, cap" width="160"> | Camera clamp, cap | [`stl/02_camera_clamp_cap.stl`](stl/02_camera_clamp_cap.stl) | 1 |
| 6 | <img src="docs/img/02_camera_sleeve.png" alt="Camera sleeve" width="160"> | Camera sleeve | [`stl/02_camera_sleeve.stl`](stl/02_camera_sleeve.stl) | 1 |
| 7 | <img src="docs/img/03_adapter_plate.png" alt="Adapter plate" width="160"> | Adapter plate | [`stl/03_adapter_plate.stl`](stl/03_adapter_plate.stl) | 1 |
| 8 | <img src="docs/img/03_projector_bracket.png" alt="Projector bracket" width="160"> | Projector bracket (support from the build plate) | [`stl/03_projector_bracket.stl`](stl/03_projector_bracket.stl) | 1 |
| 9 | <img src="docs/img/04_tube_clamp.png" alt="Tube clamp" width="160"> | Tube clamp | [`stl/04_tube_clamp.stl`](stl/04_tube_clamp.stl) | 1 |
| 10 | <img src="docs/img/05_baffle_ring.png" alt="Baffle ring" width="160"> | Baffle ring (optional) | [`stl/05_baffle_ring.stl`](stl/05_baffle_ring.stl) | 4 |
| 11 | <img src="docs/img/06_board_rail.png" alt="Board rail" width="160"> | Board rail | [`stl/06_board_rail.stl`](stl/06_board_rail.stl) | 2 |
| 12 | <img src="docs/img/07_chip_holder.png" alt="Chip holder" width="160"> | Chip holder | [`stl/07_chip_holder.stl`](stl/07_chip_holder.stl) | 1 |
| 13 | <img src="docs/img/08_stage_base.png" alt="Stage base" width="160"> | Stage base | [`stl/08_stage_base.stl`](stl/08_stage_base.stl) | 1 |
| 14 | <img src="docs/img/09_side_board_holder.png" alt="Side board holder" width="160"> | Side board holder | [`stl/09_side_board_holder.stl`](stl/09_side_board_holder.stl) | 1 |

14 files, 18 pieces. Without the two optional parts: 12 files, 13 pieces.

The files `stl/10_*.stl` and `stl/11_*.stl` are for the micro-manipulator stage (design A). They are not in this table.
The 11 files of design B are in [`xyz_stage/stl/`](xyz_stage/stl/). [xyz_stage/README.md](xyz_stage/README.md), section 4, has a picture of each.

## Assembly guides

Each guide is a PDF with one page for each step: the parts, a picture of the action, a picture of the result.

| Guide | Steps | Sample pages |
| --- | --- | --- |
| [assembly_guide.pdf](docs/assembly_guide.pdf): optics, frame, projector, boards | 16 | <img src="docs/img/guide_stepper.png" alt="Four pages of the stepper guide" width="520"> |
| [stage_assembly_guide.pdf](docs/stage_assembly_guide.pdf): stage of design A | 17 | <img src="docs/img/guide_stage.png" alt="Four pages of the stage guide" width="520"> |

The text version, with the checks and the focus procedure, is [procedures.md](docs/procedures.md). The guide for design B is in [xyz_stage/README.md](xyz_stage/README.md).

## Optics results

These pictures come from the programs in [`optics/`](optics/). [optics.md](docs/optics.md) explains each one.

<p><img src="docs/img/optics_rays.png" alt="Ray diagram" width="49%"> <img src="docs/img/optics_3d.png" alt="Two mirrors and their images" width="49%"></p>
<p><img src="docs/img/optics_3d_chip.png" alt="Images of two mirrors on the chip" width="49%"> <img src="docs/img/optics_pixels.png" alt="Mirror pitch and image pitch" width="49%"></p>
<p><img src="docs/img/optics_sim_1_airy.png" alt="Airy pattern" width="49%"> <img src="docs/img/optics_sim_2_lines.png" alt="Lines of 1 to 4 mirrors" width="49%"></p>
<p><img src="docs/img/optics_sim_3_focus.png" alt="Contrast against focus" width="49%"> <img src="docs/img/optics_sim_4_pattern.png" alt="Test pattern" width="49%"></p>
<p><img src="docs/img/optics_sim_5_dose.png" alt="Line width against dose" width="49%"></p>

## Projector and camera programs

Three programs in [`tools/`](tools/) operate the projector and the camera from a Mac. Each one runs with `uv run` and gets its own libraries. The camera program also needs the ZWO camera library, which is not in this repository. [procedures.md](docs/procedures.md), sections 6 and 7, has the steps.

| Program | Function |
| --- | --- |
| [`tools/projector/projector.py`](tools/projector/projector.py) | Reads and sets the LED current of the projector over USB |
| [`tools/projector/pattern.py`](tools/projector/pattern.py) | Shows a picture on the projector over HDMI: a test pattern, white, black, or a picture file. 1 pixel is 1 mirror. |
| [`tools/camera/camera.py`](tools/camera/camera.py) | Shows the live picture of the camera with a sharpness number, and saves pictures |

The test pattern of `pattern.py` (1920 × 1080; line widths of 2 to 32 mirrors):

![Test pattern for the projector](docs/img/projector_test_pattern.png)

## Run the optics checks

```sh
# First-order optical numbers and a side-view ray diagram
uv run --with optiland python -m optics.layout

# 3D ray views and the browser viewer's ray data
uv run --with optiland --with pyvista python -m optics.rays

# Diffraction, line contrast, defocus, resist threshold, and dose
uv run --with optiland python -m optics.simulate
```

To render the gallery views from the checked-in public GLB:

```sh
uv run --no-project --python 3.12 --with pyvista --with trimesh python cad/render_gallery.py
```

To render the picture of each part in `stl/`:

```sh
uv run --with pyvista python -m cad.render
```

The pictures of design B come from `xyz_stage.assembly` and `xyz_stage.render`: see [xyz_stage/README.md](xyz_stage/README.md), section 10.

## Files

| Path | What's there |
| --- | --- |
| [`stl/`](stl/) | Printable parts in their print orientations |
| [`cad/params.py`](cad/params.py) | Shared dimensions and fit allowances |
| [`cad/parts/`](cad/parts/) | Python geometry for each printed part |
| [`cad/assembly.py`](cad/assembly.py), [`cad/purchased.py`](cad/purchased.py) | Part placement and purchased component models |
| [`cad/render.py`](cad/render.py), [`cad/render_gallery.py`](cad/render_gallery.py) | Pictures of the parts and of the assembly |
| [`assembly/public/`](assembly/public/) | Shareable STEP and GLB assemblies |
| [`viewer/`](viewer/) | Interactive assembly and light-path viewer |
| [`optics/`](optics/) | Ray tracing and image simulations |
| [`xyz_stage/`](xyz_stage/) | Design B of the stage: parts, checks, parts list, assembly, wiring |
| [`tools/`](tools/) | Programs for the projector and the camera |
| [`pcb/`](pcb/) | Order files for the two circuit-board parts of design A |
| [`docs/assembly_guide.pdf`](docs/assembly_guide.pdf), [`docs/stage_assembly_guide.pdf`](docs/stage_assembly_guide.pdf) | Assembly guides with a picture for each step |
| [`docs/assembly.md`](docs/assembly.md) | Assembly views, coordinates, and dimensions |
| [`docs/parts.md`](docs/parts.md) | Parts, hardware, and print settings |
| [`docs/procedures.md`](docs/procedures.md) | Printing, assembly, focus, projector and camera tests |
| [`docs/optics.md`](docs/optics.md) | Optical calculations and simulations |
| [`docs/dimensions.md`](docs/dimensions.md) | Dimension sources and open questions |
| [`RESOURCES.md`](RESOURCES.md) | Component links and upstream projects |

## Next steps

1. Complete one stage. For design B: buy the stage and the motors, do the checks on the real stage, then print the parts.
2. Bring the chip into focus with the camera, then the projected pattern.
3. Find the UV focus and the exposure dose with test patterns.

Measured line widths, repeatability of the stage, and registration between adjacent exposures will show what the complete machine can actually do.
