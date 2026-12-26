"""Finish of printed parts: round corners, fillets and chamfers. Design B (xyz_stage) uses this file too.

Run from the repository root:  uv run python -m cad.finish

A part file calls finish(part, up, keep, fillets). "Up" is the direction that points away from the bed
in the print. "keep" is a list of boxes in which no edge changes: the faces that touch another part, and
the seats of screw heads and nuts. Holes, slots and pockets do not change.

  round    An outer corner along "up", between two flat faces at 90 degrees. The print has no overhang there.
  fillet   An inner corner along "up", or an inner corner between a wall and a flat face that points up.
           A print breaks first at a sharp inner corner. A fillet adds material: the part gives a box
           ("fillets") around each inner corner that gets one. All other inner corners do not change.
  chamfer  The outer rim of each flat face that points up in the print, and the outer rim of the face on the bed.
           A chamfer is 45 degrees: no overhang. On the bed it removes the lip of the first layer.

A rim is "outer" if a line from it, away from the part, does not touch the part again. Thus the rims of
holes, pockets and slots do not change.
The kernel cuts edges that join with no corner between them as one item. Such a run of edges is cut only
if each of its edges can be cut. Thus a rim that goes into a keep box has no chamfer on its full length.

Versions of the stepper parts: version 1 is the first printed set (stl/v1). Version 2 (stl/v2) has the
finish, and the changes that the part files give. In a `v1()` block each part file builds version 1.
In a `raw()` block each part file builds its shape without the finish.
"""
import sys
from contextlib import contextmanager

from build123d import Axis, GeomType, Vector

EPS = 0.02
ROUND = 2.0                  # outer corners
FILLET = 1.5                 # inner corners
RIM = 0.6                    # chamfer of the rims that point up in the print
BED = 0.5                    # chamfer of the rim on the bed
MIN_LEN = 2.5                # shorter edges do not change
CLEAR = 0.3                  # a round or a chamfer is at least this far from each face that touches another part
ADDED = 1.0                  # a fillet is at least this far from each other part
ENABLED = True
VERSION = 2                  # refer to version()
_DONE = {}


def version():
    """Version of the stepper parts that the part files build: 2, or 1 in a `v1()` block."""
    return VERSION


@contextmanager
def v1():
    """In this block the part files build version 1: the first printed set, with no finish."""
    global VERSION
    VERSION = 1
    try:
        with raw():
            yield
    finally:
        VERSION = 2


@contextmanager
def raw():
    """In this block the parts are built without their finish."""
    global ENABLED
    ENABLED = False
    try:
        yield
    finally:
        ENABLED = True


def _unit(up):
    """up: "x", "y", "z", or "-x", "-y", "-z" if the bed is at the high end of the axis."""
    sign = -1.0 if up.startswith("-") else 1.0
    return Vector(*[sign if a == up[-1] else 0.0 for a in "xyz"])


def _key(edge):
    p = edge.position_at(0.5)
    return round(p.X, 2), round(p.Y, 2), round(p.Z, 2)


def _in(p, boxes, margin=0.0):
    return any(b[0] - margin <= p.X <= b[1] + margin and b[2] - margin <= p.Y <= b[3] + margin
               and b[4] - margin <= p.Z <= b[5] + margin for b in boxes)


def _kept(edge, boxes, margin):
    return any(_in(edge.position_at(t), boxes, margin) for t in (0.0, 0.25, 0.5, 0.75, 1.0))


def _adjacent(part):
    adj = {}
    for f in part.faces():
        for e in f.edges():
            adj.setdefault(e, []).append(f)
    return adj


def _width(face, across):
    d = [v.center().dot(across) for v in face.vertices()]
    return max(d) - min(d)


def _corners(part):
    """Straight edges between two flat faces at 90 degrees: (edge, faces, point, normal 1, normal 2, convex)."""
    solid = part.solids()[0]
    for e, faces in _adjacent(part).items():
        if e.geom_type != GeomType.LINE or e.length < MIN_LEN or len(faces) != 2:
            continue
        if any(f.geom_type != GeomType.PLANE for f in faces):
            continue
        p = e.position_at(0.5)
        n1, n2 = (f.normal_at(p) for f in faces)
        if abs(n1.dot(n2)) < 1e-6:
            yield e, faces, p, n1, n2, not solid.is_inside(p + (n1 - n2) * EPS)


def _outer(part, up, keep, radius):
    """Outer corners along `up` that are not near a keep box: [(edge, radius)].

    The radius is smaller at the end of a thin wall. A wall that is too thin does not change.
    """
    u, out = _unit(up), []
    for e, faces, p, n1, n2, convex in _corners(part):
        if not convex or abs(abs(e.tangent_at(0.5).dot(u)) - 1) > 1e-6 or _kept(e, keep, radius + CLEAR):
            continue
        w = min(_width(f, u.cross(f.normal_at(p))) for f in faces)
        r = radius if w >= 2 * radius + 1 else radius / 2 if w >= radius + 1 else 0
        if r:
            out.append((e, r))
    return _whole_runs(part, out, lambda edge: _kept(edge, keep, radius + CLEAR))


def _inner(part, up, fillets, radius):
    """Inner corners with their centre in a fillet box: along `up`, or between a wall and a face that points up."""
    u, out = _unit(up), []
    for e, faces, p, n1, n2, convex in _corners(part):
        if convex or not _in(p, fillets):
            continue
        along = abs(e.tangent_at(0.5).dot(u))
        if along > 1 - 1e-6 or (along < 1e-6 and max(n1.dot(u), n2.dot(u)) > 1 - 1e-6):
            out.append((e, radius))
    return out


def _ends(part):
    """Edges that meet at each corner point of the part: {point: [(edge, 0.0 or 1.0)]}."""
    ends = {}
    for e in part.edges():
        for t in (0.0, 1.0):
            p = e.position_at(t)
            ends.setdefault((round(p.X, 3), round(p.Y, 3), round(p.Z, 3)), []).append((e, t))
    return ends


def _whole_runs(part, found, bad=None):
    """Remove each edge that is in a run with an edge that must not change.

    A run: edges that join with no corner between them. The kernel cuts a run as one item: a cut on one
    edge continues on the next. Thus a run is cut only if each of its edges can be cut.
    bad: a test for an edge that must not change. If it is not given, each edge that is not in `found` is bad.
    """
    link = {}
    for group in _ends(part).values():
        for i, (a, ta) in enumerate(group):
            for b, tb in group[i + 1:]:
                if a != b and abs(a.tangent_at(ta).dot(b.tangent_at(tb))) > 0.9999:
                    link.setdefault(a, []).append(b)
                    link.setdefault(b, []).append(a)
    good, out = {e for e, _ in found}, []
    for e, size in found:
        run, todo = {e}, [e]
        while todo:
            for n in link.get(todo.pop(), ()):
                if n not in run:
                    run.add(n)
                    todo.append(n)
        if (run <= good) if bad is None else not any(bad(n) for n in run):
            out.append((e, size))
    return out


def _free(part, origin, direction):
    """True if a line from `origin` along `direction` does not touch the part."""
    for point, _ in part.find_intersection_points(Axis(origin, direction)):
        if (point - origin).dot(direction) > 0.05:
            return False
    return True


def _rims(part, up, keep, size, bed):
    """Outer rims of the flat faces that point up (bed = False) or of the face on the bed (bed = True)."""
    u, solid, out = _unit(up), part.solids()[0], []
    low = min(v.center().dot(u) for v in part.vertices())
    for e, faces in _adjacent(part).items():
        if len(faces) != 2 or e.geom_type not in (GeomType.LINE, GeomType.CIRCLE) or e.length < size:
            continue
        p = e.position_at(0.5)
        flat = [f for f in faces if f.geom_type == GeomType.PLANE and abs(abs(f.normal_at(p).dot(u)) - 1) < 1e-6]
        if len(flat) != 1:
            continue
        side = faces[1] if faces[0] is flat[0] else faces[0]
        if side.geom_type not in (GeomType.PLANE, GeomType.CYLINDER):
            continue
        ns, points_up = side.normal_at(p), flat[0].normal_at(p).dot(u) > 0
        if abs(ns.dot(u)) > 1e-6 or _kept(e, keep, size + CLEAR):
            continue
        on_bed = not points_up and abs(p.dot(u) - low) < 1e-6
        if (bed and not on_bed) or (not bed and not points_up):
            continue
        s = 1.0 if points_up else -1.0
        if solid.is_inside(p + ns * EPS - u * (s * EPS)):                       # an inner edge
            continue
        spots = [e.position_at(t) for t in (0.25, 0.5, 0.75)]
        if all(_free(part, q + side.normal_at(q) * 0.02 - u * (s * size / 2), side.normal_at(q)) for q in spots):
            out.append((e, size))
    return _whole_runs(part, out)


def _try(part, cut, edges):
    try:
        new = cut(part, edges)
    except Exception:                                        # the kernel cannot make this set of edges
        return None
    return new if new.is_valid and len(new.solids()) == 1 else None


def _apply(part, select, cut, report):
    """Cut all edges that `select` gives. If the kernel cannot make them together, cut them in smaller sets."""
    def some(part, keys):
        edges = [e for e, _ in select(part) if _key(e) in keys]
        if not edges:
            return part
        new = _try(part, cut, edges)
        if new is not None:
            report["done"] += len(edges)
            return new
        if len(edges) == 1:
            report["failed"].append(_key(edges[0]))
            return part
        keys = sorted(_key(e) for e in edges)
        return some(some(part, set(keys[:len(keys) // 2])), set(keys[len(keys) // 2:]))

    return some(part, {_key(e) for e, _ in select(part)})


def finish(part, up="z", keep=(), fillets=(), report=None, sharp=()):
    """Return the part with its finish. keep, fillets, sharp: boxes (x0, x1, y0, y1, z0, z1) in the frame of the part.

    sharp: outer corners in these boxes get no round. Their rims can get a chamfer.
    """
    report = report if report is not None else {}
    for name in ("fillet", "round", "rim", "bed"):
        report[name] = {"done": 0, "failed": []}
    if not ENABLED:
        return part
    # The assembly builds each part many times: keep the result. The key identifies the shape before the finish.
    key = (round(part.volume, 4), len(part.faces()), tuple(round(v, 4) for v in _box(part)), up, tuple(keep), tuple(fillets),
           tuple(sharp))
    if key in _DONE:
        result, counts = _DONE[key]
        report.update(counts)
        return result

    def sized(select, size):
        return lambda p: [(e, r) for e, r in select(p) if r == size]

    def fillet(size):
        return lambda p, edges: p.fillet(size, edges)

    def chamfer(size):
        return lambda p, edges: p.chamfer(size, None, edges)

    for name, select, cut in (
            ("fillet", lambda p: _inner(p, up, fillets, FILLET), fillet),
            ("round", lambda p: _outer(p, up, list(keep) + list(sharp), ROUND), fillet),
            ("rim", lambda p: _rims(p, up, keep, RIM, False), chamfer),
            ("bed", lambda p: _rims(p, up, keep, BED, True), chamfer)):
        for size in sorted({r for _, r in select(part)}, reverse=True):
            part = _apply(part, sized(select, size), cut(size), report[name])
    _DONE[key] = (part, dict(report))
    return part


def seats(items, grow=0.0):
    """Boxes around screw heads and nuts ([(name, solid)]). A part file adds them to its keep boxes."""
    return [_box(solid, grow) for _, solid in items]


def _box(shape, grow=0.0):
    b = shape.bounding_box()
    return (b.min.X - grow, b.max.X + grow, b.min.Y - grow, b.max.Y + grow, b.min.Z - grow, b.max.Z + grow)


def _apart(a, b):
    return a[0] > b[1] or b[0] > a[1] or a[2] > b[3] or b[2] > a[3] or a[4] > b[5] or b[4] > a[5]


def _point_on(face):
    """A point in the face, not on its rim and not in one of its holes."""
    def good(p):
        return face.distance_to(p) < 1e-6 and min(e.distance_to(p) for e in face.edges()) > 0.01

    steps = (0.5, 0.25, 0.75, 0.1, 0.9, 0.375, 0.625, 0.03, 0.97, 0.175, 0.825)
    for u in steps:
        for v in steps:
            p = face.position_at(u, v)
            if good(p):
                return p
    for e in sorted(face.edges(), key=lambda e: -e.length):        # a thin face: go in from the middle of an edge
        q = e.position_at(0.5)
        side = face.normal_at(q).cross(e.tangent_at(0.5))
        for step in (0.3, -0.3, 0.1, -0.1):
            if good(q + side * step):
                return q + side * step
    return face.position_at(0.5, 0.5)


def changed(old, new):
    """Faces of `new` that are not on a face of `old`: [(index in new.faces(), True if the face is outside `old`)].

    Outside: the finish added material there (a fillet). Not outside: it removed material (a round or a chamfer).
    """
    solid, faces = old.solids()[0], [(f, _box(f, 0.01)) for f in old.faces()]
    out = []
    for i, f in enumerate(new.faces()):
        p = _point_on(f)
        near = [g for g, b in faces if b[0] <= p.X <= b[1] and b[2] <= p.Y <= b[3] and b[4] <= p.Z <= b[5]]
        if not any(g.distance_to(p) < 1e-3 for g in near):
            out.append((i, not solid.is_inside(p)))
    return out


class Others:
    """The other solids of the assembly, with the boxes of their faces."""

    def __init__(self, items):
        self.items = [(name, solid, _box(solid)) for name, solid in items]
        self.faces = {}

    def gap(self, faces, limit, only=None):
        """Smallest distance from the faces to the faces of the other solids, and the name of that solid.

        Distances above `limit` are not calculated. only: a test on the name of the other solid.
        """
        best, where = 99.0, ""
        for f in faces:
            box = _box(f, limit)
            for i, (name, solid, around) in enumerate(self.items):
                if (only and not only(name)) or _apart(box, around):
                    continue
                if i not in self.faces:                     # two solids can have the same name
                    self.faces[i] = [(g, _box(g)) for g in solid.faces()]
                for g, b in self.faces[i]:
                    if not _apart(box, b):
                        d = f.distance_to(g)
                        if d < best:
                            best, where = d, name
        return best, where


def main():
    """Check the finish of the stepper parts (version 2) against version 1 and against the other parts."""
    from . import assembly as A
    from . import purchased
    from .parts import (adapter_plate, baffle_ring, ball_joint_plate, beamsplitter_holder as holder, board_rail, camera_clamp,
                        camera_sleeve, chip_holder, projector_bracket, side_board_holder, stage_base, test_piece, tube_clamp)

    # name in the assembly: (builder, screw heads and nuts on the part)
    parts = {"stage base": (stage_base.build, stage_base.hardware), "chip holder": (chip_holder.build, None),
             "tube clamp": (tube_clamp.build, tube_clamp.hardware),
             "beamsplitter holder base": (holder.base, holder.base_hardware),
             "beamsplitter holder cover": (holder.cover, holder.cover_hardware),
             "camera sleeve": (camera_sleeve.build, None), "camera clamp block": (camera_clamp.block, camera_clamp.block_hardware),
             "camera clamp cap": (camera_clamp.cap, camera_clamp.cap_hardware), "adapter plate": (adapter_plate.build, None),
             "projector bracket": (projector_bracket.build, projector_bracket.hardware),
             "board rail lower": (board_rail.build, board_rail.hardware), "board rail upper": (board_rail.build, board_rail.hardware),
             "side board holder": (side_board_holder.build, side_board_holder.hardware)}
    loose = {"test piece": test_piece.build, "baffle ring": baffle_ring.build, "ball joint plate": ball_joint_plate.plate,
             "ball alignment disc": ball_joint_plate.disc}                    # not in the assembly: no finish
    ok = True

    def inside(solid, items):
        """Screw heads and nuts that are in the material of the part: [(name, mm3)]."""
        out = []
        for name, item in items:
            common = solid & item
            if common and common.volume > 0.01:
                out.append((name, common.volume))
        return out

    print("Stepper parts, version 2 against version 1")
    facts = {}
    for name, (build, hardware) in list(parts.items()) + [(n, (b, None)) for n, b in loose.items()]:
        if name == "board rail upper":
            continue
        with v1():
            first = build()
        with raw():
            plain = build()
        new = build()
        design, cut = changed(first, plain), changed(plain, new)
        removed, added = sum(1 for _, o in cut if not o), sum(1 for _, o in cut if o)
        good = new.is_valid and len(new.solids()) == 1
        text = f"{first.volume / 1000:7.2f} -> {new.volume / 1000:7.2f} cm3   "
        text += f"design: {len(design)} faces changed   " if design else ""
        text += f"finish: {removed} faces of rounds and chamfers, {added} of fillets" if cut else "no finish" + ("" if design else ": the same shape as version 1")
        lines = []
        if hardware:
            items, mine = hardware(), new.faces()
            before, after = inside(first, items), inside(new, items)
            d, where = Others(items).gap([mine[k] for k, _ in cut], CLEAR + 1.0)
            good &= not after and d >= CLEAR - 0.005
            if before:
                lines.append("version 1: in the material of the part: " + ", ".join(f"{n} ({v:.1f} mm3)" for n, v in before))
            lines.append("version 2: no screw head or nut is in the material of the part" if not after
                         else "version 2: in the material of the part: " + ", ".join(f"{n} ({v:.1f} mm3)" for n, v in after))
            if cut:
                lines.append("finish to the nearest screw head or nut: " + (f"{d:.2f} mm ({where})" if where else f"more than {CLEAR + 1.0:.1f} mm")
                             + f"   limit {CLEAR}")
        ok &= good
        facts[name] = bool(cut)
        print(f"   {'OK  ' if good else 'FAIL'} {name:26s} {text}")
        for line in lines:
            print(f"        {line}")

    models = [("simple models of the bought parts", False)]
    if purchased.VENDOR_DIR.exists():
        models.append(("models of the manufacturers (vendor/)", True))
    for label, real in models:
        print(f"\nIn the assembly, {label}")
        with raw():
            plain = {name: solid for name, _, solid in A.parts(real)}
        after = {name: solid for name, _, solid in A.parts(real)}
        for name in parts:
            cut = changed(plain[name], after[name])
            if not cut:
                continue
            mine = after[name].faces()
            others = Others([(n, s) for n, s in after.items() if n != name])
            (d_cut, n_cut) = others.gap([mine[k] for k, outside in cut if not outside], CLEAR + 1.0)
            (d_add, n_add) = others.gap([mine[k] for k, outside in cut if outside], ADDED + 1.0)
            good = d_cut >= CLEAR - 0.005 and d_add >= ADDED - 0.005
            ok &= good
            print(f"   {'OK  ' if good else 'FAIL'} {name:26s} rounds and chamfers to the nearest other part: "
                  + (f"{d_cut:.2f} mm ({n_cut})" if n_cut else f"more than {CLEAR + 1.0:.1f} mm") + f", limit {CLEAR}")
            if any(outside for _, outside in cut):
                print(f"        {'':26s} fillets to the nearest other part: "
                      + (f"{d_add:.2f} mm ({n_add})" if n_add else f"more than {ADDED + 1.0:.1f} mm") + f", limit {ADDED}")
    print("\nAll checks OK" if ok else "\nFAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    from cad import finish as module                # the copy of this file that the part files use

    module.main()
