"""AHC rear spring hardware for May 2005 onward, U.S. UZJ100.

RM000001BI1000X, BI2000X, EPC 482093A. The frame reference follows
the Toyota frame sheet. Spring pitch, end index, mark positions, seat
sections and the local reliefs are estimates for this installed model.
"""
import math
import numpy as np
from lc_lib import box, loft, part, tube
from lc_frame import sect, hy, hz, K, XF, turn
from lc_points import drop
from lc_mat import mat, BLACK, RUBBER, STEEL, DARK
G='Suspension'
Z=(0,0,1)
CX,CY=2811.,460.
ST=hz(1320)-drop(CX)
ENAMEL=mat('Coil spring enamel',(48,50,53),.37,.39)
BROWN=mat('AHC LH patch',(158,88,42),0,.62)
PURPLE=mat('AHC RH patch',(132,73,156),0,.62)

def rail(x):
    """Seat ends at the inboard face of the frame web."""
    return hy(sect(1260+(x-XF)/K)[1])-.42

def seat():
    import lc_mounts
    import lc_ride
    with part('Rear spring seat','Frame','traced',10,'welded'):
        # Pre-compensate the frame slope around each flat spring seat.
        # Keep the central bore open through the threaded boss.
        profile=[(5.1,0),(34,0),(46,0),(84,0),(91,1),(96,6),(99,18),
                 (99,53),(97,61),(91,70),(84,74),(42,74),(36,69),
                 (36,16),(22,12),(5.1,12)]
        def ring(t):
            rim=[]
            for r,z in profile:
                x=CX+r*math.cos(t)
                rim.append((x,min(CY+r*math.sin(t),rail(x)),ST+z+drop(x)))
            return rim
        loft('cup',[ring(t) for t in np.linspace(0,math.tau,57)],BLACK,'Frame',caps=False,mirror=True)
        def flange(a,b,u,v):
            return [(a,b,u),(a,rail(a),u),(a,rail(a),v),(a,b,v)]
        # The tapered landing and gussets are welded into the same cup.
        pad=loft('shock mount',[flange(x,440,661,669)for x in (2626,2670,2720)],
                 BLACK,'Frame',mirror=True)
        lc_ride.bore_seat(pad,False)
        box('shock rib',(2626,531,665),(2720,536,690),BLACK,'Frame',1,True)
        loft('back flange',[flange(x,380,hz(1330),hz(1312)) for x in (2953,2963)],
             BLACK,'Frame',mirror=True)
        for y in (420,502):
            loft('brace',[[(x,h,z) for x,z in ((2894,660),(2960,666),
                 (2960,697),(2894,715))]for h in (y-2,y+2)],BLACK,'Frame',mirror=True)
        lc_mounts.stops()

def springs(hub):
    asm='Rear suspension'
    c=(CX,CY,ST)
    # H=500 (brown, LH) and H=485 (purple, RH) are off-vehicle
    # catalog dimensions. Both coils are compressed between their pads.
    with part('Rear coil spring',asm,'estimated',15,'seated',out=(0,0,-1)):
        radius=6.15
        s0,s1=hub+50+radius+.36,ST-9.75-radius-.38
        t=np.linspace(0,1,277)
        zf=np.interp(t,[0,.073,.927,1],[0,.009,.991,1])
        r=np.interp(t,[0,.105,.19,.81,.9,1],[57.7,59.5,64.5,64.5,59.5,57.7])
        # The pair has the same winding hand. A small paint patch on
        # the second coil identifies the side, as on 6A770 and 6A780.
        for side,sgn,paint in [('L',1,BROWN),('R',-1,PURPLE)]:
            phi=t*math.tau*5.75+(0 if sgn>0 else math.pi)
            q=np.c_[CX+r*np.cos(phi),CY+sgn*r*np.sin(phi),s0+(s1-s0)*zf]
            tube('coil',q,radius,ENAMEL,G,14,side,transport=True)
            rows=[]
            for i in (203,204,205):
                v=np.array([math.cos(phi[i]),sgn*math.sin(phi[i]),0])
                u=np.cross(v,q[i+1]-q[i-1])
                u/=np.linalg.norm(u)
                rows.append([q[i]+(radius+.2)*(math.cos(a)*v+math.sin(a)*u)
                            for a in np.linspace(-.66,.66,8)])
            loft('paint mark',rows,paint,G,closed=False,caps=False,mirror=side)
    with part('Rear spring insulator',asm,'traced',20,'seated',out=(0,0,-1)):
        # The upper pad is separate from the bolted hollow spring.
        turn('insulator',c,Z,[(-.32,45.6),(-.32,77),(-1,78),(-8.1,78),
             (-9.75,76),(-9.75,46.6),(-8.7,45.6)],RUBBER,48,True)
        for phi in np.linspace(0,math.tau,12,endpoint=False):
            faces=[]
            for a in (phi-.036,phi+.036):
                faces.append([(CX+math.cos(a)*r,CY+math.sin(a)*r,ST+z)
                             for r,z in ((76,-2),(78.9,-2),(78.9,-7),(76,-8))])
            loft('mold rib',faces,DARK,G,mirror=True)
    with part('Rear follow spring',asm,'traced',25,'bolt','28',out=(0,0,-1)):
        turn('hollow spring',c,Z,[(-.32,5.3),(-.32,43),(-1,44),(-5,44),
            (-7,37),(-14,36),(-22,31),(-26,31),(-28,35),(-35,35),
            (-46,27),(-50,27),(-53,30),(-58,29),(-63,26),(-74,21),
            (-77,21),(-78,19),(-78,15),(-66,15),(-54,18),(-37,20),
            (-18,19),(-10,15),(-9,5.3)],RUBBER,40,True)
        turn('flange',c,Z,[(-9,3),(-9,11.8),(-10.8,11.8),(-10.8,3)],STEEL,24,True)
        turn('shank',c,Z,[(-11,.1),(-11,4), (10,4),(10,.1)],STEEL,16,True)
        turn('bolt',c,Z,[(-10.76,.1),(-10.76,8.65),(-16.8,8.65),
            (-17.45,7.6),(-17.45,.1)],STEEL,6,True)

