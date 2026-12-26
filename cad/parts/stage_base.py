"""Part 8. Stage base: flat plate on the table that locates the micro-manipulator stand.

The stand is demoStandV1.stl from the koalazak fork (101 x 100 mm foot, no holes).
It sits in the rim. The flange bolts to the front face of the base bar below the uprights.
With the stand in the rim, the centre of the end effector is on the optical axis.
Finish, version 2 (refer to cad/finish.py): round corners on the rim, and a fillet where the flange joins
the plate. The face on the base bar and the inner faces of the rim do not change.
"""
from .. import params as P
from ..finish import finish, seats
from ..shapes import box, slot

PRINT_ROT = (0, 0, 0)
T = 3.0
RIM = 3.0
FIT = 0.4                   # clearance around the stand foot
# Stand foot, measured from the end effector centre [V], from the STL files.
X0, X1 = -97.85, 3.15
Y0, Y1 = -97.5, 2.5
SLOTS = (-80, -15)          # M5 screws into the base bar


def build():
    x0, x1, y0, y1 = X0 - FIT, X1 + FIT, Y0 - FIT, Y1 + FIT
    yf = P.AXIS_TO_FRAME
    part = box(x0 - RIM, x1 + RIM, y0 - RIM, yf, 0, T)
    part += box(x0 - RIM, x1 + RIM, y0 - RIM, y1 + RIM, T, T + RIM) - box(x0, x1, y0, y1, T, T + RIM)
    part += box(x0 - RIM, x1 + RIM, yf - P.FLANGE, yf, 0, P.BAR)
    for x in SLOTS:
        part -= slot("y", "x", P.M5_HOLE, P.M5_TRAVEL, yf - P.FLANGE, yf, x, P.BAR / 2)
    keep = [(-999, 999, yf - 0.05, yf + 0.05, -9, 99),                 # the face on the base bar
            (x0, x1, y0, y1, T, T + RIM)] + seats(hardware())          # the space of the stand foot, the screw heads
    fillets = [(x0 - RIM, x1 + RIM, yf - P.FLANGE - 0.1, yf - P.FLANGE + 0.1, T - 0.1, T + 0.1)]      # flange to plate
    # A round at the ends of the flange continues along the fillet and then along the side of the 3 mm plate.
    sharp = [(-999, 999, yf - P.FLANGE, yf - P.FLANGE, T, P.BAR)]
    return finish(part, "z", keep, fillets, sharp=sharp)


def hardware():
    """Screws on the part (not printed): [(name, solid)]."""
    d, h = P.M5_SCREW_HEAD
    y = P.AXIS_TO_FRAME - P.FLANGE
    return [("head of an M5 screw", slot("y", "x", d, P.M5_TRAVEL, y - h, y, x, P.BAR / 2)) for x in SLOTS]
