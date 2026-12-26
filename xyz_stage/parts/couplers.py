"""Parts B5 to B9. Couplings from the motor shafts to the micrometer thimbles.

Each part has its axis on z. The side that points to the motor is at z = 0: that side is on the print bed.

The web is a flat sheet, 0.6 mm thick, of six straight links. The links are a truss:
  - a torque pulls and pushes along the links: the web does not twist (no lost motion)
  - a tilt bends the thin links: the web is a soft hinge
Two webs in series make a coupling that takes an offset between the two axes with a small force.

X and Y: thimble half (B5) + shaft half (B6). Three M2 screws join them.
Z:       the thimble moves 10 mm along its axis. A tube on the thimble (B8) has three steel pins.
         The pins slide in three slots of a cup (B9) on the motor shaft. The cup has one web.
All:     a collet with a lock ring (B7) holds the part on the knurl of the thimble. It centres itself.
         No set screw touches the thimble.
         The end face of the thimble stops on a floor in the bore. The sources agree on the position of that
         end face. They do not agree on the cap behind it (8.0 x 3.25 [H], 9.0 x 4.0 [F]): the bore is
         13.4 down to the floor, thus the size of the cap is not important.
"""
import math

from build123d import Box, Pos, Rot

from cad.shapes import box, cone, cyl, hexagon

from .. import hf
from .. import layout as L
from .. import params as Q

HUB_A = 8.6                                     # outer radius of the hub on the thimble, at the web
HUB_B = Q.SHAFT_HUB / 2
GRIP = hf.KNURL[0] + 2.0 + Q.COLLET             # 14.75: the finger tips are this far from the thimble end
RING_A = 2.6                                    # thickness of the rim of the thimble half
RIM_B = Q.WEB_GAP - Q.HUB_START                 # 16.76: rim of the shaft half; it ends on the thimble half
LUG_START = 4.0                                 # the lugs of the shaft half start here: they are outside the motor plate
M2_GRIP = 9.2                                   # an M2 x 12 screw: 9.2 in the shaft half, 2.8 in the rim and the nut
NUT_POCKET = 1.4
LUGS = (30, 150, 270)                           # degrees
PIN_ANGLES = (30, 150, 270)
SET_Z = 5.5                                     # height of the set screw: 2.5 above the motor plate
ROUND = 2.0                                     # the bore is round up to here: the shaft has no flat near the motor
RING_PUSH = 1.1                                 # push the ring this far after it touches: the fingers close 0.12 on the radius
PIN_IN = Q.PIN_TIP - Q.PIN_LEN                  # 8.5: inner end of a pin
TIP_BORE = 6.0                                  # for the tip of the motor shaft (5.0)
TIP_IN = Q.SHAFT + 1.0 - Q.WEB_GAP + 0.5        # 1.74: the longest shaft goes 1.24 into the thimble half
FLOOR = 1.0                                     # smallest thickness of the floor between the shaft tip and the thimble
VENT = 2.0                                      # hole in the floor of the Z tube
GAUGE = Q.HUB_START - Q.BOSS_H                  # 1.0: distance from the boss of the motor to the hub
Z_SLIT = 11.0                                   # slits of the Z tube


def _tube(r_in, r_out, z0, z1):
    return cyl("z", 2 * r_out, z0, z1) - cyl("z", 2 * r_in, z0, z1)


def _link(p0, p1, more=1.0):
    """One link of the web, from p0 to p1. It goes `more` mm into the hub and into the rim."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, Q.WEB_T / 2)
    return Pos(*mid) * Rot(0, 0, math.degrees(math.atan2(dy, dx))) * Box(math.hypot(dx, dy) + 2 * more, Q.LINK, Q.WEB_T)


def web(r_hub, r_rim):
    """Six links: from three points on the hub (0, 120, 240 degrees) to three points on the rim (60, 180, 300)."""
    out = None
    for i in range(3):
        a = math.radians(120 * i)
        p0 = (r_hub * math.cos(a), r_hub * math.sin(a))
        for side in (-1, 1):
            b = a + side * math.radians(60)
            link = _link(p0, (r_rim * math.cos(b), r_rim * math.sin(b)))
            out = link if out is None else out + link
    return out


def web_stiffness(r_hub, r_rim, e=2000.0):
    """Estimate, in N m / rad: (twist, tilt) of one web. e = modulus of PETG in MPa."""
    length = math.sqrt(r_hub ** 2 + r_rim ** 2 - r_hub * r_rim)
    arm = r_hub * r_rim * math.sin(math.radians(60)) / length          # link axis to the centre
    twist = 6 * (e * Q.LINK * Q.WEB_T / length) * arm ** 2
    inertia = Q.LINK * Q.WEB_T ** 3 / 12
    tilt = 3 * (12 * e * inertia / length ** 3 * r_hub ** 2 + 4 * e * inertia / length)   # 3 of the 6 links do the work
    return twist / 1000, tilt / 1000


def _collet(z0, z1, reverse=False):
    """Tube with a collet at its top end (z1). No bore: the caller cuts it.

    Below the fingers the diameter is ROOT_D: the lock ring is loose there. The fingers get wider
    to the tip. Push the ring to the tip: it closes the fingers on the knurl.

    reverse (Z tube): the fingers get wider from the tip to the root. The ring comes from the tip side:
    it waits on the thimble. Pull it to the root: it closes the fingers. Thus the ring does not go across the X motor.
    """
    flare, tip = Q.COLLET_D
    if reverse:
        part = cyl("z", Q.ROOT_D, z0, z1 - 9.1) + cone("z", Q.ROOT_D, tip, z1 - 9.1, z1 - 8.0)
        return part + cone("z", tip, flare, z1 - 8.0, z1)
    part = cyl("z", Q.ROOT_D, z0, z1 - 8.5) + cone("z", Q.ROOT_D, flare, z1 - 8.5, z1 - 8.0)
    return part + cone("z", flare, tip, z1 - 8.0, z1)


def _slits(z1, length=Q.COLLET):
    out = None
    for i in range(6):
        s = Rot(0, 0, 60 * i + 15) * box(0, 12, -0.4, 0.4, z1 - length, z1 + 0.1)
        out = s if out is None else out + s
    return out


def _shaft_hub():
    """Hub for the 5 mm shaft. The flat is at +y. An M3 x 6 set screw goes on the flat."""
    r, h = HUB_B, Q.SHAFT_HUB_LEN
    part = cyl("z", Q.SHAFT_HUB, 0, h)
    part -= cyl("z", Q.SHAFT_BORE, 0, h) - box(-r, r, Q.FLAT, r, ROUND, h)
    return part - cyl("y", Q.SET_SCREW, Q.FLAT - 0.5, r + 0.1, 0, SET_Z)


def _lug_xy():
    return [(Q.LUG * math.cos(math.radians(a)), Q.LUG * math.sin(math.radians(a))) for a in LUGS]


def hub_a_len(axis="x"):
    """Length of the hub of B5, from its web to the finger tips. axis: "x" or "y"."""
    return L.WEB_A[axis] + GRIP


def same_thimble_half():
    """True if one B5 file is correct for X and for Y."""
    return abs(L.WEB_A["x"] - L.WEB_A["y"]) < 0.005


def thimble_half(axis="x"):
    """B5. Web, thin rim with three nut pockets, hub with a collet. The hub points to the stage.

    The hub is as long as the distance from the web to the knurl of the thimble (params.THIMBLE_OUT).
    """
    n = hub_a_len(axis)
    part = web(HUB_A, Q.RIM_IN) + _tube(Q.RIM_IN, Q.RIM_OUT, 0, RING_A)
    for x, y in _lug_xy():
        part += cyl("z", Q.LUG_D, 0, RING_A, x, y)
    part += cyl("z", 2 * HUB_A, 0, RING_A) + _collet(0, n)
    end = L.WEB_A[axis]                                               # the end face of the thimble stops here, on the floor
    part -= cyl("z", Q.THIMBLE_BORE, end, n) + _slits(n)
    # Below the floor: a bore for the shaft tip. If the thimble end is too near for a floor, the bore goes
    # through and the thimble stops on the ring around it.
    part -= cyl("z", TIP_BORE, 0, TIP_IN if end - TIP_IN >= FLOOR else end)
    for x, y in _lug_xy():
        part -= cyl("z", Q.M2_HOLE, 0, RING_A, x, y)
        part -= hexagon("z", RING_A - NUT_POCKET, RING_A, x, y, af=Q.M2_NUT)
    return part


def shaft_half():
    """B6. Web, hub for the shaft, rim. The rim ends on the rim of the thimble half."""
    part = web(HUB_B, Q.RIM_IN) + _tube(Q.RIM_IN, Q.RIM_OUT, 0, RIM_B)
    for x, y in _lug_xy():
        part += cyl("z", Q.LUG_D, LUG_START, RIM_B, x, y)
    part += _shaft_hub()
    for x, y in _lug_xy():
        part -= cyl("z", Q.M2_HOLE, LUG_START, RIM_B, x, y)
        part -= cyl("z", 4.2, LUG_START, RIM_B - M2_GRIP, x, y)       # head of the M2 x 12 screw
    return part - cyl("y", 4.5, Q.RIM_IN - 1, Q.RIM_OUT + 1, 0, SET_Z)    # hex key to the set screw


def lock_ring():
    """B7. The bore is a cone. The small end (z = 0) points away from the finger tips."""
    flare, tip = Q.COLLET_D
    slope = (tip - flare) / 8.0
    small = flare + 0.02                            # the ring touches the fingers when its small end is 8 from the tips
    part = cyl("z", Q.RING_D, 0, Q.RING_LEN) - cone("z", small, small + slope * Q.RING_LEN, 0, Q.RING_LEN)
    # Mark: the outer edge of the small end has a chamfer. This end goes on the collet first.
    return part - (cyl("z", Q.RING_D + 1, 0, 1.0) - cone("z", Q.RING_D - 2.0, Q.RING_D, 0, 1.0))


def ring_start(n):
    """z of the small end of a tight lock ring, on a collet that ends at z = n."""
    return n - 8.0 + RING_PUSH


def lock_ring_z():
    """B7 on the Z tube: the small end points to the finger tips. The ring is from z = -RING_LEN to z = 0."""
    return Rot(180, 0, 0) * lock_ring()


def ring_start_z(n):
    """z of the small end of a tight lock ring on the Z tube, which ends at z = n."""
    return n - 0.1 - RING_PUSH


def z_tube():
    """B8. Disc with three pin holes at the bed, then the tube, then the collet for the Z thimble."""
    n = L.TUBE_LEN
    end = Q.DISC_T - L.DISC                       # the thimble end is here, from the bed (41.3)
    knurl = end + hf.KNURL[0]
    part = cyl("z", Q.DISC_D, 0, Q.DISC_T) + cyl("z", Q.TUBE_D, Q.DISC_T, knurl)
    part += _collet(knurl, n, reverse=True)
    # The end face of the thimble stops on a floor at `end`. Below the floor the bore closes with a 45 degree
    # cone: it prints without support. The shaft tip goes into the 10 mm bore at the disc.
    # The slits are longer than the cone of the collet: the thin wall below it is the hinge.
    part -= cyl("z", 10.0, 0, end - FLOOR - 4.0) + cone("z", 10.0, VENT, end - FLOOR - 4.0, end - FLOOR)
    part -= cyl("z", VENT, end - FLOOR, end)
    part -= cyl("z", Q.THIMBLE_BORE, end, n) + _slits(n, Z_SLIT)
    for a in PIN_ANGLES:
        part -= Rot(0, 0, a) * cyl("x", Q.PIN_D - 0.05, PIN_IN - 0.1, Q.DISC_D / 2 + 0.1, 0, Q.DISC_T / 2)
    return part


def z_pins():
    """The three dowel pins of the Z tube (steel, not printed)."""
    out = None
    for a in PIN_ANGLES:
        pin = Rot(0, 0, a) * cyl("x", Q.PIN_D, PIN_IN, Q.PIN_TIP, 0, Q.DISC_T / 2)
        out = pin if out is None else out + pin
    return out


def z_cup():
    """B9. Web and hub for the shaft, then a sleeve with three slots. The slots are open at the top."""
    n = L.CUP_MOUTH - L.CUP_WEB
    slot = L.SLOT_END - L.CUP_WEB
    part = web(HUB_B, Q.CUP_IN) + _tube(Q.CUP_IN, Q.CUP_OUT, 0, n) + _shaft_hub()
    for a in PIN_ANGLES:
        part -= Rot(0, 0, a) * box(Q.CUP_IN - 1, Q.CUP_OUT + 1, -Q.SLOT / 2, Q.SLOT / 2, slot, n + 0.1)
    return part - cyl("y", 4.5, Q.CUP_IN - 1, Q.CUP_OUT + 1, 0, SET_Z)


def gauge():
    """B10. Fork, 1 mm thick. It sets the distance from the round boss of the Z motor to the hub of the cup."""
    return box(-8, 8, -8, 14, 0, GAUGE) - cyl("z", 5.6, 0, GAUGE) - box(-2.8, 2.8, -8, 0, 0, GAUGE)
