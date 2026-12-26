"""Render one picture of each STL file: stl/v2/ to docs/img/parts/, and stl/v1/ to docs/img/parts/v1/.

Version 1 gets a picture only for the files that are not the same as in version 2.

Run from the repository root:  uv run --with pyvista python -m cad.render
"""
from pathlib import Path

import numpy as np
import pyvista as pv

ROOT = Path(__file__).resolve().parent.parent
SIZE = (1000, 750)


def main():
    v1, v2 = ROOT / "stl" / "v1", ROOT / "stl" / "v2"
    out = ROOT / "docs" / "img" / "parts"
    render(sorted(v2.glob("*.stl")), out)
    render([p for p in sorted(v1.glob("*.stl")) if p.read_bytes() != (v2 / p.name).read_bytes()], out / "v1")


def render(files, out):
    out.mkdir(parents=True, exist_ok=True)
    for path in files:
        picture(path, out / f"{path.stem}.png")
        print(path.parent.name, path.stem)


def picture(path, out, turn=(-75, 8)):
    """One picture of an STL file, in its print position. The part fills the picture.

    turn: the camera goes this far from the isometric view (degrees to the side, degrees up). Design B uses (0, 0).
    """
    raw = pv.read(path).clean()
    edges = raw.extract_feature_edges(feature_angle=30, boundary_edges=False,
                                      non_manifold_edges=False, manifold_edges=False)
    mesh = raw.compute_normals(split_vertices=True, feature_angle=30, auto_orient_normals=True)
    p = pv.Plotter(off_screen=True, window_size=SIZE, lighting="three lights")
    p.set_background("white")
    p.add_mesh(mesh, color="#8fa3b8", smooth_shading=True, specular=0.25, specular_power=20,
               ambient=0.18, diffuse=0.85)
    if edges.n_points:
        p.add_mesh(edges, color="#2b3440", line_width=2.0)
    p.enable_anti_aliasing("ssaa")
    p.enable_ssao(radius=mesh.length * 0.04, bias=0.5, kernel_size=128, blur=True)
    p.camera_position = "iso"
    p.camera.azimuth, p.camera.elevation = turn
    p.enable_parallel_projection()
    p.reset_camera()
    fit(p.camera, raw.points)
    p.reset_camera_clipping_range()
    p.screenshot(out)
    p.close()


def fit(camera, points):
    """Move the camera so that the points fill the picture, with a margin of 6 % on the tighter side."""
    position, focus = np.array(camera.position), np.array(camera.focal_point)
    look = (focus - position) / np.linalg.norm(focus - position)
    right = np.cross(look, camera.up)
    right /= np.linalg.norm(right)
    up = np.cross(right, look)
    u, v = (points - focus) @ right, (points - focus) @ up
    shift = (u.max() + u.min()) / 2 * right + (v.max() + v.min()) / 2 * up
    camera.position, camera.focal_point = tuple(position + shift), tuple(focus + shift)
    camera.parallel_scale = 1.06 * max((v.max() - v.min()) / 2, (u.max() - u.min()) / 2 * SIZE[1] / SIZE[0])


if __name__ == "__main__":
    main()
