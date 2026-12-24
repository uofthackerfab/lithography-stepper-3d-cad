# PCB fabrication files

These are the order files for the two PCB parts of the Open Micro-Manipulator.
They are copies of the upstream files. They are not changed.

Source: <https://github.com/0x23/MicroManipulatorStepper>, folder `construction/v4_PCB_zip` (MIT License, copyright GitHub user 0x23).

| File | Part | Quantity for one stage | SHA-256 (first 12) |
|---|---|---|---|
| `balljoint_plate_pcb_jlcpcb.zip` | Ball joint plate | 6 | `99de430e934a` |
| `ball_alignment_disc_pcb.zip` | Ball alignment disc (rod press tool) | 2 | `e7e0ad55909d` |

The file sizes are the same as the upstream files on 2026-12-23 (16878 and 10235 bytes).

## Ball joint plate

The zip holds one board. It is not a panel.

| Item | Value in the gerber files | Value in `cad/parts/ball_joint_plate.py` |
|---|---|---|
| Outline | 20 x 8 mm, two 45° chamfers, 1 mm corner radius | Same |
| Thickness | 1.6 mm (from the upstream KiCad board file) | 1.6 mm |
| Ball seats | 2 holes, Ø0.8 mm, not plated, 17 mm apart | Same |
| Pin holes | 4 holes, Ø2.0 mm, not plated | Same |
| Cord holes | 4 holes, Ø1.0 mm, plated, Ø2.0 mm pad on each side | Ø1.2 mm (the size is not important) |
| Copper layers | 2 | Not applicable |

All hole positions agree with the CAD part.

Each seat has a copper ring on the top side (inner radius 0.75 mm, outer radius 1.25 mm).
The solder mask opening at the seat is Ø1.51 mm.
Thus the 1 mm ball touches the bare board at the rim of the Ø0.8 mm hole. The ball does not touch the copper or the surface finish.

The ball goes 0.2 mm into a Ø0.8 mm hole.
A change of 0.05 mm in the hole diameter moves the ball height by approximately 0.03 mm.

## Ball alignment disc

One board: a Ø8 mm disc, 1.6 mm thick, with one Ø1.0 mm hole at the centre (not plated).

## Order settings

Upstream gives no board specification other than "order the PCBs" from these files (bill of materials item "Balljoint Plate PCB", quantity 6).
The upstream board file gives 2 layers and 1.6 mm thickness.

| Setting | Value | Reason |
|---|---|---|
| Material | FR-4 | Standard |
| Layers | 2 | From the files |
| Thickness | 1.6 mm | From the upstream board file |
| Quantity | 10 | The minimum is 5. Six plates are necessary. |
| Delivery format | Single PCB | The files hold one board |
| Surface finish | ENIG | Flat pads. The finish does not touch the ball. |
| Deburring / edge rounding | Yes | The board is small |
| Mark on PCB | Remove mark | No order number on the board |
| Outline tolerance | ±0.2 mm | ±0.1 mm is not available for a board of this size |
| Colour | Green | Not important |

The ball alignment disc has no copper. Thus the surface finish is not important for it (the JLCPCB default, OSP, is used). Its quantity is 5, which is the minimum.

Quote from JLCPCB on 2026-12-23 with these settings and a 24-hour build:

| Item | Quantity | Price |
|---|---|---|
| Ball joint plate | 10 | US$29.73 |
| Ball alignment disc | 5 | US$9.80 |
| DHL Express to Canada, 2 to 4 business days | | US$25.00 |
| Total (duties and tax are not included) | | US$64.53 |

## Fabricator comparison (read on 2026-12-23)

The values are from each vendor's own pages.

| Fabricator | Non-plated hole diameter | Hole position | Outline | Thickness | Fabrication time | Holiday |
|---|---|---|---|---|---|---|
| JLCPCB (China) | ±0.08 mm (see the note below) | ±0.075 mm | ±0.2 mm | ±10 % | 24 hours (ENIG, with a fee) or 3 days | PCB lines work as usual. Carriers can be late. |
| PCBWay (China) | ±0.05 mm | ±0.075 mm | ±0.2 mm | ±10 % | 24 hours | Closed on January 1 |
| OSH Park (USA) | ±0.064 mm maximum, ±0.025 mm typical | ±0.05 to ±0.064 mm maximum | Not given | Core ±0.15 mm | 4 to 5 business days (Super Swift) or 9 to 12 days | Not given |
| Canadian Circuits (Surrey, BC) | ±0.05 mm standard, ±0.025 mm advanced | Not given | ±0.25 mm standard, ±0.13 mm advanced | ±10 % | "24 hour rush" is available. Quote by request only. | Not given |
| Candor Industries (Toronto) | Not given | Not given | Not given | Not given | 1 day for up to 8 layers. Quote by request only. | Not given |

Note on the JLCPCB hole tolerance. JLCPCB gives different values on different pages:

- Capability page: no value for round non-plated holes. Plated holes: +0.13 / -0.08 mm. Non-plated slots: ±0.2 mm.
- "NPTH Design Guide" (updated 2026-12-04): "approximately ±0.08 mm" for mechanical non-plated holes. This is the value for standard boards.
- "HDI PCB Capabilities & FAQ" (updated 2026-12-10): ±0.05 mm for non-plated component holes. This page is for HDI boards only.

With ±0.08 mm, the ball height can change by ±0.05 mm. With ±0.05 mm (PCBWay), it can change by ±0.03 mm.
The hole of the ball alignment disc can be from 0.92 mm to 1.08 mm.

Shipping to Canada: JLCPCB and PCBWay use express carriers (2 to 4 business days). OSH Park uses FedEx or UPS (approximately 7 days) or free mail (2 to 4 weeks).
