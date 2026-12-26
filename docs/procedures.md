# Procedures

## 1. Print the parts

1. Open the STL files in the slicer. Do not turn the parts.
2. Set the quantity of each part. Refer to [parts.md](parts.md).
3. Set the material of each part.
4. Slice the parts.
5. Examine the preview:
   - Each part touches the bed with a flat face.
   - The slicer added no supports.
6. Print the parts.

## 2. Examine the fits

1. Close the two halves of the beamsplitter holder on a lens tube. A seam gap of less than 0.5 mm is satisfactory.
2. Put the cube into the base half. Hold the cube by its rough faces. Push lightly. The ribs hold the cube.
3. If a fit is incorrect, change the value in `cad/params.py` and build the part again.

| Fault | Value to change |
|---|---|
| Seam gap is larger than 0.5 mm | Increase `TUBE_BORE` by 0.2 |
| Tube is loose in a closed holder | Decrease `TUBE_BORE` by 0.1 |
| Cube does not enter | Decrease `CUBE_RIB` by 0.1 |
| Cube is loose | Increase `CUBE_RIB` by 0.1 |
| Sleeve does not enter the camera block | Increase `SLEEVE_BORE` by 0.2 |

The test piece (`00_test_piece.stl`) is optional. It has holes of 30.6, 30.7 and 30.8 mm with 1, 2 and 3 notches. Use it to measure a printer before a long print.

## Assemble the lens tubes (possible before the printed parts arrive)

![Section view of the two tube assemblies](img/assembly/tubes_now_section.png)

Each lens tube contains a retaining ring. This is a thin threaded ring with two notches. Turn it with a fingertip or a pen.

Objective tube:

1. Turn the retaining ring of the SM1L05 clockwise until it is approximately 5 mm below the rim.
2. Screw the objective into the SM1A3 adapter by hand.
3. Screw the SM1A3 into the end of the SM1L05 that has no outer thread. Stop when it touches the retaining ring. The face of the SM1A3 is then level with the rim.
4. Remove the retaining ring from the SM1L03.
5. Screw the outer thread of the SM1L05 into the SM1L03.
6. Put the dust cap back on the objective.

Projector tube:

1. Turn the lock nut of the SM1V10 down to its collar.
2. Screw the barrel of the SM1V10 into the end of the SM1L10 that has no outer thread. Leave approximately 12 mm of barrel visible. If the retaining ring of the SM1L10 stops the barrel, turn the ring deeper.
3. Turn the lock nut up against the SM1L10. Do not tighten it yet. The focus procedure sets this length.
4. Screw the outer thread of the SM1L10 into the SM1A53 flange. The counterbores of the flange point away from the tube.

Keep these parts as spares: SM1V05, SM1CPL05, SM1A9.

## 3. Assemble the frame

The frame uses the four 500 mm bars:

```
   view from above                    view from the front

   A ====[U]==[U]=========            U   U     two uprights, on bar A
              |                       |   |
              B                    ===A=========
              |  (to the front)
```

- Bar A lies on the table, from left to right.
- The two uprights (U) stand on bar A, at its centre.
- Bar B lies on the table. It points to the front. It joins bar A to the right of the uprights.

1. Put the two halves of the beamsplitter holder together. Their total thickness is 44 mm.
2. Put the two uprights on bar A, with the holder between them as a gauge.
3. Attach each upright to bar A with two corner brackets. Make sure that the front faces of the uprights and of bar A align.
4. Attach bar B to the front face of bar A, 60 mm or more to the right of the right upright.
5. Put T-nuts into the slots: 3 in each front slot of the uprights, 4 in each back slot, 2 in the inner slot of the left upright, and 2 in the front slot of bar A.

CAUTION: The frame falls to the rear if it tilts more than approximately 13°. Do not push the top of the frame to the rear.

## 4. Install the parts

Install the parts from the top to the bottom. Tighten the frame screws only after all tubes align.

1. Prepare the projector. The Hacker Fab V2.1 build page shows a photo of each step (see [resources.md](resources.md)).
   1. Disconnect all cables. Make a photo before each step.
   2. Remove the four poles and the top board.
   3. Remove the side board and the cover.
   4. Remove the screws and poles that hold the engine on the bottom plate. Remove the bottom plate.
   5. Remove the four screws at the lens face. Remove the lens with its mount.

   Keep the LED block, the heat sinks, the red board at the mirror chip and the two flat cables on the engine.

   ![Projector from below. The round disc on the square flange is the lens mount.](img/assembly/projector_lens_mount.png)

   The lens mount is the square flange with the round disc. The four screws are at its corners. The red line is the optical axis.

2. Put the adapter plate on the lens face. The cut edge of the plate is at the lip of the projector. The countersinks point down. Attach the plate with four M2 screws.
3. Look into the light hole. The mirror chip is in the centre.
4. Attach the SM1A53 flange below the plate with four M3 × 6 screws.
5. Attach the projector bracket to the uprights: two M5 screws at the right, one at the left. Do this before the projector is on the bracket. The LED block will cover the left screw.
   Then put the plate on the projector bracket. The LED block of the projector points to the left. Attach the plate from below with four M3 screws.
6. Bolt the base half of the beamsplitter holder to the inner face of the left upright.
7. Put the cube, the tubes and the sleeve into the base half. Install the cover.
8. Bolt the camera clamp block to the back faces of the uprights.
9. Install the tube clamp on the objective tube. Install the board rails. Put the rails at a height where the projector cables reach the main board. Install the side board holder at the top of the uprights, with its two M3 nuts in the pockets. Hang the side board on it with the cable connector down.
10. Bolt the stage base to the front face of bar A, on the left. Put the micro-manipulator stand in the rim.
11. Attach the chip holder to the end effector.

Recommended lens tubes:

| Arm | Parts, from the holder outward | Length |
|---|---|---|
| Objective (down) | SM1L03, SM1L05, SM1A3, objective | 21.9 mm to the objective shoulder |
| Projector (up) | SM1V10 (collar in the holder, barrel up), SM1L10, SM1A53 | adjustable: 45 to 66 mm; 54 in the model |
| Camera (back) | printed sleeve | 78 mm |

CAUTION: The distance between the objective and the chip is 1.5 mm. Lift the stage slowly.

## 5. Set the focus

1. Move the stage in Z until the camera shows a sharp image of the chip.
2. If the stage has no travel left, slide the camera in its saddle.
3. Project a pattern. Turn the SM1V10 until the pattern is sharp on the camera.

If the SM1V10 has no travel left, change the tubes. No new part is necessary.

| Fault | Change |
|---|---|
| Barrel is fully out and the pattern is not sharp (tube too short) | Put the SM1V05 between the SM1L10 and the SM1A53. This adds approximately 21 mm. |
| Barrel is fully in and the pattern is not sharp (tube too long) | Objective tube: SM1L10 only. Projector tube: SM1V05, SM1L05, SM1A53. |

## 6. Set the LED current of the projector

The program `tools/projector/projector.py` sends USB commands to the projector from the Mac. HDMI carries only the picture.

Status on 2026-12-10: tested on the real projector (firmware 4.5.0). The level changed from 1023 to 150, and the picture became darker. The level was still 150 after `SW1` off and on, and after a restart with the 19 V plug disconnected.

CAUTION: The factory level is 1023 (approximately 4 A). The UV LED board cannot take this current. Set level 150 and read it back after a restart before the UV LED board is installed. The projector keeps the level, but TI does not document this. Read the level again after a firmware change or a fault.

1. Point the loose fan at the heat sinks.
2. With power off, connect a micro-USB data cable from `J2` of the main board to the Mac.
3. Connect the 19 V plug. Set `SW1` to on. Wait for the heartbeat light. Do not look into the lens.
4. Find the projector and read its state. These commands change nothing:

   ```bash
   uv run tools/projector/projector.py list
   ```

   ```bash
   uv run tools/projector/projector.py status
   ```

5. Show the bytes of the write command. This sends nothing:

   ```bash
   uv run tools/projector/projector.py set
   ```

6. Set level 150 on the three colours. The program reads the values back:

   ```bash
   uv run tools/projector/projector.py set --write
   ```

7. Set `SW1` to off. Wait until the `PROJ_ON` light is off. Then unplug.

Level 150 is approximately 0.61 A, if the sense resistor is 0.036 ohm (Hacker Fab value, not measured). The program refuses levels below 51 and above 150. It also refuses to write if Dynamic Black or White Point Correction is on. The projector accepted level 51 but stayed at 150. Thus it also has a minimum level, which is not known.

Flash at start-up: for approximately 0.1 s, the LEDs do not use the stored level. Two videos, at level 150 and at level 600, show the same brightness for this flash. The current is approximately 2.5 A to 2.8 A (estimate from the videos; the maximum possible is 4.2 A). The 4-LED Hacker Fab board has two parallel pairs, so each LED gets half: approximately 1.4 A, or 2.1 A at most. The LED data sheet (Lumileds DS178) permits 2.0 A continuous and 2.6 A in 10 ms pulses. Thus the flash is probably not a danger, if the LEDs have good contact with the heat sink. This is not tested with the UV LED board.

## 7. Show a pattern and see it with the camera

Two programs do a quick test of the light path from the Mac. They do not move the stage.

The Mac sees the projector as a second display with the name "DLP PICO 4K" (HDMI to the side board).
The camera is a ZWO ASI174MM on USB. Use the square USB 3.0 socket of the camera, not the ST4 socket.

Connections to the Mac: the full machine needs three connections at the same time.

| Device | Cable |
|---|---|
| Projector picture | HDMI |
| Camera | USB |
| Pico 2 of the stage | Micro-USB data cable |

A Mac with two USB-C ports has no port for each device. Use a USB-C adapter with an HDMI port and a USB port for two of the devices. Connect the third device to the second port of the Mac. Then no port is free for the charger, so charge the Mac before a long session, or use an adapter that also has a power input.
The USB cable of the projector (section 6) is necessary only to set the LED current. Disconnect a different device for that time.

The camera program needs the ZWO camera library. It is not in this repository.

1. Download the "ASI Camera SDK" from https://www.zwoastro.com/software/product-sdk/.
2. Copy `lib/mac_arm64/libASICamera2.dylib` from `ASI_linux_mac_SDK` to `vendor/zwo/libASICamera2.dylib`.
3. Install libusb: `brew install libusb`.

Procedure:

1. Connect the HDMI cable and the camera. Connect the power of the projector. Set `SW1` to on.
2. Show the test pattern on the projector. Stop the program with Ctrl+C.

   ```bash
   uv run tools/projector/pattern.py
   ```

   Other pictures: `--white`, `--black`, or `--image file.png` (1 pixel is 1 mirror).

3. Open the live picture of the camera in a second terminal.

   ```bash
   uv run tools/camera/camera.py view
   ```

4. Put a flat surface that reflects below the objective. Lift it slowly. The focus is approximately 1.5 mm below the metal tip of the objective.
5. Look at the sharpness number in the window. It is highest when the picture is in focus.

Keys in the camera window: `+` and `-` change the exposure, `]` and `[` change the gain, `r` resets the best sharpness, `s` saves a picture, `q` quits.

Other commands: `camera.py info` shows the camera data, and `camera.py snap file.png` saves one picture.

Results on 2026-12-17, with nothing in focus: black gives a dark picture, white gives a fully white picture at 5 ms, and the test pattern gives a glow without detail.
