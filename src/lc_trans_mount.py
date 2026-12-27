"""A750F rear support and front differential support interfaces.

RM0010U RM0000018ZC000X plate 2 and RM0000018ZB000X identify the
crossmember attachments. The catalog calls this beam No. 4, 51204-60150.
The automatic transmission article calls it No. 3. The separate beam
behind the front axle supports the front differential.

Approximate folded sections follow the existing DI-14/17 datums,
the original part's underside and installed U.S. photographs. Locations,
sleeves, tab thickness and the pattern of drain holes are illustrative.
"""
import numpy as np
from lc_lib import bolt, cut, loft, tube, prism
from lc_frame import G, BLACK, STEEL, K, XF, fx, hy, hz, sect, rrect, turn
import lc_points as M
import lc_rig

Z = (0,0,1)
# Two of the slots on each rail share existing underbody datum locations.
# The second pair sits inboard on the same pads. Work in the unpitched
# frame coordinates. lc_parts.lower handles the installed pitch.
SEATS = [(fx(p),hy(q)-offset) for p,q in ((915,238),(973,229))
         for offset in (0,37.5)]
LAND = hz(1451)
TOP = hz(1440)-.09

def frame_bores():
    for x,y in SEATS+[(fx(945),hy(233))]:
        for tool in tube('tapped passage',[(x,y,LAND-6),(x,y,LAND+33)],
                         6.5,BLACK,G,20,True):
            cut(tool)

def front_eye_pad():
    """Reinforcement and threaded seat for the carrier cover cushion."""
    p=(-150,-182,350.20+M.drop(-150))
    turn('seat',p,Z,[(0,7.5),(0,17),(1.6,20),(8,21),(9,7.5)],BLACK,28)
    cut(tube('tap',[(p[0],p[1],p[2]-1),(p[0],p[1],p[2]+27)],
             7.6,BLACK,G,24))

def beam():
    # (half width y, x leading, x trailing, underside, upper skin)
    stations=[(0,889,1035,hz(1469),TOP),(112,889,1035,hz(1469),TOP),
              (179,891,1033,364,TOP),(245,894,1031,365,419),
              (296,896,1032,365,401),(321,896,1032,365,391),
              (350,895,1033,365,390),(411,892,1036,367,390),
              (452,888,1040,369,391),(487,886,1042,371,396),
              (515,886,1042,374,396)]
    rows=[(-y,*p) for y,*p in stations[:0:-1]]+stations
    def skin(inner):
        shapes=[]
        for y,a,b,z0,z1 in rows:
            t=3.8 if inner else 0
            h=5.75 if abs(y)<140 else 4.8
            xz=rrect(a+t,b-t,z0+t,z1-(h if inner else 0),4.0 if inner else 8.0,4)
            shapes.append([(x,y,z) for x,z in xz])
        return shapes
    shell=skin(False)
    loft('formed section',shell,BLACK,G)
    inside=skin(True)
    cut(loft('internal pocket',inside,BLACK,G))
    # Lower access to the two insulator nuts and stamped relief holes.
    for sign in (-1,1):
        for x,y,rad in ((955,49,22.5),(962,180,24),(962,284,24),
                        (960,357.4,18),(962,463,19)):
            z1=386
            cut(tube('service opening',[(x,sign*y,352),(x,sign*y,z1)],rad,BLACK,G,28))
        cut(tube('stud bore',[(955,sign*49,410),(955,sign*49,432)],6.6,BLACK,G,20))
    # Small drain apertures and the three shield attachment pads.
    for sign in (-1,1):
        for x in (910,1015):
            for y in (120,234):
                cut(tube('drain',[(x,sign*y,356),(x,sign*y,379)],4,BLACK,G,12))
    for x,y in ((909,0),(950,-80),(950,80)):
        turn('guard boss',(x,y,360.8),Z,[(0,4.4),(0,13),(2,15.2),
             (6,15.2),(10,10),(14,9),(14,4.4)],BLACK,22)
        cut(tube('shield tap',[(x,y,359),(x,y,380)],4.5,BLACK,G,16))
    # Pads sit just under the diverging rail flanges. Each outer end
    # is wider than the beam and has four elongated holes.
    for sign in (-1,1):
        poly=rrect(872,1055,495,580,8,4)
        loft('frame plate',[[(x,sign*(y+.185*(x-956)),h) for x,y in poly]
             for h in (LAND-6.1,LAND-.12)],BLACK,G)
        for x0 in (884,1040):
            end=578+.185*(x0-956)
            shape=np.array([(486,LAND-6.25),(end,LAND-6.25),
                            (end-8,LAND-12.4),(508,373),(486,373)])
            prism('reinforcing rib',shape,x0,x0+5,BLACK,G,1,False,
                  lambda y,z,x:np.stack([x,sign*y,z],-1))
        for x,y in SEATS:
            cut(tube('slot',[(x,sign*y,LAND-10),(x,sign*y,LAND+3)],
                     7,BLACK,G,18,squash=(1,1.43)))
            q=(x,sign*y,LAND-8.3)
            turn('washer',q,Z,[(0,6.2),(0,13),(2.1,13),(2.1,6.2)],STEEL,20)
            turn('shank',q,Z,[(0,.1),(0,5.85),(34,5.85),(36,4.9),(36,.1)],STEEL,18)
            bolt(q,12,'z',-1,G,STEEL)
    # These nuts leave the vehicle with the beam on removal. The studs
    # stay on the insulator. Keep the bore clear along the extraction path.
    for sign in (-1,1):
        p=(955,sign*49,TOP)
        turn('washer',p,(0,0,-1),[(5.81,6.4),(5.81,13),(7.8,13),(7.8,6.4)],STEEL,20)
        turn('nut',p,(0,0,-1),[(7.8,7.2),(7.8,10.8),(16,10.8),
             (17,10),(17,7.2)],STEEL,6)
