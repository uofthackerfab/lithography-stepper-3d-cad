"""Positions along the three drive axes, in frame H (refer to hf.py). All values are in mm.

X and Y: the motor moves with the thimble. The motor and the two webs of the coupling have fixed positions on
         the slide. The hub of B5 goes from its web to the thimble: its length comes from the measured
         position of the thimble end (params.THIMBLE_OUT).
Z:       the thimble moves along x when Z changes (10 mm). The motor is on the top slide and does not move.
         The Z motor is behind the X motor: the two axes are only 38 mm apart.
"""
from . import hf
from . import params as Q

X_FACE = hf.X_SLIDE - Q.MOTOR_OUT                        # front face of the X motor
X_REAR = X_FACE - Q.MOTOR_LEN
Y_FACE = hf.Y_SLIDE + Q.MOTOR_OUT
X_WEB = X_FACE + Q.WEB_GAP                               # web of the thimble half
Y_WEB = Y_FACE - Q.WEB_GAP
WEB_A = {"x": hf.X_END - X_WEB, "y": Y_WEB - hf.Y_END}   # web of the thimble half to the thimble end
SHAFT_GAP = {a: Q.MOTOR_OUT - t - Q.SHAFT - 1.0 for a, t in zip("xy", Q.THIMBLE_OUT)}   # longest shaft to the thimble end

Z_END_TOP = hf.Z_END + hf.z_thimble(Q.Z_TRAVEL)          # thimble end with Z at 10: nearest to the stage
Z_END_LOW = hf.Z_END + hf.z_thimble(0.0)
DISC = X_REAR - 1.5 - Z_END_TOP                          # stage side of the disc, from the thimble end (negative)
PINS = DISC - Q.DISC_T / 2                               # plane of the three pins, from the thimble end
TUBE_LEN = hf.KNURL[0] + 2.0 + Q.COLLET - (DISC - Q.DISC_T)      # full length of the Z tube
CUP_MOUTH = X_REAR - 1.7                                 # open end of the cup
SLOT_END = Z_END_LOW + PINS - Q.PIN_D / 2 - 1.25         # closed end of the slots
# With Z at its low end, the disc is 1 mm from the hub of the cup. The shaft tip goes into the bore of the tube.
Z_FACE = Z_END_LOW + DISC - Q.DISC_T - 1.0 - Q.SHAFT_HUB_LEN - Q.HUB_START      # front face of the Z motor
CUP_WEB = Z_FACE + Q.HUB_START                           # motor side of the cup (its web)


def pins(z):
    """x of the pin plane for the Z position z (0 to 10)."""
    return hf.Z_END + hf.z_thimble(z) + PINS
