# Design B: bought XYZ stage

This folder is a second design for the stage of the stepper.
It replaces the micro-manipulator (design A) with a bought manual XYZ stage. Three motors turn its micrometers.
The frame, the optics and the projector do not change.

![The stepper with design B, from the front left](img/build_front_left.jpg)

| | |
|---|---|
| Stage | ToAuto LD40-LM. Table 40 × 40 mm. X and Y ± 6.5 mm, Z 10 mm. |
| Motors | Three 17HS08-1004S (NEMA 17, 1.8°, 21.5 mm long, 140 g). Design A keeps its three motors. |
| Control | CNC Shield V3 and TMC2209 drivers, in stock. The controller board in stock is an STM32 Nucleo-F446RE, not an Arduino: refer to section 7. |
| Mounts and couplings | Own design, made for accuracy. Refer to section 9. The stage stays as the maker assembled it: only its three locks come off. |
| Screws | All from stock. No screw to buy. |
| Chip surface | 134.7 mm above the bench, on the optical axis. Same as design A. |

## Pictures

All angle views are isometric: the camera is 45° to the side and 35.3° above the horizon.
Blue and orange: printed mounts. Yellow and red: printed couplings and lock rings. Black: motors.

The stage zone:

<p><img src="img/stage_left_angle.png" alt="Stage zone from the front left" width="49%"> <img src="img/stage_angle.png" alt="Stage zone from the front right" width="49%"></p>
<p><img src="img/stage_rear_left.png" alt="Stage zone from the rear left" width="49%"> <img src="img/stage_rear_right.png" alt="Stage zone from the rear right" width="49%"></p>
<p><img src="img/stage_front.png" alt="Stage zone from the front" width="32%"> <img src="img/stage_right.png" alt="Stage zone from the right" width="32%"> <img src="img/stage_top.png" alt="Stage zone from above, optics hidden" width="32%"></p>

The full stepper:

<p><img src="img/build_front_left.jpg" alt="Stepper from the front left" width="49%"> <img src="img/build_front_right.jpg" alt="Stepper from the front right" width="49%"></p>
<p><img src="img/build_rear_left.jpg" alt="Stepper from the rear left" width="49%"> <img src="img/build_rear_right.jpg" alt="Stepper from the rear right" width="49%"></p>

The pictures of the full stepper show the public model: the projector is a simple shape.

## 1. Status

The design is complete in CAD. It is not tested on hardware. The stage and the motors were bought on 2026-12-25. No part is printed.

Checked in CAD (`uv run --with pyvista python -m xyz_stage.assembly` and `uv run python -m xyz_stage.access`):

- The chip surface is at the focus of the objective with Z at 7 of 10 mm. The frame can be 7 mm lower or 3 mm higher than its drawing.
- No part touches another part at 19 positions of the stage (all corners of X and Y, the two ends of Z).
- The sources do not agree on the position of the X and Y thimbles (refer to "Not checked"). All checks in this list pass
  with the thimble ends at 21.0, 23.0 and 26.4 mm from their slides, and with different values for X and Y (23.0 and 25.0).
- The pins of the Z drive stay in their slots for the full Z travel. This is also correct if the Z thimble moves 9.0 to 10.5 mm (expected: 10.0).
- Each part can go to its position in the order of section 6.
- An L key goes into each screw, and its handle can turn 70° or more (a hex key needs 60°). One screw of the Z motor needs the short arm of the key.
- A finger can get to each lock ring. The key can get to the set screw of each coupling.
- No part touches a lock ring in its tight position. This is correct for a thimble of 13.25 mm and for a thimble of 13.0 mm:
  on the smaller thimble the ring goes 1.1 mm farther.
- All four sides of each motor are free for its leads.
- B1 to B4 have a finish: round corners, fillets and chamfers (`uv run python -m xyz_stage.finish`).
  No round or chamfer is at a face that touches the stage, a motor, the chip or B11: these faces are the same as before the finish.
  No round, chamfer or fillet is nearer than 0.3 mm to a screw head or a nut.
  The face of B1 on the bench keeps its full width. The face of B1 on bar A has a chamfer of 0.5 mm on its rim:
  this face is on the bed in the print, and the first layer of a print is wider than the model.
  With the chamfer, the first layer cannot hold B1 off the bench.
  Each fillet is 1.0 mm or more from all other parts at the 19 positions.
- Each print file is one closed body. No file has a face that needs support: the longest bridge is 32 mm (the floor of B2).
- The load of the motors, mounts and couplings on the slides. The catalogue load of the stage is 19.2 N (about 2 kg) at the centre of the table.

  | Slide | Added weight | Tilt moment | The same as 19.2 N at this distance from the centre |
  |---|---|---|---|
  | Lower (X) | 6.0 N (31 %) | 0.37 N·m | 19.1 mm |
  | Upper (Y) | 4.3 N (22 %) | 0.24 N·m | 12.2 mm |

  The edge of the table is 20 mm from the centre. Thus the tilt moment is less than that of the catalogue load at the edge of the table.
  The margin on the lower slide is small. Printed parts are calculated as solid PETG: real prints are lighter.

Checked on the factory CAD model of the stage, SELN LD40-LM, thin type (`uv run python -m xyz_stage.factory`, section 11):

- Height 65.0 mm. The ends of the X and Y thimbles are 23.0 mm from their slides. The end of the Z thimble is 45.5 mm from the top slide.
- The axes of the three micrometers are 0.1 mm or less from the positions that the design uses.
- The two holes of B3 and the M3 hole of B4 are 0.05 mm or less from the lock screws of the factory model.
- The two lock screws in the Z column are 18.0 mm apart. In the Hacker Fab model they are 16.0 mm apart.
  B4 has two slots: each goes from the position in the factory model to the position in the Hacker Fab model.
- B3 and B4 touch the factory model only on their contact faces. B4 is 0.7 mm from the Z slide, which moves.

Checked in the data of the manufacturers (read 2026-12-25):

- Motor 17HS08-1004S (StepperOnline): four leads of 400 mm, the lead colours of each coil, 1.0 A, shaft and body dimensions.
- Driver TMC2209 (BigTreeTech): 8 microsteps with no jumpers. RMS current = Vref ÷ 1.41. Factory setting: about 1.2 V.
- Stage (catalogue drawing): the base has four holes for M3 countersunk screws. The factory model shows a flat step for socket head screws (check 13). The Z thimble is 45.5 mm out at the low end of Z.
  The X and Y thimbles are 23 mm out from the edge of the table.
- The parts list of the project has the CNC Shield V3, four TMC2209 V1.3, the 12 V supply, jumper wires, and all screws, nuts and pins. No Arduino is in stock: refer to section 7.

Not checked. These are the risks:

- No real LD40-LM was measured. The stage dimensions are from three sources: the catalogue drawing, the factory CAD model
  and the Hacker Fab CAD model (section 11). Do the checks in section 5 when the stage arrives.
- The sources do not agree on three items:
  - The end of the X and Y thimbles is 23 mm from the stage in the catalogue drawing and in the factory model,
    and 26 mm in the Hacker Fab model. A top-view photograph of the seller gives 22 to 24 mm.
    The design uses 23.0 mm and accepts 21.0 to 26.4 mm: only the hub length of B5 changes (checks 8 and 9 of section 5).
  - The two lock holes in the Z column are 18.0 mm apart in the factory model and 16.0 mm apart in the Hacker Fab model.
    The photographs of the seller agree better with the factory model (estimate). B4 accepts the two patterns (check 20).
  - The thimble has a knurl of 13.0 mm and an end cap of 9.0 mm in the factory model, 13.25 mm and 8.0 mm in the Hacker Fab model.
    The collets accept the two: the bore is 13.4 mm, the lock ring closes it, and the thimble stops on its end face (checks 1 and 2).
- The mounts use the threaded holes of the three stage locks. Their thread (M2.5, M3) and depth are from the Hacker Fab model, not from a real stage.
  The factory model shows the lock screws, not the threads. Their heads are 4.5 and 5.0 mm, the sizes of M2.5 screws. The stud of the lock knob is 3.0 mm.
- The maker of the stage gives no limit for a tilt moment. The limit in the table above (the catalogue load at the edge of the table) is an assumption.
  Do the load test in section 5 when the stage arrives.
- No part is printed or tested. The stiffness and lost-motion values in section 9 are estimates. A fit can make a second print of a small part necessary.
- The webs of the couplings are 0.6 mm thick. They are strong enough for the torque, but a hard push from the side can break one. A spare prints in about 20 minutes.
- The electronics are not tested together. Test the shield, one driver and one motor on the bench before the motors go on the stage.
- There are no limit switches. A wrong command can push the chip against the objective or a micrometer against its end. Refer to section 8.
- This repository has no control program for design B. G-code is sent by hand or with a sender program.
- The motor listing on Amazon.ca was read on 2026-12-24. The other Amazon links are not checked.

## 2. Parts to buy

Bought on 2026-12-25: the stage (eBay item 960320942653) and the pack of three motors. The table keeps the data of the listings as they were read.

| Part | Qty | Where | Note |
|---|---|---|---|
| XYZ stage LD40-LM | 1 | [eBay.ca item 287802404825](https://www.ebay.ca/itm/287802404825) | Checked 2026-12-24: C$94.57 + C$21.58 shipping (US$65.82 + US$15.02), from New Jersey, 30-day returns. Estimated delivery: January 6 to 18. Import fees can apply. This is the slowest part: order it first. |
| | | [eBay.ca item 960320942653](https://www.ebay.ca/itm/960320942653) | Checked 2026-12-24: the same stage, US$65.72, from California, 30-day returns. Its pictures show the LM version. One page showed free shipping and delivery December 29 to January 4. A second page showed US$15.02 shipping and January 7 to 18. Look at the shipping cost before the purchase. |
| | | [Amazon B07D7N9GT6](https://www.amazon.com/dp/B07D7N9GT6) | The listing that Hacker Fab used (about US$125). Not checked. |
| Motor 17HS08-1004S: NEMA 17, 1.8°, 1 A, 21.5 mm long, 140 g, shaft 5 × 20 mm with a flat | 3 (one pack of 3) | [Amazon.ca B091Y1GWNR](https://www.amazon.ca/dp/B091Y1GWNR) | Read on 2026-12-24: C$55.37 for the pack of 3, "Only 8 left in stock", sold by StepperOnline, sent by Amazon, delivery December 29, returns until January 31, 2027, import fees deposit included. The label on the motor shows P/N 17HS08-1004S. Shaft, flat, leads and weight agree with the data of the manufacturer. Body length: 20 mm on the listing, 21.5 mm maximum on the drawing; the CAD uses 21.5. One buyer measured a flat of 18 mm, not 16.5 mm: the parts accept the two values. |
| Adapter: 5.5 × 2.1 mm jack to screw terminals | 0 or 1 | [DigiKey search: Adafruit 368](https://www.digikey.ca/en/products/result?keywords=adafruit%20368) | Only if none is in stock. It connects the 12 V plug to the shield. Stock and price not checked. |
| 12 V power supply, 2 A or more, 5.5 × 2.1 mm plug | 0 or 1 | [Amazon B01GEA8PQA](https://www.amazon.com/dp/B01GEA8PQA) | Only if design A must stay connected. Design A uses the supply that is in stock. Not checked. |

- Buy the LD40-**LM**. The LD40-RM is the mirror image: these parts do not fit it.
- No screws to buy. The stage has M2.5 threads in its lock holes: the M2.5 countersunk kit (4 to 12 mm) has the four screws.

## 3. Parts in stock

| Part | Use |
|---|---|
| CNC Shield V3 | Carries the three drivers. Design A does not use it. |
| STM32 Nucleo-F446RE | Controller board. No Arduino is in stock. Refer to section 7. |
| TMC2209 V1.3 drivers (pack of 4) | Three are necessary. Design A does not use them. |
| 12 V power supply | Motor power. Design A uses it too. |
| Jumper wires with a female end, 12 | Solder one to each motor lead. The female end goes on a pin of the shield. |
| Soldering iron, solder, tape, multimeter | Motor leads, Vref of the drivers, polarity of the 12 V supply |
| M3 kit (550 pieces) | 13 × M3 × 8 (12 for the motors, 1 for the saddle), 3 × M3 × 12 (plate of the Y motor), 6 × M3 nut |
| M3 × 12 countersunk (100 pieces) | 3, stage to the riser. If the base holes have a flat step: 3 × M3 × 10 socket head from the M3 kit. |
| M3 × 6 set screws (100 pieces) | 4: three motor shafts, one chip frame |
| M2.5 countersunk kit, 4 to 12 mm | 2 × M2.5 × 10 for the X mount, 2 × M2.5 × 6 for the saddle. Design A needs 8 of the 250. |
| M2 socket head screws (300 pieces) and M2 nuts | 6 × M2 × 12 and 6 nuts: they join the halves of the two couplings |
| Dowel pins 2 × 8 mm (100 pieces) | 6: three in the Z tube, three below the chip. Design A needs 21. |
| Superglue | Only if a pin is loose in the Z tube |
| M5 × 12 screws and T-nuts | 2, riser to bar A |
| Hex keys 1.5, 2 and 2.5 mm | 1.5 for M2, M2.5 countersunk and the set screws. 2 for M3 countersunk. 2.5 for M3 socket head. The 2.5 mm key must be an L key: the screws of the Z motor have only 60 to 80 mm of space in front of them, and one has 22 mm. For the other screws, a straight hex driver is also possible. |
| 2020 frame, optics, projector | No change |

- A motor screw must not go more than 2.5 mm into the motor: the thread is only 2.5 mm deep. M3 × 8 goes 2 mm in.
  If the M3 kit has no M3 × 8: use M3 × 10 with 2 mm of washers below the head.
- Three screws for each motor are sufficient.
- Not used in design B: the micro-manipulator and its electronics, part `07_chip_holder`, part `08_stage_base`.
- The M12 proximity sensors are not used in this design. Refer to section 8.

## 4. Parts to print

Files are in `xyz_stage/stl/`. Each file is in its print position. No part needs support.
Material: PETG, 0.4 mm nozzle, layer height 0.2 mm.

| Picture | File | Qty | Walls, infill | Function |
|---|---|---|---|---|
| <img src="img/part_B1_riser.png" alt="B1_riser" width="150"> | [`B1_riser`](stl/B1_riser.stl) | 1 | 4 walls, 40 % | Holds the stage 60.2 mm above the bench, on three pads. Bolts to bar A. |
| <img src="img/part_B2_chip_frame.png" alt="B2_chip_frame" width="150"> | [`B2_chip_frame`](stl/B2_chip_frame.stl) | 1 | 4 walls, 40 % | Cap on the table. Keeps three steel pins and the chip in position. |
| <img src="img/part_B3_x_motor_mount.png" alt="B3_x_motor_mount" width="150"> | [`B3_x_motor_mount`](stl/B3_x_motor_mount.stl) | 1 | 4 walls, 40 % | X motor to the middle slide. The motor is attached on the bench. |
| <img src="img/part_B4_saddle.png" alt="B4_saddle" width="150"> | [`B4_saddle`](stl/B4_saddle.stl) | 1 | 4 walls, 40 % | Z motor and the plate of the Y motor to the top slide. 173 × 92 × 52 mm: it needs a bed of 256 mm (P1S, X1C). |
| <img src="img/part_B5_coupling_thimble_half.png" alt="B5_coupling_thimble_half" width="150"> | [`B5_coupling_thimble_half`](stl/B5_coupling_thimble_half.stl) | 2 | 100 % | Collet on the thimble, and one web. X and Y. The length of its hub comes from checks 8 and 9. |
| <img src="img/part_B6_coupling_shaft_half.png" alt="B6_coupling_shaft_half" width="150"> | [`B6_coupling_shaft_half`](stl/B6_coupling_shaft_half.stl) | 2 | 100 % | Hub on the motor shaft, and one web. X and Y. |
| <img src="img/part_B7_lock_ring.png" alt="B7_lock_ring" width="150"> | [`B7_lock_ring`](stl/B7_lock_ring.stl) | 3 | 100 % | Closes a collet on its thimble. X, Y and Z. |
| <img src="img/part_B8_z_tube.png" alt="B8_z_tube" width="150"> | [`B8_z_tube`](stl/B8_z_tube.stl) | 1 | 100 % | Collet on the Z thimble. Its disc holds three steel pins. |
| <img src="img/part_B9_z_cup.png" alt="B9_z_cup" width="150"> | [`B9_z_cup`](stl/B9_z_cup.stl) | 1 | 100 % | Hub on the Z motor shaft, one web, and three slots for the pins. |
| <img src="img/part_B10_gauge.png" alt="B10_gauge" width="150"> | [`B10_gauge`](stl/B10_gauge.stl) | 1 | 100 % | Fork, 1 mm thick. Sets the position of B9 on the motor shaft. |
| <img src="img/part_B11_y_motor_plate.png" alt="B11_y_motor_plate" width="150"> | [`B11_y_motor_plate`](stl/B11_y_motor_plate.stl) | 1 | 100 % | Plate of the Y motor. The motor is attached on the bench, then the plate to B4 from the front. |

- The web of B5, B6 and B9 is the first three layers. Layer height must be 0.2 mm, the first layer too. Do not use a raft or a brim on these parts.
- B1 has a window in its right wall, 28 × 12 mm. A hex key or tweezers go through it to the screw position at the right rear.
- B1 to B4 have round corners, fillets at inner corners, and chamfers on their rims.
  The edges at the faces that touch the stage, a motor, the chip or B11 are sharp: do not change them.
- B2 prints upside down: its top face is on the bed. The floor below the chip is a bridge, 32 mm long and 1.4 mm above the bed.
  The floor has two channels through the pin slots, 0.2 mm deep. They are correct: the first layer of the bridge is then
  straight strips, and each slot gets straight rims.
  Check on the stage (assembly step 13): each pin lies on the table. Push one end of a pin down: the other end must not lift.
  Put a steel rule on two pins: the rule must not touch the floor. The model has 1.0 mm between the rule and the floor.
- B3: the slicer makes one bridge of 26 mm below the foot. This is correct.
- B4 prints upside down. Its two beams are hollow: each has one small hole in a side wall.
- B4 has two slots for the M2.5 screws of the Z column. The upper slot is 0.75 mm long and the lower slot is 2.2 mm long.
- B1 and B2 can be printed now. They depend only on catalogue dimensions (base holes 32 × 32, table 40 × 40, height 65 mm).
- B3 to B11 use dimensions of the stage. The sequence with no risk: print them after the checks in section 5.
  A print before the checks has a small risk. The factory model and the Hacker Fab model agree on these dimensions,
  or the parts accept the values of the two models. The exception is the hub length of B5 (checks 8 and 9).
- B3, B4, B6, B9 and B11 are for the 17HS08-1004S motor. A different motor needs other files: change the motor values in `params.py`.
- The motor plates are 6 mm thick. Do not make them thinner: the motor screws then go too far into the motor.
- Print one B5 and one B7 first. Do the fit test in step 4 of section 6 before the other parts are printed.
- The file of B5 is for thimble ends at 23.0 mm: the value of the catalogue drawing and of the factory model.
  If check 8 or check 9 gives a different value, build B5 again with the measured values.
  If the X value and the Y value are not the same, the build writes two files, `B5_coupling_thimble_half_x` and `B5_coupling_thimble_half_y`: print one of each.
- The three steel pins of B8 go in holes of 1.95 mm. If the pins do not go in, open the holes with the pin vise and a 2 mm drill.

## 5. Checks on the real stage

Do these with the caliper before B3 to B11 are printed. Put the stage on a flat surface.
If a value is not in the range, change that value in `params.py`. Then build the parts and do the CAD checks again (section 10).

| # | Measure | Expected | If different |
|---|---|---|---|
| 1 | Diameter of the knurled part of a thimble | 13.0 to 13.3 | Collet bore changes |
| 2 | The end of a thimble: diameter of the thin end part (the cap). Is the end face flat? | 8.0 to 9.0. The end face is flat or a little round. | The floor in the collets changes |
| 3 | Length of the knurled part | 12 to 13 | Collet length changes |
| 4 | Top of the lowest (X) thimble above the surface | 16.5 to 17.5 | X motor plate moves |
| 5 | Top of the middle (Y) thimble above the surface | 28.7 to 29.7 | Y motor plate moves |
| 6 | Top of the highest (Z) thimble above the surface | 47.6 to 48.6 | Z motor plate moves |
| 7 | Gap from the side face of the stage to the X thimble. Same for the Y thimble. | 4.9 (4.4 to 5.4) | Motor plate moves |
| 8 | End of the X thimble to the nearest face of the middle slide, along the micrometer | 23.0 (21.0 to 26.4) | Hub of B5 changes. Refer to the text below the table. |
| 9 | End of the Y thimble to the nearest face of the top slide, along the micrometer | 23.0 (21.0 to 26.4) | Hub of B5 changes. Refer to the text below the table. |
| 10 | End of the Z thimble to the nearest face of the top slide, Z micrometer at its low end | 45.5 to 45.7 (45 to 46.5) | Z tube length changes |
| 11 | Turn the Z micrometer to its high end. Do check 10 again. | 10.0 less than at the low end (9.0 to 10.5) | The Z drive changes: the pins must stay in their slots |
| 12 | Table above the surface, Z micrometer at its low end | 65 | Riser height changes |
| 13 | The four corner holes of the base: through holes or threaded holes? A cone or a flat step for the screw head? | Through holes, 3.5 mm. The catalogue shows a cone. The factory model shows a flat step, 6.5 mm. | Refer to step 3 of section 6 |
| 14 | Motor shaft: length from the flat motor face (not from the round boss) to the tip | 19.0 to 21.0 | Coupling length changes |
| 15 | Motor shaft: length of the flat, from the tip | 16 to 18 | No change is necessary |

Checks 8 and 9: the catalogue drawing and the factory model show 23 mm. The Hacker Fab model shows 26 mm. The two values are in the range.
Put the two measured values in `THIMBLE_OUT` in `params.py` (X first, then Y) and build the parts again. Only B5 changes:
the motors, the mounts and the webs of the couplings keep their positions. If a value is not in the range, the design must change.
The position of the slides does not change these two values: each thimble moves with its slide.

Then remove the three locks (step 2 of section 6) and do these checks:

| # | Check | Expected | If different |
|---|---|---|---|
| 16 | Middle slide, face at the thimble side of X: two small holes. Distance between them, height above the surface | 17.9 to 18.0 apart, 16.0 high | Foot of B3 changes |
| 17 | Put an M2.5 screw in each of these two holes by hand | It turns in easily, 5 turns or more | Screw size changes |
| 18 | Top slide, same side: one hole. Height above the surface | 24.5 | Hole in B4 moves |
| 19 | Put an M3 screw in this hole by hand | It turns in easily, 5 turns or more | Screw size changes |
| 20 | Z column (the part that does not move with Z), same side: two small holes. Distance between them, height of the lower hole, distance to the side from the hole of check 18 | 18.0 apart, 37.0 high, 2.0 to the side (factory model). Or 16.0 apart, 39.1 high, 2.75 to the side (Hacker Fab model). | Slots of B4 change |
| 21 | Put an M2.5 screw in each of these two holes by hand | It turns in easily, 3 turns or more | Screw size changes |
| 22 | Middle slide: from the centre of the hole that is nearer to the X micrometer, to the near side of the X thimble (the knurl) | 15.8 (15.5 to 16.6) | The key for one foot screw goes beside the X motor. If the value is less, the foot of B3 changes |

Names: the middle slide moves with X. The top slide moves with X and Y. The Z stage is on the top slide.
Checks 16 to 21 are the most important: the two mounts hang on these five holes.
Check 20: the two CAD models do not agree. The slots of B4 accept the two patterns, and each position between them.
If a screw does not turn in easily, stop. Do not use force: the thread can be a different size.

### Load test

Do this test when the stage arrives. It shows if the slides accept the tilt moment of the motors.

1. Put the stage on a flat surface. Set X and Y to 6.5 mm.
2. Put a stiff flat strip (a steel ruler) on the table. Hold it with tape. It must point to the corner between the two sides that have micrometers.
3. Hang a weight of 0.65 kg on the strip. A bag with 650 ml of water is 0.65 kg.
   Position of the weight, from the centre of the table: 50 mm to the side of the X and Z thimbles, and 33 mm to the side of the Y thimble. This is 60 mm from the centre.
   This gives 6.4 N and 0.38 N·m. The motors, mounts and couplings give 6.0 N and 0.37 N·m.
4. Turn the X micrometer and the Y micrometer through their full travel, in the two directions.
5. Correct result: each thimble turns as easily as without the weight. Each slide follows its micrometer in the two directions, without a stop or a jump.
6. If a slide stops or jumps: remove the weight. Do not print B3 to B11: the design must change first.

In this test the weight is also on the Z stage. The motors do not load the Z stage. Thus the test is more severe than the real load.

## 6. Assembly

![View from the front left](img/stage_left_angle.png)

Tools: hex keys 1.5, 2 and 2.5 mm. The 2.5 mm key must have an L shape. Many screws are in narrow places: put the long arm of the key in the screw.

1. Set the X and Y micrometers to 6.5 mm. Set Z to its low end.
2. Remove the three stage locks. Each lock is a small bent plate with two screws, and one knob screw. Keep the parts.
   Do not loosen other screws of the stage: they set the fit of the slides.
3. Attach the stage to the riser B1. Put B1 with its ears at the rear. Turn the stage so that the X and Z micrometers point to the right. The Y micrometer then points to the front, the open end of B1.
   - B1 has three pads. Use three screws, at the three holes with a pad. The hole at the rear left has no pad: leave it empty.
   - Base with through holes (the catalogue shows this type):
     1. Push an M3 nut into the pocket below each pad, through the open front end of B1. The pocket at the right rear is 44 mm inside: use a finger, or tweezers through the window in the right wall of B1. If a nut is loose in its pocket, hold it with tape.
     2. Turn the Y micrometer until the upper part of the stage is at its rear end. The Z micrometer is then not above the hole at the right front.
     3. Turn the X micrometer until the upper part is at its left end. The two holes at the right are then open. Put an M3 × 12 countersunk screw in each.
     4. Turn the X micrometer until the upper part is at its right end. The hole at the left front is then open. Put in the third screw.
     5. In the model, the edge of the slide is 2.5 mm from the centre of each hole. A screw head is 5.5 to 6 mm: tilt the screw to put it in. The 2 mm key goes in straight.
     6. If the holes have a flat step and not a cone (the factory model shows this type), use M3 × 10 socket head screws and the 2.5 mm key.
   - Base with threaded holes: put 3 × M3 × 8 socket head screws up through B1, from inside the tube. Put the short arm of the 2.5 mm key in the screw.
     For the screw at the right rear, the long arm of the key goes out through the window.
   - The screw heads must be below the top face of the base. The middle slide moves 0.5 mm above it.
4. Prepare these parts on the bench.
   - Fit test: push a B5 on a thimble by hand. It must slide on freely and stop when the end of the thimble touches the floor of the bore. Remove it.
   - Lock rings: put a ring B7 on the collet of each B5. The end of the ring with the chamfer goes on first. Push the ring down to the thin part of the collet. It is loose there. Keep the third ring for step 8.
   - Couplings (two): put an M2 nut in each of the three pockets of B5. Put B6 on B5, rim on rim. Attach with 3 × M2 × 12 from the side of B6.
   - Z tube B8: push a dowel pin into each of the three holes in the disc. Stop when 4 mm of the pin is out of the disc. If a pin is loose, put one drop of superglue in the hole.
   - Z motor: put the gauge B10 on the shaft of a motor, against the round boss. Push the cup B9 on the shaft down to the gauge. The flat of the shaft points to the screw hole in the hub. Put an M3 × 6 set screw through the hole in the sleeve and tighten it on the flat. Remove the gauge.
   - Y motor: attach a motor to the plate B11 with 4 × M3 × 8. Look at the side with the motor: the three small holes must be two at the top and one at the right. The leads point down.
5. X motor on B3, on the bench.
   - Put B3 on its shelf. Put a coupling through the large hole of the motor plate, from the outer side. The collet points to the foot.
   - Put the last motor on the outer side of the plate. Its shaft goes into the hub of the coupling: the flat points to the screw hole in the hub. The leads point away from the low part of the plate.
   - Attach the motor with 4 × M3 × 8 from the foot side. One screw is behind a web: put the key through the hole in that web.
6. B3 on the stage.
   - Hold B3 at the right of the stage. The foot points to the stage. The shelf is at the bottom.
   - Push it to the left. The collet goes on the X thimble. The foot goes on the face of the middle slide, where the lock plate was.
   - Attach with 2 × M2.5 × 10 countersunk screws. One screw is near the motor: put the long arm of the 1.5 mm key beside the motor, in the notch at the edge of the plate.
   - Push the coupling to the stage until it stops. Push the lock ring to the finger tips of the collet until it is tight. The ring is accessible from above and from the front.
   - Turn the coupling until the hole in its rim points to the front. Put an M3 × 6 set screw through this hole, into the hub. Tighten it lightly on the flat of the shaft.
   - Look from the side: the web near the motor must be inside the plate hole, about 1 mm from the round boss. It must not touch the motor.
7. Saddle B4.
   - Hold it above the stage, 5 mm to the right of its position. The slot in the block must be above the Z micrometer. The hood is at the front, above the Y thimble.
   - Lower it. Then push it to the left, against the stage.
   - Put the M3 × 8 screw through the pocket in the back wall, into the top slide. Do not tighten.
   - Put 2 × M2.5 × 6 countersunk screws through the two slots in the thin strip, into the Z column.
   - Tighten the M3 screw. Then tighten the two M2.5 screws.
8. Z tube.
   - Put the third ring B7 on the Z thimble. The end with the chamfer goes on first. Push it to the stage as far as it goes.
   - Put B8 through the large hole of the Z motor plate, collet first. Push it on the Z thimble until it stops.
   - Pull the ring back on the collet, in the direction of the motor, until it is tight. The ring is accessible from above and from the front.
9. Z motor (the motor with the cup B9). Put the cup through the large hole of the plate. Turn it until the three pins go into the three slots.
   Attach the motor with M3 × 8 screws from the stage side. Do not tighten. Turn the Z tube one full turn by hand. Then tighten.
   The X motor is in front of the screw at the lower front: use the short arm of the key there.
10. Y coupling. Put the second coupling through the open end of the hood, collet first. Push it on the Y thimble until it stops. Push the lock ring to the finger tips until it is tight. The ring is accessible from below and from the left.
11. Y motor.
    - Put an M3 nut in each of the three slots at the end of the hood. Two slots are open at the top. One slot is open at the right side: hold this nut with a finger.
    - Put the motor shaft into the hub of the coupling: the flat points to the screw hole in the hub. Put B11 against the end of the hood.
    - Attach B11 with 3 × M3 × 12 from the front. Do not tighten. Turn the coupling one full turn. Then tighten.
    - Turn the coupling until the hole in its rim points to the left. Put an M3 × 6 set screw through this hole and tighten it lightly on the flat.
12. Put B1 on the bench, against the front face of bar A. Attach it with 2 × M5 × 12 and T-nuts. The slots permit 2 mm of movement to the left and right. Bar A must be free from 41 mm left to 41 mm right of the optical axis.
13. Chip frame B2. Put it on the table as a cap. The notch points to the front. Tighten the M3 × 6 set screw at the left lightly.
    Put a dowel pin in each of the three slots. Each pin must lie on the table: push one end down, the other end must not lift.
    Put the chip on the pins.
    The pins are loose. Lift the chip with tweezers at the notch. Do not turn the frame over.

- To remove a coupling of X or Y: push the lock ring back to the thin part of the collet.
- To remove the Z tube: push its ring to the stage.
- The order of steps 5 to 9 is necessary. The X motor does not go in when the Z tube is on, and the lock ring of the Z tube does not go across the X motor.

![View from above, optics hidden](img/stage_top.png)

## 7. Wiring and GRBL

Controller board: steps 1 to 7 are for an Arduino Uno R3 with GRBL 1.1. No Arduino is in stock. The board in stock is an STM32 Nucleo-F446RE.

- grblHAL has a pin map for this board with the CNC Shield V3 (`BOARD_PROTONEER_3XX`): <https://github.com/grblHAL/STM32F4xx>.
- The pins of the Nucleo give 3.3 V. The shield gives the drivers a logic supply of 5 V.
  A TMC2209 with a logic supply of 5 V reads a high level only above 3.5 V (0.7 × the supply, data sheet). Thus the drivers must get a logic supply of 3.3 V.
- The steps for this change are not written and not tested. Do not put the shield on the Nucleo before they are.
- The Nucleo connects with a USB Mini-B cable.

Do the steps in this order. Disconnect the 12 V supply before a driver or a motor plug is put in or removed.
A driver can fail if a motor is disconnected while the power is on.

1. Load GRBL 1.1 on the Arduino: <https://github.com/gnea/grbl>. The Arduino must be an Uno R3 or a copy of it (ATmega328P).
2. Put three TMC2209 drivers on the shield (X, Y, Z). The EN pin of the driver goes to the EN mark of the socket.
   A driver that is turned 180° fails when the power comes on.
   Do not install microstep jumpers: the driver then makes 8 microsteps (data of BigTreeTech).
3. Connect 12 V to the power terminal of the shield. The supply has a 5.5 × 2.1 mm plug and the shield has screw terminals: use a jack-to-screw-terminal adapter.
   Measure the polarity with the multimeter before the shield is connected: the shield has no protection against a wrong polarity.
   Do not cut the plug off: design A uses the same supply.
4. Set the driver current. Do this with no motor connected. The 12 V supply and the USB cable must be connected.
   Measure Vref with the multimeter, from the metal top of the small adjustment screw to GND.
   - Set Vref to 0.6 V. Data of BigTreeTech: the RMS current is Vref ÷ 1.41. Thus 0.6 V gives 0.42 A RMS (0.6 A peak).
   - The drivers come with about 1.2 V. That is 1.2 A peak: more than the motor limit of 1 A.
   - If a motor loses steps, go up to 0.9 V. Do not go higher: a thin motor gets hot at its limit, and the motor plate is PETG.
5. Motor leads. The motor has four loose leads, 400 mm long (data of the manufacturer). The shield has a 4-pin header for each motor.
   - Solder a jumper wire with a female end to each lead. Put tape or shrink tube on each joint: two joints must not touch.
   - Black and green are one coil. Red and blue are the other coil. Put one coil on pins 1 and 2 of the header and the other coil on pins 3 and 4.
6. Position of the shield: on the bench, at the front right of the stage.
   - Each motor must be 200 mm or less from the shield, in a straight line. A lead of 400 mm then gets there with a loose loop.
     Example: with the shield 170 mm in front of the chip and 60 mm to the right, the motors are 130 to 185 mm away.
   - All sides of each motor are free: the leads can come out at any side. Point them down.
   - The motors move with the slides (13 mm). Make a loose loop in each bundle near its motor. A tight lead pulls on the slide.
   - Attach the bundles to the bench with tape, not to the stage.
7. To send commands: use a serial terminal at 115200 baud, or Universal G-code Sender. This repository has no control program for design B.

| Setting | Value | Reason |
|---|---|---|
| `$100`, `$101`, `$102` | 3200 | Steps for 1 mm: 200 steps × 8 microsteps ÷ 0.5 mm for each turn of the micrometer |
| `$110`, `$111` | 20 | X, Y speed, mm/min. The motor turns 0.7 turns each second. Start value. |
| `$112` | 3 | Z speed, mm/min. Slow: the focus range is small. Start value. |
| `$120`, `$121` | 4 | X, Y acceleration, mm/s². Start value. |
| `$122` | 1 | Z acceleration, mm/s². Start value. |
| `$1` | 255 | The motors stay on between moves and hold the position. With the default (25) the motors are off between moves. Start value. |

- One microstep is 0.31 µm. One full step is 2.5 µm.
- GRBL shows a position to 0.001 mm. Thus the display is less fine than one microstep.
- The motor torque is 16 N·cm at 1 A, thus about 10 N·cm at 0.6 A. The estimate for a micrometer is 3 N·cm or less. This is not measured.
- The accuracy of the full stage is not measured. Measure it with the camera when the stage is in the stepper.
- If an axis moves in the wrong direction, change `$3`.

## 8. Operation

- The Z travel goes 3 mm above focus. The objective is 1.5 mm above the chip. **The stage can push the chip against the objective.**
  Always start with Z at its low end. Move up to find focus. Do not move more than 1 mm above focus.
- There are no limit switches in this design. Before each session, set X and Y to 6.5 mm by hand (motor power off) and send `G92 X0 Y0 Z0`. Keep X and Y between −6 and +6.
- Move to a position from the same direction each time. For Z, always move up to the position. This removes the lost motion of the Z pins (about 0.5 µm, estimate) and of the micrometers.
- Focus again when the room temperature changes. The riser is PETG: 1 °C moves the chip about 4 µm in Z (estimate).
- The stage is turned 180° in the stepper. +X of GRBL can be to the left. Set the direction with `$3`.
- The Z value of GRBL is approximate. `$102` is correct only if the Z thimble moves 1.00 mm for 1 mm of Z. Find focus with the camera, not with the Z value.
- Limit sensors are a possible later step. This folder has no holders for them.

## 9. Why the parts have this shape

The goal is accuracy. The first version of design B copied the Hacker Fab layout: rigid couplers, and printed plates below the micrometer holders. These were its weak points, and the changes:

| Weak point of the first version | Change | Result |
|---|---|---|
| Z coupler: a square sleeve (8.0) slid in a square hole (8.4). The motor turned about 3° before the thimble followed: about 8 µm of Z (estimate). The focus depth is about ± 3 µm (estimate). | Three steel pins on the thimble slide in three slots on the motor side. The clearance is 0.1 mm at a radius of 15 mm. | Lost motion about 0.5 µm (estimate) |
| Rigid X and Y couplers. An offset between the motor and the micrometer bends the micrometer screw. A set screw pushed the shaft off centre. | Each coupling has two thin webs. A web is six straight links: it does not twist, but it bends easily. | Side force 1.6 N for each mm of offset (estimate). Twist: 0.03 µm of travel at a torque of 2 N·cm (estimate). |
| The couplers were pressed on the knurl of the thimble. | A collet with a lock ring. It centres itself and comes off without force. A floor in the bore gives a fixed depth. | No set screw on a thimble |
| Printed plates, 3.8 to 4.5 mm thick, were between the stage and the micrometer holders and stops. Plastic creeps: the position of a micrometer drifts. | The mounts use the holes of the three stage locks. | No plastic between a micrometer and its slide |
| Six screws of the stage guides were replaced with longer screws through printed tabs. | No such screw is touched. | The fit of the slides stays as the maker set it |
| The weight of a motor bent its mount. With a rigid coupler, this force goes into the micrometer. | Box beams and plates at 90° to each other. The couplings take the rest. | Motor sag 0.02 to 0.05 mm (estimate). Side force on the micrometer less than 0.1 N. |
| The chip lay on a printed floor. A print is not flat: the chip tilts. | The chip lies on three steel pins. The pins lie on the machined table. | No plastic below the chip |
| The stage base was on a flat printed face with four screws. This can bend the base. | Three pads, three screws. | The base cannot bend |
| 13 new M2.5 screws | 4 screws from the M2.5 kit in stock | No screw to buy |
| The chip frame B2 did not print without support: its skirt was 2.6 mm above the bed. The face that lies on the table was a bridge of 40 mm. The chip was only 0.2 mm above the floor: a floor that sags 0.2 mm touches the chip. | B2 prints upside down. The floor is 1.0 mm below the chip. The rim of the chip pocket has a chamfer of 0.4 mm. Two channels of 0.2 mm go through the pin slots. | No support. The face on the table is a top face of the print: it is flat. The floor can sag 1.0 mm before it touches the chip. The slots have straight rims: a rough rim cannot hold a pin above the table. |
| The mounts had sharp inner corners where the beams and plates of the motors join. A print breaks first at a sharp inner corner. All outer edges were sharp. | Fillets of 1.5 mm at these inner corners. Round outer corners of 2 mm. Chamfers on the outer rims, and on the rim that is on the bed. | Stronger joints. No lip of the first layer on the chamfered rims. No face that touches the stage or a motor is changed, and no seat of a screw head or a nut. |

Position of the X and Y thimbles: the catalogue drawing and the factory model (23 mm) do not agree with the Hacker Fab model (26 mm).
An earlier version had couplings of a fixed length, made for 26 mm. With the thimbles at 23 mm, the couplings then touch B3, B4 and a stop of the stage.
Now the motors and the two webs of each coupling have fixed positions on the slides. Only the hub of B5 goes to the thimble: its length comes from the measured value.

What this does not change:

- The step size (0.31 µm for one microstep) and the errors of the micrometer threads and of the stage guides.
- The riser is PETG. It moves the chip about 4 µm in Z for each °C (estimate).
- The drive trains are longer than those of the first version. The tilt moment on the lower slide went from 0.32 to 0.37 N·m: do the load test.

Why M2.5: it is the thread of the lock holes in the stage. The first version needed 13 longer M2.5 screws because printed plates went below stock parts. This version puts no plate below a stock part.

## 10. Files

| File | Content |
|---|---|
| `params.py` | Dimensions and their sources |
| `layout.py` | Positions along the three drive axes. The hub length of B5 comes from `THIMBLE_OUT` in `params.py`. |
| `hf.py` | Loads the Hacker Fab model of the stage. Says where to get the file. Only the assembly check needs it. |
| `parts/` | B1 to B11 |
| `assembly.py` | Puts the stage in the stepper, does the checks, makes the pictures of the stage zone and the model for the 3D viewer |
| `render.py` | Makes the pictures of the full stepper and of each printed part |
| `build.py` | Writes the STL files |
| `access.py` | Checks that each part can go to its position, that an L key can go into each screw and turn, and that a finger can get to each lock ring |
| `factory.py` | Compares the design with the factory model of the stage. Says where to get the file. |
| `finish.py` | Check of the round corners, fillets and chamfers of B1 to B4: it compares each part with its shape before the finish, at 19 positions, and with its screw heads and nuts. The tool that makes the finish is [`cad/finish.py`](../cad/finish.py). |
| `vendor/full_design.step` | Hacker Fab model. Not in git. |
| `vendor/seln_ld40_lm.stp` | Factory model of the stage (SELN LD40-LM). Not in git. |

```bash
uv run python -m xyz_stage.build
```

```bash
uv run --with pyvista python -m xyz_stage.assembly
```

```bash
uv run python -m xyz_stage.access
```

```bash
uv run python -m xyz_stage.factory
```

```bash
uv run python -m xyz_stage.finish
```

```bash
uv run --with pyvista python -m xyz_stage.render
```

### 3D viewer

1. Make the model. This command writes `xyz_stage/step/design_b.glb`. The file is not in git. It takes about 30 seconds.

   ```bash
   uv run --with pyvista python -m xyz_stage.assembly --no-check --no-render
   ```

2. Start a web server in the repository folder.

   ```bash
   python3 -m http.server 8765
   ```

3. Open <http://localhost:8765/viewer/#b> in a browser. Or select **Design B** in the viewer.
4. Remove the check mark from **Transparent parts** to see the parts as solids.

## 11. Sources

- Catalogue drawing of the LD40-LM (page 18): <https://29563365.s21i.faiusr.com/61/ABUIABA9GAAg0tzwmwYoyfTw9Qc.pdf>
- Factory CAD model of the stage, SELN LD40-LM, on 3Dfindit (CADENAS). Select the row LD40-LM, "M: Thin type". The download needs an account: <https://www.3dfindit.com/en/digitaltwin/ld-series?path=seln%2Fmanual_stages%2Fcross_roller_series%2Fld_asmtab.prj>
- Hacker Fab CAD "XYZ Stage" (Onshape), used for the dimensions of the stage and for the collision check: <https://cad.onshape.com/documents/063eef6ab069a37e76b64c19/w/360bb32d9a47955784cca530/e/fcf33b779ad27577b4ad1dc7>
- Reiser lab adapter plates for the LD40-LM: <https://reiserlab.org/Fly-Lab-Gear/miscellaneous/adapter>
- Motor 17HS08-1004S, data of the manufacturer: <https://www.omc-stepperonline.com/nema-17-bipolar-1-8deg-16ncm-22-6oz-in-1a-3-7v-42x42x20mm-4-wires-17hs08-1004s>
- Motor 17HS08-1004S, drawing of the manufacturer: <https://www.omc-stepperonline.com/image/catalog/dimensions/17HS08-1004S_Dimension.svg>

The printed parts B1 to B11 contain no Hacker Fab geometry and no geometry of the factory model. The 3D viewer model (`step/design_b.glb`) and `vendor/` contain the stage model of Hacker Fab: they are not in git.
The factory model has the licence CC BY-ND 4.0: it stays in `vendor/` and is not in git.
