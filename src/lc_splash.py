"""Front wheelhouse inner seals and push clips for U.S. 2006 UZJ100.

RM0010U RM000001ADW000X step 3, front shock component plate,
U.S. parts diagram front fender apron and dash panel, 53736B,
53737A, 53738B and 53739C. Driver wheel-well photos, IH8MUD
thread 1213998. Edges, folds and clip positions are approximate.
"""
import math
from collections import Counter

import numpy as np
from lc_frame import turn
from lc_lib import ccw, fillet, mesh, part, resample, triangulate, tube
from lc_mat import mat

G = 'Front body'
CLIPS = 'Front wheelhouse shield clips'
SHEET = mat('Wheelhouse splash rubber', (56, 54, 52), .03, .87)
EDGE = mat('Wheelhouse seal edging', (40, 39, 39), .02, .74)
RIVET = mat('Apron push clip', (31, 31, 32), .11, .54)
NYLON = mat('Retainer button', (68, 68, 68), .05, .45)

# Developed outlines in the X-Z plane, with the upper rim on the apron.
# The longer rear panel wraps above the upper arm and down behind it.
FRONT = [
    (-409, 670), (-381, 654), (-359, 645), (-327, 606), (-303, 608),
    (-278, 666), (-260, 710), (-238, 744), (-207, 772), (-195, 807),
    (-199, 825), (-229, 832), (-261, 808), (-278, 807), (-308, 763),
    (-355, 754), (-360, 741), (-399, 744), (-415, 714)]
REAR = [
    (-185, 824), (-180, 798), (-162, 797), (-135, 806), (-11, 804),
    (39, 801), (71, 785), (122, 754), (150, 727), (169, 704),
    (206, 700), (242, 705), (259, 693), (256, 630), (238, 596),
    (315, 573), (339, 572),
    (355, 587), (393, 630), (393, 680), (327, 693), (298, 722),
    (248, 726), (227, 749), (198, 744), (174, 781), (162, 828),
    (105, 837), (54, 831), (-32, 838), (-117, 834), (-179, 840)]
HOLES = [
    [(-391, 707), (-282, 765), (-214, 809)],
    [(-111, 822), (36, 819), (140, 804), (276, 708), (362, 662)]]
CREASES = [
    [[(-380, 688), (-341, 682), (-315, 697), (-289, 734),
      (-260, 768), (-238, 796)]],
    [[(302, 665), (314, 660), (324, 654), (339, 647), (372, 644)],
     [(292, 684), (304, 683), (317, 680), (328, 677)]]]


def point(x, z, aft, level=0):
    # The inner wall narrows at the front. The lower flexible edge turns
    # inboard, leaving a gap around the sensor link and moving control arm.
    def formed(a, b):
        t = np.clip((-a-205)/82, 0, 1)
        h = np.clip((669 if aft else 700)-b, 0, 180)
        pleat = (10 if aft else 7)*math.sin(.027*a+.014*b)*min(1, h/42)
        if aft:
            h = b + max(0, a-281)*.54
            base = np.interp(h, [567, 608, 640, 656, 682, 707],
                             [477, 501, 523, 534, 548, 553.8])
            return base+.13*pleat
        return 553.8-30.2*t-.11*h+.4*pleat
    base = formed(x, z)
    # Hold each clip land flush even where the sheet curves.
    for a, b in HOLES[aft]:
        r = math.hypot(x-a, z-b)
        if r < 31:
            base += (formed(a, b)-base)*np.clip((31-r)/16, 0, 1)
    return np.array((x, base+level, z), float)


def outline(pts):
    return resample(ccw(fillet(np.array(pts, float), 7.5, 5)), 6)


def clip_hole(x, z):
    return [(x+4.95*math.cos(a), z+4.95*math.sin(a))
            for a in np.linspace(0, math.tau, 18, endpoint=False)]


def seal(aft):
    rim = outline(REAR if aft else FRONT)
    pts, faces = triangulate([rim]+[clip_hole(*p) for p in HOLES[aft]], 11)
    # Close every opening on the folded surface, including the clip bores.
    n = len(pts)
    border = Counter(tuple(sorted((row[i], row[i-1])))
                     for row in faces for i in range(len(row)))
    fs = list(faces)+[tuple(n+i for i in reversed(f)) for f in faces]
    fs += [(a, b, b+n, a+n) for (a, b), count in border.items() if count == 1]
    verts = [point(x, z, aft, h) for h in (0, 2.4) for x, z in pts]
    mesh('splash seal', verts, fs, SHEET, G, 32, mirror=True, recalc=True)
    tube('edge bead', [point(x, z, aft, 1.2) for x, z in np.vstack([rim, rim[0]])],
         1.45, EDGE, G, 9, mirror=True, transport=True)
    for fold in CREASES[aft]:
        tube('crease', [point(x, z, aft, 2.3) for x, z in resample(np.array(fold, float), 5, False)],
             1.6, EDGE, G, 9, mirror=True, transport=True)
    for x, z in HOLES[aft]:
        turn('pressed seat', point(x, z, aft), (0, 1, 0),
             [(.25, 5), (.25, 10), (2.6, 11), (3.1, 10), (3.1, 5)], SHEET, 20, True)


def clips():
    for aft in (False, True):
        for x, z in HOLES[aft]:
            q = point(x, z, aft)
            turn('clip', q, (0, 1, 0),
                 [(-13, .1), (-13, 2.6), (-10, 3.8), (-8, 4.8), (-7, 3.8),
                  (-5, 4.8), (-4, 3.8), (-2.5, 4.6), (-1, 4.3), (3.25, 4.3),
                  (3.25, 8.8), (4.1, 9.3), (5, 8.7), (5, 4.6), (4.5, .1)], RIVET, 20, True)
            turn('button', q, (0, 1, 0),
                 [(4.5, .1), (4.5, 4.2), (5.25, 4.2), (5.7, 3.6), (5.7, .1)], NYLON, 18, True)


def build():
    for aft, name in enumerate(('forward', 'aft')):
        with part('Front wheelhouse shield, '+name, G, 'estimated', 42, 'Push clips',
                  out=(0, 1, 0), move=CLIPS+' #'):
            seal(aft)
    with part(CLIPS, G, 'estimated', 42, 'Release the retainer',
              out=(0, 1, 0), move='Front wheel and tire #'):
        clips()

