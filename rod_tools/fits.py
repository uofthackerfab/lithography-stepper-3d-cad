"""Shared fits for the rod tools: Bambu P1S, 0.2 mm nozzle, 0.10 mm layers, ELEGOO PETG.

Every hole and slot size in jigs.py, sharpener.py and press.py comes from here.
ROD_HOLE is the CAD diameter of a vertical hole that a 2.00 mm rod slides through without rattling.
2.20 comes from the printed fit gauge (Dec 31): a rod would not enter 2.15 and slides with some friction in 2.20.
To change it:  set ROD_HOLE=2.25  then run build.py.
Units: mm. Print layer 0.10, so put every critical Z height on a multiple of 0.1.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYER = 0.10
LINE = 0.22

ROD = 2.00
ROD_HOLE = float(os.environ.get("ROD_HOLE", "2.20"))   # vertical hole, slides without rattle
SLIDE = 0.07                                           # real clearance wanted on diameter
HOLE_BIAS = ROD_HOLE - ROD - SLIDE                     # how much under its CAD size a small hole prints


def hole(d, clearance):
    """CAD diameter for a vertical hole with this real clearance on diameter."""
    return round(d + clearance + HOLE_BIAS, 3)


def slot(w, clearance):
    """CAD width for a slot or pocket (walls print about as far under as a hole does)."""
    return round(w + clearance + HOLE_BIAS, 3)


# Screws: self-tapping pilot in PETG, clearance hole, head
M3_CLEAR = hole(3.0, 0.30)
M3_PILOT = hole(2.60, 0.0)      # M3 cuts its own thread in PETG
M3_HEAD_D = hole(5.5, 0.50)     # socket cap head
M3_HEAD_H = 3.2
M3_NUT_AF = slot(5.5, 0.15)     # hex nut across flats
M3_NUT_H = 2.6
M25_CLEAR = hole(2.5, 0.30)
M25_PILOT = hole(2.15, 0.0)
BALL = 1.00
BLADE_T = 0.50                  # 18 mm snap-off knife blade; measure yours, some are 0.4 to 0.6
BLADE_W = 18.0
MIN_WALL = 1.2                  # nothing thinner than this
