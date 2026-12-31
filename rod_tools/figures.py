"""Figures for INSTRUCTIONS.md, rendered from the same CAD as the STL files.   python figures.py [name ...]"""
import math, os, sys, tempfile
from pathlib import Path
import numpy as np, vtk
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image, ImageDraw, ImageFont
from build123d import Box, Cylinder, Pos, Rot, Torus, export_stl
import fits as F, jigs, sharpener as sh, press as pr

IMG = Path(__file__).resolve().parent / "img"
PLA, PLA2, PLA3 = (.36, .52, .70), (.55, .70, .82), (.42, .64, .52)
BRASS, STEEL, BLADE, BAND, PAPER, RED = (.85, .63, .22), (.62, .63, .66), (.86, .87, .9), (.75, .27, .2), (.33, .33, .35), (.85, .2, .15)
W, H = 1200, 800
FONT = "C:/Windows/Fonts/segoeui.ttf"


def actor(p, col, op=1.0):
    f = tempfile.mktemp(suffix=".stl"); export_stl(p, f, tolerance=0.02, angular_tolerance=0.15)
    r = vtk.vtkSTLReader(); r.SetFileName(f); r.Update(); os.unlink(f)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(r.GetOutput()); n.SetFeatureAngle(25); n.SplittingOn(); n.Update()
    e = vtk.vtkFeatureEdges(); e.SetInputData(r.GetOutput()); e.SetFeatureAngle(30); e.ManifoldEdgesOff(); e.NonManifoldEdgesOff(); e.ColoringOff(); e.Update()
    out = []
    for src, c, line in ((n, col, 0), (e, tuple(.45 * x for x in col), 1)):
        m = vtk.vtkPolyDataMapper(); m.SetInputData(src.GetOutput()); m.ScalarVisibilityOff()
        a = vtk.vtkActor(); a.SetMapper(m); q = a.GetProperty(); q.SetColor(*c); q.SetOpacity(op)
        if line: q.SetLineWidth(1.6); q.LightingOff()
        else: q.SetAmbient(.28); q.SetDiffuse(.75)
        out.append(a)
    return out


def shot(name, items, eye, up=(0, 0, 1), zoom=1.0, labels=(), focus=None):
    """items: (part, colour[, opacity]); eye: view direction; labels: (text, world point, text x, y in 0..1)."""
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for it in items:
        for a in actor(*it): ren.AddActor(a)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetMultiSamples(8); win.SetSize(W, H); win.AddRenderer(ren)
    k = vtk.vtkLightKit(); k.AddLightsToRenderer(ren)
    b = np.array(ren.ComputeVisiblePropBounds()); c = np.array(focus) if focus else (b[::2] + b[1::2]) / 2
    d = np.array(eye, float); d /= np.linalg.norm(d); cam = ren.GetActiveCamera(); cam.ParallelProjectionOn()
    cam.SetFocalPoint(*c); cam.SetPosition(*(c + 500 * d)); cam.SetViewUp(*up); ren.ResetCameraClippingRange()
    cam.SetParallelScale(np.linalg.norm(b[1::2] - b[::2]) / 2 / zoom); ren.ResetCameraClippingRange(); win.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(win); g.ReadFrontBufferOff(); g.Update(); o = g.GetOutput()
    im = Image.fromarray(vtk_to_numpy(o.GetPointData().GetScalars()).reshape(H, W, -1)[::-1, :, :3].copy())
    dr = ImageDraw.Draw(im); font = ImageFont.truetype(FONT, 27)
    for text, p, x, y in labels:
        ren.SetWorldPoint(*p, 1); ren.WorldToDisplay(); q = ren.GetDisplayPoint(); q = (q[0], H - q[1])
        t = (x * W, y * H); bb = dr.multiline_textbbox(t, text, font=font); w = bb[2] - bb[0]
        near = (bb[0] - 6 if q[0] < bb[0] else bb[2] + 6 if q[0] > bb[2] else (bb[0] + bb[2]) / 2,
                (bb[1] + bb[3]) / 2 if not bb[0] <= q[0] <= bb[2] else (bb[1] - 4 if q[1] < bb[1] else bb[3] + 4))
        dr.line([near, q], fill=(40, 40, 40), width=2); dr.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=(40, 40, 40))
        dr.multiline_text(t, text, fill=(20, 20, 20), font=font, stroke_width=4, stroke_fill="white")
    im.save(IMG / f"{name}.png", optimize=True)


def rods(length, extra=0.0, z=0.0):
    return [(Rot(0, 0, 60 * i + 30) * Pos(8, 0, 4 + z + (length + extra) / 2) * Cylinder(1, length + extra), BRASS) for i in range(6)]


BANDS = [(Pos(0, 0, z) * Torus(9.6, .7), BAND) for z in (22, 25, 50, 53)]
CUT = Pos(0, -50, 38) * Box(200, 100, 300)


def f_jig_load():
    s = Rot(0, 0, 30) * Pos(8, 0, 0) * Cylinder(.01, .01)
    shot("jig_load", [(jigs.length_jig(72.8, 1), PLA)] + rods(72.8, 2.5), (1, -1.6, .55),
         labels=[("cut about 0.5 mm\nabove this face", (6.9, -4, 78.5), .70, .06), ("rods lie in open troughs", (6.9, -4, 28), .72, .62),
                 ("window: rod end\nseated on the floor", (11.5 * .866, -5.75, 6), .72, .80), ("mark: one bar = A,\ntwo bars = B", (0, 0, 76.8), .06, .08)])


def f_jig_section():
    r = Rot(0, 0, -30)
    j = (r * jigs.length_jig(72.0, 2)) - CUT
    shot("jig_section", [(j, PLA2)] + [(Rot(0, 0, 60 * i) * Pos(8, 0, 40) * Cylinder(1, 72), BRASS) for i in (0, 3)], (0, -1, 0), zoom=1.05,
         labels=[("top guide", (9, 0, 71), .72, .10), ("middle guide", (9, 0, 39), .72, .47), ("funnel", (9.4, 0, 42), .72, .38), ("bottom guide", (9, 0, 11), .72, .80),
                 ("floor sets the\nrod length", (8, 0, 4), .72, .90), ("72.0", (-8, 0, 40), .20, .47)])


def f_jig_sand():
    T = Pos(0, 0, 76.0) * Rot(180, 0, 0)
    it = [(T * jigs.length_jig(72.0, 2), PLA)] + [(T * p, c) for p, c in rods(72.0) + BANDS] + [(Pos(0, 0, -.6) * Box(90, 70, 1.2), PAPER)]
    shot("jig_sand", it, (1, -1.6, .55), labels=[("rubber bands press all\nsix rods into the troughs", (9.5, -4, 51), .68, .22), ("wet sandpaper on\nglass or a flat tile", (38, -28, 0), .74, .86), ("sanding face down,\nmove in circles", (13, -8, 2), .03, .60)])


def f_blade():
    im = Image.new("RGB", (W, 620), "white"); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 27)
    a = math.radians(58); s = 20; w, L = 18 * s, 10 * s
    p0 = (150, 420); p = [p0, (p0[0] + w / math.tan(a), p0[1] - w), (p0[0] + w / math.tan(a) + L, p0[1] - w), (p0[0] + L, p0[1])]
    d.polygon(p, fill=(205, 208, 214), outline=(60, 60, 60)); d.line([p[1], p[2]], fill=(120, 120, 120), width=9); d.line([p[0], p[3]], fill=(210, 50, 40), width=9)
    d.text((p[1][0] - 60, p[1][1] - 48), "old edge: dull it, keep it straight", fill=(20, 20, 20), font=f)
    d.text((70, 440), "opposite edge: sharpen this one", fill=(210, 50, 40), font=f)
    d.multiline_text((p[3][0] + 130, 220), "17.7 mm\nbetween the\ntwo edges", fill=(20, 20, 20), font=f); d.line([(p[3][0] + 115, 62), (p[3][0] + 115, 418)], fill=(20, 20, 20), width=2)
    d.multiline_text((60, 530), "Seen flat", fill=(90, 90, 90), font=f)
    gx, gy = 820, 430; d.rectangle([700, gy, 1160, gy + 22], fill=(84, 84, 88)); t = math.radians(60); th = 26
    e = (math.cos(t) * 330, -math.sin(t) * 330); n = th / math.sin(t)
    d.polygon([(gx, gy), (gx + n, gy), (gx + n + e[0], gy + e[1]), (gx + e[0], gy + e[1])], fill=(205, 208, 214), outline=(60, 60, 60))
    d.arc([gx - 80, gy - 80, gx + 130, gy + 110], 302, 360, fill=(210, 50, 40), width=4); d.text((gx + 135, gy - 75), "60°", fill=(210, 50, 40), font=f)
    d.text((700, 465), "sandpaper or stone, one side only", fill=(20, 20, 20), font=f); d.text((700, 530), "Seen from the end of the blade", fill=(90, 90, 90), font=f)
    im.save(IMG / "blade.png", optimize=True)


def sharp(*skip):
    col = lambda n: PLA if n == "body" else PLA2 if n == "cap" else PLA3 if n in ("clamp",) else RED if n == "shim" else BLADE if n == "blade" else BRASS if n == "rod" else STEEL
    return [(p, col(n)) for n, p in sh.assembly().items() if not any(n.startswith(k) for k in skip)]


def f_sharp_blade():
    shot("sharpener_blade", sharp("clamp", "rod"), (.55, -1.6, .45), zoom=1.15,
         labels=[("touches the cap", (3, 0, 30), .05, .06), ("touches the\nsloped wall", (25, -1, 20), .80, .30), ("new edge\ntoward the bore", (4.0, -.3, 24), .03, .45), ("blade lies flat\non the body", (13, -.5, 20), .40, .88)])


def f_sharp_done():
    shot("sharpener_done", sharp(), (.75, -1.6, .55), zoom=1.1,
         labels=[("stop screw", (-1.4, .2, 41), .06, .05), ("0.5 shim", (2.8, -2, 39.4), .52, .06), ("clamp, 2 screws", (22, -7, 17), .74, .66), ("rod in the drill,\nreverse", (0, -1, -20), .52, .84), ("chips leave here", (-6, -8, 28), .03, .48)])


def f_sharp_section():
    c = Pos(0, -50, 20) * Box(200, 100, 200)
    it = [((p - c) if n not in ("rod", "stop_screw", "blade") else p, k) for (n, p), (_, k) in zip([(n, p) for n, p in sh.assembly().items() if not n.startswith("clamp")], sharp("clamp"))]
    shot("sharpener_section", it, (0, -1, 0), zoom=3.0, focus=(5, 0, 29), labels=[("screw tip stops the rod", (-1.4, 0, 29.8), .02, .36), ("1.0 mm flat", (0, 0, 29.5), .06, .52), ("cutting edge,\n32° to the rod", (2.0, 0, 27.5), .62, .62), ("shim", (2.6, 0, 39.3), .66, .08)])


def pcol(n):
    return PLA if n == "tray" else PLA2 if n.startswith("head") else PLA3 if n == "lid" else BRASS if n == "rod" else RED if n.startswith("ball") else STEEL


def f_press_parts():
    off = {"head_a": (-22, 0, 14), "screw_a": (-40, 0, 14), "head_b": (22, 0, 14), "screw_b": (40, 0, 14), "stop_screw": (22 - 14, 0, 14), "stop_pad": (12, 0, -0), "lid": (0, 0, 32), "lid_screw_1": (0, 0, 44), "lid_screw_2": (0, 0, 44), "rod": (0, 0, 18), "ball_a": (-6, 0, 18), "ball_b": (6, 0, 18), "tray": (0, 0, -6)}
    off["stop_pad"] = (0, 0, -6)
    A = pr.assembly(); x = pr.TIP_B
    shot("press_exploded", [(Pos(*off[n]) * p, pcol(n)) for n, p in A.items()], (.35, -1.5, .75), zoom=1.2,
         labels=[("head A", (-24, -8, 24), .04, .22), ("head B", (x + 24, -8, 24), .86, .30), ("lid", (30, -11, 50), .30, .08), ("tray", (30, -11, 4), .40, .90), ("backing screw", (x + 48, 0, 29), .82, .62), ("backing screw", (-48, 0, 29), .02, .60)])


def f_press_head():
    A = pr.assembly(); x = pr.TIP_B
    shot("press_head", [(A[n], pcol(n)) for n in ("tray", "head_a", "head_b", "screw_a", "screw_b", "ball_a", "ball_b", "rod", "stop_screw", "stop_pad")], (.45, -1.0, 1.2), zoom=4.2, focus=(4, 0, 15),
         labels=[("steel screw tip", (-.6, 0, 15.6), .04, .20), ("1 mm ball on\nthe raised land", (.5, 0, 15.5), .40, .05), ("rod in the V groove", (9, 0, 16), .68, .22), ("head A", (8, -7, 15.4), .60, .86)])


def f_press_stop():
    A = pr.assembly(); c = Pos(40, -50, 20) * Box(300, 100, 200)
    x = pr.TIP_B
    shot("press_stop", [((A[n] - c) if n in ("tray", "head_b", "lid") else A[n], pcol(n)) for n in ("tray", "head_b", "lid", "screw_b", "ball_b", "rod", "stop_screw", "stop_pad")], (0, -1, 0), zoom=2.6, focus=(62, 0, 11),
         labels=[("paper strip goes here", (pr.POST[1] + pr.PAD_H, 0, 7.6), .10, .86), ("steel stop pad", (pr.POST[1] - 3, 0, 7.6), .04, .70), ("stop screw", (x - 10, 0, 7.6), .56, .90), ("backing screw", (x + 5, 0, 15), .78, .08), ("rod", (52, 0, 15), .10, .10)])


def f_press_vise():
    A = pr.assembly(); x = pr.TIP_B; z = 15
    j = [(Pos(-13 - 7, 0, 4) * Box(14, 60, 34), STEEL), (Pos(x + 13 + 7, 0, 4) * Box(14, 60, 34), STEEL)]
    shot("press_vise", [(p, pcol(n)) for n, p in A.items()] + j, (.4, -1.4, .8), zoom=1.15,
         labels=[("vise jaws touch only\nthe two screw heads", (-13, 0, 17), .03, .06), ("lid closed,\nboth screws tight", (48, 6, 25), .56, .06)])


def f_targets():
    im = Image.new("RGB", (W, 460), "white"); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 25); s = 110
    def tip(cx, flat, title, note, seat=0, col=(60, 140, 80)):
        y = 90; h = (1 - flat / 2) / math.tan(math.radians(32))
        d.polygon([(cx - flat / 2 * s, y), (cx + flat / 2 * s, y), (cx + s, y + h * s), (cx + s, 330), (cx - s, 330), (cx - s, y + h * s)], fill=(222, 170, 70), outline=(110, 80, 20))
        if seat:
            r = .5 * s; dep = .125 * s; d.pieslice([cx - r, y + dep - 2 * r, cx + r, y + dep], 0, 180, fill="white"); d.rectangle([cx - r, y - 60, cx + r, y - 1], fill="white")
            d.ellipse([cx - r, y + dep - 2 * r, cx + r, y + dep], outline=(90, 90, 90), width=3)
        d.text((cx, 350), title, fill=col, font=f, anchor="mt"); d.multiline_text((cx, 385), note, fill=(20, 20, 20), font=f, anchor="ma", align="center")
    tip(160, 1.0, "Good", "flat 1.0 mm"); tip(460, 1.5, "Too wide", "stop screw out,\n0.16 mm per 1/4 turn", col=(200, 50, 40)); tip(760, .45, "Too narrow", "use the 0.2 shim,\nscrap this rod", col=(200, 50, 40)); tip(1050, 1.0, "Pressed", "round seat 0.66 mm across,\ncentred", 1)
    im.save(IMG / "targets.png", optimize=True)


if __name__ == "__main__":
    fs = {k[2:]: v for k, v in globals().items() if k.startswith("f_")}
    for n in sys.argv[1:] or fs: fs[n]()
