"""The model of the stage LD40-LM, from the Hacker Fab file. Reference geometry, read only.

Design B uses only the stage of that file. The printed parts of Hacker Fab are not used.

File: xyz_stage/vendor/full_design.step (not in git). To get it again:
  1. Open the public Onshape document "XYZ Stage" of Hacker Fab (free account):
     https://cad.onshape.com/documents/063eef6ab069a37e76b64c19/w/360bb32d9a47955784cca530/e/fcf33b779ad27577b4ad1dc7
  2. Right-click the tab FULL DESIGN. Select Export, format STEP. Save it as vendor/full_design.step.

Frame H is the frame of that file. The X and Z micrometers point to -x. The Y micrometer points to +y.

The stage has four groups. Each group moves as one body:
  ground      bottom slide, X micrometer holder
  x           middle slide and all that moves with X: X L-stop, Y micrometer holder
  y           top slide and all that moves with X and Y: Z stage frame, Y L-stop, Y and Z micrometers
  platform    the table and the plate below it; it moves with X, Y and Z
The X micrometer is special: its holder is on the ground, but its thimble moves in x with the X slide.
The Z micrometer is special too: its holder moves with the top slide, and its thimble moves along x
when Z changes. The file shows the table at Z = 8.8 of 10.

Stock state: in the file, printed plates of Hacker Fab are below the X and Y micrometer holders and
below the X and Y L-stops. Thus these parts are 3.8 to 4.5 mm away from their slides. Design B has no
plates there. STOCK moves each part back to its slide. Check: the catalogue drawing gives 18 mm for the
width of the Y micrometer assembly. The file gives 21.8 with the plate and 18.0 without it.
"""
from functools import lru_cache
from pathlib import Path

from build123d import Compound, Pos, Rot, import_step

from . import params as Q

STEP = Path(__file__).resolve().parent / "vendor" / "full_design.step"

# name: (index in the file, group). "8.0" is solid 0 of child 8.
INDEX = {
    "X micrometer holder": ("3.2", "ground"), "X holder screw 1": ("3.0", "ground"), "X holder screw 2": ("3.3", "ground"),
    "X micrometer": ("3.1", "x thimble"), "X L-stop": ("6", "x"),
    "Y micrometer holder": ("2.3", "x"), "Y holder screw 1": ("2.1", "x"), "Y holder screw 2": ("2.2", "x"),
    "Y micrometer": ("2.0", "y"), "Y L-stop": ("4", "y"), "Z micrometer": ("1", "y"),
}
# Move of each part from its place in the file to its place on a stock stage (flat on its slide).
STOCK = {
    "X micrometer holder": (0, -4.0, 0), "X holder screw 1": (0, -4.0, 0), "X holder screw 2": (0, -4.0, 0),
    "X micrometer": (0, -4.0, 0), "X L-stop": (0, -4.05, 0),
    "Y micrometer holder": (-3.8, 0, 0), "Y holder screw 1": (-3.8, 0, 0), "Y holder screw 2": (-3.8, 0, 0),
    "Y micrometer": (-3.8, 0, 0), "Y L-stop": (-4.5, 0, 0),
}
# Micrometer axes on a stock stage, and the thimble ends [H].
X_AXIS = (38.10 - 4.0, -6.61)       # (y, z)
Y_AXIS = (33.275 - 3.8, 5.545)      # (x, z)
Z_AXIS = (15.365, 24.445)           # (y, z)
X_SLIDE, Y_SLIDE = -22.02, 23.82    # -x face of the middle slide and of the top slide; +y face of the top slide
X_DRAWN, Y_DRAWN = -47.97, 49.76    # thimble ends as drawn in the file: 25.95 and 25.94 from these faces
X_END, Y_END = X_SLIDE - Q.THIMBLE_OUT[0], Y_SLIDE + Q.THIMBLE_OUT[1]      # thimble ends of the real stage
Z_END = -58.89
Z_RATIO = 1.0               # thimble travel for 1 mm of Z. Catalogue: 45.5 out at Z = 0; file: 36.9 at Z = 8.8 -> 0.98
Z_DRAWN = 8.78              # Z position of the table in the file: table 73.78 above the bottom face, low end 65
KNURL = (3.75, 16.75)       # the 13.25 mm knurled part of a thimble, measured from the thimble end.
                            # Factory model [F]: 13.0 mm, from 4.94 to 17.0. The collets hold from 5.75 to 14.75.
CAP = 3.25                  # the end cap (8.0 mm) is this long. Then a flat face, 8.0 to 12.25, and a chamfer.
                            # Factory model [F]: 9.0 mm, 4.0 long with a round end. No part uses this value:
                            # the collets stop on the end face of the thimble.
HF_PRINTED = {"x mount": "8.0", "y mount": "8.2", "z mount": "8.8", "xy coupler": "0", "z coupler": "8.7",
              "z sleeve": "8.5"}
VOLUME = {"x mount": 7091, "y mount": 14605, "z mount": 22208}       # to make sure the file is the same one


def _centre(solid):
    b = solid.bounding_box()
    return (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2


def _overlap(a, b):
    p, q = a.bounding_box(), b.bounding_box()
    if (p.min.X > q.max.X or q.min.X > p.max.X or p.min.Y > q.max.Y or q.min.Y > p.max.Y
            or p.min.Z > q.max.Z or q.min.Z > p.max.Z):
        return 0.0
    common = a & b
    return common.volume if common else 0.0


def _biggest(shape):
    return max(shape.solids(), key=lambda s: s.volume)


@lru_cache(maxsize=1)
def load():
    """Return (items, printed, info). Coordinates: frame H, as drawn in the file."""
    if not STEP.exists():
        raise FileNotFoundError(f"{STEP} is missing. Refer to the top of xyz_stage/hf.py.")
    kids = list(import_step(str(STEP)).children)

    def pick(index):
        i, _, j = index.partition(".")
        return kids[int(i)].solids()[int(j)] if j else kids[int(i)]

    items = {name: (group, pick(index).solids()) for name, (index, group) in INDEX.items()}
    zm = items["Z micrometer"][1]
    thimble = [b for b in zm if b.bounding_box().min.X < -50]
    if len(thimble) != 1:
        raise ValueError(f"Z micrometer: {len(thimble)} thimble bodies, expected 1")
    items["Z micrometer"] = ("y", [b for b in zm if b.bounding_box().min.X >= -50])
    items["Z micrometer thimble"] = ("z thimble", thimble)
    stage = kids[7]
    screws = [k for k in stage.children if len(k.solids()) == 1]
    z_stage, xy = [k for k in stage.children if len(k.solids()) > 1]
    if len(z_stage.solids()) != 36:
        z_stage, xy = xy, z_stage
    frame, platform = sorted(z_stage.children, key=lambda k: k.bounding_box().max.Z)
    bottom, middle, top = sorted(xy.children, key=lambda k: k.bounding_box().max.Z)
    items["stage bottom slide"] = ("ground", bottom.solids())
    items["stage middle slide"] = ("x", middle.solids())
    items["stage top slide"] = ("y", top.solids() + [s for k in screws for s in k.solids()])
    items["Z stage frame"] = ("y", frame.solids())
    items["Z stage table"] = ("platform", platform.solids())

    printed = {name: pick(index) for name, index in HF_PRINTED.items()}
    for name, vol in VOLUME.items():
        if abs(printed[name].volume - vol) > 5:
            raise ValueError(f"{STEP.name}: '{name}' has volume {printed[name].volume:.0f}, not {vol}. Wrong file?")

    # Stock screws of the top slide that Hacker Fab puts through its mounts: the four screws at the rail
    # ends and two of the three screws of the Z stage base. They get their own item. Design B does not
    # touch them: these screws set the fit of the slides.
    through = []
    for name in ("stage top slide", "stage middle slide", "stage bottom slide"):
        group, solids = items[name]
        keep = []
        for s in solids:
            hit = s.volume < 100 and any(_overlap(s, printed[m]) > 1 for m in VOLUME)
            (through if hit else keep).append(s)
        if len(keep) != len(solids) and group != "y":
            raise ValueError(f"{name}: a screw goes through a mount; expected this on the top slide only")
        items[name] = (group, keep)
    items["top slide end and base screws"] = ("y", through)

    cb, cm, ct = _centre(_biggest(bottom)), _centre(_biggest(middle)), _centre(_biggest(platform))
    z0 = bottom.bounding_box().min.Z
    info = {
        "centre": cb,                                              # stage axis = centre of the bottom slide
        "bottom": z0,                                              # bottom face of the stage
        "table": platform.bounding_box().max.Z - z0,               # table height as drawn (73.8)
        # Shift of each group that puts the slides at the middle of the travel. The middle slide moves
        # only in x, thus its y does not change.
        "shift": {"ground": (0, 0, 0), "x": (cb[0] - cm[0], 0, 0),
                  "y": (cb[0] - cm[0], cb[1] - ct[1], 0)},
    }
    info["shift"]["platform"] = info["shift"]["y"]
    if abs(info["table"] - Q.STAGE_LOW - Z_DRAWN) > 0.01:
        raise ValueError(f"{STEP.name}: the table is {info['table']:.2f} above the bottom face. Wrong file?")
    return items, printed, info


def to_stepper():
    """Frame H to the frame of the stepper: the stage axis on the optical axis, the stage on the riser.

    The stage is turned 180 degrees. The X and Z motors then point to the right (+x) and the Y motor
    points to the front (-y). Those are the free sides of the frame.
    """
    _, _, info = load()
    cx, cy = info["centre"]
    return Pos(0, 0, Q.RISER_TOP - info["bottom"]) * Rot(0, 0, 180) * Pos(-cx, -cy, 0)


def group_move(group, dx=0.0, dy=0.0, z=Q.FOCUS_Z):
    """Move of a group in frame H.

    dx, dy = position of the X and Y slides from the middle of the travel (-6.5 to 6.5), in frame H.
    z = position of the Z stage from its low end (0 to 10).
    """
    _, _, info = load()
    if group == "x thimble":
        return Pos(info["shift"]["x"][0] + dx, 0, 0)
    if group == "z thimble":
        sx, sy, _ = info["shift"]["y"]
        return Pos(sx + dx + z_thimble(z), sy + dy, 0)
    sx, sy, sz = info["shift"][group]
    if group in ("x", "y", "platform"):
        sx += dx
    if group in ("y", "platform"):
        sy += dy
    if group == "platform":
        sz = Q.STAGE_LOW + z - info["table"]
    return Pos(sx, sy, sz)


def z_thimble(z):
    """Move of the Z thimble along x from its place in the file, for the Z position z (0 to 10)."""
    return -(Z_DRAWN - z) * Z_RATIO


def stock(name):
    """Move of a part from its place in the file to its place on the real stage.

    The X and Y micrometers also move along their axes, to the measured position of the thimble end.
    The spindle then goes into the pin of the stop: the pin of the real stage is not as in the file.
    """
    x, y, z = STOCK.get(name, (0, 0, 0))
    if name == "X micrometer":
        x += X_END - X_DRAWN
    if name == "Y micrometer":
        y += Y_END - Y_DRAWN
    return Pos(x, y, z)


def reference(dx=0.0, dy=0.0, z=Q.FOCUS_Z):
    """Return [(name, group, solid)] of the stage in the stepper frame."""
    items, _, _ = load()
    T = to_stepper()
    out = []
    for name, (group, solids) in items.items():
        move = T * group_move(group, dx, dy, z) * stock(name)
        out.append((name, group, Compound(children=[move * s for s in solids])))
    return out
