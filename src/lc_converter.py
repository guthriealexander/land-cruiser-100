"""U.S. 2UZ-FE drive plate, A750F converter and front oil pump.

The clutch bolt circles and contours follow the 32101-50010 plate,
RM000000W6T003X step 28 and RM0000018ZB000X steps 2 and 10. The 120
starter teeth and 9/10 gerotor pair are visual references. Fits, tooth
profiles, housing outlines and deck heights are schematic. Never set
a clearance, gear grade or bolt identity by measuring this model.

The crank, plate, converter, pump and input shaft are coaxial through
the pump. The longitudinal slope of the rest of the driveline resolves
inside the clutch drum in this illustration. A real input shaft must
remain aligned. There is no flexible joint at that interface.
"""
import math
import numpy as np
from lc_lib import part, mesh, triangulate, bolt, loft, lathe_x, cut
from lc_shields import circle
from lc_mat import mat, STEEL, DARK, RUBBER
from lc_engine import ENDX, CZ, BOLT, ALU, CAST
E='Engine'
T='Driveline'
TAU=2*math.pi
C=(0,0,CZ)
PLATE=mat('Tempered drive plate',(149,135,110),.81,.44)
HUB=mat('Hardened hub',(113,113,118),.84,.41)
DARKZ=mat('Phosphate bolt head',(74,73,72),.79,.49)

def ring(name,x0,x1,ri,ro,c,k=36,y=0.,z=0.,a=T):
    return lathe_x(name,(0,y,z+CZ),[(ri,x0),(ro,x0),(ro,x1),
                   (ri,x1),(ri,x0)],c,a,k)

def pitch(n,r,phase=0.):
    return [(r*math.sin(u),r*math.cos(u))
             for u in np.arange(n)*TAU/n+phase]

def disk(name,x0,x1,rim,holes,color,a=T):
    """A stamped annulus with genuine through-holes in the axial plane."""
    yz,f=triangulate([rim]+list(holes),500.)
    L=len(yz)
    v=np.vstack([np.c_[np.full(L,x),yz]for x in (x0,x1)])
    v[:,2]+=CZ
    walls=set()
    for face in f:
        for i,j in zip(face,face[1:]+face[:1]):
            if (j,i) in walls:walls.remove((j,i))
            else:walls.add((i,j))
    fs=[a[::-1]for a in f]+[tuple(v+L for v in a)for a in f]
    fs.extend((i,j,j+L,i+L)for i,j in sorted(walls))
    return mesh(name,v,fs,color,a,34,recalc=True)

# Both circles have evenly distributed stations. The hole radii are
# for the visual fit of the threads and spring washers, not drill sizes.
MAIN=pitch(8,38.7)
PADS=pitch(6,119.86)
PORTS=pitch(6,96.4,math.pi/6)
def inner_holes(r=5.76,k=12,center=20.45):
    return [circle(0,0,center,n=32)]+[circle(y,z,r,n=k)for y,z in MAIN]

def crank_tail(start,forge):
    # The converter pilot enters a recess in the crank. Give each of
    # the eight drive plate bolts a matching seat in the rear flange.
    lathe_x('journal extension',C,[(.1,start),(33,start),(33,232.),
              (20.,232.),(20.,228.),(.1,228.)],forge,E,36)
    disk('flange',232.,248.,circle(0,0,47.32,n=52),
         inner_holes(5.68,12,19.65),forge,E)
    lathe_x('pilot bore',C,[(16.25,244.3),(20.14,244.3),
        (20.14,260.4),(19.56,261.1),(16.8,261.1),
        (16.25,260.5),(16.25,244.3)],forge,E,44)

def shank(name,x0,x1,y,z,r,c,a):
    v=circle(y,z+CZ,r,n=12)
    loft(name,[np.c_[np.full(len(v),x),v] for x in (x0,x1)],c,a)

def plate():
    # Separate service order. Rear is toward the transmission.
    with part('Drive plate front spacer',E,'estimated',26,out=(1,0,0),
              move='Drive plate and ring gear'):
        disk('spacer',248.055,251.11,circle(0,0,52.,n=48),inner_holes(),STEEL,E)
    with part('Drive plate and ring gear',E,'estimated',31,'8 bolts','',
              (1,0,0),'Drive plate rear spacer'):
        disk('center land',251.17,254.32,circle(0,0,54.,n=60),inner_holes(),PLATE,E)
        lathe_x('draw',C,[(53.6,251.17),(55.,251.17),(58.,252.2),
           (63.3,259.5),(65.,260.6),(65.,263.7),(62.,263.45),
           (56.,255.2),(54.,254.32),(53.6,254.32),(53.6,251.17)],PLATE,E,60)
        holes=[circle(0,0,64.9,n=60)]
        holes.extend(circle(y,z,19.9,n=24) for y,z in PORTS)
        holes.extend(circle(y,z,12.02,n=16) for y,z in PADS)
        disk('plate',260.6,263.7,circle(0,0,135.8,n=96),holes,PLATE,E)
        for y,z in PADS:
            lathe_x('pilot land',(0,y,z+CZ),[(12.15,260.6),(12.15,263.7),
              (10.05,265.28),(5.63,265.28),(5.63,262.14),
              (9.18,262.14),(11.2,260.6),(12.15,260.6)],PLATE,E,16)
        # A toothed annulus. A solid polygon across the ring obscures
        # the reliefs, the rear crank face and the setting bolt access.
        toothed=[(r*math.sin(w),r*math.cos(w))for i in range(120)
             for p,r in ((-.36,147.),(-.116,152.5),(.116,152.5),(.36,147.))
             for w in [(i+p)*TAU/120]]
        disk('ring gear',251.8,263.15,np.array(toothed),
             [circle(0,0,135.45,n=96)],HUB,E)
        for y,z in pitch(12,134.2,math.pi/12):
            # Intermittent welds, as on the stamped plate.
            d=math.atan2(y,z)
            L=[[(x,r*math.sin(d+w),CZ+r*math.cos(d+w))
                for x,r in [(259.6,131.7),(260.9,131.7),(261.,136.),(257.,136.)]]
                for w in (-.062,0,.062)]
            loft('weld',L,HUB,E)
    with part('Drive plate rear spacer',E,'estimated',25,out=(1,0,0),
              move='Drive plate mounting bolts'):
        disk('spacer',254.38,257.63,circle(0,0,52.45,n=48),inner_holes(),STEEL,E)
    with part('Drive plate mounting bolts',E,'estimated',24,'8 bolts','',
              (1,0,0),'Automatic transmission (A750F)'):
        for y,z in MAIN:
            shank('shank',232.85,257.87,y,z,5.18,HUB,E)
            bolt((257.70,y,z+CZ),10.,'x',1,E,DARKZ)
    # EPC 32101A calls out the 90119-09026 first bolt as green
    # or black. Distinguish it from the five 09027 bolts. Angular
    # positions reflect the model resting pose only.
    with part('Torque converter setting bolts',T,'estimated',24,'6 bolts','48',(-1,0,0),
              'Flywheel housing under cover'):
        for i,(y,z) in enumerate(PADS):
            shank('shank',260.65,272.46,y,z,4.43,HUB,T)
            ring('spring washer',260.58,262.07,5.16,8.88,DARKZ,12,y,z)
            bolt((260.62,y,z+CZ),8.,'x',-1,T,DARKZ if i==0 else BOLT)

def slot_profiles(r,half,depth):
    # Slotted pump hub. Two tabs reach into its slots on the 9-lobe
    # gear. Keep both the gap and the flat face on each side visible.
    t=math.asin(half/r)
    a=np.linspace(t,math.pi-t,24)
    arc=np.c_[r*np.cos(a),r*np.sin(a)]
    arc=np.vstack([[(depth,half)],arc,[(-depth,half)]])
    return np.vstack([arc,-arc])

def converter():
    from lc_drive import Axis, O, SHELL, ALLOY, FRIC
    axis=Axis(O)
    with part('Torque converter',T,'estimated',30,'6 bolts to the drive plate','48',
              (1,0,0),'Automatic transmission (A750F)'):
        # Dished steel cover, locating pilot and the impeller shell.
        # The pilots of the setting bolts land on six distinct bosses.
        axis.ring([(12.5,.1),(12.5,15.27),(13.27,15.95),
            (30.,15.95),(32.5,19.),(32.5,124.),(36.,138.),(44.,147.7),
            (49.,150.5),(69.,150.5),(78.,148.),(103.,135.),
            (119.,108.),(127.,74.),(126.,40.),(128.,23.),
            (127.,18.91),(151.,18.91),(151.,15.86),(124.,15.86),
            (122.,40.),(123.,74.),(115.4,106.),(100.,131.45),
            (75.,144.),(70.,146.8),(49.,146.8),(41.,138.),
            (36.,124.),(36.,.1)],SHELL,52,False)
        axis.tube(57.,59.,150.35,151.5,STEEL,64)
        for sign in (1,-1):
            # Relief all the way through the end wall in two places.
            r0,r1=15.84,18.91
            def arc(r):
                t=math.asin(4.48/r)
                a=np.linspace(t,math.pi-t,22)
                return sign*np.c_[r*np.cos(a),r*np.sin(a)]
            poly=np.vstack([arc(r0),arc(r1)[::-1]])+[0,CZ]
            loft('hub lip',[np.c_[np.full(len(poly),ENDX+t),poly]
                  for t in (150.8,163.94)],HUB,T)
        for y,z in PADS:
            ring('pad',ENDX+22.34,ENDX+34.1,5.07,11.7,STEEL,18,y,z)
        for k in range(28):
            w=k*TAU/28
            loft('impeller vane',[[axis.p(t,r,w+a)for t,r in
                ((119,70),(115,106),(100,132),(93,127),(103,104),(105,74))]
                for a in (0,.012)],SHELL,T)
    with part('Torque converter turbine',T,'estimated',30,'splined to the input shaft','',
              (1,0,0),'Torque converter'):
        axis.ring([(54,11.),(54,40),(49,60),(51,100),(62,124),
              (69,134),(72,132),(65,121),(54,99),(52,61),
              (57,40),(69,22),(69,11.)],ALLOY,40)
        for k in range(26):
            w=k*TAU/26
            loft('turbine vane',[[axis.p(t,r,w+a)for t,r in
              ((55,62),(57,99),(69,122),(83,124),(82,104),(85,72),(73,62))]
              for a in (0,.012)],ALLOY,T)
    with part('Torque converter stator',T,'estimated',30,'on a one-way clutch','',
              (1,0,0),'Torque converter'):
        axis.tube(74,92,15.04,40,HUB,36)
        axis.tube(85,94,64,68,ALLOY,36)
        for k in range(16):
            w=k*TAU/16
            loft('stator vane',[[axis.p(t,r,w+a)for t,a in
                ((85,0),(89,.06),(94,.16),(94,.11),(89,.02))]for r in (39,65)],ALLOY,T)
    with part('Lock-up clutch piston',T,'estimated',30,'turns with the turbine','',
              (1,0,0),'Torque converter'):
        axis.ring([(44.6,16),(44.6,60),(46.6,100),(43.6,134),
                   (40.2,134),(41.6,100),(40.6,60),(40.6,16)],STEEL,40)
        axis.tube(37.2,40.,104,125,FRIC,40)

# Annular rotor with nine teeth. The conjugate ten-lobe gear is centered
# below it. Profile constants and port depths are illustrative.
PUMP_OFFSET=2.57
DRIVEN_OD=42.6
def gerotor():
    e=PUMP_OFFSET
    a,d=40.48,7.62
    # Offset the generating roller path by its normal. A coarse sine
    # wheel would lock against the outer lobes at part of the cycle.
    w=np.arange(9*28)*TAU/(9*28)
    w=w-.72*np.sin(9*w)/9
    orig=np.exp(1j*w)
    track=a*orig-e*orig**10
    radial=a*orig-10*e*orig**10
    inner=track-(d+.126)*radial/np.abs(radial)
    q=np.linspace(-math.pi/10,math.pi/10,23,endpoint=False)
    q=np.sort(np.r_[q[q<0],0.,q[q>0]])
    det=d*d-(a*np.sin(q))**2
    R=a+2*e-d+.18
    radii=np.where(det<0.,R,np.minimum(R,a*np.cos(q)-np.sqrt(np.maximum(det,0.))))
    outer=np.concatenate([radii*np.exp(1j*(q+k*TAU/10))-e for k in range(10)])
    return np.c_[inner.imag,inner.real],np.c_[outer.imag,outer.real]

BOLTS=pitch(10,83.2)
STATOR=pitch(14,62.4,math.pi/14)

def case_seat():
    # The casting's original Ø236 bore follows the gearbox. This
    # register locates the pump on the converter section's axis.
    disk('pump register',ENDX+151.0,ENDX+164.4,circle(0,-5.8,118.2,n=60),
        [circle(0,0,90.68,n=64)],CAST)
    disk('machined land',ENDX+164.4,ENDX+183.2,circle(0,-6.2,118.5,n=60),
        [circle(0,0,77.92,n=56)]+[circle(y,z,4.35,n=12)for y,z in BOLTS],CAST)

def pump():
    from lc_drive import Axis,O
    axis=Axis(O)
    # RM0000013F8004X and RM0000013FA005X distinguish the 10 external
    # pump-to-case bolts, the 14 internal bolts and the two large seals.
    with part('Transmission oil pump',T,'estimated',30,'10 bolts, new outer O-ring',
              '21',(-1,0,0),'Torque converter'):
        rings=[circle(y,z,4.46,n=12)for y,z in BOLTS]
        inner=[circle(y,z,3.61,n=10)for y,z in STATOR]
        flange=disk('pump flange',ENDX+144.3,ENDX+164.33,circle(0,0,87.45,n=64),
             [circle(0,-PUMP_OFFSET,42.9,n=68)]+rings+inner,CAST)
        cut(axis.ring([(161.47,70.22),(161.47,73.78),(165.,73.78),
                        (165.,70.22)],CAST,52),[flange])
        axis.tube(144.3,154.29,87.37,90.19,CAST,48)
        axis.tube(157.71,164.33,87.37,90.19,CAST,48)
        axis.ring([(135.,27.92),(135.,35.),(139.,37.),(144.4,44.72),
                   (153.43,44.72),(153.43,19.36),(143.,19.36),(143.,27.92)],CAST,36)
        for y,z in BOLTS:
            bolt((ENDX+144.23,y,CZ+z),8,'x',-1,T,BOLT)
            shank('shank',ENDX+144.18,ENDX+182.,y,z,3.84,HUB,T)
        # Radial webs on the outside face of the pump.
        for a in np.arange(5)*TAU/5+math.pi/10:
            loft('rib',[[axis.p(t,r,a+q)for t,r in
                 ((139.,36.),(141.,57.),(144.5,71.),(145.,36.))]
                 for q in (-.037,.037)],CAST,T)
        # Two kidney ports are visible once the pump gears are lifted.
        for sign in (0.,math.pi):
            loft('passage',[[axis.p(t,r,a+sign)for t,r in
                        ((153.25,28.),(153.25,37.),(153.48,37.),(153.48,28.))]
                        for a in np.linspace(.2,2.94,19)],DARK,T)
    with part('Transmission front pump oil seal',T,'estimated',23,out=(-1,0,0),
              move='Transmission oil pump'):
        axis.ring([(135.06,19.19),(135.06,27.77),(142.9,27.77),
           (142.9,25.76),(137.,25.76),(137.,20.4),(141.9,19.13),
           (141.9,19.08),(137.,19.11)],RUBBER,36)
    with part('Transmission pump outer O-ring',T,'estimated',18,out=(-1,0,0),
              move='Transmission oil pump'):
        axis.ring([(156.+1.58*math.sin(a),89.03+1.44*math.cos(a))
                   for a in np.arange(6)*TAU/6],RUBBER,64)
    with part('Transmission pump inner O-ring',T,'estimated',18,out=(1,0,0),
              move='Transmission pump stator shaft'):
        axis.ring([(163.01+1.43*math.sin(a),72.+1.56*math.cos(a))
                   for a in np.arange(6)*TAU/6],RUBBER,40)
    inner,outer=gerotor()
    with part('Transmission pump driven gear',T,'estimated',23,out=(1,0,0),
              move='Transmission pump drive gear'):
        disk('driven',ENDX+153.58,ENDX+164.34,circle(0,-PUMP_OFFSET,DRIVEN_OD,n=68),
             [outer],STEEL)
    with part('Transmission pump drive gear',T,'estimated',23,out=(1,0,0),
              move='Transmission pump stator shaft'):
        disk('drive',ENDX+153.58,ENDX+164.34,inner,[slot_profiles(19.20,3.98,15.47)],HUB)
    with part('Transmission pump stator shaft',T,'estimated',30,'14 bolts','12',
              (1,0,0),'Transmission pump seal rings'):
        disk('stator support',ENDX+164.51,ENDX+178.2,circle(0,0,77.3,n=56),
             [circle(0,0,23.,n=32)]+[circle(y,z,3.67,n=12)for y,z in STATOR],CAST)
        axis.ring([(74.4,10.94),(74.4,14.53),(164.46,14.53),
               (164.75,25.),(171.8,25.),(171.8,21.8),(185.,21.8),
               (185.,10.94)],HUB,32)
        for a,b in ((178.16,178.54),(180.48,180.81),(182.69,183.05),(184.86,185.)):
            axis.tube(a,b,21.71,23.39,HUB,28)
        # Rear face and No. 1 thrust race. RM0000013F0002X step 32(a)
        # identifies this 74.2 x 87.74 race opposite the drum bearing.
        axis.ring([(178.13,29.3),(178.13,51.),(181.,49.),(186.1,45.),
                (186.1,34.8),(182.2,32.4)],CAST,32)
        axis.tube(186.18,187.48,37.1,43.87,STEEL,28)
        for y,z in STATOR:
            bolt((ENDX+178.16,y,z+CZ),6,'x',1,T,BOLT)
            shank('shank',ENDX+146.9,ENDX+178.4,y,z,3.,HUB,T)
    with part('Transmission pump seal rings',T,'estimated',25,out=(1,0,0),
              move='Transmission oil pump'):
        for t in (178.7,180.93,183.16):
            loft('split ring',[[axis.p(v,r,w)for v,r in
                 ((t,21.98),(t,23.44),(t+1.64,23.44),(t+1.64,21.98))]
                 for w in np.linspace(.049,TAU-.049,28)],STEEL,T)
    # One service assembly in RM0000013FC004X. The shaft can be
    # selected independently to see the splined turbine and bushes.
    with part('Transmission input shaft',T,'estimated',35,out=(-1,0,0),
              move='Transmission oil pump'):
        axis.rod(46.9,190.55,10.51,HUB,36)
        axis.ring([(178.47,23.76),(178.47,28.4),(190.55,28.4),
                   (190.55,10.4),(185.3,10.4),(185.3,23.76)],HUB,36)

        # Front thrust bearing on the drum and shaft assembly,
        # RM0000013F0002X step 31(a). Rollers shown as a group.
        axis.tube(189.68,190.5,25.6,44.45,HUB,28)
        axis.tube(187.61,189.76,35.95,37.5,STEEL,28)
        axis.tube(187.61,189.76,41.95,42.8,STEEL,28)
        for a in np.arange(20)*TAU/20:
            loft('needle',[[axis.p(188.61+.97*math.cos(b),r,a+.027*math.sin(b))
                for b in np.arange(6)*TAU/6]for r in (37.36,42.12)],HUB,T)
