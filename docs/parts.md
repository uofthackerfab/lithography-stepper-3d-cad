# Parts

## How the parts fit together

```
            [ projector ]            lens removed, points down
            adapter plate            03_adapter_plate
            projector bracket        03_projector_bracket
            SM1A53 + lens tubes
                  |
   [ light trap | cube ] -- sleeve -- [ camera ]
     01_beamsplitter_holder   02_camera_sleeve   02_camera_clamp
                  |
              lens tube              04_tube_clamp
            [ objective ]
                  |  1.5 mm
            [ chip holder ]          07_chip_holder
            [ micro-manipulator ]    in its printed stand
            stage base               08_stage_base, on the table
```

View from above:

```
        back
   [ camera clamp ]         on the back faces of the uprights
   [bar]  sleeve  [bar]     two uprights, 44 mm apart
          cube              optical axis, 64 mm in front of the uprights
        light trap
        front
```

- The frame has two vertical 2020 bars (uprights). The clear distance between them is 44.0 mm.
- The optical axis is vertical. It is 64 mm in front of the uprights, on the centre line between them.
- The camera arm goes back between the uprights. The light trap points to the front.

## Part list

Print one of each file unless the table gives a different quantity.
The files are in `stl/v2/`. The folder `stl/v1/` has the first printed set. Only the tube clamp of version 1 has a problem: refer to the [README](../README.md#versions-1-and-2-of-the-printed-parts).

| File | Qty | Function | Material |
|---|---|---|---|
| `00_test_piece` | 0 or 1 | Optional. Shows the accuracy of the printer. | Same as part 01 |
| `01_beamsplitter_holder_base` | 1 | Half of the cube holder. Bolts to the left upright. | Matte black PETG |
| `01_beamsplitter_holder_cover` | 1 | Other half. Closes the holder. | Matte black PETG |
| `02_camera_clamp_block` | 1 | Holds the camera behind the uprights. | Matte black PETG |
| `02_camera_clamp_cap` | 1 | Locks the camera in the block. | Any |
| `02_camera_sleeve` | 1 | Light tube between the holder and the camera. | Matte black PETG |
| `03_adapter_plate` | 1 | Joins the projector lens face to the SM1A53 flange. | PETG or ASA |
| `03_projector_bracket` | 1 | Carries the adapter plate and the projector. | PETG or ASA |
| `04_tube_clamp` | 1 | Holds the objective tube to the frame. A second clamp is a spare. | Any |
| `05_baffle_ring` | 4 to 6 | Optional. Decreases reflections in a lens tube. | Matte black PETG |
| `06_board_rail` | 2 | Holds the TI main board on the uprights. | Any |
| `07_chip_holder` | 1 | Holds the chip on the micro-manipulator. | Any |
| `08_stage_base` | 1 | Locates the micro-manipulator stand below the objective. | Any |
| `09_side_board_holder` | 1 | Holds the TI side board (HDMI) above the main board. | Any |
| `10_ball_joint_plates_x8` | 1 | Eight ball joint plates of the micro-manipulator on one bed. Six are necessary. They replace the six plate PCBs. Use a 0.2 mm nozzle. Not tested with that nozzle. The plate PCBs were ordered on 2026-12-23 (see `pcb/README.md`). Use this print only as a spare. | Any |
| `11_ball_alignment_discs_x4` | 1 | Four ball alignment discs for the rod press tool, 0.6 mm thick. Two are necessary. They replace the disc PCBs. Use a 0.2 mm nozzle. Not tested. The disc PCBs (0.8 mm) were ordered on 2026-12-23 (see `pcb/README.md`). Use this print only as a spare. | Any |

"Any" means PLA or PETG of any colour.
One 1 kg spool of matte black PETG is sufficient for all parts. This is the simplest selection.
The printer bed must be 170 × 120 mm or larger.
Parts in the light path must be black and opaque.
Parts near the projector become warm. PLA can deform there.

## Print files of the micro-manipulator

These files are not in this repository. They are in the repository of the micro-manipulator project (MIT licence). Print them also.
Quantities are from the project's bill of materials. See [resources.md](resources.md).

Folder: https://github.com/0x23/MicroManipulatorStepper/tree/main/construction/v4_3dprinting_stl

| File | Qty | Function |
|---|---|---|
| `machine/BaseBlock.stl` | 1 | Body of the stage |
| `machine/EndEffector.stl` | 1 | Moving platform. The chip holder attaches to it. |
| `machine/MotorMount.stl` | 3 | Holds one motor |
| `machine/MotorHorn.stl` | 3 | Arm on one motor shaft |
| `machine/RubberBandCollet.stl` | 12 | Holds the stretch cord of one rod |
| `tools/rod_length_setting_press/RodGrindingJigA.stl` | 1 | Tool. Used one time, to make the rods. |
| `tools/rod_length_setting_press/RodGrindingJigB.stl` | 1 | Tool |
| `tools/rod_length_setting_press/CaliperClamp.stl` | 2 | Tool |
| `tools/rod_length_setting_press/RodCollet.stl` | 2 | Tool |
| `tools/rod_length_setting_press/RodGuide.stl` | 1 | Tool |
| `tools/rod_sharpener/BladeCarrier.stl` | 1 | Tool |
| `tools/rod_sharpener/RodGuide.stl` | 1 | Tool. A different file from the other `RodGuide.stl`. |

The folder [`rod_tools/`](../rod_tools/README.md) has new versions of all the `tools/` files above and of the rubber band collet, for a 0.2 mm nozzle and PETG. They include sliced plates, a [user guide](../rod_tools/USER_GUIDE.md) and [full instructions](../rod_tools/INSTRUCTIONS.md). The new ball press does not use the ball alignment discs (part 11). Only the fit gauge has been tested so far.

One more file is in a different repository:

| File | Qty | Function |
|---|---|---|
| [`demoStandV1.stl`](https://github.com/koalazak/MicroManipulatorStepper/tree/stl-extras/construction/v4_3dprinting_stl/extras) | 1 | Stand of the stage. `08_stage_base` holds it. |

## Print settings

| Setting | Value |
|---|---|
| Nozzle | 0.4 mm |
| Layer height | 0.2 mm |
| Walls | 4 |
| Infill | 40 % |
| Supports | Off. For `03_projector_bracket` only: on, from the build plate only. |
| Orientation | As opened. Do not turn the parts. |

These settings are recommendations. They are not tested on a printer.
A geometry check of each STL file found only small bridges (nut pockets and screw slots). Thus supports are not necessary.

### Small parts of the stage and its tools

Use these settings for the parts that hold a 1 mm ball or a 2 mm rod:

- `10_ball_joint_plates_x8` and `11_ball_alignment_discs_x4`
- `machine/RubberBandCollet.stl`
- All files in `tools/` of the micro-manipulator project (rod jigs, rod sharpener, rod press)

| Setting | Value |
|---|---|
| Nozzle | 0.2 mm |
| Layer height | 0.1 mm |
| Walls | 8. This gives the same wall thickness as four walls of a 0.4 mm nozzle. |
| Infill | 40 % |
| Supports | Off |
| Orientation | As opened. Do not turn the parts. |

- These parts have holes of 0.8 mm to 2 mm. A 0.4 mm nozzle makes these holes too small or closes them.
- In the first prints (0.4 mm nozzle), the ball seats of the plates were not open and the balls did not stay on the plates.
- These settings are recommendations. They are not tested on a printer.
- Use the 0.4 mm settings for all other parts.

## Screws

| Joint | Screw | Qty |
|---|---|---|
| Printed part to frame | M5 × 12 and T-nut | 13 |
| Board rail and side board holder to upright | M5 × 8 and T-nut | 6 |
| Beamsplitter holder, base to cover | M3 × 20 and nut | 8 |
| Tube clamp pinch screw | M3 × 16 and nut | 1 |
| Camera cap | M3 × 16 and nut | 2 |
| Adapter plate to projector bracket | M3 × 12 and nut | 4 |
| Main board to rails, side board to holder | M3 × 12 and nut | 6 |
| SM1A53 flange to adapter plate | M3 × 6 socket head and nut | 4 |
| Adapter plate to projector | M2 × 8 countersunk | 4 |
| Chip holder to end effector | M3 × 8 countersunk, no nut | 2 |

- The Taiss kit contains 20 M5 × 12 screws. Seven are spares.
- At the projector, use the four screws that held the lens mount if they are long enough. If not, try M2 × 8, then M2 × 10. Do not use force.
- The end effector holes are plain 3.0 mm holes, 8 mm deep. The M3 screws cut their own thread in the plastic.
- The corner bracket kit contains 40 more M5 × 8 screws and 40 T-nuts. Its T-nuts enter only from the end of a bar.

## Notes for each part

**01 Beamsplitter holder**
- The two halves close around the cube, two lens tubes and the sleeve.
- The cube sits on a 2 mm ledge. The tubes stop on the other side of the ledge and do not touch the glass.
- Four thin ribs hold the cube at its sides. The ribs crush if the cube is larger than 30.0 mm.
- The halves close on the tubes. A small gap at the seam is permitted.
- Put felt on the two large inner faces. The felt presses the cube.
- Line the light trap with felt.
- Put black tape on the seam between the halves.

**02 Camera clamp**
- The camera lies in the saddle. Slide it to set focus, then tighten the cap.
- The camera nose must stay in the closed ring. The ring blocks room light.
- Turn the camera until its ports point up. The ports are in the rear 10 mm of the body, behind the cap.
- The block is large (approximately 240 cm³). Its print time is long.

**03 Adapter plate and projector bracket**
- The light hole is 2.9 mm from the centre of the M2 hole square.
- The projector has a lip beside its lens face. The LED block and its heat sinks are behind the lip. They go lower than the lens face.
- Thus the plate ends before the lip, and the bracket is open on the left side.
- The plate fits on the projector in one position. On the bracket, the cut edge of the plate points to the left.
- One heat sink of the LED block points to the rear. It is above the left leg of the bracket. Thus the left leg is short and has one screw. A rear wall joins it to the plate.
- Print the bracket with support below the left leg.
- The housing dimensions are from the CAD model of the projector. The positions of the heat sinks are from photos of the open projector (±3).

**07 Chip holder**
- The pocket is 32.15 mm square and 0.4 mm deep. The chip surface is 0.1 mm above the plate.
- The screw heads are below the chip.
- One corner of the plate is open. The upper rod of motor 1 is 0.5 mm below the plate, and the rod tilts up when the end effector moves down. The open corner gives space for the rod and its band collet.
- A 2.5 mm pocket in the bottom face gives space for the rod end and the stretch cord.
- The chip corner above the open corner has no support. This is permitted.
- Put the open corner above the rods of motor 1.
- Hold the chip with polyimide tape on two corners. The tape is thinner than the 1.5 mm space below the objective.

**08 Stage base**
- The micro-manipulator has a printed stand: `demoStandV1.stl`. See [resources.md](resources.md). Print it with the micro-manipulator parts.
- Five M3 screws join the stand and the motor mounts. Refer to step 32 of the Stepwise assembly guide.
- The stand clears motors up to 48 mm long.
- The stage base lies on the table. Its flange bolts to the front of the base bar.
- Put the stand in the rim. The centre of the end effector is then on the optical axis.
- The chip is approximately 135 mm above the table.
- The stage moves approximately 20 mm in Z. Use this travel to focus.

**09 Side board holder**
- The side board is the small TI board with the HDMI socket.
- It hangs from two M3 screws. These are the same two holes that hold it in the projector.
- The board is 76.2 mm square. Its corner holes are 68.58 mm apart [V], from the TI drill file. The slots give ±3 mm.
- Put the two M3 nuts into the pockets on the back of the holder before the holder is bolted to the uprights.
- The cable connector of the board points down, to the main board.

**10 Ball joint plate**
- The plate replaces the plate PCB of the micro-manipulator. It is 20 × 8 × 1.6 mm.
- The outline and the hole positions agree with the KiCad file of the project (`balljoint_plate_pcb.kicad_pcb`) [V]: two ball seats of 0.8 mm, 17 mm apart, and four pin holes of 2.0 mm.
- The cord holes are 1.2 mm. They are 1.0 mm in the board. This size is not important.
- A 1 mm ball sits on the rim of a seat. It goes 0.2 mm into the seat. Its top is 0.8 mm above the plate.
- Put the balls on the face that was up on the printer. The holes are smaller on the face that was on the bed.
- After the print, look through each seat and each cord hole. If a hole is closed, open it with a pin or a 0.8 mm drill bit. Do not make a seat larger than 0.8 mm.
- Before the glue is applied, put a ball on each seat and look from the side. All balls must be at the same height.
- Clean the balls with acetone before the glue is applied.

**11 Ball alignment disc**
- The disc holds a 1 mm ball on the end of a rod collet of the press tool. It replaces the disc PCB of the project.
- It is 8 mm in diameter and 0.6 mm thick. The hole is 1.0 mm.
- The ball must be out of the two faces of the disc. The caliper jaw pushes the ball on one face. The ball pushes the rod on the other face.
- If the ball is below a face, the force goes through the plastic. Then the seat in the rod is not accurate.
- The KiCad file of the project gives 1.6 mm, but that is the KiCad default. The Stepwise guide shows a thinner disc: approximately 0.8 mm, with the ball out of the two faces (step 15, section drawing and side photo) [E].
- The file is 0.6 mm because a printed disc can be thicker than its file. The ball is then out by 0.2 mm on each face.
- The first version of this file was 1.6 mm thick. Do not use a disc of that version.
- Check after the print: push a ball into the hole. The ball must be visible above the two faces. If it is not, the disc is too thick. Do not use it.
- The ball must fit with light force. If it does not go in, open the hole with a 1 mm drill bit.
