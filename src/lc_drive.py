"""A750F, HF2A, shafts, axle differentials, ATF cooler.

2006 RM0010U 8CX / 8D6 / 8D8 / 8D3 / 8D5 show the twin range
sleeves, low gear fixed to the carrier, and separate idler low gear.
The four-pinion axle sets follow ADB / ADE / ACX / ACY. Both final
drives are 41:10 (NCF275U and 41201-69805 / 41201-80202).
Transfer gear tooth counts use the same-ratio 100-series homologation
T-1097 item 604 as a proxy. Gears show pitch, direction and power path.
Profiles, helix angles, splines, clearances and dimensions are schematic.
"""
from lc_panels import *
from lc_lib import part, lathe_v, lathe_x, bolt, pipe, cut
from lc_mat import mat as newmat
from lc_engine import ALU, CAST, BOLT, HOSE, CZ, ENDX
from lc_inner import FORGE, COPR
from lc_frame import turn
import lc_rig as RG, lc_points as M
G = 'Driveline'; A = 'Driveline'; TAU = 2*math.pi; P_ = lambda *a: np.array(a, float); FRIC = newmat('Friction disc', (92,72,54), .1, .85); PEEK = newmat('Solenoid body', (44,46,48), .2, .5); SHELL = newmat('Converter shell', (96,100,104), .75, .45)
H, hub = RG.HP, RG.HUB; ax = H['rax'][0]; RY = -100.
D = P_(1, 0, -.035); D /= np.linalg.norm(D); UP = P_(.035, 0, 1); UP /= np.linalg.norm(UP); LE = P_(0, 1, 0); O = P_(ENDX, 0, CZ)      # transmission axis; angles run clockwise from the top, seen from the front
class Axis:
    def __init__(s, o, d=(1,0,0), up=(0,0,1), le=(0,1,0)): s.o, s.d, s.up, s.le = P_(*o), P_(*d), P_(*up), P_(*le)
    def p(s, t, r=0., w=0.): return s.o+s.d*t+(s.up*math.cos(w)+s.le*math.sin(w))*r
    def off(s, r, w): return Axis(s.p(0, r, w), s.d, s.up, s.le)
    def ring(s, prof, mat, seg=40, closed=True, name='ring'):                                        # profile (t, r); closed: hollow body
        P = list(prof)+([prof[0]] if closed else []); return loft(name, [[s.p(t, max(r, .1), w) for w in np.linspace(0, TAU, seg, endpoint=False)] for t, r in P], mat, G, caps=not closed)
    def tube(s, t0, t1, r0, r1, mat, seg=40): return s.ring([(t0,r0),(t0,r1),(t1,r1),(t1,r0)], mat, seg)
    def rod(s, t0, t1, r, mat, seg=28): return s.ring([(t0,.1),(t0,r),(t1,r),(t1,.1)], mat, seg, False)

    def gear(s, t0, t1, T, rp, m, back, ph, mat, inner=False, cone=1., helix=0):
        """T teeth. Phase at mid-face in radians. Helix angle in degrees."""
        hi, lo = (rp-.82*m, rp+1.12*m) if inner else (rp+.82*m, rp-1.12*m)
        # Add intermediate profiles on a helical face to limit chord error.
        twist = math.tan(math.radians(helix))*(t1-t0)/rp
        N = max(1, math.ceil(abs(twist)/.13))
        W = [(ph+(k+f)*TAU/T, r) for k in range(T)
             for f,r in ((-.33,lo),(-.115,hi),(.115,hi),(.33,lo))]
        E = lambda a: [s.p(t0+(t1-t0)*a, r*(1+(cone-1)*a), w+twist*(a-.5)) for w,r in W]
        B = lambda t,w0: [s.p(t,back,w+w0) for w,r in W]
        rings = [B(t0,-twist/2)] + [E(i/N) for i in range(N+1)]
        # Bore vertices share their angles at both ends. A long helix
        # would otherwise cut the shaft diagonally across the bore.
        rings += [B(t1,-twist/2),rings[0]] if not helix else [B(t1,twist/2)]
        if helix:
            # Rotate the final bore boundary by integral pitches, preserving
            # vertex order and the four samples per tooth.
            offset = 4*round(twist*T/TAU) % len(W)
            rings.append(rings[0][offset:]+rings[0][:offset])
        return loft('gear',rings,mat,G,caps=False,sharp=25)
T0 = Axis(O, D, UP)
def mesh_ext(Ta, pa, Tb, w): return w+math.pi-TAU/Tb*((.5-(w-pa)*Ta/TAU) % 1)                          # phase of gear b that sits at angle w of gear a
def mesh_int(Tb, pb, Tr, w): return w-TAU/Tr*((.5+(w-pb)*Tb/TAU) % 1)                                  # phase of the ring gear around it
# ---- planetary gears: name, sun, pinion(s), ring, module, front, rear
# 2006 US NCF275U p. 89 gives front inner 22, outer 21.
PG = {'front': (40, (22, 21), 91, 2.05, 438, 462), 'center': (31, (23,), 77, 2.3, 500, 524), 'rear': (25, (19,), 63, 2.6, 560, 584)}; NP = {'front': 3, 'center': 4, 'rear': 4}
def planets(k):
    """list of (name, teeth, distance, angle, phase), and the phase of the ring gear"""
    S, P, R, m, a, b = PG[k]; out = []; pr = None
    for i in range(NP[k]):
        w = i*TAU/NP[k]+.2
        if len(P) == 1:
            d = (S+P[0])/2*m; ph = mesh_ext(S, 0, P[0], w); out.append((f'{k.capitalize()} planet gear {i+1}', P[0], d, w, ph))
            if pr is None: pr = mesh_int(P[0], ph, R, w)
        else:
            d1, d2, e = (S+P[0])/2*m, (R-P[1])/2*m, (P[0]+P[1])/2*m; g = math.acos((d1*d1+d2*d2-e*e)/(2*d1*d2)); p1 = mesh_ext(S, 0, P[0], w); w2 = w+g
            c1, c2 = P_(d1*math.cos(w), d1*math.sin(w)), P_(d2*math.cos(w2), d2*math.sin(w2)); q = c2-c1; v = math.atan2(q[1], q[0]); p2 = mesh_ext(P[0], p1, P[1], v)
            out += [(f'Front planet gear {i+1}, inner', P[0], d1, w, p1), (f'Front planet gear {i+1}, outer', P[1], d2, w2, p2)]
            if pr is None: pr = mesh_int(P[1], p2, R, w2)
    return out, pr
def discs(name, t0, n, r0, r1, gap=2.9, why='', first='', fixed=False):
    with part(name, A, 'estimated', 30, why, '', (1, 0, 0), first):
        for i in range(n): t = t0+i*2*gap; T0.tube(t, t+gap-.5, r0, r1-3, FRIC, 48); T0.tube(t+gap, t+2*gap-.5, r0+3, r1, STEEL, 48)
def sprags(ax_, t0, t1, r0, r1, n):
    for k in range(n): w = k*TAU/n; loft('sprag', [[ax_.p(t, r, w+a) for r, a in ((r0+.4,-.012),(r1-.4,.03),(r1-.4,.075),(r0+.4,.035))] for t in (t0, t1)], FORGE, G)
def slab(name, s0, s1, y0, y1, h0, h1, r, mat, grow=0):
    """block on the tilted axis: s along, y left, h up from the axis"""
    c = fillet(np.array([(y0-grow,h0-grow),(y1+grow,h0-grow),(y1+grow,h1+grow),(y0-grow,h1+grow)], float), r) if r else [(y0,h0),(y1,h0),(y1,h1),(y0,h1)]; return loft(name, [[T0.o+D*s+LE*y+UP*h for y, h in c] for s in (s0-grow, s1+grow)], mat, G)
at_ = lambda s, y, h: T0.o+D*s+LE*y+UP*h
CASE = [(0,205),(22,208),(130,168),(190,142),(430,133),(660,123),(700,122)]
SP2, NT, E1 = at_(643, -146, 6), at_(265, 146, 24), at_(364, 149, -48)
def converter():
    import lc_converter
    lc_converter.converter()
def gearbox():
    with part('Automatic transmission (A750F)', A, 'estimated', 30, '10 bell housing bolts', '71 and 37, see the page', (1, 0, -.4), 'Torque converter setting bolts; Transfer case (HF2A)'):
        import lc_bell
        lc_bell.gearbox(T0,CASE,ALLOY)
        cut(slab('cutter', 196, 596, -128, 138, -190, -96, 0, ALLOY)); slab('skirt', 190, 602, -136, 146, -146, -84, 12, ALLOY); cut(slab('cutter', 196, 596, -129, 139, -190, -92, 0, ALLOY)); cut(T0.ring([(150,.1),(150,118.4),(186,118.4),(196,128),(430,123),(600,116),(690,112),(690,.1)], ALLOY, 48, False))
        import lc_a750
        lc_a750.casing(CI_,CO2)
        # Angled pads for the rear support. Match the insulator in lc_frame.
        for s in (-1,1):
            d = unit(P_(0,-s*.4,1))
            for x in (877,914):
                turn('mount pad',P_(x,s*60,500),d,[(.07,5.2),(.07,13),(25,15),
                     (29,14),(29,5.2)],CAST,20)
        lc_bell.bolts()
        for q, d, r in ((SP2, -LE, 13), (NT, LE, 13)): turn('sensor boss',q-d*30,d,[(0,8.85),(0,r),(30,r),(30,8.85)],ALLOY,22)
        turn('plug boss',E1-LE*25,LE,[(0,.1),(0,19),(17,19),(17,.1)],ALLOY,24)
        # The E1 harness enters through its side socket and follows a
        # passage outside brake B3 to the inner wire and sensor branch.
        cut(turn('feedthrough bore',E1-LE*20,LE,[(0,.1),(0,14.15),(26,14.15),(26,.1)],ALLOY,28))
        cut(lc_a750.e1_passage(bore=True))
        for q,d in ((NT,LE),(SP2,-LE)):
            cut(turn('speed pickup bore',q-d*48,d,[(0,.1),(0,8.75),(53,8.75),(53,.1)],ALLOY,22))
            cut(turn('pickup seat',q,d,[(0,.1),(0,11.4),(20,11.4),(20,.1)],ALLOY,22))
            off = D*22*(1 if d[1]>0 else -1)
            turn('sensor bolt seat',q+off-d*19,d,[(0,3.4),(0,9),(19,8.4),(19,3.4)],ALLOY,18)
        # Stop and pivot brackets for the parking pawl. Keep the rotating
        # gear clear and let the rod withdraw before selecting a drive range.
        pivot = at_(637,-66,-74)
        for t in (-14,8):
            turn('pivot support',pivot+D*t,D,[(0,6.3),(0,14),(6,14),(6,6.3)],CAST,20)
            q = pivot+D*(t+3)
            tube('rib',[q-LE*7-UP*7,q-LE*13-UP*13],5.3,CAST,G,12)

        import lc_converter
        lc_converter.case_seat()
    lc_a750.sump()
    lc_a750.valve_body()
def inside():
    import lc_converter
    lc_converter.pump()
    with part('Input shaft and clutch drum', A, 'estimated', 30, 'splined to the turbine', '', (-1, 0, 0), 'Transmission oil pump'):
        T0.rod(192, 197, 104, FORGE, 56); T0.ring([(194,104),(194,112.6),(334,112.6),(334,108.4),(197,108.4),(197,104)], FORGE, 60)
        for k in range(30): w = k*TAU/30; loft('sensor tooth', [[T0.p(t, r, w+a) for r, a in ((112,-.03),(114.6,-.03),(114.6,.03),(112,.03))] for t in (252, 276)], FORGE, G)
    discs('Clutch C1', 202, 7, 64.4, 107.8, why='7 friction discs', first='Input shaft and clutch drum'); discs('Clutch C2', 250, 6, 64.4, 107.8, why='6 friction discs', first='Clutch C1'); discs('Clutch C3', 294, 5, 64.4, 107.8, why='5 friction discs', first='Clutch C2')
    with part('Intermediate shaft with center and rear sun gears', A, 'estimated', 30, 'splined to the hub of clutch C1', '', (-1, 0, 0), 'Clutch C1'):
        T0.rod(202, 586, 10.8, FORGE, 26); T0.tube(202, 240, 59, 64, FORGE, 48); T0.tube(240, 244, 10, 64, FORGE, 48)
        for k in ('center', 'rear'): S, P, R, m, a, b = PG[k]; T0.gear(a,b,S,S*m/2,m,10,0,FORGE,helix=18)
    with part('Center carrier with rear ring gear', A, 'estimated', 30, 'splined to the hub of clutch C2', '', (-1, 0, 0), 'Clutch C2'):
        T0.tube(284, 492, 12.6, 16.8, FORGE, 30); T0.tube(250, 280, 59, 64, FORGE, 48); T0.tube(280, 284, 12.6, 64, FORGE, 48); T0.tube(490, 495, 12.6, 82, FORGE, 48); T0.tube(529, 533, 12.6, 100, FORGE, 48); T0.tube(533, 590, 96, 100, FORGE, 60)
        P, pr = planets('center'); _, rr_ = planets('rear'); S, _, R, m, a, b = PG['rear']; T0.gear(a,b,R,R*m/2,m,97,rr_,FORGE,True,helix=-18)
        for n, T, d, w, ph in P: T0.off(d, w).rod(492, 531, 6.6, STEEL, 18)
    with part('Front sun gear', A, 'estimated', 30, 'splined to the hub of clutch C3', '', (-1, 0, 0), 'Clutch C3'):
        T0.tube(330, 462, 18.4, 24, FORGE, 34); T0.tube(294, 326, 59, 64, FORGE, 48); T0.tube(326, 330, 18.4, 64, FORGE, 48); S, _, R, m, a, b = PG['front']; T0.gear(a,b,S,S*m/2,m,22,0,FORGE,helix=18)
    with part('Front planetary carrier', A, 'estimated', 30, 'turns on one-way clutch F1', '', (-1, 0, 0)):
        T0.tube(432, 436, 26, 88, ALU, 48); T0.tube(464.4, 468, 26, 88, ALU, 48); T0.tube(389, 432.5, 75.4, 80, ALU, 48)
        for n, T, d, w, ph in planets('front')[0]: T0.off(d, w).rod(434, 466, 6.2, STEEL, 18)
    with part('Front and center ring gears', A, 'estimated', 30, 'one drum', '', (-1, 0, 0)):
        for k in ('front', 'center'): S, P, R, m, a, b = PG[k]; T0.gear(a,b,R,R*m/2,m,103,planets(k)[1],FORGE,True,helix=18 if k=='front' else -18)
        T0.tube(461, 501, 99, 103, FORGE, 60)
    with part('Rear carrier and output shaft', A, 'estimated', 30, 'splined to the transfer case', '', (1, 0, 0), 'Transfer case (HF2A)'):
        T0.tube(550, 554, 12.6, 72, FORGE, 48); T0.rod(590, 594, 72, FORGE, 48); T0.ring([(592,.1),(592,18),(699,18),(699,17.5),(738,17.5),(738,17.9),(742,17.9),(742,.1)],FORGE,30,False); [T0.off(d, w).rod(551, 592, 7, STEEL, 18) for n, T, d, w, ph in planets('rear')[0]]
        # SP2 senses the parking gear itself, RM 8N9 and 2TD. The 18
        # pockets follow the related 35760-60060 image as a visual proxy.
        T0.tube(594,626,17.8,35,FORGE,32)
        T0.tube(598,606,34.9,57,FORGE,40)
        T0.tube(606,626,52,57,FORGE,40)
        T0.tube(626,650,17.8,60,FORGE,42)
        tooth = [((i+.5+f)*TAU/18,r) for i in range(18)
              for f,r in ((-.263,59.8),(-.235,69),(-.18,70.2),(.18,70.2),(.235,69),(.263,59.8))]
        edge = lambda t: [T0.p(t,r,w) for w,r in tooth]
        bore = lambda t: [T0.p(t,58,w) for w,r in tooth]
        loft('park gear',[bore(626),edge(626),edge(650),bore(650),bore(626)],
             FORGE,G,caps=False,sharp=22)
        T0.ring([(650,18),(650,44),(652,44),(654,38),(655,18)],STEEL,40)
        T0.gear(699,738,23,17.8,.64,17.5,0,FORGE)
    for k in PG:
        S, P, R, m, a, b = PG[k]
        for n, T, d, w, ph in planets(k)[0]:
            with part(n, A, 'estimated', 30, 'on needle bearings', '', (-1, 0, 0)): T0.off(d,w).gear(a,b,T,T*m/2,m,7.6,ph,FORGE,helix=18 if 'outer' in n else -18)
    discs('Brake B3', 342, 4, 82.4, 121, why='4 friction discs'); discs('Brake B1', 409.1, 4, 80.6, 121, gap=2.8, why='4 friction discs'); discs('Brake B2', 466, 3, 103.6, 119.4, why='3 friction discs'); discs('Brake B4', 555.4, 8, 100.8, 114.6, gap=2.7, why='8 friction discs')
    with part('One-way clutch F2', A, 'estimated', 30, 'on the front sun gear shaft', '', (-1, 0, 0)): T0.tube(346, 384, 40, 44, FORGE, 40); T0.tube(364, 368, 44, 78, FORGE, 44); T0.tube(342, 384, 77.6, 82, FORGE, 48); T0.tube(350, 380, 24.6, 27, FORGE, 34); sprags(T0, 352, 378, 27, 40, 25)
    with part('One-way clutch F1', A, 'estimated', 30, 'splined to the case', '', (-1, 0, 0)): T0.tube(390, 408, 93, 121, FORGE, 48); sprags(T0, 391, 407, 80, 93, 18)
    with part('One-way clutch F3', A, 'estimated', 30, 'splined to the case', '', (-1, 0, 0)): T0.tube(536, 552, 107.6, 117, FORGE, 48); sprags(T0, 537, 551, 100, 107.6, 26)
    with part('Parking lock pawl',A,'estimated',40,'shaft, spring and bracket bolts','7.4',(0,0,-1)):
        # Static pose is P. The pawl turns clear of the teeth in R/N/D.
        prof = [(-76,-79),(-77,-70),(-70,-64),(-61,-64),(-49,-73),(-13,-77),
                (-5.5,-72),(-4.8,-64),(4.8,-64),(5.5,-72),(10,-77),(13,-86),
                (6,-92),(-22,-89),(-58,-82),(-70,-83)]
        prism('pawl',np.array(prof),631,643,FORGE,G,.9,False,
              lambda y,h,t: T0.o+np.outer(t,D)+np.outer(y,LE)+np.outer(h,UP))
        pivot = at_(637,-66,-74)
        turn('shaft',pivot,D,[(-16,.1),(-16,5.8),(16,5.8),(16,.1)],STEEL,18)
        turn('stop head',pivot,D,[(-17,.1),(-17,7),(-15,7),(-15,.1)],STEEL,18)
        turn('clip',pivot,D,[(14.3,5.8),(14.3,7),(15.5,7),(15.5,5.8)],STEEL,18)
SOL = {'SLT': (300, 79, 1), 'SL1': (342, 79, 1), 'S1': (470, 82, 1), 'S2': (508, 82, 1), 'SL2': (448, -75, -1), 'SLU': (485, -75, -1), 'SR': (525, -76, -1)}
ROLE = {'SL1': 'pressure of brake B1', 'SL2': 'pressure of clutch C1', 'SLT': 'line pressure', 'SLU': 'lock-up clutch', 'S1': 'gear changes', 'S2': 'gear changes', 'SR': 'gear changes, 5th gear'}
def control():
    import lc_a750
    lc_a750.solenoids()
    lc_a750.harness()
    lc_a750.electrical()
    lc_a750.selector()
# ================================================================ transfer case
XO = ENDX+700; TZ = CZ-26.; TY, TQ = -190., TZ-92; TI = Axis((0,0,TZ)); TO = Axis((0,TY,TQ)); CI = Axis((0,TY/2,TZ-46)); LEN = math.hypot(TY, 92); WA = math.atan2(TY, -92)      # direction from the input to the output shaft
G1, G2 = (1040, 1064), (1096, 1118); Z1, Z2, Z3, Z4 = 33, 39, 19, 40; m1, m2 = LEN/(Z1+Z2), LEN/(Z3+Z4); CX = 1153.; rx = 1277.
def bevel(c, d, u, teeth, mate, mod, bore, ph=0, back=3.5):
    """Straight bevel with intersecting axes and a shared pitch apex.
    d points away from the apex. u points to the first mating axis.
    Both faces have the same cone distance and opposing tooth normals.
    """
    r = teeth*mod/2
    a = mate*mod/2
    length = math.hypot(r,a)
    A0 = Axis(c,d,u,np.cross(d,u))
    profile = [(ph+(i+w)*TAU/teeth,m*mod) for i in range(teeth)
               for w,m in ((-.33,-1.12),(-.115,.82),(.115,.82),(.33,-1.12))]
    face = lambda z: [A0.p(z*(a-h*r/length),z*(r+h*a/length),w) for w,h in profile]
    ring = lambda t,r0: [A0.p(t,r0,w) for w,h in profile]
    shoulder = a+1.12*mod*r/length
    root = r-1.12*mod*a/length
    assert bore < .71*root
    rings = [ring(shoulder+back,bore),ring(shoulder+back,.94*root),
             ring(shoulder+.2,root),face(1),face(.72),ring(.72*shoulder+.2,.71*root),
             ring(.72*shoulder+.2,bore)]
    loft('bevel',rings+[rings[0]],FORGE,G,caps=False,sharp=22)
    return shoulder+back

def needle(ax_,a,b,r,n):
    """Caged rollers, all grouped with their race for the cutaway."""
    for i in range(n):
        ax_.off(r,i*TAU/n).rod(a,b,1.35,STEEL,8)
    for t in (a-1,b):ax_.tube(t,t+1,r-1.3,r+1.3,FORGE,32)

def bearing(ax_,a,b,r,s,taper=0):
    """A fixed illustrated bearing, scaled for the housing section."""
    h = .18*(s-r)
    ax_.tube(a,b,r,r+h,FORGE,32)
    ax_.tube(a,b,s-h,s,FORGE,36)
    r0 = (r+s)/2
    v = (s-r)/2-h-.2
    for i in range(16):
        if taper:
            ax_.off(r0,TAU*i/16).ring([(a+.8,.1),(a+.8,v*(1-.29*max(-taper,0))),
                (b-.8,v*(1-.29*max(taper,0))),(b-.8,.1)],STEEL,10,False)
        else:
            rr = min(v,(b-a)*.45)
            mid = (a+b)/2
            ax_.off(r0,TAU*i/16).ring([(mid+rr*math.cos(w),rr*math.sin(w))
                  for w in np.linspace(0,math.pi,7)],STEEL,10,False)

def clutch(ax_,a,n,r,b,outer):
    """Shaft-axis sliding sleeve, 16 mm wide, grooved for the shift fork."""
    ax_.gear(a,a+16,n,r,1.85,b,TAU/(2*n),FORGE,True)
    ax_.tube(a,a+4.5,b-.1,outer,FORGE,44)
    ax_.tube(a+11.5,a+16,b-.1,outer,FORGE,44)

def transfer():
    import lc_transfer
    from lc_powertrain import FRONT_OUT, REAR_OUT, TRANSFER
    # Viewer spread vector. In the service steps the transmission and
    # transfer are supported together before bench separation (8ZD).
    with part('Transfer case (HF2A)', A, 'estimated', 36, '6 bolts', '69', (.33, .4, -1), 'Front propeller shaft; Rear propeller shaft'):
        lc_transfer.shell()
        bearing(TI,995,1011,26.3,44)
        bearing(TI,1067,1082,25.2,41)
        bearing(CI,1033,1039.5,15.3,34,1)
        bearing(CI,1118.6,1128.9,15.3,34,-1)
        bearing(TO,1020,1039.3,34.2,54,1)
        bearing(TO,1186.6,1197,40.3,51,-1)
    with part('Transfer input shaft and gear',A,'estimated',40,'two bearings and snap rings','',(-1,0,0),'Transfer case (HF2A)'):
        TI.ring([(XO+6,20.2),(XO+6,26),(1039,26),(1039,18.4),(986,18.4)],FORGE,32)
        TI.rod(1038,1082,25,FORGE,32)
        TI.gear(*G1,Z1,Z1*m1/2,m1,23,0,FORGE,helix=19)
        TI.tube(992.5,994.5,26,31,STEEL,32)
    pi = mesh_ext(Z1,0,Z2,WA)
    po = mesh_ext(Z2,pi,Z1,WA)
    pl = mesh_ext(Z3,0,Z4,WA)
    # Input / idler / high output always mesh. The reduced pair is
    # permanently meshed too, but its idler turns freely in H and N.
    with part('Transfer idler gear',A,'estimated',40,'two tapered bearings','',(0,0,-1),'Transfer case (HF2A)'):
        CI.rod(1033,1129,15,FORGE)
        CI.gear(*G1,Z2,Z2*m1/2,m1,14.9,pi,FORGE,helix=-19)
        CI.gear(1064,1088.5,30,26,1.85,14.9,0,FORGE)
    with part('Transfer idler low gear',A,'estimated',40,'needle bearing on the idler shaft','',(1,0,0),'Transfer idler clutch sleeve'):
        CI.gear(*G2,Z3,Z3*m2/2,m2,18.4,0,FORGE,helix=21)
        CI.gear(1090,1096,30,26,1.85,18.4,0,FORGE)
        needle(CI,1091.3,1116.7,16.7,28)
    with part('Transfer idler clutch sleeve',A,'estimated',40,'engages the idler low gear in L','',(0,0,-1),'Transfer shift fork No.1'):
        clutch(CI,1064.6,30,26,32,37)
    with part('Transfer high gear',A,'estimated',40,'needle bearing on the center case','',(0,0,-1),'High and low clutch sleeve'):
        TO.gear(*G1,Z1,Z1*m1/2,m1,37.5,po,FORGE,helix=19)
        TO.gear(1064,1070,36,42,1.85,37.5,0,FORGE)
        needle(TO,1041.2,1068.8,35.75,42)
    with part('Transfer low gear',A,'estimated',40,'fixed to the center case','',(0,0,-1),'Center differential case'):
        TO.gear(*G2,Z4,Z4*m2/2,m2,45,pl,FORGE,helix=-21)
    with part('High and low clutch sleeve',A,'estimated',40,'engages the high output gear in H','',(0,0,-1),'Transfer shift fork No.1'):
        clutch(TO,1064.6,36,42,48,53)
    with part('Center differential case',A,'estimated',40,'12 case bolts in stages','',(0,0,-1),'Transfer case (HF2A)'):
        TO.tube(1007,1122,27,34,FORGE,36)
        TO.gear(1007,1019,28,35.6,1.85,33.4,0,FORGE)
        TO.gear(1071.6,1095.4,36,42,1.85,33.7,0,FORGE)
        TO.tube(1096,1121,34,45,FORGE,44)
        TO.ring([(1121,27),(1121,62),(1186,62),(1186,40),(1198,40),(1198,25),
                 (1180,25),(1180,56),(1127,56),(1127,27)],FORGE,48)
        TO.tube(1150,1156,61.9,64,FORGE,48)
        for i in range(12):
            b = TO.off(58.5,TAU*i/12)
            b.tube(1186,1187,3,6,STEEL,12)
            b.rod(1187,1192,5.4,BOLT,6)
    C = TO.p(CX)
    e = P_(1,0,0)
    z = P_(0,0,1)
    with part('Center differential side gear, front',A,'estimated',40,'drives the front axle','',(-1,0,0),'Center differential case'):
        bevel(C,-e,z,16,10,4.3,19.6,back=.4)
        TO.tube(988,CX-23,19.6,25.6,FORGE,34)
        TO.gear(990,1006,28,35.6,1.85,25.5,0,FORGE)
        TO.tube(1127.05,1127.3,26,38,STEEL,32)
    with part('Center differential side gear, rear',A,'estimated',40,'drives the rear axle and speedometer','',(1,0,0),'Center differential case'):
        bevel(C,e,z,16,10,4.3,14,back=.4)
        # Extend only the plain shaft outboard of the V2 drive gear.
        TO.rod(CX+20,1262+REAR_OUT-TRANSFER,22,FORGE,34)
        TO.tube(1179.4,1179.9,23,38,STEEL,32)
        TO.gear(1214.5,1229.5,12,25.8,.48,21.9,lc_transfer.V2_ANGLE,FORGE,
                helix=lc_transfer.V2_HELIX)
    for i,s in ((1,1),(2,-1)):
        with part(f'Center differential pinion {i}',A,'estimated',40,'on the pinion shaft','',(0,0,s),'Center differential case'):
            end = bevel(C,z*s,-e,10,16,4.3,8,TAU/20,8)
            k = Axis(C,z*s,e,LE)
            k.ring([(end,8),(end,17),(49,16),(53,13),(53,8)],FORGE,28)
            k.tube(53,54,8,13,STEEL,28)
    with part('Center differential pinion shaft',A,'estimated',40,'straight pin','',(0,0,1),'Center differential case'):
        lathe_v('shaft',(CX,TY,TQ),[(.1,-57),(7.6,-57),(7.6,57),(.1,57)],STEEL,G,20)
    with part('Center differential lock sleeve',A,'estimated',40,'moved by shift fork No.2','',(0,0,-1),'Transfer case (HF2A)'):
        clutch(TO,990,28,35.6,42,47)
    with part('Transfer front output shaft', A, 'estimated', 40, 'nut at the flange', '', (-1, 0, 0), 'Front propeller shaft'):
        f = FRONT_OUT - TRANSFER
        TO.rod(925+f,1024,18.6,FORGE,30)
        TO.gear(988,1023,30,19,.56,18.4,0,FORGE)
        TO.ring([(899+f,.1),(899+f,48),(908+f,48),(911+f,30),
                 (930+f,26),(944+f,26),(944+f,18)],FORGE,36,False)
        for k in range(4):
            TO.off(36,k*TAU/4+.78).rod(908+f,914+f,8.3,BOLT,6)
    with part('Transfer rear output flange', A, 'estimated', 40, 'nut on the shaft', '', (1, 0, 0), 'Rear propeller shaft'): TO.ring([(1236,22.4),(1236,26),(1261,26),(1264,34),(1268,52),(1277,52),(1277,22.4)], FORGE, 40); [TO.off(40,k*TAU/4+.78).rod(1262,1268,9,BOLT,6) for k in range(4)]
    with part('Transfer shift fork No.1',A,'estimated',50,'slotted spring pin','',(0,0,1),'Transfer case (HF2A)'):
        # One rail moves both range sleeves. Travel along X is 7.4 mm
        # to neutral and another 7.4 to low, matching driveTo().
        a = P_(1036,TY+20,TQ+80)
        turn('rail',a,e,[(0,.1),(0,7),(78,7),(78,.1)],STEEL,16)
        for ax_,rad,lo,hi in ((TO,51.4,-1.47,1.43),(CI,35.5,-2.68,.28)):
            tube('fork',[ax_.p(1072.6,rad,w) for w in np.linspace(lo,hi,23)],3.1,FORGE,G,10)
        hub = a+e*36.6
        turn('fork head',hub,e,[(-6,7),(-6,10),(6,10),(6,7)],FORGE,20)
        turn('spring pin',hub,z,[(-10,.85),(-10,2),(10,2),(10,.85)],STEEL,12)
        tube('bridge',[TO.p(1072.6,51.8,.37),hub,
              P_(1072.6,TY+39,TQ+77),CI.p(1072.6,35.8,-.95)],3.1,FORGE,G,10)
    with part('Transfer shift fork No.2',A,'estimated',50,'three snap rings','',(0,0,1),'Center differential lock motor'):
        a = P_(998,TY,TQ+54.5)
        turn('rail',a,e,[(-32,.1),(-32,5.7),(16,5.7),(16,.1)],STEEL,16)
        turn('fork head',a,e,[(-5,5.8),(-5,6.8),(5,6.8),(5,5.8)],FORGE,16)
        for t in (-7,5.4,9):turn('snap ring',a+e*t,e,[(0,5.6),(0,7),(1.4,7),(1.4,5.6)],STEEL,16)
        tube('fork',[TO.p(998,45.5,w) for w in np.linspace(-1.55,1.55,23)],3.06,FORGE,G,10)
    lc_transfer.detail()
# ================================================================ propeller shafts
def unit(a):
    return a/np.linalg.norm(a)

def fitting(c,d):
    """Small serviceable ball-check zerk with a hex base."""
    turn('fitting base',c,d,[(0,.1),(0,4.1),(3,4.1),(3,.1)],BOLT,6)
    turn('nipple',c,d,[(2.9,.1),(2.9,3),(5.5,2.3),(6.6,3.3),
         (8.6,3.2),(10,2),(10,.1)],STEEL,12)
    turn('check ball',c,d,[(10,.1),(10,.94),(10.3,.7),(10.4,.1)],BOLT,10)

def prop(side,a,b,R,tq,da=P_(1,0,0)):
    """a and b are flange faces, ca and cb are the spider centers.
    Both slip joints are at the front of their shaft, per RM 8UU,
    8QU000X and 8QU001X step 5. The AMB removal drawing differs.
    The shaft and flange ears meet the perpendicular spider trunnions.
    """
    db = P_(1,0,0)
    ca,cb = a+46*da,b-46*db
    u = unit(cb-ca)
    z = unit(np.cross(u,LE))
    y = np.cross(z,u)
    front = side=='Front'
    X = Axis(ca,u,z,y)
    L = np.linalg.norm(cb-ca)
    n = f'{side} propeller shaft'
    w = 19 if front else 23
    radius = 36 if front else 40
    pin = 7 if front else 8
    cap = pin+3
    def ears(c,d,e):
        r = cap+4
        f = np.cross(d,e)
        bend = [(34,-r*.84),(34,r*.84),(17,r),(2,r),(-.37*r,.96*r),
                (-.78*r,.72*r),(-r,.32*r),(-r,-.32*r),(-.78*r,-.72*r),(-.37*r,-.96*r),(2,-r)]
        for s in (1,-1):
            outer = lambda h: [c+d*t+e*s*h+f*q for t,q in bend]
            bore = lambda h: [c+unit(d*t+f*q)*cap+e*s*h for t,q in bend]
            loft('forged ear',[outer(w-3),outer(w+9),bore(w+9),bore(w-3),
                 outer(w-3)],FORGE,G,caps=False)
            # Fixed cup, seal and retaining ring stay with each yoke.
            turn('bearing cup',c,e*s,[(w-4,pin+.23),(w-4,cap),(w+10.9,cap),
                   (w+11.5,cap-.8),(w+11.5,.1),(w+10.4,.1),(w+10.4,pin+.23)],STEEL,18)
            turn('seal',c,e*s,[(w-5,pin+.23),(w-5,cap),(w-4,cap),(w-4,pin+.23)],RUBBER,18)
            turn('retainer',c,e*s,[(w+9,cap),(w+9,cap+1.5),(w+10,cap+1.5),(w+10,cap)],BOLT,20)
    with part(n,A,'estimated',30,'4 nuts at each flange',tq,(0,0,-1),f'{n} flange yoke, front'):
        ears(ca,u,y)
        ears(cb,-u,y)
        # Female slip yoke, its grease port, the male splines and seal.
        X.ring([(31,.1),(31,w+8),(40,w+8),(52,24),(143,24),
                (148,22),(148,18.6),(54,18.6),(54,.1)],FORGE,32,False)
        X.gear(69,155,24,17.6,.85,12,0,FORGE)
        X.rod(68,185,12.3,FORGE,22)
        X.ring([(153,12),(153,18),(186,18),(189,22),(192,R),(199,R),
                (199,R-3),(194,R-3),(188,15),(184,12)],FORGE,28)
        X.ring([(112,24.4),(112,27.2),(118,28),(158,28),(164,25),(166,22),
                (166,18.6),(163,18.6),(161,22),(157,24.4)],STEEL,36)
        X.tube(162,167,18.6,22,RUBBER,32)
        # No.2 points left in the view from the rear. No.1 lies 45
        # degrees below it and No.3 45 degrees above on the opposite end.
        fitting(X.p(72,23.7,TAU/4),y)
        X.tube(199,L-63,R-3,R,STEEL,36)
        X.ring([(L-63,.1),(L-63,R),(L-58,R),(L-41,w+8),(L-31,w+8),
                (L-31,.1)],FORGE,32,False)
        for t in (198,L-63):X.tube(t-1.7,t+1.7,R-.2,R+1.6,FORGE,36)
        loft('balance weight',[[X.p(t,r,q) for r,q in ((R,-.3),(R+3,-.3),(R+3,.3),(R,.3))]
             for t in (L-110,L-90)],STEEL,G)
    for k,c,f,d,s in (('front',ca,a,da,1),('rear',cb,b,db,-1)):
        # The flange trunnion must be square to the shaft trunnion,
        # even at the rear shaft's combined vertical and lateral offset.
        zf = unit(np.cross(d,y))
        with part(f'{n} spider, {k}',A,'estimated',30,'four cups and snap rings','',(0,1,0),n):
            for v in (y,zf):
                turn('trunnion',c,v,[(-w-10,.1),(-w-10,pin),(-w+5.32,pin),(-w+5.32,pin+2),
                     (w-5.32,pin+2),(w-5.32,pin),(w+10,pin),(w+10,.1)],STEEL,16)
            normal = unit(y-s*zf+s*.82*u)
            fitting(c+normal*(pin+1.8),normal)
        with part(f'{n} flange yoke, {k}',A,'estimated',30,'4 nuts',tq,(0,0,-1)):
            ears(c,d*(-s),zf)
            turn('flange',f+s*d*.25,s*d,[(0,.1),(0,radius+9),(8,radius+9),
                (9,radius+8.8),(10,w+10),(13,w+6),(15,w+5),(15,.1)],FORGE,36)
            frame = Axis(f,d,unit(np.cross(d,LE)),LE)
            for i in range(4):
                e = frame.p(0,radius,i*TAU/4+.78)
                turn('washer',e,d*s,[(9.3,5),(9.3,10),(11.3,10),(11.3,5)],STEEL,16)
                turn('nut',e,d*s,[(11.3,4.4),(11.3,8.6),(19.5,8.6),
                     (20,8),(20,4.4)],BOLT,6)
                # Seat the bolt inside the yoke. A coplanar end cap can
                # trigger a clearance cut across the entire mating face.
                turn('bolt',e,d*s,[(.25,.1),(.25,4.6),(21,4.6),(22,4),(22,.1)],STEEL,12)

FD = P_(0,TY,384.)
NA,NB = FD+[40,0,42], FD+[250,0,96]
FD_AXIS = unit(NB-NA)
def shafts():
    from lc_powertrain import FRONT_OUT, REAR_OUT
    # Recompute cross axes and tube lengths from flange faces. Do not
    # stretch either slip joint or scale the U-joints and fastener circles.
    prop('Rear',P_(rx+REAR_OUT,TY,TQ),P_(ax-243,RY,hub),36,'106')
    prop('Front',NB+FD_AXIS*37,P_(899+FRONT_OUT,TY,TQ),28,'80',FD_AXIS)
def final(who,C,Rg,side,pin,A_,first,bore):
    """41:10 spiral crown and pinion. The front axle has a high pinion.
    The tooth flanks approximate adjacent pitch cones for the cutaway.
    """
    front = who=='Front'
    q0,q1 = pin
    d = unit(q1-q0)
    z = unit(np.cross(d,LE))
    X = Axis(q0,d,z,LE)
    L = np.linalg.norm(q1-q0)
    # At each radial station offset the tooth trace to the actual pinion
    # axis and spiral both members with a matching pitch displacement.
    Tr,Tp = 41,10
    r = Rg*.965
    mod = 2*r/Tr
    a = mod*Tp/2
    g = np.cross(d,LE)
    offset = np.dot(g,q0-C)
    start = np.dot(d,q0-C)
    length = math.hypot(r,a)
    at = lambda f: math.sqrt((f*r)**2-offset**2)-start
    e = unit(X.p(at(1))-C)
    Y = Axis(C,LE*side,e,np.cross(LE*side,e))
    twist = .25 if front else .42
    slope = lambda z0: twist*math.log(z0)
    detail = ((-.33,-1.12),(-.115,.82),(.115,.82),(.33,-1.12))
    face = [1,.925,.85,.775,.70]
    with part(f'{who} differential ring gear and case',A_,'estimated',40,
              'ring gear bolts and case bolts','',(0,side,0),first):
        pitch = [(TAU*(i+t)/Tr,h*mod) for i in range(Tr) for t,h in detail]
        def ring_face(f):
            c = X.p(at(f))-C
            ph = math.atan2(np.dot(Y.le,c),np.dot(Y.up,c))+slope(f)
            return [Y.p(f*(a-h*r/length),f*(r+h*a/length),w+ph) for w,h in pitch]
        outer = a+1.2*mod
        c0,c1 = (.62 if front else .53)*r,.97*r
        run = lambda x,rad: [Y.p(x,rad,w) for w,h in pitch]
        # Restore radial order at the inner edge to avoid a twisted bore.
        edge = ring_face(.70)
        rem = [unit(c-C-Y.d*np.dot(Y.d,c-C)) for c in edge]
        rings = [run(outer+10,c0),run(outer+10,c1),run(outer,c1)]
        rings += [ring_face(f) for f in face]
        rings += [[Y.p(outer*.70)+v*c0 for v in rem]]
        j = 4*round(math.atan2(np.dot(Y.le,rem[0]),np.dot(Y.up,rem[0]))*Tr/TAU)%len(pitch)
        rings.append(rings[0][j:]+rings[0][:j])
        loft('spiral crown',rings,FORGE,G,caps=False,sharp=23)
        # Carrier shoulders, windows, flange and case fasteners.
        b = Rg*.29
        Y.tube(-b-7,-b,bore+1,Rg*.53,CAST,40)
        Y.tube(b,b+7,bore+1,Rg*.62,CAST,40)
        Y.tube(-b-27,-b,bore+1,bore+9,CAST,32)
        Y.tube(b,b+22,bore+1,bore+9,CAST,32)
        Y.tube(b-9,b,Rg*.48,Rg*.62,CAST,40)
        count = 10 if front else 12
        for i in range(count):
            w = TAU*(i+.5)/count
            f = Y.off((.545 if front else .565)*Rg,w)
            f.rod(b-16,b-10.5,5.8 if front else 8.1,BOLT,6)
            f.tube(b-10.5,b-9,3.2,6.5 if front else 8.4,STEEL,14 if front else 16)
        if front:
            for j in range(5):
                w = TAU*(j+.5)/5
                loft('tab washer',[[Y.p(t,rad*Rg,s) for t,rad in
                    ((b-10.5,.535),(b-10.5,.594),(b-9,.594),(b-9,.535))]
                    for s in np.linspace(w-.33,w+.33,8)],STEEL,G)
        cage = Axis(C,LE*side,(0,0,1),(1,0,0))
        for j in range(4):
            w = TAU*j/4
            prof = [(-b,.455),(-b,.53),(-b*.6,.50),(-6,.49),(-6,.54),
                    (6,.54),(6,.49),(b*.6,.50),(b,.53),(b,.455)]
            web = loft('carrier web',[[cage.p(t,z0*Rg,q) for t,z0 in prof]
                for q in np.linspace(w-.43,w+.43,9)],CAST,G,sharp=25)
            if not front:
                cut(tube('cross shaft bore',[cage.p(0,r,w) for r in (48,72)],7.35,CAST,G,20),[web])
        for j in range(8):
            v = cage.off(.45*Rg,TAU*(j+.5)/8)
            v.rod(-b-13,-b-7,5 if front else 8,BOLT,6)
        if not front:
            import lc_rear_axle as axle06
            axle06.case_bearings(C,bore)
    with part(f'{who} differential drive pinion',A_,'estimated',40,
              'companion flange nut and bearing preload','',tuple(d),f'{who} propeller shaft'):
        pitch = [(side*math.pi/2+TAU*(i+t+.5)/Tp,h*mod)
                 for i in range(Tp) for t,h in detail]
        def pin_face(f):
            ph = slope(f)*Tr/Tp
            return [X.p(at(f)-f*h*a/length,f*(a+h*r/length),w+ph) for w,h in pitch]
        root = a-1.12*mod*r/length
        rear = at(1)+4
        rings = [[X.p(rear,root,w) for w,h in pitch]]+[pin_face(f) for f in face]
        loft('spiral pinion',rings,FORGE,G,sharp=24)
        X.rod(rear-.1,L if front else L-13,root*.88,FORGE,28)
        if front:
            radius = 36
            X.ring([(L-26,root*.87),(L-26,21),(L-12.5,21),(L-10,28),(L-6,radius+9),
                    (L+3,radius+9),(L+3,root*.87)],FORGE,36)
            for i in range(4):
                X.off(radius,TAU*i/4+.78).rod(L-12,L-6,8.1,BOLT,6)
            X.rod(L,L+2.9,15,BOLT,6)
        else:
            axle06.pinion_bearings(C,root*.88)
            axle06.companion(C,root*.88)
    mod = Rg*.30/8
    v = P_(0,0,1)
    for s,n in ((1,'left'),(-1,'right')):
        with part(f'{who} differential side gear, {n}',A_,'estimated',40,
                  'splined to the axle shaft','',(0,s,0),f'{who} differential ring gear and case'):
            end = bevel(C,LE*s,v,16,10,mod,bore)
            k = Axis(C,LE*s,v,(1,0,0))
            k.tube(end-.2,Rg*.34,bore,bore+.55,FORGE,32)
            k.tube(end+.1,Rg*.284,bore+1.1,Rg*.26,STEEL,34)
    with part(f'{who} differential spider',A_,'estimated',40,
              'four trunnions','',(0,0,1),f'{who} differential ring gear and case'):
        for axis in (v,P_(1,0,0)):
            turn('cross shaft',C,axis,[(-Rg*.49,.1),(-Rg*.49,7),(Rg*.49,7),
                (Rg*.49,.1)],STEEL,16)
    for i in range(4):
        w = TAU*i/4
        d = P_(math.sin(w),0,math.cos(w))
        with part(f'{who} differential pinion {i+1}',A_,'estimated',40,
                  'pinion with thrust washer','',tuple(d),f'{who} differential spider'):
            end = bevel(C,d,LE,10,16,mod,7.5,TAU/20,5)
            k = Axis(C,d,LE,np.cross(d,LE))
            k.tube(end,Rg*.404,7.5,Rg*.12,FORGE,24)
            k.tube(Rg*.404,Rg*.418,7.5,Rg*.12,STEEL,24)
# Both recesses face vehicle right. The filler is aft of the RH inboard
# joint and the drain below it. RM ADB and IH8MUD attachment 1803879.
FRONT_PLUGS = [('filler',P_(84,TY-104,394)),('drain',P_(-19,TY-94,284))]
def oilplug(p,d,socket,drain):
    turn('gasket',p,d,[(0,9.2),(0,13),(1.4,13),(1.4,9.2)],STEEL,24)
    turn('thread',p,d,[(-10,.1),(-10,8.5),(-9,9),(1.4,9),(1.4,.1)],BOLT,20)
    if drain:
        turn('magnet',p,d,[(-21,.1),(-21,6),(-10,6),(-10,.1)],DARK,16)
    if socket:
        # Recessed hex and shallow flange, typical front plugs.
        R = Axis(p,d,(0,0,1),(1,0,0))
        rings = []
        for t,r in ((1.4,.1),(1.4,13.4),(2.3,14),(5.8,14),
                    (6.6,13),(6.6,0),(1.6,0),(1.6,.1)):
            rings.append([R.p(t,r or 5/math.cos((w+TAU/12)%(TAU/6)-TAU/12),w)
                         for w in np.linspace(0,TAU,24,endpoint=False)])
        loft('socket plug',rings,BOLT,G,sharp=24)
    else:
        turn('seat',p,d,[(1.4,.1),(1.4,14.7),(3.8,14.7),(3.8,.1)],BOLT,24)
        turn('hex plug',p,d,[(3.8,.1),(3.8,13.85),(11,13.85),(12,12.8),(12,.1)],BOLT,6)

def front_carrier():
    x,z = P_(1,0,0),P_(0,0,1)
    wall = [(27,-117.6),(42,-117.6),(42,-107),(54,-103),(77,-94),(99,-86),
            (115,-70),(115,10),(97,35),(65,52),(48,62),(44,68),(27,68),
            (27,51),(54,46),(87,30),(108,9),(108,-64),(90,-78),(65,-88),
            (44,-95),(27,-95),(27,-117.6)]
    # Profile of the cover joint cut across the housing.
    edge = [(-105,18),(-97,58),(-74,105),(3,107),(35,85),
            (55,42),(61,0),(55,-42),(35,-85),(3,-107),(-74,-105),(-97,-58),(-105,-18)]
    def seam(x0,m,r=6):
        tube('cover edge',[(x0,TY+y,384+h) for y,h in edge+[edge[0]]],r,m,G,12)
    heads = [(-98,-35),(-100,41),(-69,103),(-10,107),
             (41,73),(61,0),(41,-73),(-10,-107),(-72,-105)]
    with part('Front differential',A,'estimated',40,
              'mount hardware, two supports and side tube','see diagram',(0,0,-1),
              'Front propeller shaft; Front drive shaft L; Front drive shaft R'):
        lathe('carrier',wall,DARK,tuple(FD),G,48)
        center = [NA,NA+(NB-NA)*.35,NA+(NB-NA)*.75,NA+(NB-NA)*.94,NA+(NB-NA)*.95,NB]
        tube('pinion nose',center,[70,58,42,40,48,48],DARK,G,32)
        cut(lathe('cutter',[(.1,-96),(44,-95),(65,-88),(90,-78),(108,-64),
               (108,9),(87,30),(54,46),(.1,54),(.1,-96)],DARK,tuple(FD),G,36))
        cut(tube('cutter',[NA-(NB-NA)*.05,NA+(NB-NA)*.33,NA+(NB-NA)*.73,
                 NA+(NB-NA)*.9,NA+(NB-NA)*1.1],[61,50,34,24,24],DARK,G,26))
        cut(box('cutter',(-139,-325,244),(-44,-99,524),DARK,G))
        cut(tube('adapter face',[(0,-122,384),(0,-97,384)],53,DARK,G,32))
        cut(tube('seal bore',[(0,-312,384),(0,-295,384)],34.2,DARK,G,30))
        for name,p in FRONT_PLUGS:
            cut(tube('port',[p-LE,p+32*LE],9.4,DARK,G,22))
        seam(-39.4,DARK,4.5)
        for y,h in heads:
            turn('boss',P_(-44,TY+y,384+h),x,[(0,5.2),(0,11),(17,10),(17,5.2)],DARK,14)
        for name,p in FRONT_PLUGS:
            turn('plug seat',p,-LE,[(-26,9.2),(-26,17),(-4,18),(0,16),(0,9.2)],DARK,24)
        for side in (-1,1):
            tube('nose rib',[NA+P_(10,side*61,-8),NA+P_(78,side*55,12),
                 NB+P_(-26,side*41,-2)],5,DARK,G,12)
        # The right and left passages both take an oil seal at the CV.
        turn('seat',FD-117.6*LE,-LE,[(-15,34.4),(-15,41),(0,41),(0,34.4)],DARK,30)
        cut(tube('tube land',[(0,-122.05,384),(0,-97,384)],53.2,DARK,G,32))
        # Paired pads for the RH 52380-60030 support at the pinion nose.
        feet = [(146,-211,386),(117,-146,370)]
        for a,b,h in feet:
            v=P_(a,b,h)
            cut(tube('drill',[v-z,v+27*z],7.4,DARK,G,18))
            turn('pad',v,z,[(0,7.4),(0,15),(12,16),(31,12),(31,7.4)],DARK,22)
            turn('land',v,z,[(29,7.4),(29,11),(34,11),(34,7.4)],DARK,20)
    with part('Front differential carrier cover',A,'estimated',40,
              'cover bolts, formed-in-place gasket','47',(-1,0,0),'Front differential'):
        def frontcap(y):
            # The cover is flatter on the passenger side.
            return np.interp(y,[-118,-84,-67,-58,-45,-30,10,68],
                           [54,54,55,83,102,105,107,110])

        # Outer and inner profiles are specified separately near the
        # front clamp points to preserve the oil cavity.
        W = [(42,-106),(60,-103),(77,-94),(99,-86),(107,-73),
             (114,-56),(115,-44),(115,10),(97,35),(65,52),
             (48,61),(40,59),(45,52),(87,30),(108,9),
             (108,-44),(101,-56),(92,-73),(85,-80),(71,-86),
             (50,-96),(31,-103),(42,-106)]
        def lid(w,i,r,y):
            x = math.cos(w)*r
            cap = -frontcap(y) + (3.1 if 10<i<22 else 0)
            return (max(x,cap),TY+y,384+r*math.sin(w))
        loft('cover',[[lid(w,i,r,y) for w in np.linspace(0,TAU,56,endpoint=False)]
             for i,(r,y) in enumerate(W)],CAST,G,caps=False)
        cut(box('cutter',(-44.8,-325,244),(139,-99,524),CAST,G))
        seam(-50.4,CAST,5.5)
        seam(-44.4,RUBBER,.36)
        for y,h in heads:
            p = P_(-48.7 if y<-62 else -60,TY+y,384+h)
            b = -44.8-p[0]
            turn('boss',p,x,[(0,5.2),(0,10),(b,11),(b,5.2)],CAST,14)
            bolt(p,10,'x',-1,G,BOLT)
        # The mounting eye sits below the engine crossmember.
        eye = P_(-150,TY+8,325.7)
        tube('eye',[P_(-77,TY+6,294),P_(-103,TY+10,314),eye+30*x],
             [11,13,11],CAST,G,16)
        cut(tube('eye bore',[eye-23*z,eye+23*z],24.65,CAST,G,30))
        turn('eye seat',eye,z,[(-19,24.5),(-19,30),(19,30),(19,24.5)],CAST,24)
        turn('vent boss',P_(-54,TY-25,485),z,[(0,.1),(0,8.6),(7,8.6),(7,.1)],CAST,16)
        turn('breather',P_(-54,TY-25,492),z,[(0,.1),(0,6),(10,6),(10,.1)],BOLT,14)
    with part('Front differential axle tube',A,'estimated',40,'4 bolts to carrier','105',
              (0,1,0),'Front drive shaft L'):
        V = Axis(P_(0,0,384),LE,z,x)
        V.ring([(-121.7,22),(-121.7,35.6),(-108,35.6),(-102,34.8),(-92,32),(160,32),
                (249,36),(263,43),(300,43),(302,46),(307.6,46),(307.6,34.2),
                (263,34.2),(256,29),(175,29),(170,22)],DARK,32)
        for i in range(4):
            w = (.98,2.23,4.05,5.30)[i]
            b = V.off(36,w)
            b.tube(-121.7,-102,6.2,10.4,DARK,16)
            bolt(b.p(-102),12,'y',1,G,BOLT)
        # The side-shaft support bearing is in the tube, before the LH seal.
        V.tube(266,288,26.6,34,STEEL,32)
        V.tube(288.3,290.4,31.5,34,FORGE,32)
        # A mounting flange beneath the tube locates two vertical bolts.
        box('mounting pad',(-10,181,340.2),(26,249,353),DARK,G,3)
        for yy in (194,236):
            turn('bolt boss',P_(9,yy,340.1),z,[(0,7.6),(0,14),(14,14),(17,13),(17,7.6)],DARK,24)
            cut(tube('bolt seat',[(9,yy,330),(9,yy,359)],7.45,DARK,G,18))
    for sign,n in ((1,'L'),(-1,'R')):
        with part('Front differential side gear oil seal '+n,A,'estimated',30,
                  'pressed into the side opening','',(0,sign,0),'Front drive shaft '+n):
            p = P_(0,307.2*sign,384)
            turn('lip',p,LE*sign,[(-10,23.8),(-10,34),(.4,34),(.4,30),(-1,29),(-2,24),(-5,27),
                 (-5,25.3),(-8,23.8)],RUBBER,32)
            turn('seal shell',p,LE*sign,[(-10,32),(-10,34),(.5,34),(.5,32)],STEEL,32)
    def mount(p):
        # Upper and lower stoppers, central tube and through-bolt.
        turn('silent block',p,z,[(-19,10),(-19,24.2),(19,24.2),(19,10)],RUBBER,32)
        turn('bushing',p,z,[(-22,7.4),(-22,10),(22,10),(22,7.4)],STEEL,18)
        for s in (-1,1):
            turn('stopper',p,z*s,[(20,10.2),(20,27),(22,28),(22.7,27),(22.7,10.2)],RUBBER,24)
            turn('cup',p,z*s,[(22.7,7.6),(22.7,28),(24,26),(24,7.6)],DARK,24)
        bolt(p-z*24,14,'z',-1,G,BOLT)
        turn('stud',p,z,[(-24,.1),(-24,6.9),(44,6.9),(45,6),(45,.1)],STEEL,18)
    with part('Front differential mount cushion',A,'estimated',40,
              'support bolt','186',(0,0,-1),'Front differential'):
        mount(eye)
    with part('Front differential support, left',A,'estimated',45,
              '2 bolts to tube and 1 horizontal to No. 3 crossmember','186',
              (0,0,-1),'Front differential'):
        # 52380-60040. The tube-side eye sits in a clevis welded to the beam.
        p=P_(111,194,319)
        turn('eye',p,LE,[(-30,23.9),(-30,28),(-28,29),(28,29),(30,28),(30,23.9)],DARK,32)
        turn('rubber',p,LE,[(-34,10),(-34,22),(-30,23.7),(30,23.7),(34,22),(34,10)],RUBBER,26)
        turn('sleeve',p,LE,[(-34.9,7.4),(-34.9,9.9),(34.9,9.9),(34.9,7.4)],STEEL,20)
        turn('stud',p,LE,[(-57,.1),(-57,6.95),(40,6.95),(40,.1)],STEEL,20)
        turn('washer',p,LE,[(-43,7.2),(-43,15.5),(-40.1,15.5),(-40.1,7.2)],STEEL,24)
        turn('nut',p,LE,[(-53,7.2),(-53,13),(-43,13),(-43,7.2)],STEEL,6)
        bolt(p+LE*40.1,14,'y',1,G,BOLT)
        # Curved web and two reinforcing beads below the mounting pad.
        path=[(12,216,329),(38,212,324),(66,203,307),(83,197,303),(98,194,304)]
        tube('web',path,[18,18,17,20,21],DARK,G,18,False,(1.2,.52))
        for s in (-1,1):
            rib=[P_(*v)+P_(0,s*15,-4) for v in path]
            tube('bead',rib,[5,5,4.5,5,6],DARK,G,10)
        box('foot',(-9,180,324),(27,250,340),DARK,G,3)
        for yy in (194,236):
            cut(tube('hole',[(9,yy,315),(9,yy,344)],7.65,DARK,G,18))
            turn('stud',P_(9,yy,324),z,[(0,.1),(0,6.95),(31,6.95),(31,.1)],STEEL,16)
            bolt((9,yy,324),14,'z',-1,G,BOLT)
    with part('Front differential support, right',A,'estimated',45,
              'vertical mount and two arm bolts','mount 186, carrier 78',
              (0,0,-1),'Front differential'):
        # The 52380-60030 arm has two pads at different heights.
        p=P_(191,-277,382)
        mount(p)
        turn('eye',p,z,[(-19.4,24.4),(-19.4,30),(19.4,30),(19.4,24.4)],DARK,26)
        pts=[(177,-256,376),(163,-233,375),(146,-211,374),(139,-191,363),
             (127,-170,361),(117,-146,359)]
        tube('carrier arm',pts,[16,17,14,14,11,10],DARK,G,20,False,(1,.55))
        tube('reinforcing bead',[P_(*v)-z*6 for v in pts],3.6,DARK,G,10)
        for a,b,h in feet:
            q=P_(a,b,h)
            turn('seat',q,z,[(-21,7.4),(-21,16),(-4,16),(-.15,14),(-.15,7.4)],DARK,24)
            cut(tube('clearance',[q-z*30,q+z],7.45,DARK,G,18))
            turn('stud',q,z,[(-21,.1),(-21,6.95),(25,6.95),(25,.1)],STEEL,18)
            bolt(q-z*21,14,'z',-1,G,BOLT)
    with part('Front differential intermediate shaft',A,'estimated',40,
              'bearing and snap ring','',(0,1,0),'Front drive shaft L'):
        V = Axis(P_(0,0,384),LE,z,x)
        V.rod(-176,193,15,FORGE,24)
        V.gear(-174,-138,30,15.8,.96,14.8,0,STEEL)
        V.ring([(186,.1),(186,16),(193,25.8),(282,25.8),(286.6,23.4),
                (286.6,17.2),(201,17.2),(201,.1)],FORGE,36,False)
    for name,p in FRONT_PLUGS:
        with part('Front differential '+name+' plug',A,'estimated',35,
                  'recessed hex, new gasket','49',(0,-1,0)):
            oilplug(p,-LE,True,name=='drain')

def axles():
    front_carrier()
    final('Front',FD,101.5,-1,(NA,NB+34*FD_AXIS),A,'Front differential',17)
    final('Rear',P_(ax,RY,hub),120.7,1,(P_(ax-62,RY,hub),P_(ax-240,RY,hub)),
          'Rear suspension','Rear differential carrier',18.5)
    for s, y in ((1, RY+14), (-1, RY-14)):
        with part('Rear axle shaft '+('L' if s>0 else 'R'), 'Rear suspension', 'estimated', 30,
                  '4 nuts at the bearing case', '', (0, s, 0), 'Rear axle hub'):
            V = Axis(P_(ax,y,hub),(0,s,0),(0,0,1),(1,0,0))
            V.rod(0,42,15,FORGE,28)
            V.gear(1,38,30,16.9,1,14.8,0,STEEL)
            V.rod(39,741.6-s*y,17,FORGE,28)
    for n,p,d in (('filler',P_(ax+138.5,RY,hub+4),P_(1,0,0)),
                  ('drain',P_(ax+20,RY,hub-137.3),P_(0,0,-1))):
        with part('Rear differential '+n+' plug','Rear suspension','estimated',35,
                  'hex plug, new gasket','49',tuple(d)):
            oilplug(p,d,False,n=='drain')
# ================================================================ ATF cooler ahead of the condenser
def cooler():
    import lc_front_coolers as aux
    aux.cooler()
    aux.hoses()
CI_, CO2 = at_(236, -150, -60), at_(276, -148, -86)
LINES = {
    'Transmission oil cooler pipe, to the cooler': (6, [CI_, P_(279.6,-187.7,557.6), P_(-320,-149,559), P_(-480,-184,557)]),
    'Transmission oil cooler pipe, from the cooler': (6, [CO2,P_(335.4,-198,564.1), P_(-320,-220,556), P_(-480,-212,555)])}
LINES = {k: (r, [[float(v) for v in q] for q in p]) for k, (r, p) in LINES.items()}
def lines():
    import json, os; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lc_drive_lines.json'); J = json.load(open(f)) if os.path.exists(f) else {}
    import lc_a750
    lc_a750.fittings((CI_,CO2))
    for i,(n,(r,p)) in enumerate(LINES.items()):
        with part(n,A,'estimated',64,'one tube nut and shared clamp','',
                  (0,0,-1),lc_a750.COOL_CLAMP):
            lc_a750.hardline(i,J.get(n,p),(CI_,CO2)[i])
SECTIONS = [converter, gearbox, inside, control, transfer, shafts, axles, cooler, lines]
