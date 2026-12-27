"""Engine electrical units: engine ECU, sensors on the engine and exhaust, grounds of the engine wire.
Connector references: EM0011U and RM0010U SFI Terminals of ECM. Earlier placement references: Toyota EWD602E sheets E 58, 59, 67, 102, 110 (left hand drive, 2UZ-FE). The sheets have no
dimensions, so the places are estimates (50 to 100 mm); the timing pulleys they point at are traced."""
from lc_panels import *
from lc_lib import part, lathe_v, lathe_x, bolt, pipe
from lc_mat import BRASS, RESERV as WHITE
from lc_engine import ALU, CAST, HOSE, BOLT, COPPER, EX, CZ, BY, BZ, BK, CYL
from lc_frame import turn
G = 'Engine electrical'; P_ = lambda *a: np.array(a, float); N_ = lambda v: np.array(v, float)/np.linalg.norm(v)
ECU = P_(908,-430,960)
CMP = P_(-286, BY(2393)-99, BZ(258)-15)       # camshaft position sensor, beside the left camshaft timing pulley
CKP = P_(-330.5, 55, CZ-38)                      # crankshaft position sensor, beside the crankshaft timing pulley
KN = [P_(-55,44,CZ+168),P_(-19,-44,CZ+168)]     # knock sensors, on the block between the banks (bank 1 is the left bank)
from lc_exhaust_path import START,HT
from lc_exh_joint import pickup
import lc_probe_leads as probes
# RM0000018C6000X, RM0000018C7000X. The downstream probe
# screws into the converter body. Use the same boss centre as lc_exh.
O1,O1D=zip(*(pickup(s) for s in (1,-1)))
O2=[P_(START+132,s*286,HT)+N_((0,-s*.43,.9))*34 for s in (1,-1)]
# RM00000110G001X. The gauge sender projects beside the filter base.
OPS = P_(-212,141,614)
OPD = N_((.18,.94,-.29))
# The CMP sensing tip sits inboard. C31 is on the front of the cover,
# separated from that tip by the sensor's own molded cable and grommet.
C31 = P_(-392,132,936)
VSV = P_(-117,159,1069); NOI = P_(76,284,1022); NOI5 = P_(-108,-293,1021)
def out(p, d, l): return p+N_(d)*l
O2D = [(0, -s*.43, .9) for s in (1, -1)]
EO, EN = P_(-258,265,808), P_(20,70,835)      # ground points on the engine
# Tail of each plug on the engine harness. The C3 pickup is radial,
# with the plug turned back toward the top of the lower cover.
C3_D=P_(0,.8,-.6)
C3_UP=P_(0,.6,.8)
CON = dict(cmp=C31+[0,0,23], ckp=CKP+C3_D*17+C3_UP*39, k1=KN[0]+[34,0,9], k2=KN[1]+[-34,0,9], 
           ops=OPS+OPD*56, vsv=VSV+[0,0,-24], noi=NOI+[0,-18,12], noi5=NOI5+[0,18,12])
CON.update(probes.endpts())
def units():
    with part('Engine ECU',G,'estimated',75,'3 mounting screws','5.5',(1,0,0),
              'Glove compartment door; Lower No.2 panel'):
        import lc_cabin_wiring
        lc_cabin_wiring.ecm()

def crank_pickup():
    # RM0000017FU001X, RM0000017FR001X, EM0011U ECS 9 and
    # 90919-05035. The pickup faces the 34-tooth NE plate.
    from lc_engine_plugs import connector
    p=CKP
    d=C3_D
    a=C3_UP
    u=P_(1,0,0)
    with part('Crankshaft position sensor',G,'estimated',60,'1 bolt','6.5',tuple(d)):
        turn('pickup',p,d,[(-14.2,.1),(-14.2,6.25),(-13.4,6.65),(-2,6.65),
             (-2,6.25),(2.4,6.25),(2.4,.1)],STEEL,25)
        turn('seal',p,d,[(-.55+1*math.sin(t),6.58+.85*math.cos(t))
             for t in np.linspace(0,math.tau,11)],RUBBER,23)
        turn('collar',p,d,[(.7,.1),(.7,7.08),(2.5,7.08),(2.5,10.6),
             (7.6,10.6),(7.6,9),(18,9),(20,8.2),(20,.1)],BLACK,22)
        loft('tab',[[p+d*h+u*x+a*y for x,y in ((0,-8),(18,-7),(18,7),
             (0,8))]for h in (2.5,7.6)],BLACK,G,.75)
        turn('eye',p+u*18,d,[(2.5,4.4),(2.5,7.25),(7.6,7.25),(7.6,4.4)],BLACK,20)
        turn('bush',p+u*18,d,[(2.5,3.2),(2.5,5.15),(7.8,5.15),(7.8,3.2)],ALU,20)
        turn('fastener flange',p+u*18,d,[(7.8,0),(7.8,6.3),(9,6.3),(9,0)],STEEL,18)
        turn('bolt',p+u*18,d,[(-7,.1),(-7,2.8),(9,2.8),(9,5.6),(13,5.6),(13,.1)],BOLT,6)
        connector('C3','Engine wire',p+d*17+a*12,u,d,CON['ckp'],17,13,
                  {1:'L',2:'G'},11)

def lam(n, p, d, side):
    d = N_(d)
    u=N_(np.cross(d,[0,1,0]))
    base='exhaust manifold' if n.startswith('Air-fuel') else 'converter housing'
    with part(n, 'Exhaust', 'estimated', 45, 'threads into the '+base, '44', tuple(d)):
        # The bosses remain on their parent castings. Each probe has a
        # shielded tip, hexagon, crimp, insulator and lead relief.
        turn('tip',p,d,[(3,.1),(3,4.6),(5,6.2),(20,6.2),(20,.1)],STEEL,24)
        for t in (6,10,14):
            for w in np.linspace(0,math.tau,7,endpoint=False):
                v=u*math.cos(w)+np.cross(d,u)*math.sin(w)
                turn('slot',p+d*t,v,[(6,.1),(6,1),(6.4,1),(6.4,.1)],DARK,6)
        turn('shell',p,d,[(17,.1),(17,8),(19,8.6),(28,8.6),
            (29,11.4),(31,11.4),(31,.1)],STEEL,20)
        for u in range(18,29,2):
            turn('thread',p,d,[(u,8.5),(u+.9,9),(u+1.7,8.5)],ALU,20)
        turn('nut',p,d,[(31,.1),(31,12.7),(40,12.7),(40,.1)],STEEL,6)
        turn('body',p,d,[(40,.1),(40,10.1),(43,10.1),(45,9),(62,9),(63,9.5),
             (66,9.5),(70,8.1),(72,8.1),(74,9),(76,7),(92,6),(92,.1)],ALU,20)
        turn('sleeve',p,d,[(92,.1),(92,5),(104,4),(104,.1)],RUBBER,14)
        code=('A50' if side=='L' else 'A51') if n.startswith('Air-fuel') else ('H6' if side=='L' else 'H12')
        probes.lead(code,p+d*103.8)
def sensors():
    with part('Camshaft position sensor',G,'estimated',40,'bolt and stud bolt','7.5',(0,-.6,-.8),'Timing belt cover No.3 L'):
        # Upright target on the back of the left-bank pulley. Keep the
        # winding behind the belt. The probe tip points at the target rim.
        tip=P_(-293.1,139.3,CZ+257)
        pipe('pickup',[tip,(-293.1,133,CZ+257),tuple(CMP)],4.2,BLACK,G,16)
        d=P_(0,-.6,-.8)
        turn('body',CMP,d,[(0,.1),(0,7.3),(24,7.3),(24,.1)],BLACK,18)
        turn('ear',CMP+[0,-10,10],(1,0,0),[(-3,.1),(-3,9),(3,9),(3,.1)],STEEL,16)
        bolt(tuple(CMP+[-3,-10,10]),6,'x',-1,G,BOLT)
        # RM0000018KC000X, second drawing, and RM000000SLE004X.
        # Bolt, mounting flange and the distinct hex-base stud.
        box('flange',(-289,106,901),(-283,129,932),BLACK,G,2)
        turn('ear',CMP+[0,-11,-10],(1,0,0),[(-3,3.3),(-3,8),(3,8),(3,3.3)],STEEL,16)
        s=CMP+[0,-11,-10]
        turn('stud',s,(1,0,0),[(-20,.1),(-20,2.8),(-9,2.95),(8.6,3),(8.6,.1)],STEEL,13)
        turn('hex',s,(1,0,0),[(-10,2.9),(-10,5.8),(-3,5.8),(-3,2.9)],BOLT,6)
        pipe('pickup tail',[tuple(CMP+d*23),(-293,109,889),(-314,125,885),
             (-337,139,887),(-351,139,887),(-365,140,888),(-381,137,897),
             (-391,132,908),(-392,132,916)],3.2,RUBBER,G,11,False,9)
        lathe_x('grommet',(-359,139,887),[(3.3,-6),(9.5,-6),(10.5,-3),
             (7,-2.4),(7,2.4),(10.4,3),(10.4,6),(3.3,6)],BLACK,G,18)
        # The OBD signal is G2. C34/C35 report individual cam timing.
        # The C31 plug remains on the harness when the pickup is removed.
        lathe_v('ferrule',(-392,132,914),[(3.1,-7),(4.6,-7),(5,2),(3,2)],BLACK,G,12)
        box('retaining lug',(-386,122.8,919),(-380.08,126,933),BLACK,G,.7)
        from lc_engine_plugs import connector
        connector('C31','Engine wire',C31,P_(0,1,0),P_(-1,0,0),
                  CON['cmp'],19.6,16,{1:'G',2:'R',3:'L-R'},22)
    crank_pickup()
    for i, s in enumerate('LR'):
        # RM0000017G4001X. Viewed from above with the nose toward
        # the left, bank one faces aft and bank two faces forward.
        with part(f'Knock sensor {s}', G, 'estimated', 42, out=(0,0,1),move='Intake manifold; Air injection pump'):
            a=KN[i]
            sign=1 if s=='L' else -1
            lathe_v('case',a,[(5,0),(10.9,0),(11,2),(14.7,3),(15,4),(15,15),
                (12,16),(11,17),(11,19),(5,19),(5,0)],BLACK,G,30)
            lathe_v('insert',a,[(4.3,-.1),(8.25,-.1),(8.25,19.1),
                (4.3,19.1),(4.3,-.1)],STEEL,G,22)
            lathe_v('stud',a,[(.1,-6),(4,-6),(4,28),(3.2,29),(.1,29)],STEEL,G,16)
            lathe_v('nut',a,[(4,19.1),(8.6,19.1),(8.6,26.2),(4,26.2),(4,19.1)],BOLT,G,6)
            lathe_v('flange',a,[(4,19),(10,19),(10,20.3),(4,20.3),(4,19)],BOLT,G,18)
            def rect(name,d1,d2,y,z,h,m):
                x0,x1=sorted((sign*d1,sign*d2))
                box(name,a+[x0,-y,z],a+[x1,y,z+h],m,G,1.4)
            rect('two-pin socket',10.4,24,8,2.6,12.3,BLACK)
            rect('shell',21,32,7.2,3.7,10.6,DARK)
            rect('latch',17,29,3.6,14.5,2.7,BLACK)
            for y in (-2.3,2.3):
                tube('seal',[a+[sign*31,y,9],a+[sign*36,y,9]],2.2,WHITE,G,10)
        lam(f'Air-fuel ratio sensor {s}', O1[i], O1D[i], s); lam(f'Oxygen sensor, between catalyst bricks {s}', O2[i], O2D[i], s)
    with part('Oil pressure sender', G, 'estimated', 55, out=tuple(OPD)):
        turn('thread',OPS,OPD,[(-12,.1),(-12,5),(-1,5.5),(1,6),(1,.1)],BRASS,16)
        turn('hex',OPS,OPD,[(0,.1),(0,12.4),(8,12.4),(8,.1)],STEEL,6)
        turn('can',OPS,OPD,[(7,.1),(7,13),(9,17),(12,18.5),(14,19.5),
             (16,19.5),(16,18),(33,18),(36,16),(38,11),(38,.1)],STEEL,24)
        turn('insulator',OPS,OPD,[(38,.1),(38,9.3),(42,9),(43,5.5),(49,5.5),(49,.1)],BLACK,18)
        turn('O2',OPS,OPD,[(48,.1),(48,2.1),(54,2.1),(54,4),(56,4),(56,.1)],BRASS,16)
    # No wired level sender on this U.S. application. EM0011U shows
    # O2 (gauge pressure). The oil level is read at the dipstick.
    with part('Purge valve (VSV for EVAP)', 'Fuel', 'estimated', 80, '1 bolt', '18',
              (0, 0, 1), 'V-bank cover'):
        import lc_evap
        lc_evap.purge(VSV)
    # Both ends of the selector shaft are built together in lc_a750.selector().
    # EM0011U 2UZFEL-P2 engine plate, IS sheet 2. Compact two-wire
    # suppressors in gray sockets on each coil loom. Position along
    # the bundle and external proportions are representative.
    for name,p,s in [('Ignition noise filter',NOI,1),('Ignition noise filter No.2',NOI5,-1)]:
        with part(name,'Ignition','estimated',60,'connector on the engine harness','',(0,0,1),'V-bank cover'):
            def shell(n,y0,y1,z,h,w,m):
                a,b=sorted((s*y0,s*y1))
                box(n,p+[-w,a,z],p+[w,b,z+h],m,G,1.2)
            shell('capacitor',2,22,-5,16,10.6,ALU)
            shell('potting',20,24,-5,15,10.1,BLACK)
            shell('tab',-5,5,-3,12,8.9,DARK)
            shell('socket',-19,1,5,13,9,COPPER)
            shell('latch',-13,4,16,3.5,4,STEEL)
            shell('release',-6,4,18,2.7,4,DARK)
            for x in (-2.6,2.6):
                tube('seal',[p+[x,-s*17,12],p+[x,-s*21,12]],2.1,BLACK,G,9)
    # ED: rear end of the left cylinder head. EO: front end of the left cylinder head. EN: in the valley of the block, near the starter (EM0011U, routing sheet 1)
    for n, p, d, t in (('ED', P_(204, 196, CZ+232), (1,0,0), [(2,0,10),(8,0,24),(10,6,60)]), ('EO', EO, (-1,0,0), [(-2,0,10),(-8,0,24),(-20,0,60)]), ('EN', EN, (0,-.69,.72), [(-10,0,1),(-24,-6,10),(0,-10,50)])):
        with part(f'Ground point {n}', 'Wiring', 'estimated', 80, '1 bolt', '', d):
            d = P_(*d); d = d/np.linalg.norm(d); turn('eye', p, tuple(d), [(0,.1),(0,12),(4,12),(4,.1)], BRASS, 20); turn('head', p+d*4, tuple(d), [(0,.1),(0,6.5),(6,6.5),(6,.1)], STEEL, 6); pipe('tail', [p+d*2+P_(*k) if i == 0 else p+P_(*k) for i, k in enumerate(t)], 3, HOSE, G, 8)
SECTIONS = [units, sensors]
