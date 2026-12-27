"""Air conditioning and heater, front and rear units (dual A/C), with the inside of the compressor.
Toyota: part names, arrangement and torques (RM616E AC-16 to AC-147), core and fan sizes (New Features book p. 257), compressor 10PA20 with ten cylinders,
condenser with super cooling part and modulator, order of the units: blower at the right, cooling unit, heater unit in the center.
Estimated: exact places (about 50 mm in front, 80 mm at the rear), the inside of the compressor, all ducts and tube routes. The 472 mm core height is estimated from the clearance between the support and the front crossmember."""
from lc_panels import *
from lc_lib import part, lathe_v, lathe_x, bolt, pipe, cut
from lc_mat import BRASS, RESERV, DARK
from lc_engine import ALU, CAST, BOLT, HOSE, EX, BY, BZ
import lc_compressor as refrigerant
import lc_heating
from lc_bay import COREM
from lc_cabin import DARKP, HEADL
from lc_frame import turn
import lc_drive as DR
G = 'Air conditioning'; A = 'Air conditioning'; TAU = 2*math.pi; P_ = lambda *a: np.array(a, float); CASE_ = DARKP
def shell(name, lo, hi, r, t=3., mat=CASE_, open_=None):
    """hollow box with walls t; open_: list of (lo, hi) openings"""
    box(name, lo, hi, mat, G, r); cut(box('cutter', tuple(a+t for a in lo), tuple(a-t for a in hi), mat, G, max(r-t, 0)))
    for a, b in open_ or (): cut(box('cutter', a, b, mat, G))
def core(name, lo, hi, ax, n, tank, mat=ALLOY, d=2):
    """heat exchanger: tanks at both ends of axis d, flat tubes side by side on axis ax, fins between them"""
    lo, hi = P_(*lo), P_(*hi); a, b = lo.copy(), hi.copy(); b[d] = lo[d]+tank; box('tank', tuple(a), tuple(b), mat, G, 3); a, b = lo.copy(), hi.copy(); a[d] = hi[d]-tank; box('tank', tuple(a), tuple(b), mat, G, 3)
    w = (hi[ax]-lo[ax])/n; e = 3-ax-d
    for k in range(n):
        c = lo[ax]+(k+.5)*w; a, b = lo.copy(), hi.copy(); a[d] += tank; b[d] -= tank; a[ax], b[ax] = c-w*.13, c+w*.13; a[e] += 2; b[e] -= 2; box('tube', tuple(a), tuple(b), mat, G)
        if k < n-1:
            L = hi[d]-lo[d]-2*tank; m = int(L/9); Q = []
            for i in range(m+1): p = (lo+hi)/2; p[d] = lo[d]+tank+i*L/m; p[ax] = c+w*(.2 if i % 2 else .8); Q.append(p)
            u = np.zeros(3); u[e] = (hi[e]-lo[e])/2-3; loft('fin', [[q-u, q+u] for q in Q], COREM, G, closed=False, caps=False)
def compressor():
    refrigerant.build()
HX, HY = -647., 342.
import lc_condenser as condenser06
condenser=condenser06.condenser
# ---- front units
BC = P_(752,-505,0); FZ = 872.
def scroll(z, grow=0, seg=40): return [(BC[0]+(r+grow)*math.cos(t), BC[1]+(r+grow)*math.sin(t), z) for t in np.linspace(0, TAU, seg, endpoint=False) for r in (88+34*(((t-.3) % TAU)/TAU),)]
def fan(c, r, h, n, name='fan', mat=BLACK, up=1):
    x, y, z = c; lathe_v('hub', c, [(.1,0),(r*.45,0),(r*.94,h*.12*up),(r*.94,h*.17*up),(r*.45,h*.05*up),(.1,h*.05*up)], mat, G, 36); lathe_v('rim', c, [(r*.8,h*up),(r,h*up),(r,h*.94*up),(r*.8,h*.94*up),(r*.8,h*up)], mat, G, 36)
    for k in range(n): w = k*TAU/n; loft('blade', [[(x+q*math.cos(w+a), y+q*math.sin(w+a), z+k_*up) for q, a in ((r*.8,0),(r*.9,.05),(r*.98,.03),(r*.98,.05),(r*.9,.075),(r*.8,.03))] for k_ in (h*.12, h*.95)], mat, G)
def front():
    import lc_front_ac as fc06
    fc06.blower(shell)
    fc06.cooler(shell)
    import lc_front_heater as heater
    heater.build()
    import lc_ducts
    lc_ducts.build()
    import lc_defrost
    lc_defrost.lower()

def outside():
    with part('Ambient temperature sensor', A, 'estimated', 80, 'clip', '', (-1, 0, 0), 'Front bumper cover'): turn('t', (-700,-330,600), (0,0,-1), [(0,.1),(0,9),(10,9),(12,6),(34,5),(36,.1)], BLACK, 18); box('plug', (-710,-342,600), (-690,-318,620), BLACK, G, 2); box('stay', (-692,-336,612), (-650,-324,616), STEEL, G, 1)
    condenser06.pressure()
    condenser06.liquid()
# Rear cooling unit behind the right rear trim
def rear():
    import lc_rear_cooling
    lc_rear_cooling.build(core)
    z = lambda x, y: float(ROOFF(ROOFF.inv([(x, y)], (0, 1)))[0, 2])-44
    with part('Rear A/C control switch', A, 'estimated', 65, '4 claws', '', (0, 0, -1)):
        import lc_rear_switch
        lc_rear_switch.build(HEADL,lc_rear_cooling.N['RCS'])
    with part('Room temperature sensor, rear', A, 'estimated', 80, 'clip', '', (0, 0, -1)):
        h=z(2680,0)
        lc_rear_cooling.room_plug()
        box('grille',(2656,-24,h-11),(2704,24,h+2),HEADL,G,4)
        for y in np.linspace(-13,13,6):
            box('slot',(2663,y-1.4,h-12.4),(2697,y+1.4,h-10),DARKP,G,.7)
    import lc_seat_heater_unit
    lc_seat_heater_unit.build(core,fan)
    with part('Rear heater duct', A, 'estimated', 80, 'bolts', '', (0, 0, 1), 'Front floor carpet; Rear console box'): R = [[(x+u*h[0]*a, y+u*h[1]*a, z+b*22) for a, b in ((-1,-.7),(-.8,-1),(.8,-1),(1,-.7),(1,.7),(.8,1),(-.8,1),(-1,.7)) for u in (1,)] for x, y, z, u, h in ((1718,355,658,46,(0,1)),(1790,350,650,42,(.3,.95)),(1868,280,646,40,(.75,.66)),(1888,150,644,40,(1,.05)),(1890,-60,644,40,(1,0)))]; loft('d', R, CASE_, G)
import lc_refrigerant as ac_pipes


def lines():
    refrigerant.lines()
    import lc_rear_duct
    lc_rear_duct.upright()
    ac_pipes.build()


SECTIONS = [compressor, condenser, front, outside, rear, lines]
