"""Dimensions of design B. All values are in mm.

Sources:
  [C] catalogue drawing of the stage maker (LD40-LM)
  [H] Hacker Fab CAD model "XYZ Stage", assembly FULL DESIGN (vendor/full_design.step)
  [F] factory CAD model of the stage: SELN LD40-LM, thin type, from 3Dfindit (vendor/seln_ld40_lm.stp, not in git)
  [M] motor data of the manufacturer (StepperOnline 17HS08-1004S)
  [S] this stepper (cad/params.py, cad/assembly.py)
  [E] estimate
"""
from cad import assembly as A
from cad import params as P
from cad.parts import chip_holder as old_holder

# --- Stage ---
TABLE = 40.0                 # table and body are 40 x 40 [C]
GRID = 16.0                  # table: 9 x M3 on a 16 mm grid, depth 6 [C]
BASE_HOLES = 32.0            # base: 4 holes for M3 countersunk screws on a 32 mm square [C]; 3.5 mm holes through a 6 mm flange [H];
                             # 3.5 mm holes with a flat step of 6.5 mm, 2.5 above the bottom face, for socket head screws [F]
STAGE_LOW = 65.0             # bottom face to table with Z at its low end [C]; Z travel is 10
TRAVEL = 6.5                 # X and Y travel is +/- 6.5 [C]
Z_TRAVEL = 10.0
STAGE_LOAD = 19.2            # N (2 kgf): load of the stage, at the centre of the table [C]. No limit is given for a tilt moment.
# End of the X thimble and of the Y thimble, measured from the face of its slide, along the micrometer:
# (X, Y). The sources do not agree:
#   [C] 23 from the table edge. A top-view photograph of the seller gives 22 to 24.
#   [F] 23.00 and 23.00.
#   [H] 25.95 and 25.94.
# Measure the real stage (README, section 5, checks 8 and 9) and put the two values here.
# Only B5 changes with these values: the motors and the mounts have fixed positions on the stage.
THIMBLE_OUT = (23.0, 23.0)
THIMBLE_OUT_RANGE = (21.0, 26.4)         # the design is checked for this range

# --- Heights in the stepper [S] ---
PIN_D = 2.0                              # steel dowel pins 2 x 8. The chip lies on three of them: no plastic below the chip
PIN_LEN = 8.0
RIM = old_holder.DEPTH                   # the rim of the chip frame is this much above the pins, same as part 07
FLOOR = 1.0                              # floor of the chip frame: its top is at the centre line of the pins, 1.0 below the chip.
                                         # The floor is a bridge in the print: it can sag 1.0 and not touch the chip.
SKIRT = 2.4                              # the chip frame goes this far down the sides of the table
CHIP_TOP = A.CHIP_TOP                    # 134.7: chip surface above the bench. The optics do not move.
FOCUS_Z = 7.0                            # Z position at focus, from the low end. 3 mm of travel stay above it.
TABLE_TOP = CHIP_TOP - P.CHIP_T - PIN_D                          # 132.2
RISER_TOP = TABLE_TOP - STAGE_LOW - FOCUS_Z                      # 60.2: top of the three pads of the riser
PAD_H = 0.6                              # height of the pads

# --- Motor 17HS08-1004S [M]: NEMA 17, 1.8 degrees, 1 A, 140 g ---
# Motors before this one: 17HM19-2004S (MOTOR_LEN 48, SHAFT 24, FLAT_LEN 15, PLATE_T 5, 370 g) and
# 17HM15-0904S (39, 22, 15, 5, 280 g). They fit too, but they put a larger load on the slides (README, section 1).
MOTOR = 42.3                 # body, square, maximum
MOTOR_LEN = 21.5             # maximum
MOTOR_HOLES = 31.0           # 4 x M3, thread depth 2.5 minimum
PILOT = 22.0                 # boss on the front face
BOSS_H = 2.0                 # height of the boss
SHAFT = 20.0                 # shaft length from the front face, +/- 1; diameter 5
FLAT_LEN = 16.5              # the flat is on the last 16.5 of the shaft. Nearer to the motor, the shaft is round.
MOTOR_MASS = 140.0           # g
MOTOR_STEP = "motor_17hs08_1004s.step"   # model of the manufacturer in vendor/, if the file is there. If not: a plain model.
PLATE_T = 6.0                # motor plate; M3 x 8 then enters the motor by 2. The thread is 2.5 deep: not a thinner plate.
PLATE_HOLE = 37.0            # hole in each motor plate: the coupling goes through it, and its web turns inside it
MOTOR_SCREW = 3.8            # holes for the M3 motor screws: the motor can move 0.4 in each direction
HEAD = 3.0                   # head of an M3 socket head screw

# --- Couplings [E]: two thin webs make a coupling that bends but does not twist ---
MOTOR_OUT = 47.95            # face of the slide to the front face of the motor, X and Y. The shaft is 21 at most:
                             # its tip is then 0.55 from a thimble end at 26.4.
WEB_GAP = 19.76              # motor face to the web of the thimble half. Nearer to the stage, the rim of the Y coupling
                             # touches the X L-stop at the end of the Y travel. The hub of B5 goes from this web to
                             # the knurl of the thimble: only the length of this hub changes with THIMBLE_OUT.
WEB_T = 0.6                  # web thickness: 3 layers of 0.2
LINK = 3.0                   # width of each of the 6 links of a web
RIM_IN = 14.0                # radius where the links join the rim
RIM_OUT = 16.6
LUG = 15.3                   # radius of the 3 x M2 screws that join the two halves
LUG_D = 5.6
SHAFT_HUB = 13.0             # hub on the motor shaft, diameter
SHAFT_HUB_LEN = 9.5
HUB_START = BOSS_H + 1.0     # 3.0: motor face to the web of the shaft half. The web is inside the plate hole.
THIMBLE_BORE = 13.4          # the knurl is 13.25 [H] or 13.0 [F]. The lock ring closes the fingers on the two sizes.
COLLET = 9.0                 # length of the collet fingers
COLLET_D = (16.6, 18.4)      # finger diameter 8 mm from the tip, and at the tip: the fingers get wider to the tip
ROOT_D = 16.2                # diameter below the fingers: the lock ring is loose there
RING_LEN = 6.0               # lock ring
RING_D = 21.6
SHAFT_BORE = 5.3             # the shaft is 5.0
FLAT = 1.87                  # bore flat, from the axis. The shaft flat is 2.0 from the axis.
SET_SCREW = 2.8              # an M3 set screw cuts its thread in this hole
M2_HOLE = 2.3
M2_NUT = 4.1                 # across flats; the nut is 4.0 x 1.6

# --- Z drive: the thimble moves 10 mm along its axis, the motor does not ---
TUBE_D = ROOT_D              # tube on the Z thimble. It goes above the X motor: 1.8 mm of clearance.
DISC_D = 25.0                # disc at the end of the tube, with three pins (dowel pins 2 x 8)
DISC_T = 6.0
PIN_TIP = 16.5               # radius of the pin tips
CUP_IN = 13.3                # cup on the Z motor shaft: the pins slide in its three slots
CUP_OUT = 16.3
SLOT = PIN_D + 0.1           # slot width

M25_HOLE = 2.9               # clearance for the M2.5 screws of the stage
M25_HEAD = 5.4               # countersink for an M2.5 countersunk screw (head 4.7 to 5.0)
