"""Pictures of design B for the README files.

    uv run --with pyvista python -m xyz_stage.render

It writes to xyz_stage/img/:
  build_*.jpg   the full stepper with design B, from the four upper corners
  part_*.png    one picture of each printed part, from its STL file, in its print position
All views are isometric: the camera is 45 degrees to the side and 35.3 degrees above the horizon.
The stepper is the public model: its projector is a simplified body.
The pictures of the stage zone (stage_*.png) come from xyz_stage.assembly.
"""
import tempfile
from pathlib import Path

import numpy as np
import pyvista as pv
from build123d import export_stl

from cad import assembly as A
from cad.render import picture

from . import assembly as B

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "img"
SIZE = (1920, 1500)
BUILDS = {"build_front_left": (-1, -1), "build_front_right": (1, -1),      # name: side of the camera in x and y
          "build_rear_left": (-1, 1), "build_rear_right": (1, 1)}
PAPER = "#f4f3ef"


def meshes():
    """One mesh for each colour of the model."""
    groups = {}
    with tempfile.TemporaryDirectory() as d:
        for name, colour, solid in B.parts(stepper=A.parts(real=False)):
            export_stl(solid, f"{d}/a.stl", tolerance=0.05, angular_tolerance=0.3)
            groups.setdefault(str(colour), []).append(pv.read(f"{d}/a.stl"))
    return [(colour, pv.merge(items).compute_normals(split_vertices=True, feature_angle=35))
            for colour, items in groups.items()]


def frame(points, side, margin=1.06):
    """Camera position, focus and scale of an isometric view that shows all the points."""
    out = np.array([side[0], side[1], 1.0]) / np.sqrt(3)        # from the model to the camera
    right = np.cross(-out, (0, 0, 1))
    right /= np.linalg.norm(right)
    up = np.cross(right, -out)
    u, v, w = points @ right, points @ up, points @ out
    focus = (u.min() + u.max()) / 2 * right + (v.min() + v.max()) / 2 * up + w.mean() * out
    scale = max(np.ptp(v) / 2, np.ptp(u) / 2 * SIZE[1] / SIZE[0]) * margin
    return tuple(focus + 2500 * out), tuple(focus), scale


def build(model, name, side):
    """The same light, ground and frame as cad/render_gallery.py."""
    position, focus, scale = frame(np.vstack([mesh.points for _, mesh in model]), side)
    p = pv.Plotter(off_screen=True, window_size=SIZE, lighting=None)
    p.set_background(PAPER)
    for colour, mesh in model:
        p.add_mesh(mesh, color=colour, smooth_shading=True, ambient=0.2, diffuse=0.78, specular=0.35, specular_power=40)
    p.add_mesh(pv.Plane(center=(0, 0, -1), direction=(0, 0, 1), i_size=30000, j_size=30000),
               color=PAPER, ambient=0.45, diffuse=0.55)
    for place, power, colour in (((-600, -500, 1000), 1.0, "#fff5e8"), ((550, -200, 550), 0.65, "#e4eeff"),
                                 ((50, 500, 800), 0.9, "#ffffff")):
        place = (place[0], place[1] * -side[1], place[2])       # the lights are on the side of the camera
        p.add_light(pv.Light(position=place, focal_point=(0, 0, 230), color=colour, intensity=power,
                             light_type="scene light"))
    p.enable_anti_aliasing("ssaa")
    p.enable_ssao(radius=35, bias=0.5, kernel_size=128, blur=True)
    p.camera_position = [position, focus, (0, 0, 1)]
    p.enable_parallel_projection()
    p.camera.parallel_scale = scale
    p.reset_camera_clipping_range()
    p.screenshot(OUT / f"{name}.jpg")
    p.close()
    print(f"img/{name}.jpg", flush=True)


def part(path):
    """The same style as the stepper parts (cad/render.py), in the isometric view."""
    picture(path, OUT / f"part_{path.stem}.png", turn=(0, 0))
    print(f"img/part_{path.stem}.png", flush=True)


def main():
    OUT.mkdir(exist_ok=True)
    for path in sorted((ROOT / "stl").glob("*.stl"), key=lambda f: int(f.stem.split("_")[0][1:])):
        part(path)
    model = meshes()
    for name, side in BUILDS.items():
        build(model, name, side)


if __name__ == "__main__":
    main()
