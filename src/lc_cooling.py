"""Engine cooling system: pump, thermostat, water passages, radiator plumbing, heater circuit, oil cooler.
RM0010U, U.S. water piping catalog, earlier NCF147E p.76 for the shared flow paths only.
heights and widths fit the traced engine (lc_engine). The routes of the hoses are estimates (route.py, lc_cooling_lines.json)."""
import json, os
from lc_panels import *
from lc_lib import loft, part, lathe_v, lathe_x, bolt, pipe
from lc_mat import RESERV, BRASS
from lc_engine import ALU, CAST, HOSE, BOLT, EX, CZ, BY, BZ, BK, cyl_x
from lc_frame import turn
import lc_heating
from lc_powertrain import ENGINE
from lc_mat import mat as newmat
TAU = 2*math.pi; G = 'Cooling'; HERE = os.path.dirname(os.path.abspath(__file__)); P_ = lambda *a: np.array(a, float); N_ = lambda v: np.array(v, float)/np.linalg.norm(v)
RESIN = newmat('Pump rotor resin', (58,52,46), 0, .6); COPR = newmat('Copper', (170,100,62), .9, .35); FIN = newmat('Radiator core', (70,72,74), .7, .55)
from lc_belt import PUMP_Z as PZ                                       # water pump centre, on the timing belt
HA, HB = P_(-325,-86,980), P_(-308,40,956)       # water inlet housing: thermostat end (right side), bypass end
HD = N_(HB-HA); INL = P_(-354,-133,1006)          # neck of the water inlet, where the lower radiator hose ends
IN_AXIS = N_([-32,-16,-2])
JF, JR = EX(334), EX(848)                         # front and rear water bypass joints, between the cylinder heads
JZ = CZ+268; OUT = P_(-318,96,981)               # water outlet neck
OC, OD = P_(-281,168,CZ-54), N_((-.2,.95,-.07))    # oil filter seat and its axis (lc_engine)
OA, OB = OC-OD*14+[-4,-3,56], OC-OD*14+[-40,-3,35]
TB1, TB2 = P_(-286,-52,1018), P_(-262,-62,1010)   # water nipples under the throttle body
# 15767-50101 on the front of the LH cover. The water pipe spans
# the two clamp joints in RM000000SLB004X step 10. The third water
# connection is shown at the cooler. Routing profiles are approximate.
PIPENAME='Oil cooler pipe'
OCPIPE=[(-378,123,712),(-396,123,726),(-404,140,738),(-404,148,750),
        (-407,148,881),(-408,142,906),(-411,125,927),(-411,116,934)]
OCUPPER='Oil cooler hose, upper'
OCTEE=P_(-407,146,890)
TBF=P_(-283,-114,949)
SPIGOT=P_(-280,39,951)
INPORT=P_(-282,-9,950)
# 2006 dual-heater UZJ100. The small throttle return shares the
# steel cooler pipe (U.S. 150248C and 162375A), not the casting.
COOLERLINES={
   'Oil cooler hose, block side':[OA,(-278,141,694),(-269,130,713),
        (-266,126,730),(-266,124,747),(-265,123,757),(-263,123,766)],
   'Oil cooler hose, lower':[OB,(-310,129,667),(-326,123,682),
        (-358,128,697),OCPIPE[0]],
   OCUPPER:[OCPIPE[-1],(-406,102,946),(-379,81,955),(-345,65,951),(-321,65,954),(-306,56,948)],
   'Throttle body water hose, joint':[TBF,(-283,-114,974),(-266,-97,996),
        (-262,-77,1004),TB2],
   'Throttle body water hose, pipe':[TB1,(-286,-68,1016),(-301,-70,1019),
        (-325,-55,1015),(-342,-44,1007),(-357,-27,991),(-367,5,981),
        (-401,41,972),(-421,71,944),(-417,99,917),(-411,126,901)]}
LINES = {**{k:(6.8 if k.startswith('Throttle') else 9.4,v) for k,v in COOLERLINES.items()},
         'Radiator reservoir hose': (6, [P_(-573,-113,1052), P_(-573,-150,1054), P_(-560,-230,1064), P_(-520,-312,1078), P_(-501,-336,1072), P_(-501,-336,1052)])}
LINES = {k: (r, [[round(float(x), 1) for x in p] for p in q]) for k, (r, q) in LINES.items()}
def route(n): f = HERE+'/lc_cooling_lines.json'; r = json.load(open(f)).get(n) if os.path.exists(f) else None; return r or LINES[n][1]
def clip(a, d, r): turn('clip', a, N_(d), [(6,r+.1),(6,r+1.8),(15,r+1.8),(15,r+.1),(6,r+.1)], STEEL, 20)
def nip(a, d, r, l=22, m=STEEL): turn('nipple', a, N_(d), [(0,r-2),(0,r),(l-3,r),(l-2,r+.7),(l,r+.4),(l,r-2),(0,r-2)], m, 18)
X=(1,0,0)
def port(name,start,stop):
    # Rounded rectangular port common to the casting and the pump.
    def section(y,z,x):
        a=fillet(np.array([(-y,-z),(y,-z),(y,z),(-y,z)]),6,5)
        return np.array([INPORT+[x,b,h] for b,h in a])
    loft(name,[section(y,z,x) for y,z,x in ((12.7,11,start),(21,18,start),(21,18,stop),
             (12.7,11,stop),(12.7,11,start))],ALU,G,caps=False)

def flange(housing):
    a,b=(0,8) if housing else (-11,-3.3)
    u=N_(np.cross(HD,(0,0,1)))
    v=np.cross(HD,u)
    turn('seat',HA,HD,[(a,25),(a,35.8),(b,35.8),(b,25),(a,25)],ALU,42)
    for i in range(3):
        k=1.5+i*TAU/3
        p=HA+(u*math.cos(k)+v*math.sin(k))*41.4
        turn('ear',p,HD,[(a,4.1),(a,10),(b,10),(b,4.1),(a,4.1)],ALU,18)
        if housing:
            turn('stud',p,HD,[(-23,.1),(-23,3.25),(-22,3.92),(6,3.92),(6,.1)],STEEL,16)
            for t in np.arange(-22,-19,.95):
                turn('thread',p,HD,[(t,3.9),(t+.43,4.25),(t+.81,3.9)],STEEL,16)
        else:
            turn('flange',p,HD,[(-12,4),(-12,9),(-11,9),(-11,4),(-12,4)],BOLT,18)
            turn('nut',p,HD,[(-19,4),(-19,7.5),(-12,7.5),(-12,4),(-19,4)],BOLT,6)

# The two bolt positions straddle opposite corners of the FIPG bed.
HARDWARE=[(-344,-33,965,76),(-291,13,932,22)]
# Oblique Toyota pump plate RM000000V25003X, step 1. The view
# from the grille identifies two upper studs and one lower LH nut.
# Outline and depth fitted to a 2UZ-FE casting and WPT-800 gasket.
WBOLTS=[(-94,6),(-55,-29),(36,-50),(60,9),(120,-15)]
WSTUDS=[(-54,50),(45,49)]
WNUT=(97,-66)
WPROFILE=[(-146,-55),(-122,-21),(-100,18),(-68,49),(-54,61),(-42,54),(-11,55),(28,53),
          (50,61),(85,24),(115,5),(131,-10),(150,-46),
          (172,-68),(172,-82),(138,-68),(125,-69),(112,-73),
          (98,-78),(68,-58),(43,-60),(32,-61),(11,-52),
          (-39,-52),(-50,-42),(-60,-39),(-72,-44),(-77,-69),
          (-87,-84),(-120,-81)]
WOPEN=[(-126,-50),(-104,-10),(-82,15),(-52,40),(-28,47),(22,44),
       (37,24),(47,-2),(71,1),(93,-5),(115,-22),(128,-47),(117,-60),
       (99,-54),(76,-33),(55,-28),(28,-36),(0,-42),(-22,-39),
       (-42,-25),(-48,-6),(-71,-13),(-87,-35),(-87,-63),(-102,-73),(-122,-68)]

def pump_face(is_gasket):
    from lc_shields import circle
    from lc_lib import mesh,triangulate
    # Open through the gasket. The plate behind the pulley has
    # clearance for its pressed shaft and an inlet for the valley pipe.
    cutouts=[circle(y,z,4.5) for y,z in WBOLTS+WSTUDS+[WNUT]]
    if is_gasket:
        cutouts.append(fillet(WOPEN,10))
    else:
        cutouts.extend((circle(0,0,10),circle(-53,18,13.1)))
    uv,f=triangulate([fillet(WPROFILE,9),*cutouts],9)
    n=len(uv)
    a,b=(-265,-263.6) if is_gasket else (-273.4,-265.02)
    vertices=[(x,y,z+PZ) for x in (a,b) for y,z in uv]
    walls=set()
    for face in f:
        for i,j in zip(face,face[1:]+face[:1]):
            if (j,i) in walls:walls.remove((j,i))
            else:walls.add((i,j))
    faces=[r[::-1] for r in f]+[tuple(i+n for i in r) for r in f]
    faces.extend((i,j,j+n,i+n) for i,j in sorted(walls))
    mesh('pump flange',vertices,faces,STEEL if is_gasket else ALU,G,46,recalc=True)
    if is_gasket:
        a=fillet(WOPEN,10)
        tube('seal ridge',[(-265,y,PZ+z) for y,z in [*a,a[0]]],
             1.8,DARK,G,9,False,(1,.22),(1,0,0))
        return
    for y,z in ((-136,-51),(-81,-74),(-34,-46),(150,-49),(171,-75)):
        lathe_x('dowel',(0,y,PZ+z),[(4.3,-280),(10,-280),(10,-265.1),
                (4.3,-265.1),(4.3,-280)],ALU,G,19)

def pump():
    with part('Water pump',G,'estimated',40,'5 bolts, 2 stud bolts, 1 nut',
              'bolts 21, stud bolts and nut 18',(-1,0,0),'Timing belt; Water inlet housing'):
        pump_face(False)
        # Two scrolls cast into the flange, with an integral long foot.
        for shape in [[(-29,16),(-70,12),(-110,-30),(-125,-53),(-110,-78),
                       (-84,-74),(-73,-32),(-47,-16),(-20,-23)],
                      [(18,17),(52,26),(110,-2),(142,-43),(129,-68),(102,-62),
                       (78,-37),(35,-33),(16,-22)]]:
            scroll=prism('water gallery',fillet(shape,14),-281,-269,ALU,G,4,False,
                  lambda u,v,d:np.stack([d,u,v+PZ],-1))
            if shape[0][0]<0:
                # The valley pipe spigot enters the flange from behind.
                # Keep the adjacent scroll clear through the seal seat.
                from lc_lib import cut
                cut(turn('pocket',(-277.,-53,PZ+18),X,[(0,.1),
                    (.7,13.35),(8,13.35),(9,.1)],ALU,24),[scroll])
        tube('scroll', [(-275,y,PZ+z) for y,z in
              [(33,-10),(68,-11),(88,-18),(107,-32),(115,-48)]],
              [17,17,19,18,16],ALU,G,22,False,(1,.7),(1,0,0))
        tube('ear', [(-273,136,PZ-48),(-273,153,PZ-62),(-273,171,PZ-75)],
             [18,12,10],ALU,G,20,False,(1,.52),(1,0,0))
        turn('bearing boss',(0,0,PZ),X,[(-293,16.6),(-293,28),(-291,33),(-280,41),
                (-273,43),(-273,10),(-291,10),(-291,16.6),(-293,16.6)],ALU,38)
        for y,z,yy,zz in [(-140,-52,-94,6),(-94,6,-54,50),(-54,50,45,49),
                    (45,49,120,-15),(120,-15,152,-45),(152,-45,104,-63),
                    (-83,-74,-55,-29),(-94,6,-55,-29),(36,-50,97,-66)]:
            tube('flange rib',[(-276,y,PZ+z),(-276,yy,PZ+zz)],3.8,ALU,G,8)
        # Machine reliefs around the pump mounting features.
        for y,z in [(-94,6),(-54,50),(-55,-29),(45,49),(36,-50),(60,9),(97,-66)]:
            r=math.hypot(y,z)
            tube('radial rib',[(-290,y*31/r,PZ+z*31/r),(-286,y,PZ+z)],3.3,ALU,G,9)
        tube('rise',[(-279,-11,PZ+27),(-275,-9,925),(-274,-9,939)],15,ALU,G,22,False,(1,.68),(1,0,0))
        port('pump face',0,10)
        for x,y,z,length in HARDWARE:
            turn('boss',(-282,y,z),X,[(0,4.1),(0,10),(14,10),(14,4.1),(0,4.1)],ALU,18)
        for y,z in WBOLTS:
            lathe_x('boss',(0,y,PZ+z),[(4.2,-288),(10,-288),(10,-273),(4.2,-273),(4.2,-288)],ALU,G,20)
            bolt((-288,y,PZ+z),8,'x',-1,G,BOLT)
        for y,z in WSTUDS:
            lathe_x('boss',(0,y,PZ+z),[(4,-293),(11,-293),(11,-273),(4,-273),(4,-293)],ALU,G,20)
            lathe_x('stud',(0,y,PZ+z),[(.1,-349),(3.9,-348),(3.9,-265),(.1,-265)],STEEL,G,14)
            lathe_x('shoulder',(0,y,PZ+z),[(4,-301),(7.2,-301),(7.2,-293),(4,-293),(4,-301)],BOLT,G,6)
            for x in np.arange(-348,-337,1.6):
                lathe_x('thread',(x,y,PZ+z),[(3.8,0),(4.5,.55),(3.8,1.1)],STEEL,G,12)
        y,z=WNUT
        lathe_x('boss',(0,y,PZ+z),[(4,-283),(10,-283),(10,-273),(4,-273),(4,-283)],ALU,G,20)
        lathe_x('nut',(0,y,PZ+z),[(4,-290),(8,-290),(8,-283),(4,-283),(4,-290)],BOLT,G,6)
        lathe_x('end',(0,y,PZ+z),[(.1,-293),(3.95,-293),(3.95,-265),(.1,-265)],STEEL,G,14)
        # Drain and vent are different features in the inspection drawing.
        p=P_(-285,56,PZ-32)
        turn('weep channel',p,(0,0,-1),[(-10,3),(-10,6),(16,6),(17,5.7),(17,3),(-10,3)],ALU,20)
        turn('drain',p,(0,0,-1),[(10,.1),(10,3.1),(14,3.1),(14,.1)],DARK,18)
        turn('vent',(-285,-26,PZ-27),(0,-1,-1),[(-7,1.4),(-7,3.5),(5,3.5),(5,1.4),(-7,1.4)],ALU,16)
    with part('Water pump rotor', G, 'estimated', 40, 'pressed on the shaft', '', (1, 0, 0), 'Water pump'):
        from lc_timing import wp
        wp()
        x = EX(334); lathe_x('disk', (0, 0, PZ), [(.1,x-3),(33,x-3),(33,x),(.1,x)], RESIN, G, 36); lathe_x('shaft', (0, 0, PZ), [(.1,-293.65),(7,-293.65),(7,x+4),(.1,x+4)], STEEL, G, 16)
        for t in np.linspace(0, TAU, 7, endpoint=False): tube('vane', [(x+5, (9+24*k)*math.cos(t+k*.9), PZ+(9+24*k)*math.sin(t+k*.9)) for k in np.linspace(0, 1, 7)], 4.6, RESIN, G, 6, False, (1, .35), (1, 0, 0))
    with part('Water pump gasket',G,'estimated',40,out=(-1,0,0),move='Water pump'):
        pump_face(True)

def inlet():
    with part('Water inlet housing',G,'estimated',45,out=(-1,0,.4),
              move='Water inlet; Timing belt; Oil cooler hose, upper'):
        L=np.linalg.norm(HB-HA)
        turn('barrel',HA,HD,[(0,26),(0,35),(9,35),(17,30),(36,29),
              (L-42,21.5),(L-24,20),(L-16,16),(L,15),(L,11),(L-22,12),
              (L-42,16),(32,25),(0,26)],ALU,42)
        flange(True)
        # Two distinct joints. The housing slides axially into the
        # crossover at one end and seals against the pump beside it.
        from lc_lube import hollow
        hollow('bent spigot',lc_heating.bend([HA+HD*(L-13),
          (-306,39,951),SPIGOT-[8,0,0],SPIGOT],9),10,14,ALU,G,24)
        turn('groove',SPIGOT,X,[(-4,10),(-4,14),(1,14),(1,11.3),
             (6,11.3),(6,14),(10,14),(10,10),(-4,10)],ALU,28)
        port('sealing face',-9,-.9)
        hollow('transfer',[(-315,-12,965),(-309,-9,955),(-299,-9,950),(-290,-9,950)],12.75,17,ALU,G,24)
        # Two casting ribs tie the port to the tapered barrel.
        for k in (-1,1):
            tube('rib',[(-331,k*14-9,972),(-309,k*17-9,944),(-290,k*17-9,935)],
                 3.4,ALU,G,10)
        stub=np.array(COOLERLINES[OCUPPER][-1])
        unit=N_(COOLERLINES[OCUPPER][-2]-stub)
        tube('cooler stub',[HB-6*HD,HB+[5,4,-5],stub-unit*4,stub],7,STEEL,G,18)
        nip(stub,unit,6.65,15)
        for x,y,z,length in HARDWARE:
            turn('boss',(x,y,z),X,[(0,4.1),(0,10),(-283-x,10),
                 (-283-x,4.1),(0,4.1)],ALU,18)
            bolt((x,y,z),8,'x',-1,G,BOLT)
    with part('Water inlet housing O-ring',G,'estimated',42,out=(1,0,0),move='Water inlet housing'):
        turn('seal',SPIGOT,X,[(3.5+2.2*math.cos(t),13.4+2.2*math.sin(t))
                  for t in np.linspace(0,TAU,15)],RUBBER,30)
    with part('Water inlet housing seal packing',G,'estimated',42,out=(-1,0,0),move='Water inlet housing'):
        contour=fillet(np.array([(-16,-14),(16,-14),(16,14),(-16,14)]),5.8,5)
        tube('seal bead',[INPORT+[-.45,y,z] for y,z in [*contour,contour[0]]],
              1.23,DARK,G,10,False,(1,.39),up=(1,0,0))
    with part('Thermostat', G, 'estimated', 45, 'held by the water inlet', '', tuple(-HD), 'Water inlet'):
        # wax element in the middle; main valve toward the radiator hose, bypass valve toward the engine
        turn('frame', HA, HD, [(-3,25),(-3,27.6),(-.6,27.6),(-.6,22),(-9,17),(-9,15.5),(1,21),(-3,25)], BRASS, 34); turn('valve', HA, HD, [(-2,.1),(-2,20.5),(.6,20.5),(1.4,8),(1.4,.1)], BRASS, 30); turn('wax', HA, HD, [(-6,.1),(-6,6),(4,6),(4,9.5),(30,9.5),(32,6),(40,6),(40,.1)], COPR, 22); turn('bypass valve', HA, HD, [(40,.1),(40,15),(42.4,15),(42.4,.1)], BRASS, 26)
        u = N_(np.cross(HD, (0, 0, 1))); v = np.cross(HD, u); tube('spring', [HA+HD*(3+30*k)+(u*math.cos(k*TAU*4.5)+v*math.sin(k*TAU*4.5))*(17-4*k) for k in np.linspace(0, 1, 90)], 1.3, STEEL, G, 8); [tube('leg', [HA+HD*1+u*s*22, HA+HD*30+u*s*16], 2.2, BRASS, G, 6) for s in (-1, 1)]
        # Index detail points vertically up in the plane of the seat.
        swivel=HA-v*23
        turn('jiggle pin',swivel,HD,[(-7,.1),(-7,2.9),(-5.5,3.2),(-4,1.1),(3,1.1),
             (3,2.9),(4.6,2.9),(5,.1)],COPR,16)
        turn('vent',swivel,HD,[(-3,1.5),(-3,4),(-.4,4),(-.4,1.5),(-3,1.5)],BRASS,14)
    with part('Thermostat gasket', G, 'estimated', 45, 'use a new one', '', tuple(-HD), 'Water inlet'): turn('ring', HA, HD, [(-3.3,25),(-3.3,30),(0,30),(0,25),(-.45,25),(-.45,27.75),(-3.1,27.75),(-3.1,25),(-3.3,25)], RUBBER, 36)
    with part('Water inlet', G, 'estimated', 45, '3 nuts', '19', tuple(-HD), 'Radiator hose, lower'):
        from lc_lube import hollow
        flange(False)
        # Expand at the thermostat for the frame and bypass valve.
        turn('seat neck',HA,HD,[(-24,17),(-24,21),(-11,30),(-10,30),(-10,24),
             (-14,24),(-20,18),(-24,17)],ALU,32)
        hollow('inlet neck',lc_heating.bend([HA-HD*23,HA-HD*30,
               INL+[14,14,-4],INL],8),16.8,21,ALU,G,30)
        turn('hose barb',INL,-IN_AXIS,[(-19,16),(-19,18),(-16,19),(-13,18),(1,18),(1,16),(-19,16)],ALU,24)
# Centerline shared by the steel water pipe and its coolant overlay.
# The seal groove is inside the 13.1 mm radius inlet of the pump
# flange. Keep the adjacent engine wire clip on the original datum.
BYPASS=[(-273.22,-53,PZ+18),(-258.7,-53,PZ+18),(-246,-54,PZ+16),(-237,-58,883),
        (-203,-77,874),(-184,-81,869),(-91,-81,865),(84,-81,867),
        (175,-79.4,869),(212,-88,875),(245,-94,875),(304,-108,874),(327,-94,880),(327,-61,898),
        (325,-52,925),(325,-52,980)]
def joints():
    for n, x, tq in (('front', JF, 1), ('rear', JR, -1)):
        with part(f'Water bypass joint, {n}', G, 'traced', 45, '4 nuts', '18', (-tq, 0, .3)):
            # The front bridge stops short of the two OCVs. A
            # narrower footprint clears the CMP body on the LH side.
            reach=109 if n=='front' else 150
            if n=='front':
                # The center passes behind the water pump. The ECT
                # boss and short hose connection face forward.
                pipe('wb',[(x,-reach,JZ),(-250,-84,JZ),(-239,-43,JZ+4),
                    (-241,59,JZ+4),(x,reach,JZ)],14,ALU,G,22,step=6)
                tube('sender web',[(x+22,-60,JZ+4),(x+11,-60,JZ+9)],6.2,ALU,G,18)
                turn('sender boss',(x,-60,JZ),(0,0,1),[(5,6.25),(5,11),(15,11),
                      (16.45,10.6),(16.45,6.25),(5,6.25)],ALU,24)
                tube('neck',[SPIGOT+[17,0,0],(-249,39,941),(-241,39,JZ+4)],14,ALU,G,22)
            else:
                tube('wb', [(x,-reach,JZ),(x,reach,JZ)],19,ALU,G,20)
            for s in (-1,1):
                y=s*reach
                a0=x+2.2 if n=='front' else x
                dx,dy=(15,13) if n=='front' else (26,18)
                box('ear',(a0-dx,y-dy,JZ-22),(a0+dx,y+dy,JZ+20),ALU,G,5)
                for k in (-1,1):
                    a=a0+k*(8 if n=='front' else 16)
                    y=s*(reach-9*k if n=='front' else reach)
                    lathe_v('stud',(a,y,JZ),[(.1,18),(4,18),(4,31),(.1,31)],STEEL,G,16)
                    lathe_v('nut',(a,y,JZ),[(4,20),(8.4,20),(8.4,27),(4,27),(4,20)],BOLT,G,6)
                    lathe_v('flange',(a,y,JZ),[(4,20),(10,20),(10,21.4),(4,21.4),(4,20)],BOLT,G,16)
            if n=='front':
                turn('inlet socket',SPIGOT,X,[(-1,15.75),(-1,19.7),(14,19.7),
                     (17,18),(17,15.75),(-1,15.75)],ALU,30)
                # The radiator neck is integral with the front joint.
                path=lc_heating.bend([(x,97,JZ+3),(x-8,98,JZ+24),
                                 (x-23,97,977),OUT+[14,0,0],OUT],14)
                from lc_lube import hollow
                hollow('outlet neck',path,15.7,19,ALU,G,24)
                turn('hose barb',OUT,X,[(-19,16),(-19,18.5),(-16,19),(-13,18),
                     (1,18),(1,16),(-19,16)],ALU,24)
                tube('throttle branch',[(x-3,-110,JZ),TBF-[0,0,10],TBF],7,ALU,G,18)
                nip(TBF,(0,0,1),4.9,15)
            else:
                p=P_(x,40,JZ+10)
                turn('outlet standpipe',p,(0,0,1),[(0,7.5),(0,11),(8,11),(14,9.5),
                     (68,9.5),(71,9),(71,7.5),(0,7.5)],STEEL,20)
                nip(P_(x,40,1007),(0,0,1),7.7,21)
    with part('Front water bypass joint gaskets',G,'estimated',42,out=(0,0,1),move='Water bypass joint, front'):
        for s in (-1,1):
            p=P_(JF+2.2,s*109,JZ-23)
            turn('face',p,(0,0,1),[(0,8.2),(0,13),(1,13),(1,8.2),(0,8.2)],STEEL,24)
            turn('bead',p,(0,0,1),[(-.2,8.3),(-.2,9.5),(1.1,9.5),(1.1,8.3)],DARK,24)
            for k in (1,-1):
                turn('tab',p+[8*k,-9*s*k,0],(0,0,1),[(0,4),(0,7),(1,7),(1,4)],STEEL,18)
    with part('Rear water bypass joint gaskets',G,'estimated',42,out=(0,0,1),move='Water bypass joint, rear'):
        for y in (-150,150):
            p=P_(JR,y,JZ-23)
            turn('facing',p,(0,0,1),[(0,10),(0,16),(1,16),(1,10)],STEEL,28)
            turn('bead',p,(0,0,1),[(-.3,10.6),(-.3,12.5),(1.2,12.5),(1.2,10.6)],DARK,28)
            for k in (1,-1):
                turn('tab',p+[16*k,0,0],(0,0,1),[(0,4.5),(0,10),(1,10),(1,4.5)],STEEL,20)
    with part('Water bypass pipe',G,'estimated',40,out=(0,0,1),move='Intake manifold; Heater hose, outlet tee to engine'):
        q=BYPASS
        pipe('heater return',q[1:-1]+[(325,-52,977.45)],10.5,STEEL,G,20,step=8)
        p=P_(*q[0])
        turn('nose',p,(1,0,0),[(0,8),(0,11.42),(2.08,11.42),
            (2.48,10.0),(5.91,10.0),(6.42,11.42),(10.8,11.42),
            (12.45,10.5),(16.,10.5),(16.,8)],STEEL,28)
        # Seat the bead in the hollow outlet hose, following its axis.
        turn('nipple',q[-1],(0,6,55),[(-5,5.6),(-5,7.26),(16,7.26),
            (17.2,7.50),(19,7.50),(20,7.26),(21,7.26),(21,5.6)],STEEL,20)
        # One nut secures the bracket. The clip sits on its upright.
        box('ear',(163,-108,874),(186,-86,878),STEEL,G,1.4)
        lathe_v('stud',(175,-99,874),[(.1,-5.1),(3.9,-5.1),(3.9,14),(.1,14)],BOLT,G,14)
        lathe_v('nut',(175,-99,874),[(4,4),(8.5,4),(8.5,10.5),(4,10.5),(4,4)],BOLT,G,6)
        box('tab',(162,-88,876),(174,-83,892),STEEL,G,1)
        turn('clip',(168,-85,896),(1,0,0),[(-5,4.8),(-5,7),(5,7),(5,4.8)],BLACK,16)
    with part('Water bypass pipe O-ring',G,'estimated',38,out=(-1,0,0),move='Water bypass pipe'):
        turn('seal',P_(*BYPASS[0]),(1,0,0),[(4.18+1.64*math.cos(t),11.49+1.34*math.sin(t))
                    for t in np.linspace(0,math.tau,15)],RUBBER,28)
    with part('Engine coolant temperature sensor', G, 'estimated', 50, 'threads into the front water bypass joint', '20', (0, 0, 1)):
        p = P_(JF,-60,JZ+18)
        lathe_v('sender body',p,[(.1,-14),(4.3,-14),(4.6,-13),(4.6,-12),(5.6,-11),
             (5.6,0),(10,0),(10,2),(7,2),(7,11),(.1,11)],BRASS,G,20)
        lathe_v('hex',p,[(6.5,2),(10.7,2),(10.7,9.3),(6.5,9.3),(6.5,2)],BRASS,G,6)
        for k in np.arange(-11,-1,1.25):
            lathe_v('thread',p,[(5.55,k),(5.99,k+.5),(5.55,k+1)],BRASS,G,18)
        box('base',tuple(p+[-9,-7,10]),tuple(p+[9,7,19]),DARK,G,3)
        for i in (-1,1):
            box('socket',tuple(p+[i*8-1,-6,15]),tuple(p+[i*8+1,6,34]),DARK,G,1)
            box('wall',tuple(p+[-8,i*6-1,15]),tuple(p+[8,i*6+1,34]),DARK,G,1)
            box('contact',tuple(p+[i*3-1,-.55,19]),tuple(p+[i*3+1,.55,31]),BRASS,G,.3)
        box('latch',tuple(p+[-10,-3,21]),tuple(p+[-8,3,28]),DARK,G,.6)
    with part('Coolant temperature sensor gasket',G,'estimated',38,out=(0,0,1),move='Engine coolant temperature sensor'):
        turn('packing',p,(0,0,1),[(-1.55,6.15),(-1.55,9.8),(0,9.8),(0,6.15),(-1.55,6.15)],COPR,24)
# The tank ports stay on the radiator support. The other ends are
# mounted on the moving inlet and crossover. Lead each hose past the
# swept fan on its own side of the shroud before turning to the tank.
SHIFT=P_(ENGINE,0,0)
LOWER=[INL+SHIFT,P_(-393+ENGINE,-156,997),
       P_(-424+ENGINE,-186,977),P_(-432+ENGINE,-235,918),
       P_(-445+ENGINE*.85,-304,792),P_(-459+ENGINE*.60,-314,675),
       P_(-471+ENGINE*.45,-298,612),P_(-488+ENGINE*.30,-292,589),
       P_(-511+ENGINE*.15,-290,581),P_(-544,-290,579)]
# Owner scan: quick rise from the engine, then a longer run toward
# the radiator. Keep the two clamp seats and clearance to the A/C hose.
UPPER=[OUT+SHIFT,P_(-379+ENGINE,96,999),P_(-405+ENGINE,128,1025),
       P_(-417+ENGINE,208,1042),P_(-447+ENGINE,260,1055),
       P_(-463+ENGINE*.65,281,1054),P_(-495+ENGINE*.35,295,1033),
       P_(-544,300,1020)]

def installed_ends():
    return dict(PZ=PZ,OUT=UPPER[0].tolist(),INL=LOWER[0].tolist(),
                JF=JF+ENGINE,JR=JR+ENGINE,JZ=JZ,
                EX=[EX(k)+ENGINE for k in (330,345)])

def radiator_path(q):
    # The overlay and the rubber wall must follow the same eased curve,
    # including the two cylindrical portions under the spring clamps.
    from lc_front_coolers import sleeved_path
    from lc_lib import curve
    axis=IN_AXIS if q is LOWER else (-1,0,0)
    return sleeved_path(curve(q,6),46,(axis,26),((1,0,0),32))

def upper_marker(p):
    # The paper tag visible on the owner's hose reads 16571-50150.
    # Keep it on the upper surface and facing the engine, as fitted.
    from lc_lib import mesh
    from lc_controls import label,PRINT
    paper=newmat('Hose identification tag',(220,211,183),0,.71)
    s=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    mid=np.interp(190,p[:,1],s)
    def point(u,v,r):
        run=mid-u
        i=np.clip(np.searchsorted(s,run)-1,0,len(p)-2)
        a=(run-s[i])/(s[i+1]-s[i])
        center=(1-a)*p[i]+a*p[i+1]
        direction=N_((1-a)*(p[i-1]-p[i+1])+a*(p[i]-p[i+2]))
        up=N_(np.cross(direction,[0.,0.,1.]))
        normal=np.cross(up,direction)
        return center+r*(normal*np.cos(v/22)+up*np.sin(v/22))
    rows=15
    verts=[point(u,v,22.28) for u in np.linspace(-29,29,21)
                             for v in np.linspace(-12,12,rows)]
    faces=[(j,j+1,j+rows+1,j+rows) for j in range(len(verts)-rows)
                                       if (j+1)%rows]
    mesh('hose tag',verts,faces,paper,G)
    tag=label('16571-50150',(0,0,0),5.4,49,PRINT,(1,0,0),(0,1,0),G)
    for v in tag.data.vertices:
        q=point(v.co.y*1000,v.co.x*1000,22.65)
        v.co=(q[1]/1000,q[0]/1000,q[2]/1000)
    tag.data.update()

def radiator():
    from lc_lube import hollow
    for level,q,r,i,d in (('upper',UPPER,22,18.9,1),('lower',LOWER,23,18.5,-1)):
        with part('Radiator hose, '+level,G,'estimated',45,'Two spring clips','',(0,0,d)):
            p=radiator_path(q)
            hollow(level+' hose',p,i,r,HOSE,G,26)
            if q is UPPER:
                upper_marker(p)
            lc_heating.clip(p[0],p[1]-p[0],r)
            lc_heating.clip(p[-1],p[-2]-p[-1],r)
    for s, n in ((1, 'L'), (-1, 'R')):
        # EPC 11415A is the removable plug inside 11415. The
        # coolant-replacement torque applies only to that plug.
        p=P_(150,s*195.4,739.8)
        d=N_((0,s*.8,-.6))
        with part(f'Engine drain cock {n}',G,'estimated',60,out=(0,s,0)):
            turn('body',p,d,[(-.5,5.6),(-.5,11),(3,11),(3,9),(19,9),
                 (19,5.6),(-.5,5.6)],BRASS,20)
            turn('union',p,d,[(3,9),(3,11.6),(12,11.6),(12,9),(3,9)],BRASS,6)
            turn('drain pipe',p+d*13,(0,0,-1),[(6.8,2.7),(6.8,4.4),(22,4.4),
                 (23,5),(25,4.4),(25,2.7),(6.8,2.7)],BRASS,18)
        with part(f'Engine drain plug {n}',G,'estimated',60,out=tuple(d)):
            turn('plug',p,d,[(1,2.5),(1,4),(9,4),(10,5.1),(20,5.1),
                            (20,2.5),(1,2.5)],BRASS,16)
            for a in np.arange(10,18,1.25):
                turn('thread',p,d,[(a,5),(a+.57,5.6),(a+1.25,5)],BRASS,16)
            turn('hex',p,d,[(19,2.5),(19,7.5),(26,7.5),(26,2.5),(19,2.5)],BRASS,6)
    oil_cooler()
    cooler_pipe()

def oil_cooler():
    # RM00000110G001X and RM00000110F001X. The through bolt retains
    # the cooler and presents the service thread for the spin-on filter.
    with part('Engine oil cooler', G, 'estimated', 45, out=tuple(OD),
              move='Oil filter; Oil cooler hose, block side; Oil cooler hose, lower; Oil cooler union bolt; Oil cooler plate washer'):
        for k in range(5):
            turn('plate', OC-OD*(24-4.6*k), OD, [(0,20),(0,45),(1,47),
                 (3,47),(4,45),(4,20),(0,20)], STEEL,36)
        turn('hub',OC,OD,[(-28,10.4),(-28,40),(-24,40),(-24,20),
             (-1.6,20),(-1.6,40),(0,40),(0,17.6),(-13,17.6),(-13,10.4),(-28,10.4)],ALU,36)
        for p,name in ((OA,'Oil cooler hose, block side'),(OB,'Oil cooler hose, lower')):
            d=N_(np.array(COOLERLINES[name][1])-p)
            tube('spout base',[p-24*N_(p-OC),p-d*5,p],7.5,STEEL,G,16)
            nip(p,d,6.7,16)
    with part('Oil cooler O-ring',G,'estimated',45,out=tuple(OD),move='Engine oil cooler'):
        turn('seal',OC,OD,[(-30,32),(-30,34),(-29,35),(-28,34),(-28,32),
             (-29,31),(-30,32)],RUBBER,32)
    with part('Oil cooler union bolt',G,'estimated',45,out=tuple(OD),move='Oil filter'):
        turn('tube',OC,OD,[(-38,6.4),(-38,9.5),(-12,9.5),(-11,10),
             (-3,10),(-2,8.7),(13,8.7),(14,8),(14,6.4),(-38,6.4)],STEEL,25)
        turn('hex',OC,OD,[(-11,10),(-11,15.4),(-2,15.4),(-2,10),(-11,10)],STEEL,6)
        for i in range(9):
            a=1+i*1.35
            turn('crest',OC,OD,[(a,8.7),(a+.45,9),(a+.8,8.7)],STEEL,18)
    with part('Oil cooler plate washer',G,'estimated',45,out=tuple(OD),move='Oil cooler union bolt'):
        turn('washer',OC,OD,[(-13,10.2),(-13,17.1),(-11,17.1),(-11,10.2),(-13,10.2)],STEEL,28)
def cooler_return_union():
    # 15777 ends behind the metal pipe at the front face of the
    # cylinder block. Descriptive location, not a separate service PID.
    p=np.array(COOLERLINES['Oil cooler hose, block side'][-1])
    d=N_(np.array(COOLERLINES['Oil cooler hose, block side'][-2])-p)
    tube('cooler connection',[(-252,123,772),(-261,123,772),p],7.7,STEEL,G,18)
    nip(p,d,6.6,17)

def cooler_pipe():
    from lc_lube import hollow
    from lc_lib import curve
    path=curve(OCPIPE,4)
    with part(PIPENAME,G,'estimated',45,out=(-1,0,.25),
              move='Drive belt; Oil cooler hose, lower; Oil cooler hose, upper; Throttle body water hose, pipe'):
        hollow('bent return pipe',path,5.75,7,STEEL,G,20)
        b=COOLERLINES['Throttle body water hose, pipe'][-1]
        nip(OCTEE,np.subtract(b,OCTEE),4.85,36)
        for p in (path,path[::-1]):
            d=N_(p[0]-p[1])
            turn('bead',p[0],d,[(-4,6.8),(-2,7.65),(.1,7.2),(.1,6.8)],ALU,18)
        for o,k,base in [((-404,148,746),(-403,129,756),-351),
                         ((-407,146,895),(-404,174,891),-381)]:
            cap=k[1]>130
            tube('tab',[o,k],8.6,STEEL,G,12,squash=(.19,1),up=(0,0,1))
            lathe_x('standoff',(0,*k[1:]),[(3.4,k[0]+1),(6,k[0]+1),
               (6,base),(3.4,base),(3.4,k[0]+1)],ALU,G,18)
            bolt((k[0]-2,*k[1:]),6,'x',-1,G,BOLT,'cap nut' if cap else 'bolt')
            if cap:
                lathe_x('dome',k,[(.1,-10),(2.8,-9.8),(4.3,-8),
                     (4.3,-5),(.1,-5)],BOLT,G,14)
    # Hose-to-pipe clip locations are visual estimates.
def hoses():
    from lc_lube import hollow
    for n,(r,_) in LINES.items():
        q=np.array(route(n),float)
        with part(n,G,'estimated',60,'2 spring clips','',(0,0,1)):
            hollow('hose',q,r-(2.6 if r>8 else 1.9),r,HOSE,G,18)
            for p in (q,q[::-1]):
                lc_heating.clip(p[0],p[1]-p[0],r,-1 if 'pipe' in n else 1)
SECTIONS = [pump, inlet, joints, radiator, lc_heating.heating, hoses]
