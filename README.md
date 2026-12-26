# Lithography stepper

A maskless lithography stepper: a DLP projector, a microscope objective, a camera, a chip stage, and the frame that holds them.

![The stepper from the front left](docs/img/gallery/stepper-front-left.jpg)

The goal is to expose patterns with features smaller than 1 µm on a chip that has a layer of photoresist.
The projector makes the pattern. The objective makes it 10 times smaller. The stage moves the chip below the objective.

All printed parts are Python code. To change a part: change a dimension, build the parts again, print.

## Contents

1. [Status](#status)
2. [How it works](#how-it-works)
3. [The machine](#the-machine)
4. [Printed parts of the stepper](#printed-parts-of-the-stepper)
5. [Versions 1 and 2 of the printed parts](#versions-1-and-2-of-the-printed-parts)
6. [The chip stage: two designs](#the-chip-stage-two-designs)
7. [Stage design A: micro-manipulator](#stage-design-a-micro-manipulator)
8. [Stage design B: bought XYZ stage](#stage-design-b-bought-xyz-stage)
9. [Assembly guides](#assembly-guides)
10. [Optics](#optics)
11. [3D viewer](#3d-viewer)
12. [Projector and camera programs](#projector-and-camera-programs)
13. [Build and check](#build-and-check)
14. [Repository layout](#repository-layout)
15. [Documents](#documents)
16. [Next steps](#next-steps)

## Status

Status on 2026-12-26. There are no exposure results yet.

| Area | State | More |
| --- | --- | --- |
| Frame, optics mounts, projector mounts | Printed from version 1 of the CAD. The machine is in assembly. | [Printed parts](#printed-parts-of-the-stepper) |
| CAD of the printed parts | Version 2 is complete and checked. No part of version 2 is printed. One part of version 1 has a fault: the tube clamp. | [Versions 1 and 2](#versions-1-and-2-of-the-printed-parts) |
| Projector | Tested on 2026-12-10: the LED current is set from the Mac. | [procedures.md](docs/procedures.md), section 6 |
| Light path | First test on 2026-12-17: the camera sees the light of the projector. Nothing is in focus yet. | [procedures.md](docs/procedures.md), section 7 |
| Stage, design A (micro-manipulator) | In the main model. The build is in work. | [Design A](#stage-design-a-micro-manipulator) |
| Stage, design B (bought XYZ stage) | Complete and checked in CAD. The stage and the motors were bought on 2026-12-25. No part is printed. Not tested on hardware. | [Design B](#stage-design-b-bought-xyz-stage) |
| Optics | Ray model and image simulations. No measured line widths. | [Optics](#optics) |

## How it works

Light goes down from the mirror chip of the projector (the DMD), through a beamsplitter cube and a 10× objective, to the chip.
The chip is on the stage, below the objective. The stage moves the chip, and the machine exposes the next area.

The camera looks through the same objective. Light from the chip goes up to the cube. The cube turns it to the camera at the rear of the frame.
The camera and the projector are at the same optical distance from the objective. Thus a chip that is sharp in the camera is near the focus of the projector.
The focus for UV light needs its own calibration.

![The two light paths: projector to chip, chip to camera](docs/img/optics/optics_3d_field.png)

| Item | Value |
| --- | --- |
| Projector | DLP471TP, 1920 × 1080 mirrors, 5.4 µm pitch |
| Exposure wavelength | 400 nm |
| Objective | Edmund Optics #43-907, 10×, NA 0.25 |
| Pixel pitch on the chip | 0.54 µm |
| Field on the chip | About 1.04 × 0.58 mm |
| Camera | ZWO ASI174MM. It sees about 1.14 × 0.71 mm of the chip. |
| Depth of focus | About ±3.2 µm (ideal-lens model) |
| Frame | 500 × 520 mm on the bench, 520 mm high |

Pixel size and feature size are not the same. One mirror covers 0.54 µm on the chip.
The optical model (400 nm, NA 0.25) gives reliable lines of about 1.1 µm.
Features below 1 µm are the goal. They are not shown in resist yet.

Focus is a tight limit: an error of a few micrometres in the chip height decreases the contrast of narrow lines. Dose is the second limit.
The simulations include diffraction, defocus, line contrast and a simple resist threshold. They do not include the chemistry of the resist or the lens data of the objective, which are not published.
[optics.md](docs/optics.md) has the calculations. [procedures.md](docs/procedures.md) has the focus and exposure checks.

## The machine

All angle views in this file are isometric: the camera is 45° to the side and 35.3° above the horizon. This model has stage design A.

<p><img src="docs/img/gallery/stepper-front-left.jpg" alt="Stepper from the front left" width="49%"> <img src="docs/img/gallery/stepper-front-right.jpg" alt="Stepper from the front right" width="49%"></p>
<p><img src="docs/img/gallery/stepper-rear-left.jpg" alt="Stepper from the rear left" width="49%"> <img src="docs/img/gallery/stepper-rear-right.jpg" alt="Stepper from the rear right" width="49%"></p>

Front, left, right, back and top:

<p><img src="docs/img/assembly/assembly_front.png" alt="Stepper from the front" width="19%"> <img src="docs/img/assembly/assembly_left.png" alt="Stepper from the left" width="19%"> <img src="docs/img/assembly/assembly_right.png" alt="Stepper from the right" width="19%"> <img src="docs/img/assembly/assembly_back.png" alt="Stepper from the back" width="19%"> <img src="docs/img/assembly/assembly_top.png" alt="Stepper from above" width="19%"></p>

| File | Use |
| --- | --- |
| [`assembly/public/stepper.step`](assembly/public/stepper.step) | Open it in a CAD program to measure distances |
| [`assembly/public/stepper.glb`](assembly/public/stepper.glb) | For the [3D viewer](#3d-viewer) |

The model in the repository has a simple shape for the projector.
The CAD files of the manufacturers stay in the folder `vendor/`, and the model that uses them stays in `assembly/private/`. Git ignores these two folders. Do not share their files.
[assembly.md](docs/assembly.md) has the axes, the main dimensions and the source of each model.

## Printed parts of the stepper

The print files are in [`stl/v2/`](stl/v2/). Each file is in its print position.

| # | Picture | Part | Function | File | Qty |
|---|---|---|---|---|---|
| 1 | <img src="docs/img/parts/00_test_piece.png" alt="Test piece" width="150"> | Test piece | Optional. Shows the accuracy of the printer. Print it first. | [`00_test_piece.stl`](stl/v2/00_test_piece.stl) | 1 |
| 2 | <img src="docs/img/parts/01_beamsplitter_holder_base.png" alt="Beamsplitter holder, base" width="150"> | Beamsplitter holder, base | Half of the cube holder. Bolts to the left upright. | [`01_beamsplitter_holder_base.stl`](stl/v2/01_beamsplitter_holder_base.stl) | 1 |
| 3 | <img src="docs/img/parts/01_beamsplitter_holder_cover.png" alt="Beamsplitter holder, cover" width="150"> | Beamsplitter holder, cover | Other half. Closes the holder. | [`01_beamsplitter_holder_cover.stl`](stl/v2/01_beamsplitter_holder_cover.stl) | 1 |
| 4 | <img src="docs/img/parts/02_camera_clamp_block.png" alt="Camera clamp, block" width="150"> | Camera clamp, block | Holds the camera behind the uprights. | [`02_camera_clamp_block.stl`](stl/v2/02_camera_clamp_block.stl) | 1 |
| 5 | <img src="docs/img/parts/02_camera_clamp_cap.png" alt="Camera clamp, cap" width="150"> | Camera clamp, cap | Locks the camera in the block. | [`02_camera_clamp_cap.stl`](stl/v2/02_camera_clamp_cap.stl) | 1 |
| 6 | <img src="docs/img/parts/02_camera_sleeve.png" alt="Camera sleeve" width="150"> | Camera sleeve | Light tube between the holder and the camera. | [`02_camera_sleeve.stl`](stl/v2/02_camera_sleeve.stl) | 1 |
| 7 | <img src="docs/img/parts/03_adapter_plate.png" alt="Adapter plate" width="150"> | Adapter plate | Joins the lens face of the projector to the tube flange. | [`03_adapter_plate.stl`](stl/v2/03_adapter_plate.stl) | 1 |
| 8 | <img src="docs/img/parts/03_projector_bracket.png" alt="Projector bracket" width="150"> | Projector bracket | Carries the adapter plate and the projector. Needs support from the build plate. | [`03_projector_bracket.stl`](stl/v2/03_projector_bracket.stl) | 1 |
| 9 | <img src="docs/img/parts/04_tube_clamp.png" alt="Tube clamp" width="150"> | Tube clamp | Holds the objective tube to the frame. | [`04_tube_clamp.stl`](stl/v2/04_tube_clamp.stl) | 1 |
| 10 | <img src="docs/img/parts/05_baffle_ring.png" alt="Baffle ring" width="150"> | Baffle ring | Optional. Decreases reflections in a lens tube. | [`05_baffle_ring.stl`](stl/v2/05_baffle_ring.stl) | 4 |
| 11 | <img src="docs/img/parts/06_board_rail.png" alt="Board rail" width="150"> | Board rail | Holds the main board of the projector on the uprights. | [`06_board_rail.stl`](stl/v2/06_board_rail.stl) | 2 |
| 12 | <img src="docs/img/parts/07_chip_holder.png" alt="Chip holder" width="150"> | Chip holder | Holds the chip on the micro-manipulator. Design A only. | [`07_chip_holder.stl`](stl/v2/07_chip_holder.stl) | 1 |
| 13 | <img src="docs/img/parts/08_stage_base.png" alt="Stage base" width="150"> | Stage base | Holds the stand of the micro-manipulator below the objective. Design A only. | [`08_stage_base.stl`](stl/v2/08_stage_base.stl) | 1 |
| 14 | <img src="docs/img/parts/09_side_board_holder.png" alt="Side board holder" width="150"> | Side board holder | Holds the side board of the projector (HDMI) above the main board. | [`09_side_board_holder.stl`](stl/v2/09_side_board_holder.stl) | 1 |

14 files, 18 pieces. Without the two optional parts: 12 files, 13 pieces.

Print settings: 0.4 mm nozzle, 0.2 mm layers, four walls, 40 % infill, no supports. The projector bracket is the exception: it needs support from the build plate.
Parts in the light path are matte black. The projector mounts are PETG or ASA: they are near a heat source.
These settings are recommendations. [parts.md](docs/parts.md) has the materials, the screws and the notes for each part.

The print files of the two stage designs are in [Design A](#stage-design-a-micro-manipulator) and [Design B](#stage-design-b-bought-xyz-stage).

## Versions 1 and 2 of the printed parts

| Version | Folder | State |
|---|---|---|
| 1 | [`stl/v1/`](stl/v1/) | The first set. The stepper was built from these files. They do not change. |
| 2 | [`stl/v2/`](stl/v2/) | The current set. Use it for a new print. |

Version 2 fits the same frame, optics and screws. It has three corrections and a finish. No part of version 2 is printed.

**Only one part of version 1 needs a new print: the tube clamp.** Each other part of version 1 does the same work as its part of version 2.

### Corrections

A check of each screw head and each nut against the printed part found these three items. The first assembly model did not contain the screws.

| Part | Version 1 | Version 2 | For a builder who has version 1 |
|---|---|---|---|
| Tube clamp | The arm is in front of the two M5 slots. The head of each M5 screw is in the arm by 2.25 mm (socket head) or 2.75 mm (button head), and the thread by 0.5 mm. The screws cannot lie flat on the flange. | The arm is 46 mm wide at the flange (60 mm before). The head is 2.25 mm or more from the arm at each position of the slot. | Print the tube clamp of version 2. |
| Camera clamp, block | A nut of 6.35 mm across its corners stops 0.28 mm before the axis of its screw. The hole gives 0.2 mm. | Each nut slot is 0.4 mm longer. | No new print is necessary if the two cap screws went in. |
| Camera clamp, cap | The head of each cap screw is 0.3 mm in the ring. | The ring has a recess at each head. | No new print is necessary. |

| Tube clamp, version 1 | Tube clamp, version 2 |
|---|---|
| <img src="docs/img/parts/v1/04_tube_clamp.png" alt="Tube clamp, version 1" width="400"> | <img src="docs/img/parts/04_tube_clamp.png" alt="Tube clamp, version 2" width="400"> |

### Finish

Version 2 has round corners, fillets and chamfers. A fillet is a round inner corner: it makes the corner stronger. A chamfer is a 45° cut on an edge.
The finish changes no face that touches another part, no hole, no slot, and no seat of a screw head or a nut. Thus some parts change only a little.

| Part | Version 1 | Version 2 | Change in version 2 |
|---|---|---|---|
| Beamsplitter holder, cover | <img src="docs/img/parts/v1/01_beamsplitter_holder_cover.png" alt="Cover, version 1" width="200"> | <img src="docs/img/parts/01_beamsplitter_holder_cover.png" alt="Cover, version 2" width="200"> | A chamfer on the rim of the outer face |
| Camera clamp, block | <img src="docs/img/parts/v1/02_camera_clamp_block.png" alt="Block, version 1" width="200"> | <img src="docs/img/parts/02_camera_clamp_block.png" alt="Block, version 2" width="200"> | Round corners, chamfers on the rims, a fillet where the flange joins the body, longer nut slots |
| Camera clamp, cap | <img src="docs/img/parts/v1/02_camera_clamp_cap.png" alt="Cap, version 1" width="200"> | <img src="docs/img/parts/02_camera_clamp_cap.png" alt="Cap, version 2" width="200"> | A recess of 0.3 mm at each screw head. It is small: the picture does not show it. No finish. |
| Projector bracket | <img src="docs/img/parts/v1/03_projector_bracket.png" alt="Bracket, version 1" width="200"> | <img src="docs/img/parts/03_projector_bracket.png" alt="Bracket, version 2" width="200"> | Round corners, chamfers on the rims, fillets where the legs and the rear wall join the plate and where the gusset joins the leg |
| Tube clamp | Above | Above | The narrow arm, round corners at the ends of the flange, chamfers on the rims |
| Board rail | <img src="docs/img/parts/v1/06_board_rail.png" alt="Board rail, version 1" width="200"> | <img src="docs/img/parts/06_board_rail.png" alt="Board rail, version 2" width="200"> | Round corners |
| Chip holder | <img src="docs/img/parts/v1/07_chip_holder.png" alt="Chip holder, version 1" width="200"> | <img src="docs/img/parts/07_chip_holder.png" alt="Chip holder, version 2" width="200"> | A chamfer on the outer rim of the top face |
| Stage base | <img src="docs/img/parts/v1/08_stage_base.png" alt="Stage base, version 1" width="200"> | <img src="docs/img/parts/08_stage_base.png" alt="Stage base, version 2" width="200"> | Round corners on the rim, a fillet where the flange joins the plate, a chamfer on the top of the flange |
| Side board holder | <img src="docs/img/parts/v1/09_side_board_holder.png" alt="Side board holder, version 1" width="200"> | <img src="docs/img/parts/09_side_board_holder.png" alt="Side board holder, version 2" width="200"> | Round corners, a chamfer on the rim |

The other nine files are the same in the two versions: the test piece, the base of the beamsplitter holder, the camera sleeve, the adapter plate, the baffle ring, and the four files of the ball joint plates and the alignment discs.
Each outer edge of the holder base and of the adapter plate is on another part.

### Checks of version 2

- The code builds the two versions. `cad.build --v1` builds version 1 again and compares each file with its file in `stl/v1/`: all 18 files are the same.
- Each round and each chamfer is 0.3 mm or more from each other part of the assembly. Thus no face that touches another part is smaller than in version 1.
- Each fillet is 1.0 mm or more from each other part.
- Each round, chamfer and fillet is 0.3 mm or more from each screw head and each nut.
- No screw head and no nut is in the material of a part.
- The collision check finds no collisions, with the simple models of the bought parts and with the models of the manufacturers.

The commands are in [Build and check](#build-and-check).

## The chip stage: two designs

The stage holds the chip below the objective and moves it in X, Y and Z.
The frame, the optics and the projector are the same for the two designs. The chip surface is at the same position.

| | Design A | Design B |
| --- | --- | --- |
| | <img src="docs/img/gallery/stepper-detail.jpg" alt="Stage of design A below the objective" width="380"> | <img src="xyz_stage/img/stage_left_angle.png" alt="Stage of design B below the objective" width="380"> |
| Stage | [Open Micro-Manipulator](https://github.com/0x23/MicroManipulatorStepper): three motors move one platform through six rods | Bought manual XYZ stage (LD40-LM). Three motors turn its micrometers. |
| Made by hand | Rods, ball joints, magnets, cords | Nothing. Printed mounts and couplings only. |
| Travel | Refer to the project | X and Y ± 6.5 mm, Z 10 mm |
| Files in this repository | Chip holder, stage base, ball joint plates and discs, order files for two circuit boards | All of it: [`xyz_stage/`](xyz_stage/README.md) |
| Guide | [stage_assembly_guide.pdf](docs/stage_assembly_guide.pdf) | [xyz_stage/README.md](xyz_stage/README.md), section 6 |
| State | In the main model. The build is in work. | Complete and checked in CAD. Stage and motors bought. Not tested on hardware. |

## Stage design A: micro-manipulator

The stage is a separate project: the [Open Micro-Manipulator](https://github.com/0x23/MicroManipulatorStepper) (MIT licence). Its print files are in its repository.
[parts.md](docs/parts.md) lists the files to print from that project. [resources.md](docs/resources.md) has the links and the attribution.

This repository adds two stepper parts for design A (the chip holder and the stage base, in the table above) and these small parts:

| Picture | Part | One piece | One bed | Necessary |
|---|---|---|---|---|
| <img src="docs/img/parts/10_ball_joint_plate.png" alt="Ball joint plate" width="150"> <img src="docs/img/parts/10_ball_joint_plates_x8.png" alt="Eight ball joint plates on one bed" width="150"> | Ball joint plate. Holds two 1 mm balls. | [`10_ball_joint_plate.stl`](stl/v2/10_ball_joint_plate.stl) | [`10_ball_joint_plates_x8.stl`](stl/v2/10_ball_joint_plates_x8.stl) | 6 |
| <img src="docs/img/parts/11_ball_alignment_disc.png" alt="Ball alignment disc" width="150"> <img src="docs/img/parts/11_ball_alignment_discs_x4.png" alt="Four ball alignment discs on one bed" width="150"> | Ball alignment disc. A tool for the rods. | [`11_ball_alignment_disc.stl`](stl/v2/11_ball_alignment_disc.stl) | [`11_ball_alignment_discs_x4.stl`](stl/v2/11_ball_alignment_discs_x4.stl) | 2 |

- The original project makes these two parts as circuit boards. The boards have the same shape. [pcb/README.md](pcb/README.md) has the order files and the order settings. The boards were ordered on 2026-12-23.
- The printed files are spares. They need a 0.2 mm nozzle and 0.1 mm layers: a 0.4 mm nozzle closes the ball seats.

## Stage design B: bought XYZ stage

Design B replaces the micro-manipulator with a bought manual XYZ stage, the LD40-LM. Three NEMA 17 motors turn its three micrometers.
The stage stays as its maker assembled it: only its three locks come off, and the printed mounts use the holes of the locks.
All of design B is in [`xyz_stage/`](xyz_stage/README.md): the CAD, the checks, the parts to buy, the assembly steps, and the wiring.

The stage zone, from the four upper corners:

<p><img src="xyz_stage/img/stage_left_angle.png" alt="Stage zone of design B from the front left" width="49%"> <img src="xyz_stage/img/stage_angle.png" alt="Stage zone of design B from the front right" width="49%"></p>
<p><img src="xyz_stage/img/stage_rear_left.png" alt="Stage zone of design B from the rear left" width="49%"> <img src="xyz_stage/img/stage_rear_right.png" alt="Stage zone of design B from the rear right" width="49%"></p>

Front, right and top:

<p><img src="xyz_stage/img/stage_front.png" alt="Stage zone of design B from the front" width="32%"> <img src="xyz_stage/img/stage_right.png" alt="Stage zone of design B from the right" width="32%"> <img src="xyz_stage/img/stage_top.png" alt="Stage zone of design B from above, optics hidden" width="32%"></p>

The full stepper with design B:

<p><img src="xyz_stage/img/build_front_left.jpg" alt="Stepper with design B from the front left" width="49%"> <img src="xyz_stage/img/build_front_right.jpg" alt="Stepper with design B from the front right" width="49%"></p>
<p><img src="xyz_stage/img/build_rear_left.jpg" alt="Stepper with design B from the rear left" width="49%"> <img src="xyz_stage/img/build_rear_right.jpg" alt="Stepper with design B from the rear right" width="49%"></p>

The print files are in [`xyz_stage/stl/`](xyz_stage/stl/). Material: PETG, 0.4 mm nozzle, 0.2 mm layers. No part needs support.

| Picture | Part | Function | File | Qty |
|---|---|---|---|---|
| <img src="xyz_stage/img/part_B1_riser.png" alt="B1 riser" width="150"> | B1 riser | Holds the stage 60.2 mm above the bench, on three pads. Bolts to the frame. | [`B1_riser.stl`](xyz_stage/stl/B1_riser.stl) | 1 |
| <img src="xyz_stage/img/part_B2_chip_frame.png" alt="B2 chip frame" width="150"> | B2 chip frame | Cap on the table of the stage. Keeps three steel pins and the chip in position. | [`B2_chip_frame.stl`](xyz_stage/stl/B2_chip_frame.stl) | 1 |
| <img src="xyz_stage/img/part_B3_x_motor_mount.png" alt="B3 X motor mount" width="150"> | B3 X motor mount | Holds the X motor on the middle slide. | [`B3_x_motor_mount.stl`](xyz_stage/stl/B3_x_motor_mount.stl) | 1 |
| <img src="xyz_stage/img/part_B4_saddle.png" alt="B4 saddle" width="150"> | B4 saddle | Holds the Z motor and the plate of the Y motor on the top slide. | [`B4_saddle.stl`](xyz_stage/stl/B4_saddle.stl) | 1 |
| <img src="xyz_stage/img/part_B5_coupling_thimble_half.png" alt="B5 coupling, thimble half" width="150"> | B5 coupling, thimble half | Collet on a micrometer thimble, and one thin web. X and Y. | [`B5_coupling_thimble_half.stl`](xyz_stage/stl/B5_coupling_thimble_half.stl) | 2 |
| <img src="xyz_stage/img/part_B6_coupling_shaft_half.png" alt="B6 coupling, shaft half" width="150"> | B6 coupling, shaft half | Hub on a motor shaft, and one thin web. X and Y. | [`B6_coupling_shaft_half.stl`](xyz_stage/stl/B6_coupling_shaft_half.stl) | 2 |
| <img src="xyz_stage/img/part_B7_lock_ring.png" alt="B7 lock ring" width="150"> | B7 lock ring | Closes a collet on its thimble. X, Y and Z. | [`B7_lock_ring.stl`](xyz_stage/stl/B7_lock_ring.stl) | 3 |
| <img src="xyz_stage/img/part_B8_z_tube.png" alt="B8 Z tube" width="150"> | B8 Z tube | Collet on the Z thimble. Its disc holds three steel pins. | [`B8_z_tube.stl`](xyz_stage/stl/B8_z_tube.stl) | 1 |
| <img src="xyz_stage/img/part_B9_z_cup.png" alt="B9 Z cup" width="150"> | B9 Z cup | Hub on the shaft of the Z motor, one web, and three slots for the pins. | [`B9_z_cup.stl`](xyz_stage/stl/B9_z_cup.stl) | 1 |
| <img src="xyz_stage/img/part_B10_gauge.png" alt="B10 gauge" width="150"> | B10 gauge | Tool. Sets the position of B9 on the motor shaft. | [`B10_gauge.stl`](xyz_stage/stl/B10_gauge.stl) | 1 |
| <img src="xyz_stage/img/part_B11_y_motor_plate.png" alt="B11 Y motor plate" width="150"> | B11 Y motor plate | Plate of the Y motor. Bolts to the saddle. | [`B11_y_motor_plate.stl`](xyz_stage/stl/B11_y_motor_plate.stl) | 1 |

11 files, 15 pieces.

- B1 and B2 can be printed now. B3 to B11 use dimensions of the stage: print them after the checks on the real stage ([xyz_stage/README.md](xyz_stage/README.md), section 5).
- Design B does not use the chip holder (`07`) and the stage base (`08`) of the stepper.
- Design B has no versions 1 and 2: no part of it is printed. B1 to B4 have the same finish as version 2 of the stepper parts.

## Assembly guides

Each guide is a PDF with one page for each step: the parts, a picture of the action, a picture of the result.

| Guide | Steps | Sample pages |
| --- | --- | --- |
| [assembly_guide.pdf](docs/assembly_guide.pdf): optics, frame, projector, boards | 16 | <img src="docs/img/guides/guide_stepper.png" alt="Four pages of the stepper guide" width="520"> |
| [stage_assembly_guide.pdf](docs/stage_assembly_guide.pdf): stage of design A | 17 | <img src="docs/img/guides/guide_stage.png" alt="Four pages of the stage guide" width="520"> |

- The guides show the parts of version 1. The steps are the same for version 2.
- [procedures.md](docs/procedures.md) is the text version, with the checks and the focus procedure.
- The assembly steps of design B are in [xyz_stage/README.md](xyz_stage/README.md), section 6.

## Optics

These pictures come from the programs in [`optics/`](optics/). [optics.md](docs/optics.md) explains each picture and gives the numbers.

<p><img src="docs/img/optics/optics_rays.png" alt="Ray diagram of the two light paths" width="49%"> <img src="docs/img/optics/optics_3d.png" alt="The light of two mirrors in 3D" width="49%"></p>
<p><img src="docs/img/optics/optics_3d_chip.png" alt="The images of two mirrors on the chip" width="49%"> <img src="docs/img/optics/optics_pixels.png" alt="Mirror pitch and image pitch" width="49%"></p>
<p><img src="docs/img/optics/optics_sim_1_airy.png" alt="The image of one point" width="49%"> <img src="docs/img/optics/optics_sim_2_lines.png" alt="Lines of 1 to 4 mirrors" width="49%"></p>
<p><img src="docs/img/optics/optics_sim_3_focus.png" alt="Contrast against focus" width="49%"> <img src="docs/img/optics/optics_sim_4_pattern.png" alt="A test pattern on the chip and in the resist" width="49%"></p>
<p><img src="docs/img/optics/optics_sim_5_dose.png" alt="Line width against dose" width="49%"></p>

## 3D viewer

The viewer is a web page. It shows the machine in 3D with the light rays from the projector to the chip and from the chip to the camera.
It needs only Python 3 and a browser.

![The viewer with the public model and the rays of two mirrors](docs/img/tools/viewer.png)

1. Open a terminal in the repository folder and start a web server:

   ```sh
   python3 -m http.server 8765
   ```

2. Open [localhost:8765/viewer/#public](http://localhost:8765/viewer/#public) in a browser.
3. To stop, press Ctrl+C in the terminal.

[viewer/README.md](viewer/README.md) has the controls, the three models, and what to do if the page stays empty.

## Projector and camera programs

Three programs in [`tools/`](tools/) operate the projector and the camera from a Mac. Each program runs with `uv run` and gets its own libraries.
The camera program also needs the camera library of ZWO, which is not in this repository. [procedures.md](docs/procedures.md), sections 6 and 7, has the steps.

| Program | Function |
| --- | --- |
| [`tools/projector/projector.py`](tools/projector/projector.py) | Reads and sets the LED current of the projector through USB |
| [`tools/projector/pattern.py`](tools/projector/pattern.py) | Shows a picture on the projector through HDMI: a test pattern, white, black, or a picture file. One pixel is one mirror. |
| [`tools/camera/camera.py`](tools/camera/camera.py) | Shows the live picture of the camera with a sharpness number, and saves pictures |

The test pattern of `pattern.py` (1920 × 1080, line widths of 2 to 32 mirrors):

![Test pattern for the projector](docs/img/tools/projector_test_pattern.png)

## Build and check

Install [uv](https://docs.astral.sh/uv/). The project uses Python 3.11 or 3.12. Run each command from the repository folder.

```sh
git clone https://github.com/uofthackerfab/lithography-stepper-3d-cad.git
cd lithography-stepper-3d-cad
uv run python -m cad.build
```

Stepper:

| Command | Function |
| --- | --- |
| `uv run python -m cad.build` | Builds the 18 print files of version 2 into `stl/v2/`. Checks that each file is one closed body, 200 mm or less. A good part shows `OK`. |
| `uv run python -m cad.build 04_tube_clamp` | Builds one part |
| `uv run python -m cad.build --v1` | Builds version 1 again and compares each file with its file in `stl/v1/` |
| `uv run python -m cad.finish` | Checks the finish and the screw seats of version 2 |
| `uv run --with pyvista python -m cad.assembly` | Builds the full model, checks for collisions, writes `assembly/public/` and the pictures in `docs/img/assembly/` |
| `uv run --with pyvista python -m cad.render` | Makes the picture of each print file in `docs/img/parts/` |
| `uv run --no-project --python 3.12 --with pyvista --with trimesh python cad/render_gallery.py` | Makes the isometric views in `docs/img/gallery/` |

Stage design B:

| Command | Function |
| --- | --- |
| `uv run python -m xyz_stage.build` | Builds the 11 print files into `xyz_stage/stl/` |
| `uv run --with pyvista python -m xyz_stage.assembly` | Puts the stage in the stepper, checks for collisions at 19 positions, makes the pictures of the stage zone |
| `uv run python -m xyz_stage.access` | Checks that each part can go to its position and that a hex key can go into each screw and turn |
| `uv run python -m xyz_stage.finish` | Checks the finish of B1 to B4 |
| `uv run python -m xyz_stage.factory` | Compares the design with the factory model of the stage. The model is not in the repository. |
| `uv run --with pyvista python -m xyz_stage.render` | Makes the pictures of the full stepper with design B and of each part |

Optics:

| Command | Function |
| --- | --- |
| `uv run --with optiland python -m optics.layout` | First-order numbers and the ray diagram |
| `uv run --with optiland --with pyvista python -m optics.rays` | 3D ray pictures, and the ray data of the viewer (`viewer/rays.json`) |
| `uv run --with optiland python -m optics.simulate` | Diffraction, line contrast, defocus, resist threshold and dose |

To change a dimension of the stepper, edit [`cad/params.py`](cad/params.py). For design B, edit [`xyz_stage/params.py`](xyz_stage/params.py). Then run the build and the checks again.

## Repository layout

```text
cad/                  Stepper CAD in Python (build123d)
  params.py           All shared dimensions and fit allowances
  shapes.py           Shape helpers
  parts/              One file for each printed part
  finish.py           Round corners, fillets and chamfers, and their check. Design B uses it too.
  purchased.py        Models of the bought parts
  assembly.py         Full model and collision check
  build.py            Writes the print files
  render.py           Picture of each print file
  render_gallery.py   Isometric views of the machine
  import_manipulator.py, data/   Model of the micro-manipulator for the assembly
xyz_stage/            Stage design B: CAD, checks, print files (stl/), pictures (img/), README
optics/               Ray model and image simulations
viewer/               3D viewer for the browser
tools/                Programs for the projector and the camera
stl/v1/, stl/v2/      Print files of the stepper
assembly/public/      Full model: STEP and GLB
pcb/                  Order files for the two circuit boards of design A
docs/                 Documents and assembly guides
docs/img/             Pictures: parts/, assembly/, gallery/, optics/, guides/, tools/
```

These folders are local only. Git ignores them:

| Folder | Content |
| --- | --- |
| `vendor/`, `xyz_stage/vendor/` | CAD files of the manufacturers and of other projects. They are not shared here. |
| `assembly/private/` | The full model with the CAD files of the manufacturers |
| `step/`, `xyz_stage/step/` | STEP file of each printed part, and the viewer model of design B. The builds write them. |

## Documents

| Document | Content |
| --- | --- |
| [docs/parts.md](docs/parts.md) | Parts, materials, print settings, screws |
| [docs/procedures.md](docs/procedures.md) | Printing, assembly, focus, projector and camera tests |
| [docs/assembly_guide.pdf](docs/assembly_guide.pdf), [docs/stage_assembly_guide.pdf](docs/stage_assembly_guide.pdf) | Assembly guides with a picture for each step |
| [docs/assembly.md](docs/assembly.md) | The model: views, axes, main dimensions, source of each bought part |
| [docs/optics.md](docs/optics.md) | Optical calculations and simulations |
| [docs/dimensions.md](docs/dimensions.md) | Source of each dimension, and open items |
| [docs/resources.md](docs/resources.md) | Links to the bought parts, data sheets and the projects that this design uses |
| [docs/stepper_side_view.excalidraw](docs/stepper_side_view.excalidraw) | Side view of the stepper with the name of each part. Open it at [excalidraw.com](https://excalidraw.com). |
| [xyz_stage/README.md](xyz_stage/README.md) | Stage design B: status, parts to buy, checks on the real stage, assembly, wiring |
| [pcb/README.md](pcb/README.md) | The two circuit boards of design A: files, sizes, order settings |
| [viewer/README.md](viewer/README.md) | The 3D viewer |
| [stl/README.md](stl/README.md) | The print files and their versions |

## Next steps

1. Print the tube clamp of version 2.
2. Complete one stage. For design B: do the checks on the real stage when it arrives, then print B3 to B11. B1 and B2 can be printed now.
3. Bring the chip into focus with the camera, then the projected pattern.
4. Find the UV focus and the exposure dose with test patterns.

Measured line widths, the repeatability of the stage, and the registration between adjacent exposures will show what the complete machine can do.
