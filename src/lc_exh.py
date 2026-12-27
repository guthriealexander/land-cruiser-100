"""Exhaust: two front pipes, a converter with ceramic core in each, one muffler with a valve inside, tail pipe, gaskets, clamp, hangers.
Toyota: 2006 RM0000018YD000X, RM0000018YC000X and earlier NCF147E p. 80 and 81 (stainless pipes, clamp joint between center and tail pipe, muffler with a control valve that exhaust pressure opens).
Estimated: all routes and sizes (about 50 mm). Written at the traced base heights: lc_parts.lower() lowers this assembly with the frame."""
from lc_panels import *
from lc_lib import part, bolt, pipe, cut, curve, CUR
from contextlib import contextmanager
from lc_exh_joint import barrel
from lc_engine import CZ, BOLT
from lc_frame import turn
from lc_mat import mat as newmat
import lc_drive as DR
G = 'Exhaust'; A = 'Exhaust'; TAU = 2*math.pi; CER = newmat('Converter core', (176,160,132), 0, .9); SHIELD = newmat('Heat shield', (150,152,154), .9, .5); C_ = [(1180,60,432),(1270,-150,418),(1345,-310,388),(1400,-352,380),(1480,-362,384),(1556,-362,404)]
from lc_exhaust_path import HT,START,END,FRONT,LEFT,RH,TAIL,JOIN
DOWN=(0,0,-1)
NUT=newmat('Manifold nuts',(106,94,86),.75,.53)
def flange(p,d,owner=None):
    # The mating plate is separate. Both plates have a through bore and
    # two clearance holes. The removable hardware stays on one side here.
    from lc_exh_joint import nut
    p,d=np.asarray(p,float),np.asarray(d,float)
    d/=np.linalg.norm(d)
    u=np.cross((0,0,1),d);u/=np.linalg.norm(u)
    v=np.cross(d,u)
    plate=loft('flange',[[p+d*t+u*a+v*b for a,b in ((-48,-9),(-40,-16),(-18,-31),
        (18,-31),(40,-16),(48,-9),(48,9),(40,16),(18,31),(-18,31),(-40,16),
        (-48,9))] for t in (0,8.6)],STEEL,G)
    cut(tube('mouth',[p-d,p+10*d],22,STEEL,G,30),targets=[plate])
    for s in [-1,1]:
        o=p+u*s*37
        cut(tube('opening',[o-d,o+10*d],5.48,STEEL,G,20),targets=[plate])
        if not owner:continue
        with group_with(owner):
            turn('bolt',o,d,[(-8,.1),(-8,7.8),(-1.4,7.8),(-1.4,.1)],BOLT,6)
            turn('shank',o,d,[(-2,.1),(-2,8.2),(-.22,8.2),(-.22,4.74),
                 (31.7,4.74),(33,4.1),(33,.1)],BOLT,22)
            for t in np.arange(19,32,1.85):
                turn('thread',o,d,[(t,4.48),(t+.65,4.97),(t+1.32,4.48)],STEEL,18)
            turn('washer',o,d,[(20.87,5.38),(20.87,9.6),(22.4,9.6),(22.4,5.38)],NUT,20)
            nut(o,d,22.32,7.8,5.38,8.55,NUT)
def shells(X):
    targets=[X.ring([(0,21),(0,25),(8,25),(40,55.2),(218,55.2),(256,25),
               (264,25),(264,21),(255,21),(217,52.5),(41,52.5),(8,21)],STEEL,42)]
    for v in (0,math.pi):
        def wall(t,z):return [X.p(t,z,v+w) for w in np.linspace(-1.48,1.48,22)]
        st=[(20,42),(44,59),(59,60),(107,60),(115,56),(149,56),(157,60),
            (208,60),(220,59),(241,42)]
        targets.append(loft('stamped shield',[wall(a,b)+wall(a,b-1.4)[::-1] for a,b in st],SHIELD,G))
    # Crimped edges alongside the two protector halves.
    for s in (-1,1):
        x,y,z=X.o
        box('edge',(x+38,y+61*s-6,z-2.1),(x+216,y+61*s+6,z+2.1),SHIELD,G,1.5)
        for t in (52,205):
            turn('crimp',X.p(t,63,s*math.pi/2),DOWN,
                [(-6,.1),(-6,5.2),(-2,5.2),(-2,3.3),(6,3.3),(6,.1)],BOLT,6)
    for t in (40,64,99,163,198,217):
        X.ring([(t-3,59),(t-1,62),(t+1,62),(t+3,59),(t+1,58),(t-1,58)],SHIELD,36)
    return targets
def front():
    for s,L in ((1,'L'),(-1,'R')):
        m=lambda p:(p[0],s*p[1],p[2])
        X=DR.Axis(m((START,286,HT)))
        # The two exposed collars on the pipe are welds, not joints.
        with part(f'Exhaust front pipe {L}',A,'estimated',50,out=DOWN,
                  move=f'Oxygen sensor, between catalyst bricks {L}; '+
                  ('Exhaust front pipe No.2' if s==1 else 'Exhaust center pipe')):
            from lc_exh_joint import pipe_nose,nose
            pipe_nose(s,FRONT,NUT)
            for t in (-4.2,264.28):X.tube(t,t+3.92,23.3,25.9,NUT,28)
            from lc_exh_joint import barrel
            barrel('stub',[m(q)for q in [(864.37,286,456),(869,286,456),
                   (874,286,458),(880.4,286,458)]],24,STEEL)
            flange(m((872,286,458)),(1,0,0),
                   'Exhaust front pipe No.2' if s==1 else 'Exhaust center pipe')
        with part(f'Exhaust pipe gasket, front {L}',A,'estimated',50,out=DOWN,
                  move=f'Exhaust front pipe {L}'):
            turn('gasket',nose(s),DOWN,
                [(5.55,24),(5.55,30.8),(6,32),(8,32),(8.45,30.8),(8.45,24)],SHIELD,28)
        with part(f'Exhaust catalytic converter {L}',A,'estimated',50,out=DOWN,
                  move=f'Exhaust front pipe {L}'):
            from lc_exh_joint import sensor_boss
            d=np.array([0,-s*.43,.9])
            d/=np.linalg.norm(d)
            sensor_boss(X.p(132)+34*d,d,shells(X),STEEL)
        for i,(a,b) in enumerate(((42,116),(150,216))):
            with part(f'Converter core {i+1} {L}',A,'estimated',50,out=DOWN,
                      move=f'Exhaust catalytic converter {L}'):
                X.tube(a,b,48,51,SHIELD,36)
                for k in range(-7,8):
                    h=math.sqrt(max(47.5**2-(k*6.5)**2,0))
                    o=X.o+np.array([0,k*6.5,0])
                    box('cell',tuple(o+[a,-.7,-h]),tuple(o+[b,.7,h]),CER,G)
                    o=X.o+np.array([0,0,k*6.5])
                    box('cell',tuple(o+[a,-h,-.7]),tuple(o+[b,h,.7]),CER,G)
        with part(f'Exhaust pipe gasket, rear {L}',A,'estimated',50,out=(1,0,0),
                  move='Exhaust front pipe No.2' if s==1 else 'Exhaust center pipe'):
            DR.Axis(m((881,286,458))).tube(0,2.7,25,31,SHIELD,26)

def center():
    # RM0000018YD000X. LH front No.2 with a flexible joint crosses
    # over to meet the twin-inlet centre section on the right.
    a=np.array(LEFT[-1],float)
    d=np.array(JOIN[0],float)-a;d/=np.linalg.norm(d)
    with part('Exhaust front pipe No.2',A,'estimated',55,out=DOWN,move='Exhaust center pipe'):
        # Keep the gas bore open. Use the joint normals for the
        # straight portions through both pairs of bolted flanges.
        v0=LEFT[0]
        barrel('cross',curve([v0,(903,286,458),*LEFT[1:-1],
               a-12*d,a+6*d],12),24,STEEL)
        flange(LEFT[0],(1,0,0))
        flange(a,d,'Exhaust center pipe')
        # Flexible bellows and collars in the crossover.
        b=np.array(LEFT[2],float)
        v=np.array(LEFT[3],float)-b
        v/=np.linalg.norm(v)
        profile=[(32,24),(32,30),(47,30),(51,35)]
        for i in range(13):
            t=52+i*6.3
            profile.extend([(t,32),(t+3,37),(t+5,36)])
        profile.extend([(138,30),(153,30),(153,24)])
        turn('flex',b,v,profile,STEEL,30)
        turn('collar',b,v,[(174,24),(174,28),(189,28),(189,24)],NUT,30)
    with part('Exhaust pipe gasket, crossover',A,'estimated',55,out=d,move='Exhaust center pipe'):
        turn('gasket',a,d,[(8.8,25),(8.8,31),(11.6,31),(11.6,25)],SHIELD,26)
    with part('Exhaust center pipe',A,'estimated',50,out=DOWN,move='Exhaust tail pipe'):
        # Two hollow pipes meet at an open Y. The short branch ends
        # inside the right tube rather than running along it.
        left=curve([a+d*12,a+d*56,(1343,-326,388),(1352,-337,386)],7)
        l=barrel('inlet L',left,24,STEEL)
        points=curve([RH[0],(903,-286,458),*RH[1:],*JOIN[1:-1],
               (1524,-362,402),(1545,-362,403.45)],12)
        r=barrel('inlet R',list(points)+[(1555.82,-362,403.45)],24,STEEL)
        right=[v for v in points if v[0]>=1230 and v[0]<=1440]
        cut(tube('left passage',left,21.45,STEEL,G,28,transport=True),targets=[r])
        cut(tube('right passage',right,21.45,STEEL,G,28,transport=True),targets=[l])
        flange(a+d*11.8,d)
        flange(RH[0],(1,0,0))
    # Additional sheet-metal heat shields. Offsets approximate, not
    # clearance specifications. Retained by separate flange nuts.
    for name,x0,x1,y,z,r in (('front L',528,886,315,HT+111,81),
                             ('front R',566,910,-315,HT+111,81),
                             ('center',1555,2185,-359,534,147),
                             ('rear',2310,2490,-385,567,63)):
        with part('Exhaust heat insulator, '+name,A,'estimated',65,out=DOWN):
            def sec(x):
                h=z+(.032*(x-x0) if name=='center' else 0)
                p=[(-r,-27),(-r*.89,-8),(-r*.66,0),(r*.66,0),(r*.89,-8),(r,-27)]
                def side(v):
                    return v+min(17,max(0,x-2030)) if name=='center' and v<-119 else v
                return [(x,y+side(v),h+u) for v,u in p]+[(x,y+side(v),h+u-1.35) for v,u in p[::-1]]
            loft('panel',[sec(x) for x in ([x0,2030,2047,x1] if name=='center' else [x0,x1])],SHIELD,G)
            for x in np.arange(x0+27,x1-22,64):
                c=sec(x)
                tube('rib',c[:6],3,SHIELD,G,9)
            # Relief for the probe harness, and hanger clearance at
            # both ends of the large centre shield.
            if name.startswith('front'):
                at=1 if name.endswith('L') else -1
                cut(tube('probe relief',[(732,at*227,z-50),(732,at*227,z+22)],30,STEEL,G,22))
            if name=='center':
                for a,b in ((1640,-350),(2100,-405),(2100.72,-319)):
                    cut(tube('hanger relief',[(a,b,z-60),(a,b,z+45)],37,STEEL,G,26))
            for x in [x0+20,x1-20]:
                for sign in (-1,1):
                    u=sec(x)[2][2]
                    p=(x,y+r*.64*sign,u)
                    turn('nut',p,DOWN,[(-1,.1),(-1,7),(5,7),(5,.1)],BOLT,6)

MX = DR.Axis((1560,-362,404), (1, 0, .036)); SQ = (1.12, .8)
def ov(prof, mat, seg=44):
    """hollow body with an oval section"""
    P = list(prof)+[prof[0]]; k = lambda r: min(1, max(0, (r-30)/60)); return loft('oval', [[(1560+t, -362+r*(1+(SQ[0]-1)*k(r))*math.cos(w), 404+.036*t+r*(1+(SQ[1]-1)*k(r))*math.sin(w)) for w in np.linspace(0, TAU, seg, endpoint=False)] for t, r in P], mat, G, caps=False)
def muffler():
    with part('Exhaust muffler', A, 'estimated', 50, 'part of center pipe', '', (0, 0, -1), 'Exhaust center pipe'):
        ov([(0,24.6),(0,27.4),(30,60),(34,112),(586,112),(590,60),(620,27.4),(620,24.6),(586,57),(582,109.6),(38,109.6),(34,57)], STEEL)
        for x in range(57,582,38):
            ov([(x,111),(x+3,114),(x+6,114),(x+8,111)],SHIELD)
        for x in (31,584):
            ov([(x,110),(x+1.6,116),(x+6,116),(x+7,110)],NUT)
    import lc_exh_core
    with part('Muffler inner pipes and walls', A, 'estimated', 60, 'part of the muffler', '', (0, 0, -1), 'Exhaust muffler'):
        lc_exh_core.inner(STEEL,SHIELD)
    with part('Muffler control valve', A, 'estimated', 60, 'part of the muffler', '', (0, 0, -1), 'Exhaust muffler'):
        lc_exh_core.valve(STEEL,BOLT)
def tail():
    X=DR.Axis((2186,-362,426.4))
    with part('Exhaust pipe gasket, tail',A,'estimated',45,out=(1,0,0),move='Exhaust tail pipe'):
        X.tube(-5.8,21.8,26.1,28.5,SHIELD,36)
    with part('Exhaust pipe clamp',A,'estimated',50,out=DOWN):
        # The split faces the RH rail, with the fastener through
        # two lips. See RM0000018YC000X step 5(c) for orientation.
        loft('band',[[(2194+x,-362-r*math.cos(a),426.4+r*math.sin(a))
              for x,r in ((-14,29),(-14,31),(-13,31.7),(13,31.7),(14,31),(14,29))]
              for a in np.linspace(.059,TAU-.059,52)],STEEL,G)
        for z in (420.9,428.15):
            ear=box('ear',(2182,-413,z),(2206,-391.65,z+3.75),STEEL,G,1.4)
            cut(tube('opening',[(2194,-404,z-1),(2194,-404,z+5)],4.5,STEEL,G,18),targets=[ear])
        p=(2194,-404,432.2)
        turn('shank',p,DOWN,[(-1,.1),(-1,8),(.15,8),(.15,3.85),
             (23,3.85),(24,3.35),(24,.1)],STEEL,20)
        turn('bolt',p,DOWN,[(-6.7,.1),(-6.7,6.4),(-6,7),(-.8,7),(-.8,.1)],BOLT,6)
        from lc_exh_joint import nut
        nut(p,DOWN,11.47,7.,4.34,7.,NUT)
    p=np.asarray(TAIL[-5],float)
    d=np.asarray(TAIL[-3],float)-p
    length=np.linalg.norm(d)
    d/=length
    with part('Exhaust tail pipe',A,'estimated',50,out=DOWN,move='Exhaust pipe clamp'):
        # Keep the slip joint straight under the gasket and clamp.
        bend=curve([(2236,-362,426.4),(2289,-366,434),*TAIL[1:-5],p-49*d,p-18*d],17)
        points=[(2195.22,-362,426.4),(2219,-362,426.4),*bend,p]
        barrel('tail',points,[25.52,25.52]+[26.]*(len(bend)-1)+[24.2,24.2],STEEL,22.5)
        # Straight through the resonator. Bend downward beyond its
        # outlet and form a rolled lip around the open tailpipe.
        b=p+d*length
        end=np.asarray(TAIL[-1],float)
        e=end-np.asarray(TAIL[-2],float);e/=np.linalg.norm(e)
        elbow=curve([b,b+9*d,(3754,-511,388),TAIL[-2],end-23*e],11)
        barrel('through pipe',[p-.04*d,b-19*d,*elbow,end],
               [24.2]*4+[25.3]*(len(elbow)-1),STEEL,22.5)
        turn('tip',end,e,[(-14,24.9),(-14,25.8),(-3,26),(-1,26.6),
             (.4,25.4),(.4,23.2),(-1,23.2),(-2,24.9)],STEEL,26)
    with part('Exhaust resonator',A,'estimated',60,out=DOWN,move='Exhaust tail pipe'):
        turn('shell',p,d,[(28,54),(0,25.),(0,28),(26,57),(length-30,57),
             (length,28),(length,25.),(length-32,54)],STEEL,34)
        for t in (29,length-34):
            turn('seam',p,d,[(t,56.7),(t+1,59),(t+5,59),(t+7,56.7)],NUT,34)
    supports()

@contextmanager
def group_with(owner):
    """Assign existing hardware to the correct removable assembly."""
    CUR.append(owner)
    try:
        yield
    finally:
        CUR.pop()

def isolator(P,eyes,tail):
    """Moulded rubber section, with open pockets between the pin eyes.

    Shape references 17565-46040, 17565-74280 and 17565-13030. Hole
    spacing and rubber depth are estimated at normal ride height.
    """
    from lc_shields import circle,outline
    from lc_exh_core import wall
    bores=[circle(dy,dz,5.25,n=22) for dy,dz in eyes]
    def rubber(edge,holes,x0,x1):
        wall('hanger',edge,holes,lambda a,b,t:P(a,b,x0+(x1-x0)*t),RUBBER,5)
    if tail:
        # Two eyes in the lower lobe. Leave a flexible triangular
        # window below the thicker rubber on the top mounting eye.
        edge=outline([(0,67),(9,65),(19,56),(26,41),(30,22),(29,16),
             (24,10),(13,6),(0,4.6),(-13,6),(-24,10),(-29,16),
             (-30,22),(-26,41),(-19,56),(-9,65)],8,3)
        window=outline([(-4,45),(4,45),(10,42),(11,39),(7,36),
             (3,30),(1,25),(-1,25),(-3,30),(-7,36),(-11,39),(-10,42)],3,2)
        rubber(edge,bores+[window],-9.2,9.2)
        lip=outline([(-28,22),(-26,28),(-22,31),(-14,33),(-9,31),
             (-5,26),(-3,22),(3,22),(5,26),(9,31),(14,33),(22,31),
             (26,28),(28,22),(27,16),(23,11),(12,7),(0,6),(-12,7),
             (-23,11),(-27,16)],5,3)
        for a in (-1,1):
            rubber(lip,bores[1:],a*9.,a*10.5)
    else:
        # The central cross-rib divides two shallow arch-shaped cuts.
        edge=circle(0,40,30,32,44)
        half=[(-21,42.3),(21,42.3),(22,44),(20,49),(16,54),(12,57),
               (11,48),(-11,48),(-12,57),(-16,54),(-20,49),(-22,44)]
        voids=[outline([(y,40+s*(z-40)) for y,z in half],1.8,2) for s in (-1,1)]
        rubber(edge,bores+voids,-9.4,9.4)
        for k,(dy,dz) in enumerate(eyes):
            rim=outline([(-11,dz-9),(-11,dz+9),(11,dz+9),(11,dz-9)],2,2)
            for a in (-1,1):
                rubber(rim,[bores[k]],a*9.1,a*10.45)
        for a in (-1,1):
            for y in (-26,26):
                turn('dot',P(y,40,0),(a,0,0),[(9.3,.1),(9.3,1.64),
                     (9.78,1.51),(9.78,.1)],RUBBER,10)
    for k,(dy,dz) in enumerate(eyes):
        # Rounded bead and a small chamfer into the bore on both faces.
        r=11.3 if tail and k==0 else 7.7
        turn('eye',P(dy,dz,0),(1,0,0),[(-9,5.2),(-11,5.9),(-11,r-.8),
             (-10.2,r),(10.2,r),(11,r-.8),(11,5.9),(9,5.2)],RUBBER,22)

def supports():
    # EPC 174436C, RM0000018YD000X. One ring on No.2, then one
    # forward and two aft on the main muffler, two at the resonator.
    # Only positions and ring types are identified by the catalog.
    # Rod paths, damping mass and the shape of its stay are estimates.
    for i,(x,y,h) in enumerate(((1240,-79,446),(1640,-350,497),
            (2100,-405,507),(2100,-319,507),(3262,-490,496),(3670,-501,464)),1):
        with part(f'Exhaust hanger {i}',A,'estimated',63,out=(1,0,0)):
            P=lambda v,w,u:(x+u,y+v,h+w)
            tail=i>4
            eyes=[(0,54),(-15,21),(15,21)] if tail else [(0,59),(0,21)]
            isolator(P,eyes,tail)
            lower='Exhaust front pipe No.2' if i==1 else ('Exhaust resonator' if tail else 'Exhaust muffler')
            upper='Center crossmember' if i==1 else (
                    'Exhaust support heat insulator' if i in (3,4) else 'Frame side rail R')
            for dy,dz in eyes:
                with group_with(lower if dz<30 else upper):
                    axis=(-1,0,0) if i==1 and dz>30 else (1,0,0)
                    turn('pin',P(dy,dz,0),axis,[(-24,.1),(-24,5),(13,5),
                         (14,6.5),(18,6),(20,4),(20,.1)],STEEL,14)
                if dz<30:
                    # Pick up the sloping can on each side of the bead.
                    land=(1.85,3.3,3.92,3.92,1.35 if dy<0 else 1.25,
                          4.84 if dy<0 else 4.05)[i-1]
                    with group_with(lower):
                        pipe('welded hook',[P(dy*.62,land-1.,-17 if i==6 else -13),P(dy,12,-20),
                             P(dy,dz,-20),P(dy,dz,-13)],5,STEEL,G,12)
            if tail:
                # Land the tabs on the inboard web, above its bottom radius.
                high=561 if i==5 else 546
                web=-555.64 if i==5 else -559.58
                Q=[P(0,54,-18),P(0,54,-25),P(-15,54,-30),
                   (x-30,-538,high),(x-30,web+2.5,high)]
                with group_with(upper):
                    box('mount',(x-43,web-.9,high-14),(x-18,web+5,high+14),NUT,G,1.5)
            else:
                if i==1:
                    Q=[P(0,59,12),P(0,59,33),(1301,-74,523),(1338,-69,564),(1402,-69,632),(1417,-69,632)]
                    with group_with(upper):
                        box('mount',(1416.4,-84,618),(1421.55,-54,646),NUT,G,1.5)
                elif i==2:
                    Q=[P(0,59,-16),P(0,59,-27),P(-23,64,-29),
                        (1610,-425,573),(1610,-550,556),(1610,-569,549)]
                    with group_with(upper):
                        box('mount',(1596,-572.94,537),(1624,-568.92,561),NUT,G,1.5)
                else:
                    Q=[P(0,59,-16),P(0,59,-26),P(0,64,-30),P(0,73.8,-30)]
            with group_with(upper):
                pipe('frame hook',Q,5.1,NUT,G,12,step=4)
    with part('Exhaust pipe damper',A,'estimated',80,'2 bolts','',DOWN):
        # Captive mass on the common rear support.
        foot=box('foot',(2042,-383,590),(2098,-341,594),NUT,G,2.2)
        box('tab',(2048,-378,594),(2052,-346,613),NUT,G,1.5)
        from lc_plenum import drill
        for a in (2060,2082):
            drill(tube('hole',[(a,-362,583),(a,-362,600)],3.95,STEEL,G,18),foot)
            turn('shank',(a,-362,594),(0,0,1),[(-9.38,.1),(-9.38,3.45),(.2,3.45),(.2,.1)],STEEL,18)
            turn('head seat',(a,-362,594),(0,0,1),[(0,.1),(0,8),
                 (1,8),(1,.1)],STEEL,18)
            turn('bolt',(a,-362,594),(0,0,1),[(.93,.1),(.93,7),
                 (4.75,7),(5.3,6.46),(5.3,.1)],STEEL,6)
        turn('damper',(2051,-362,612),(1,0,0),[(0,.1),(0,13),(5,13),
             (7,18),(31,18),(32,17),(32,.1)],RUBBER,28)
        turn('weight',(2051,-362,612),(1,0,0),[(10,18),(10,19.5),
             (12,20),(28,20),(28,18)],NUT,28)
    with part('Exhaust support heat insulator',A,'estimated',80,'2 nuts','',DOWN):
        # Separate folded shield around the small damper. It is not a
        # fifth exhaust floor shield and has no floor-nut torque here.
        s=[(2100,626),(2100,576),(2045,576),(2032,567),(2032,564),
           (2046,573),(2103,573),(2103,626)]
        loft('deflector',[[(a,y,b) for a,b in s] for y in (-386.9,-337.1)],SHIELD,G)
        for y in (-379,-345):
            turn('nut',(2068,y,573),(0,0,-1),[(0,.1),(0,7),(7,7),(7,.1)],NUT,6)
            tube('stud',[(2068,y,564),(2068,y,588)],3.5,STEEL,G,12)
        stay=box('stay',(2053,-421,584),(2089,-303,589.72),STEEL,G,1)
        for x in (2060,2082):
            drill(tube('hole',[(x,-362,580),(x,-362,595)],3.92,STEEL,G,18),stay)
        for y in (-405,-319):
            box('hook pad',(2060,y-9,580),(2080,y+9,584),STEEL,G,1)
        box('arm',(2075,-580,577),(2082,-419,594),NUT,G,1.3)
        box('arm lip',(2062,-580,590),(2081,-419,594),NUT,G,1.2)
        box('plate',(2048,-580,544),(2093,-577,594),NUT,G,1)

SECTIONS=[front,center,muffler,tail]
