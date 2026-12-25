"""Render unlabelled views of the checked-in public assembly: the four upper corners and the stage zone.

All views are isometric: the camera is 45 degrees to the side and 35.3 degrees above the horizon.

uv run --no-project --python 3.12 --with pyvista --with trimesh python cad/render_gallery.py
"""
from collections import defaultdict
from pathlib import Path

import numpy as np
import pyvista as pv
import trimesh

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "img" / "gallery"


def load_meshes():
    scene = trimesh.load_scene(ROOT / "assembly/public/stepper.glb")
    groups = defaultdict(list)
    for node in scene.graph.nodes_geometry:
        transform, key = scene.graph[node]
        mesh = scene.geometry[key].copy()
        mesh.apply_transform(transform)
        colour = tuple(mesh.visual.material.baseColorFactor[:3])
        groups[colour].append(mesh)

    result = []
    for colour, pieces in groups.items():
        mesh = trimesh.util.concatenate(pieces)
        # GLB is in metres, Y up. Return to the CAD's millimetres, Z up.
        points = mesh.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
        faces = np.column_stack((np.full(len(mesh.faces), 3), mesh.faces))
        surface = pv.PolyData(points, faces).clean()
        surface = surface.compute_normals(split_vertices=True, feature_angle=35)
        # The GLB stores linear colour factors; VTK expects display colours.
        linear = np.array(colour) / 255
        rgb = np.where(linear <= 0.0031308, linear * 12.92,
                       1.055 * linear ** (1 / 2.4) - 0.055)
        result.append((surface, tuple(rgb)))
    return result


def frame(points, side, size, margin=1.06):
    """Camera position, focus and scale of an isometric view that shows all the points.

    side = (x, y): the camera is on this side of the model, each value -1 or +1.
    """
    out = np.array([side[0], side[1], 1.0]) / np.sqrt(3)        # from the model to the camera
    right = np.cross(-out, (0, 0, 1))
    right /= np.linalg.norm(right)
    up = np.cross(right, -out)
    u, v, w = points @ right, points @ up, points @ out
    focus = (u.min() + u.max()) / 2 * right + (v.min() + v.max()) / 2 * up + w.mean() * out
    scale = max(np.ptp(v) / 2, np.ptp(u) / 2 * size[1] / size[0]) * margin
    return tuple(focus + 2500 * out), tuple(focus), scale


def render(meshes, name, side, box=None, dark=False):
    size = (1920, 1500) if box is None else (1920, 1200)
    points = np.vstack([mesh.points for mesh, _ in meshes])
    if box is not None:                                         # show only this zone: x0, x1, y0, y1, z0, z1
        low, high = np.array(box[0::2]), np.array(box[1::2])
        points = points[np.all((points >= low) & (points <= high), axis=1)]
    position, focus, scale = frame(points, side, size)
    plotter = pv.Plotter(off_screen=True, window_size=size, lighting=None)
    plotter.set_background("#151d29" if dark else "#f4f3ef")
    for mesh, colour in meshes:
        plotter.add_mesh(mesh, color=colour, smooth_shading=True,
                         ambient=0.25 if dark else 0.2, diffuse=0.78,
                         specular=0.35, specular_power=40)
    ground = pv.Plane(center=(0, 0, -1), direction=(0, 0, 1),
                      i_size=30000, j_size=30000)
    plotter.add_mesh(ground, color="#151d29" if dark else "#f4f3ef",
                     ambient=0.45, diffuse=0.55)
    for location, intensity, colour in [
        ((-600, -500, 1000), 1.0, "#fff5e8"),
        ((550, -200, 550), 0.65, "#e4eeff"),
        ((50, 500, 800), 0.9, "#ffffff"),
    ]:
        location = (location[0], -side[1] * location[1], location[2])   # the lights are on the side of the camera
        plotter.add_light(pv.Light(position=location, focal_point=(0, 0, 230),
                                   color=colour, intensity=intensity,
                                   light_type="scene light"))
    plotter.enable_anti_aliasing("ssaa")
    plotter.enable_ssao(radius=35, bias=0.5, kernel_size=128, blur=True)
    plotter.camera_position = [position, focus, (0, 0, 1)]
    plotter.enable_parallel_projection()
    plotter.camera.parallel_scale = scale
    plotter.reset_camera_clipping_range()
    path = OUT / f"{name}.jpg"
    plotter.screenshot(path)
    plotter.close()
    print(path, flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meshes = load_meshes()
    stage = (-110, 110, -130, 60, 0, 330)
    views = [
        ("stepper-front-left", (-1, -1), None, False),
        ("stepper-front-right", (1, -1), None, False),
        ("stepper-rear-left", (-1, 1), None, False),
        ("stepper-rear-right", (1, 1), None, False),
        ("stepper-dark", (-1, -1), None, True),
        ("stepper-detail", (-1, -1), stage, False),
    ]
    for name, side, box, dark in views:
        render(meshes, name, side, box, dark)


if __name__ == "__main__":
    main()
