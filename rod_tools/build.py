"""Check every part, export STL and STEP, slice the plates.   python build.py [--no-slice]

Another rod hole size (from the fit gauge):  PowerShell:  $env:ROD_HOLE='2.20'; python build.py
"""
import importlib, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULES = ["jigs", "sharpener", "press", "collet"]
JIG = {"wall_loops": "4", "sparse_infill_density": "15%", "brim_width": "5"}


def one(mod):
    import trimesh
    from build123d import export_step, export_stl
    m = importlib.import_module(mod)
    res = [(a, str(b), bool(c)) for a, b, c in m.checks()]
    names = []
    for n, p in m.parts().items():
        f = HERE / "stl" / f"{n}.stl"
        export_stl(p, str(f), tolerance=0.01, angular_tolerance=0.1)
        export_step(p, str(HERE / "step" / f"{n}.step"))
        t = trimesh.load(f)
        res.append((f"{n}: mesh closed, on the bed", str(t.bounds.round(2).tolist()),
                    bool(t.is_watertight and abs(t.bounds[0][2]) < 1e-3)))
        names.append(n)
    return {"checks": res, "parts": names}


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--one":
        print(json.dumps(one(sys.argv[2]))); sys.exit()
    for d in ("stl", "step", "plates"): (HERE / d).mkdir(exist_ok=True)
    def run(m):
        r = subprocess.run([sys.executable, __file__, "--one", m], cwd=HERE, capture_output=True, text=True)
        return json.loads(r.stdout.splitlines()[-1]) if r.returncode == 0 else sys.exit(m + "\n" + r.stderr[-1500:])
    with ThreadPoolExecutor(4) as e: got = dict(zip(MODULES, e.map(run, MODULES)))
    bad = 0
    for m, g in got.items():
        for a, b, c in g["checks"]:
            print("ok  " if c else "FAIL", f"[{m}]", a, b); bad += not c
    print(f"{bad} failed")
    if bad: sys.exit(1)
    if "--no-slice" in sys.argv: sys.exit()
    from slicing import slice_plate
    s = lambda names: [HERE / "stl" / f"{n}.stl" for n in names]
    col = [n for n in got["collet"]["parts"] for _ in range(2)]
    plates = [("1_jigs_gauge_collets", s(got["jigs"]["parts"] + col), JIG),
              ("2_sharpener_press", s(got["sharpener"]["parts"] + got["press"]["parts"] + ["press_head_x2"]), {"wall_loops": "6"})]
    with ThreadPoolExecutor(2) as e:
        for r in e.map(lambda a: slice_plate(HERE / "plates" / f"{a[0]}.3mf", a[1], a[2]), plates): print(json.dumps(r))
