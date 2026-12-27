"""Second-row LH center armrest, 2006 U.S. RM000001A8N000X, figure 1.

Cushion, two pivots, hinge and covers on the larger back. The bearing
arrangement follows the catalog exploded view. Axis, cover profiles and
unmarked hardware dimensions are estimates. Match the viewing pose in
page/third.txt when changing the pivot.
"""
import numpy as np
from lc_lib import loft, lathe, tube, part, mesh
from lc_frame import rrect
from lc_mat import LEATHER, STEEL, BLACK, SATIN
from lc_upholstery import WELT, THREAD, SIDES, CLIP, G

P=np.array((2535.88,25.,1048.))
D=np.array((1,0,-.36))/np.hypot(1,.36)
Y=np.array((0,1,0))
U=np.cross(D,Y)
ASM='Rear No.1 seat'
ARM=ASM+' center armrest'
HINGE=ASM+' armrest hinge'
BUSH=ASM+' armrest bushings'
COVER=ASM+' armrest hinge covers'

def pt(d,y,h):
    return P+d*D+y*Y+h*U

def pivot(name,s,points,mat,n=24):
    return lathe(name,[(r,s*y) for y,r in points],mat,P,G,n)

def tab(name,s,a,b,d0,d1,w,r,m):
    return loft(name,[[pt(d,s*y,h) for d,h in rrect(d0,d1,-w,w,r,5)]
                     for y in (a,b)],m,G,sharp=36)

def mounting():
    with part(HINGE,ASM,'estimated',42,'two bolts','',(-1,0,.3),COVER):
        # U-section stamped hinge, with separate bores for the pivot
        # bushings and both mounting bolts.
        from lc_lib import triangulate
        rim=rrect(-76.6,76.6,-13.2,13.2,5.7,5)
        theta=np.arange(22)*np.pi/11
        holes=[np.c_[s*50+4.5*np.cos(theta),4.5*np.sin(theta)] for s in (-1,1)]
        v,f=triangulate([rim,*holes],8)
        for d in (47.5,50.6):
            mesh('plate',[pt(d,y,h) for y,h in v],
                 f if d>49 else [a[::-1] for a in f],STEEL,G)
        for row in (rim,*holes):
            loft('return',[[pt(d,y,h) for y,h in row]for d in (47.5,50.6)],
                 STEEL,G,caps=False)
        for s in (-1,1):
            pivot('bearing',s,[(71.2,8.25),(71.2,13),(75.2,13),(75.2,8.25),(71.2,8.25)],STEEL)
            tab('ear',s,71.2,75.2,9,49,9.4,3,STEEL)
            for i,(a,b,r,n,m) in enumerate(((41,46.7,7.5,6,STEEL),
                 (46.6,47.35,9,18,SATIN),(46.7,50.9,3.98,16,STEEL))):
                tube('bolt' if not i else 'flange',[pt(a,50*s,0),pt(b,50*s,0)],
                     r,m,G,n)
    with part(BUSH,ASM,'estimated',42,'two flanged sleeves','',(0,1,0),ARM):
        for s in (-1,1):
            pivot('shoulder bush',s,[(69,5.75),(69,10.57),(71,10.57),
                  (71,8.03),(75.12,8.03),(75.12,5.75),(69,5.75)],CLIP)
    with part(COVER,ASM,'estimated',42,'one screw each','',(0,1,0),ARM):
        for s in (-1,1):
            pivot('cap',s,[(75.46,6.47),(75.46,14),(76.4,14.48),
                  (78.06,13.9),(78.38,12.8),(78.38,6.47),(75.46,6.47)],SIDES)
            tab('cover',s,75.5,78.2,9.8,46,10.7,5,SIDES)
            base=pt(32,s*78.32,0)
            tube('screw',[base,base+s*Y*2.15,base+s*Y*2.68],[5,5,4.17],SATIN,G,15)
            for offset in (D,U):
                tube('slot',[base+s*Y*2.78+a*offset for a in (-3,3)],.56,BLACK,G,6)

def build():
    mounting()
    with part(ARM,ASM,'estimated',42,'two pivot nuts','',(-1,0,.28)):
        # Side rolls end before the pivot ears. Trace the seam around
        # the crown and bolster rather than along a straight box edge.
        shape=[(-26,4,42),(-23,13,53),(-17,20,60),(-8,25,65),
               (0,26.5,65.8),(18,27,66.2),(33,29,68),(53,30,73),
               (86,31,74),(160,32.1,74.4),(230,32,74.2),(281,31,74),
               (297,29,73),(305,26,71),(311,21,68),(315,14,61),(317,5,41)]
        loft('armrest',[[pt(d,y,z) for d,y in rrect(-r,r,-w,w,min(15,r*.9),7)]
                        for z,r,w in shape],LEATHER,G,sharp=57)
        for z,r,w in (shape[6],shape[12]):
            edge=[pt(d,y,z) for d,y in rrect(-r-.22,r+.22,-w-.28,w+.28,15,8)]
            tube('perimeter seam',edge+edge[:1],.92,WELT,G,8,transport=True)
        for s in (-1,1):
            line=[pt(-r+.2,s*(w-min(15,r*.9)-1),z) for z,r,w in shape[1:-1]]
            tube('seam',line,1.18,WELT,G,8,transport=True)
            tube('stitched edge',[p-3.4*s*Y for p in line],.61,THREAD,G,6,transport=True)
            pivot('axle',s,[(65,.1),(65,5.48),(86,5.48),(86.6,4.9),(86.6,.1)],STEEL)
            pivot('collar',s,[(66.3,5.34),(66.3,10.25),(68.84,10.25),(68.84,5.34),(66.3,5.34)],STEEL)
            pivot('washer',s,[(78.54,5.61),(78.54,10.4),(79.8,10.4),(79.8,5.61),(78.54,5.61)],SATIN)
            pivot('nut',s,[(79.7,5.4),(79.7,8.96),(84.4,8.96),(85.2,7.75),(85.2,5.4),(79.7,5.4)],STEEL,6)
