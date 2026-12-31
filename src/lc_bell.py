"""Rear of the VVT-i 2UZ and the A750F service opening.

RM000000SMG003X, SME003X step 3, SMJ003X step 13 and the seven
directions in SMI004X step 12. The bolt stations follow the A and B
locations of RM0000018ZB000X step 5. The casing, dowel lands, size
of the service opening and the hidden oil passage are illustrative.
"""
import math
import numpy as np
from lc_lib import part, tube, bolt, prism, fillet, cut, loft
from lc_mat import mat, STEEL, RUBBER
from lc_shields import circle
from lc_converter import CZ, ENDX, C, T, E, TAU, BOLT, ALU, CAST, HUB, ring, disk, shank

# Ten fasteners, viewed from the gearbox end. Keep the two sizes
# visually distinct and leave the locating dowels untagged.
def mount_holes():
    for y,z,head in ((21,49,17),(49,19,17),(49,-19,17),(49,-31,14),(23,-53,14)):
        n=196.9/math.hypot(y,z)
        for s in (-1,1):
            yield s*y*n,z*n,head
def rim(name,x0,x1,a,m):
    bore=circle(0,0,184.9,n=92)
    # Clearance behind both rear-facing starter mounting screws.
    for yz in bore:
        if yz[1]>139. and abs(abs(yz[0])-40.)<20.:
            yz*=191.8/184.9
    holes=[bore]
    holes.extend(circle(y,z,6.49 if h==17 else 5.31,n=12)for y,z,h in mount_holes())
    for y in (-196.9,196.9):
        holes.append(circle(y,0,5.35,n=12))
    return disk(name,x0,x1,circle(0,0,206.5,n=76),holes,m,a)

def gearbox(axis,case,color):
    from lc_drive import Axis, O, TI, XO
    level=Axis(O)
    # A square joint at the engine datum with a radiused transition
    # from the front flange into the tapered transmission casting.
    rings=[(level,21.85,183.6),(level,35.,183.6)]
    rings.extend((axis,t,r)for t,r in case[2:-1])
    # Square the rear adapter to the mating HF2A annulus, just as the
    # front bell is square to the block. Retain the internal shaft tilt.
    rings.extend([(TI,XO-.08,case[-1][1]),(TI,XO-.08,64),
                  (TI,XO-6,64),(TI,XO-10,112)])
    rings.extend((axis,t,r)for t,r in ((600,116),(430,123),(196,128),(186,118.4),
                 (146,118.4),(146,150),(112,158)))
    rings.extend([(level,35.,175.5),(level,21.85,175.5),rings[0]])
    loft('case',[[ax.p(t,r,w)for w in np.arange(64)*TAU/64]
             for ax,t,r in rings],color,T,caps=False)
    rim('bell flange',ENDX+.07,ENDX+22.,T,color)
    level.tube(20.5,21.92,177.,191.,color,64)

def bolts():
    for y,z,h in mount_holes():
        bolt((ENDX+22.07,y,CZ+z),10. if h==17 else 8.1,'x',1,T,BOLT)
        shank('shank',ENDX-13.2,ENDX+22.2,y,z,5.85 if h==17 else 4.64,STEEL,T)

# The diagram of the sealant path looks at the sealing face.
SCREWS=[(-24.,102.),(24.,102.),(66.,74.),(-72.,31.),(104.,23.),
        (98.,-51.5),(-96.,-51.5)]
DOWELS=[(100.,-5.),(-96.,-5.)]
SIL=mat('Rear main seal',(85,54,42),.12,.55)
COVER=mat('Stamped steel inspection cover',(42,44,45),.4,.46)
def panel(n,yz,x0,x1,m,r=0.,a=E):
    return prism(n,np.asarray(yz,float),x0,x1,m,a,r,False,
            lambda y,z,x:np.stack([x,y,z],-1))

def boundary(d=0.):
    # One asymmetric side clears the oil gallery on the left bank.
    p=[(-105.,-61.8),(108.,-61.8),(110.,-44.),(109.,-22.),
       (111.,-9.),(110.,8.),(114.,25.),(109.,45.),(98.,61.),
       (70.,83.),(27.,110.),(15.,111.),(-15.,111.),
       (-29.,110.),(-80.,35.),(-105.,0.)]
    q=fillet(np.asarray(p,float),6.,3)
    return q*(1+d*.012)

def register(block):
    # Retain the original block and pan datums, machining only the
    # crank opening and gasket seat in the rear face of the casting.
    cut(panel('seal pocket',boundary(1.1)+[0,CZ],226.7,244.,CAST),[block])
    for y,z,h in mount_holes():
        if z>0:
            cut(panel('flange bore',circle(y,z+CZ,6.49,n=12),226.,244.,CAST),[block])
    # The upper O-ring has its own raised land at the valley.
    ring('oil gallery',208.,226.67,10.,18.12,CAST,30,0,94.,E)
    rim('bell',228.7,ENDX,E,CAST)
    for y in (-196.9,196.9):
        ring('alignment dowel',231.,253.,2.7,4.96,STEEL,14,y,0.,E)

def engine_front():
    # Lower web, cutout and landing for the removable service plate.
    # The opening exposes one pad at a time as the crank is turned.
    for s in (-1,1):
        web=[(s*y,z)for y,z in ((53.,524.),(69.,481.),(79.,478.),
             (150.,542.),(142.,585.),(123.,588.),(103.,526.))]
        panel('bridge',web,217.,228.9,CAST,1.)
        tube('land',[(222.6,s*70,475.),(222.75,s*108,501.),
                         (223.,s*129,556.)],5.,CAST,E,9)
    ring('plug seat',217.,241.,4.3,10.3,CAST,20,30.,-193.,E)

def inspection_cover():
    with part('Flywheel housing under cover',E,'estimated',23,'1 bolt','18',
              (-1,0,-.33)):
        edge=fillet(np.asarray([(-74,468),(-52,522),(52,522),(74,468),
               (69,462),(44,463),(36,459),(24,459),(16,463),
               (-35,465),(-58,461),(-69,462)],float),4.,3)
        disk('shield',214.94,216.9,edge-[0,CZ],
                [circle(30,-193.,4.5,n=16)],COVER,E)
        for y in (-20.,20.):
            prof=[[(214.95+2.4*math.cos(v),y+3.5*math.sin(v),z)
                        for v in np.linspace(math.pi/2,3*math.pi/2,8)]
                        for z in (468.,510.)]
            loft('raised bead',prof,COVER,E)
        tube('edge seal',[(214.8,y,z)for y,z in
             ((-69.,468.),(-50.,519.5),(50.,519.5),(69.,468.))],
             1.25,RUBBER,E,8)
        shank('shank',214.7,228.4,30.,-193.,4.,STEEL,E)
        bolt((214.86,30.,467.),8,'x',-1,E,BOLT)

def rear_seal():
    with part('Rear oil seal retainer',E,'estimated',28,'7 bolts','8.0',
              (1,0,0),'Drive plate front spacer; No.1 oil pan'):
        holes=[circle(0.,0.,56.73,n=52),circle(0.,94.,10.,n=26)]
        holes.extend(circle(y,z,3.49,n=12) for y,z in SCREWS)
        holes.extend(circle(y,z,4.76,n=12) for y,z in DOWELS)
        disk('retainer',228.8,234.1,boundary(),holes,ALU,E)
        ring('seal land',227.,239.5,56.73,61.85,ALU,52,a=E)
        ring('o-ring land',226.93,228.9,10.,11.7,ALU,32,0,94.,E)
        for y,z in SCREWS:
            ring('boss',227.,237.8,3.49,7.64,ALU,12,y,z,E)
            bolt((237.75,y,CZ+z),6.,'x',1,E,BOLT)
            shank('shank',227.,238.,y,z,3.,STEEL,E)
        for y,z in DOWELS:
            ring('sleeve',227.,234.7,2.56,4.5,STEEL,14,y,z,E)
        for y,z in SCREWS+DOWELS:
            d=math.hypot(y,z)
            tube('web',[(234.08,y*s/d,CZ+z*s/d) for s in (62.,d-5.8)],
                 1.8,ALU,E,8)
    with part('Rear oil seal retainer O-ring',E,'estimated',26,out=(-1,0,0),
              move='Rear oil seal retainer'):
        from lc_lib import lathe_x
        lathe_x('O-ring',(227.73,0,CZ+94.),[(13.44+1.34*math.cos(v),
            .95*math.sin(v))for v in np.linspace(0,TAU,7)],RUBBER,E,24)
    with part('Rear crankshaft oil seal',E,'estimated',23,out=(1,0,0),
              move='Drive plate front spacer'):
        from lc_lib import lathe_x
        lathe_x('rear lip',C,[(47.95,239.41),(56.37,239.41),(56.37,231.5),
              (54.4,231.5),(54.4,237.3),(50.7,237.3),(49.6,232.5),
              (47.89,232.5),(47.65,233.6),(49.2,237.66),(47.95,239.41)],
              SIL,E,48)
