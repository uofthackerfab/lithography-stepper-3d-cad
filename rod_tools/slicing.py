"""Slice STL files into a Bambu Studio project: P1S, 0.2 mm nozzle, PETG.

Base = the 3-collet plate of Dec 23 (3_collets_x3_nozzle02.3mf), which printed well on this machine:
Bambu's 0.10 mm 0.2-nozzle process and its PETG HF 0.2-nozzle filament preset (230 C first layer, 245 C,
70 C textured plate, 1 mm3/s), 4 walls, 3 mm outer brim, no raft. Hole and contour compensation stay 0
because the allowances are in the CAD (fits.py).
"""
import json, re, subprocess, tempfile, zipfile
from pathlib import Path

PROFILES = Path(r"C:/Program Files/Bambu Studio/resources/profiles/BBL")
BAMBU = Path(r"C:/Program Files/Bambu Studio/bambu-studio.exe")
PROCESS = {"wall_loops": "4", "sparse_infill_density": "40%", "enable_support": "0", "brim_type": "outer_only",
           "brim_width": "3", "raft_layers": "0", "curr_bed_type": "Textured PEI Plate",
           "xy_hole_compensation": "0", "xy_contour_compensation": "0",
           "outer_wall_speed": ["60", "60"]}      # half the collet plate's 120, for rounder small holes


def flatten(kind, name, idx):
    d = json.loads(idx[name].read_text(encoding="utf-8"))
    if "inherits" in d:
        p = flatten(kind, d.pop("inherits"), idx); p.update(d); d = p
    return d


def profile(tmp, kind, name, over=None):
    idx = {}
    for f in (PROFILES / kind).glob("*.json"):
        try: idx[json.loads(f.read_text(encoding="utf-8"))["name"]] = f
        except (KeyError, json.JSONDecodeError): pass
    d = flatten(kind, name, idx); d["from"] = "system"; d.update(over or {})
    p = Path(tmp) / f"{kind}.json"; p.write_text(json.dumps(d), encoding="utf-8")
    return p


def slice_plate(out, stls, over=None):
    """Arrange, slice and write a project 3MF. Returns hours, grams, warnings and settings read back."""
    out = Path(out).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        m = profile(tmp, "machine", "Bambu Lab P1S 0.2 nozzle")
        p = profile(tmp, "process", "0.10mm Standard @BBL X1C 0.2 nozzle", {**PROCESS, **(over or {})})
        f = profile(tmp, "filament", "Bambu PETG HF @BBL X1C 0.2 nozzle")
        r = subprocess.run([str(BAMBU), "--orient", "0", "--arrange", "1", "--load-settings", f"{m};{p}",
                            "--load-filaments", str(f), "--slice", "0", "--export-3mf", "o.3mf", "--outputdir", tmp]
                           + [str(Path(s).resolve()) for s in stls], capture_output=True, text=True, errors="replace")
        if r.returncode or not (Path(tmp) / "o.3mf").exists():
            raise RuntimeError(f"slicer exit {r.returncode}: {(r.stdout + r.stderr)[-800:]}")
        out.write_bytes((Path(tmp) / "o.3mf").read_bytes())
    z = zipfile.ZipFile(out)
    info = z.read("Metadata/slice_info.config").decode()
    head = z.read("Metadata/plate_1.gcode").decode(errors="ignore")
    keys = "nozzle_diameter layer_height wall_loops raft_layers brim_width enable_support nozzle_temperature outer_wall_speed".split()
    return {"plate": out.name, "hours": round(int(re.search(r'"prediction" value="(\d+)"', info)[1]) / 3600, 2),
            "grams": float(re.search(r'"weight" value="([\d.]+)"', info)[1]),
            "warnings": re.findall(r'<warning msg="([^"]+)"', info),
            "settings": {k: (re.findall(rf"^; {k} = (.*)$", head, re.M) or ["?"])[0] for k in keys},
            "plates": len([n for n in z.namelist() if re.fullmatch(r"Metadata/plate_\d+\.gcode", n)])}
