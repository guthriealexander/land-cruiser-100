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
    rear_heat_duct()


def rear_heat_duct():
    """RM0010U 18PY and removal step 14, twin rear-facing outlets.

    The bend starts at the foam flange in lc_seat_heater_unit. It goes
    behind the inboard seat runner and climbs the carpeted tunnel. The
    two openings match the heel of the console in lc_console_audio.
    Duct sections, tabs, wrap and bends are illustrative.
    """
    from lc_lib import fillet
    from lc_cabin import zfloor
    from lc_mat import CARPET
    with part('Rear heater duct', A, 'estimated', 80, '1 bolt and 1 screw',
              '', (0, 0, 1), 'Front floor carpet; Rear console box'):
        # x,y,z, section half width in x and y, half height.
        stations=[
            (1718.15,355,660,0,55,29.6),(1728,355,660,0,55,29.6),
            (1759,355,655,3,51,26),(1796,349,647,12,43,23),
            (1833,333,639,24,34,22),(1865,307,632,29,22,22),
            (1889,277,630,31,12,22),(1899,243,629,31,3,21),
            (1900,217,630,30,0,20),(1899,198,636,29,-1,19),
            (1898,180,650,28,-2,17),(1896,161,664,28,-3,14),
            (1892,146,673,27,-4,12),(1881,132,677,23,-6,11),
            (1868,113,677,23,-3,11),(1866,95,677,26,-3,11),
            (1866,79,677,26,0,11),(1866,-85,677,26,0,11)]
        def section(i,wall):
            x,y,z,dx,dy,h=stations[i]
            w=math.hypot(dx,dy)
            a,b=w-wall,h-wall
            return [(x+u*dx/w,y+u*dy/w,z+v) for u,v in
                    fillet([(-a,-b),(a,-b),(a,b),(-a,b)],min(b*.51,6),3)]
        outside=[section(i,0) for i in range(len(stations))]
        inner=[section(i,2.35) for i in reversed(range(len(stations)))]
        trunk=loft('console supply duct',outside+inner+[outside[0]],CASE_,G,caps=False,sharp=49)
        loft('end cap',[[(x,y-d,z) for x,y,z in outside[-1]] for d in (-.2,2.3)],CASE_,G)
        for y in (-40,40):
            cut(box('branch opening',(1887,y-27,668.6),(1897,y+27,685.4),
                    CASE_,G,1.6),[trunk])
            def mouth(x,r,h):
                return [(x,u+y,v+677) for u,v in
                        fillet([(-r,-h),(r,-h),(r,h),(-r,h)],2.6,3)]
            loft('outlet collar',[mouth(*q) for q in (
                (1891.8,29,10.9),(1894,29,10.9),(1903,30,10.7),
                (1906.6,30,10.7),(1906.6,27,8.4),(1891.8,27,8.4),
                (1891.8,29,10.9))],CASE_,G,caps=False)
        # Two different retainers at the flanges of the duct.
        for x,y,z in ((1748,355,684),(1869,-67,688)):
            if y>0:
                bolt((x,y,z),6,'z',1,G,STEEL,'heater bolt')
            else:
                lathe_v('heater screw',(x,y,z),[(.1,0),(5,0),(5,1.2),
                        (3.8,2.7),(.1,2.7)],STEEL,G,16)
                for d in ((1,0,0),(0,1,0)):
                    a=np.array([x,y,z+2.63])
                    tube('recess',[a-np.array(d)*2,a+np.array(d)*2],.4,BLACK,G,6)
        # Carpet finish over the rising section. Leave the clamped inlet
        # and both outlet necks visible in the under-seat inspection.
        wrap=[]
        for i in range(2,14):
            x,y,z,dx,dy,h=stations[i]
            dx*=1.16
            dy*=1.16
            def wrap_side(u,b):
                a=x+u*dx
                v=y+u*dy
                base=zfloor(a,v)
                return (a,v,max(base+2,z+b))
            top=[wrap_side(u,b) for u,b in
                 ((-1.02,-h+2),(-1,1),(-.965,h-1),(-.87,h+3.1),
                  (-.64,h+4.5),(0,h+4.5),(.64,h+4.5),(.87,h+3.1),
                  (.965,h-1),(1,1),(1.02,-h+2))]
            wrap.append(top+[(a,v,w-1.8) for a,v,w in reversed(top)])
        loft('console duct wrap',wrap,CARPET,G,sharp=48)


import lc_refrigerant as ac_pipes


def lines():
    refrigerant.lines()
    import lc_rear_duct
    lc_rear_duct.upright()
    ac_pipes.build()


SECTIONS = [compressor, condenser, front, outside, rear, lines]
