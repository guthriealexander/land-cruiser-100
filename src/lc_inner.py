"""Inside of the engine: crankshaft, rods, pistons, camshafts, valves, oil pump, strainer, drive plate, starter pinion.
Published: bore 94.0, stroke 84.0 mm, cylinder numbers and firing order 1-8-4-3-6-5-7-2 (RM630E). The crank pin angles follow from the firing
order. Bore pitch, camshaft centres and pan depth come from the traced drawings (lc_engine). Rod length, valve sizes and cam shapes are fitted.
Oil pump and pickup after RM000000PXQ002X, 2006 MY. At crank angle 0, cylinder 1 is at the top, about to fire."""
from lc_panels import *
from lc_lib import part, lathe_v, lathe_x, bolt, pipe, cut
from lc_mat import mat as newmat
from lc_engine import ALU, CAST, BOLT, HOSE, BK, CYL, OFF, SIDE_, CZ, EX, EZ, BY, BZ, bank, rr, Q
from lc_frame import turn
import lc_camprofile as profile
G = 'Engine'; TAU = 2*math.pi; P_ = lambda *a: np.array(a, float); FORGE = newmat('Forged steel', (120,118,114), .85, .42); PIS = newmat('Piston', (186,188,190), .8, .38); COPR = newmat('Copper', (170,100,62), .9, .35)
R0, ROD = 42., 160.                                                          # half the stroke, rod length
PIN = [45, 135, 315, 225]                                                    # crank pin angles, clockwise from the top, seen from the front
FIRE = {1: 0, 8: 90, 4: 180, 3: 270, 6: 360, 5: 450, 7: 540, 2: 630}         # crank angle at which each cylinder fires
CU, CI, CE = 349.7, -30.9, 30.9                                              # camshafts in bank axes: height, intake, exhaust
def cylinder(n): s = 1 if n % 2 else -1; k = (n-1)//2; return s, k, CYL[k]+OFF[s]
def at(deg): t = math.radians(deg); return P_(0, math.sin(t), math.cos(t))   # direction seen from the front, clockwise from the top
def stroke(n, th):
    s, k, x = cylinder(n); f = math.radians(th+PIN[k]-45*s); return R0*math.cos(f)+math.sqrt(ROD**2-(R0*math.sin(f))**2)
def valve(s, x, ex):
    # cylinder() and the cam lobes use absolute x. BK adds the bank
    # stagger, so convert back before transforming the valve axis.
    x-=OFF[s]
    v=1 if ex else -1
    a=BK(s,x,CU,CE if ex else CI)
    b=BK(s,x,241,21*v)
    return a,b
def crank():
    with part('Crankshaft', G, 'estimated', 30, '10 main bearing cap bolts', '', (0, 0, -1), 'No.1 oil pan; Oil pump; Rear oil seal retainer'):
        c = P_(0, 0, CZ); X = [CYL[0]-52.75]+[x+52.75 for x in CYL]
        for i, x in enumerate(X): lathe_x('journal', (0, 0, CZ), [(.1,max(x-15,-253.05)),(33.5,max(x-15,-253.05)),(33.5,x+15),(.1,x+15)], FORGE, G, 36)
        for k, x in enumerate(CYL):
            d = at(PIN[k]); e = P_(0, d[2], -d[1]); p = c+d*R0; lathe_x('pin', tuple(p*[0,1,1]), [(.1,x-21.5),(26,x-21.5),(26,x+21.5),(.1,x+21.5)], FORGE, G, 32)
            for a in (x-37.5, x+21.7):
                w = [(-54,-62),(-70,-44),(-76,0),(-70,44),(-54,62),(-30,60),(0,42),(44,33),(66,20),(70,0),(66,-20),(44,-33),(0,-42),(-30,-60)]
                loft('web', [[tuple(P_(t,0,0)+c+d*u+e*v) for u, v in w] for t in (a, a+15.8)], FORGE, G)
        nose_body=lathe_x('nose', (0, 0, CZ), [(.1,-376),(18.6,-376),(18.6,-252),(.1,-252)], FORGE, G, 32)
        # Relief for the trigger wheel key. Leave the two drive flats
        # on the engine pump nose unchanged.
        cut(box('keyway',(-335.2,17.78,CZ-3.2),(-312.8,20.,CZ+3.2),
                FORGE,G),[nose_body])
        import lc_converter
        lc_converter.crank_tail(X[-1]+14,FORGE)
        from lc_oil_pump import nose
        nose(FORGE)
    lc_converter.plate()
def gear_x(n, c, x0, x1, r, m, off=0., T=36, bore=0):
    loft(n, [[(x, c[1]+q*math.sin(w), c[2]+q*math.cos(w)) for k in range(T) for q, w in ((r+1.6,(k+off-.12)*TAU/T),(r+1.6,(k+off+.12)*TAU/T),(r-2,(k+off+.3)*TAU/T),(r-2,(k+off+.7)*TAU/T))] for x in (x0, x1)], m, G)
    if bore: cut(lathe_x('cutter', (0, c[1], c[2]), [(.1,x0-3),(bore,x0-3),(bore,x1+3),(.1,x1+3)], m, G, 40))
def pistons():
    for n in range(1, 9):
        s, k, x = cylinder(n); h = stroke(n, 0); d = P_(0, s*Q, Q); pn = P_(x, 0, CZ)+d*h; cp = P_(x, 0, CZ)+at(PIN[k])*R0
        with part(f'Piston {n}', G, 'estimated', 30, 'piston pin and 2 snap rings', '', tuple(d), f'Cylinder head {SIDE_[s]}; Connecting rod {n}'):
            turn('crown', pn, d, [(4,40),(4,46.4),(18,46.4),(18,44.6),(20,44.6),(20,46.4),(24,46.4),(24,44.6),(26,44.6),(26,46.4),(33,46.4),(34,45.4),(34,32),(31,28),(31,.1),(26,.1),(26,38),(4,40)][::-1], PIS, 44)
            for a in (-1, 1): e = np.cross(d, (1,0,0)); loft('skirt', [[tuple(pn+d*u+e*a*r*math.cos(t)+P_(1,0,0)*r*math.sin(t)) for r, t in [(46.3,q) for q in np.linspace(-.8,.8,13)]+[(42.5,q) for q in np.linspace(.8,-.8,13)]] for u in (-26, 5)], PIS, G)
            for r, z in ((46.7, 28.4), (46.7, 19)): turn('ring', pn, d, [(z-1,44.8),(z-1,r),(z+1,r),(z+1,44.8),(z-1,44.8)], STEEL, 44)
            for a in (-1, 1): turn('boss', pn+P_(a*15.5,0,0), (a,0,0), [(0,11.4),(0,17),(22,17),(22,11.4),(0,11.4)], PIS, 22)
            turn('pin', pn-P_(36,0,0), (1,0,0), [(0,.1),(0,11),(72,11),(72,.1)], FORGE, 22)
        with part(f'Connecting rod {n}', G, 'estimated', 30, '2 cap bolts', '', (0, 0, -1), 'No.1 oil pan'):
            q = pn-cp; L = np.linalg.norm(q); q /= L; e = np.cross(q, (1,0,0)); o = lambda c, r0, r1, w: turn('eye', c-P_(w/2,0,0), (1,0,0), [(0,r0),(0,r1),(w,r1),(w,r0),(0,r0)], FORGE, 30); o(cp, 26.6, 37, 19); o(pn, 11.6, 18, 24)
            loft('shank', [[tuple(cp+q*u+e*b*w+P_(a*t,0,0)) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))] for u, w, t in ((34,16,8),(60,11,7),(L-30,8.5,6),(L-15,10,8))], FORGE, G)
            [box('bolt', tuple(cp+e*a*33-P_(5,5,5)), tuple(cp+e*a*33+P_(5,5,5)), BOLT, G, 1) for a in (-1, 1)]
def cams():
    import lc_camdrive as cam
    for s in (1, -1):
        L = SIDE_[s]; x1 = CYL[3]+OFF[s]+42; x0 = -254.29
        for ex, v, nm in ((0, CI, 'intake'), (1, CE, 'exhaust')):
            c = BK(s, 0, CU, v); c = P_(0, c[1], c[2])
            with part(f'Camshaft, {nm} {L}', G, 'traced', 40, 'bearing cap bolts', '', (0, s*Q, Q), f'Cylinder head cover {L}'+('' if ex else f'; Camshaft timing pulley {L}')):
                a = x0 if ex else -230.41; lathe_x('shaft', tuple(c), [(.1,a),(13.48,a),(13.48,x1),(.1,x1)], FORGE, G, 28); h = CYL[0]+OFF[s]+54; lathe_x('hexagon', tuple(c), [(.1,h-7),(17,h-7),(17,h+7),(.1,h+7)], FORGE, G, 6)
                if ex:
                    cam.driven(s,c)
                else:
                    cam.nose(c)
                    w = CYL[1]+OFF[s]+52.75; loft('timing rotor', [[tuple(P_(x,0,0)+c+at(p+t)*r) for p in (0, 90, 225) for r, t in ((22,-14),(22,14),(17,20),(17,60))] for x in (w-4, w+4)], FORGE, G)          # 3 teeth: 90, 135 and 135 degrees apart
                for n in range(1, 9):
                    if cylinder(n)[0] != s: continue
                    x=cylinder(n)[2]
                    pk=FIRE[n]+profile.START[ex]+profile.DURATION[ex]*.5
                    a,b=valve(s,x,ex)
                    # Align the nose to the follower normal at full lift.
                    # Exhaust runs in the opposite sense to the intake.
                    ph=math.degrees(math.atan2(b[1]-a[1],b[2]-a[2]))+(1 if ex else -1)*pk*.5
                    d=at(ph); e=P_(0,d[2],-d[1])
                    contour=profile.profile(ex)
                    for w in (-17,17):
                        loft('lobe',[[P_(x+w+t,0,0)+c+d*u+e*v
                             for u,v in contour] for t in (-4.13,4.13)],FORGE,G)
        for n in range(1,9):
            if cylinder(n)[0]!=s:continue
            x=cylinder(n)[2]
            for ex,nm,r in ((0,'Intake',16.6),(1,'Exhaust',15.5)):
                name=f'{nm} valves, cylinder {n}'
                disp=profile.lift(ex,FIRE[n],0)
                a,b=valve(s,x,ex)
                d=(a-b)/np.linalg.norm(a-b)
                z=np.linalg.norm(a-b)-profile.coef(ex)[0]-profile.LASH[ex]
                with part(name,G,'estimated',30,out=-d,
                          move=f'Cylinder head {L}; Camshaft, {nm.lower()} {L}'):
                    for dx in (-17,17):
                        p=b+cam.X*dx-d*disp
                        turn('valve',p,d,[(0,.1),(0,r-.86),(.45,r),(1.68,r),
                             (6.8,6),(10,3.66),(14,2.98),(81.2,2.98),
                             (82,2.6),(83,2.6),(83.4,2.98),(z-4.3,2.98),
                             (z-4.3,.1)],STEEL,28)
                        u=profile.BUCKET_RADIUS
                        turn('lifter',p,d,[(z-21,14),(z-21,u-.2),(z-20.6,u),
                             (z-1.6,u),(z-1.6,13.76),(z-2.37,13.76),
                             (z-2.37,.1),(z-4.31,.1),(z-4.31,14),
                             (z-21,14)],FORGE,38)
                        cam.sleeve('shim',p,d,z-2.36,z,.05,13.68,STEEL,38)
                        # Two split keepers in the spring retainer.
                        cam.turn('retainer',p,d,[(80,4.74),(80,13.34),(81.56,13.34),
                             (82,12.8),(83.49,6.4),(83.49,5.2)],FORGE,28)
                        for start in (0.,math.pi):
                            u=cam.X;v=np.cross(d,u)
                            loft('keeper',[[p+d*h+(u*math.cos(a)+v*math.sin(a))*j
                                for h,j in [(79,3),(79,4.5),(84.31,5.2),
                                (84.31,3)]] for a in np.linspace(start+.04,start+math.pi-.04,12)],BOLT,G)
                low=b+d*profile.SPRING_SEAT
                high=b+d*(profile.SPRING_STOP-disp)
                with part(f'Valve springs, {nm.lower()} {n}',G,'estimated',30,
                          out=d,move=name,spring=[low.tolist(),high.tolist()]):
                    u=cam.X;v=np.cross(d,u)
                    for dx in (-17,17):
                        # Ground end coils. Axial spring travel is tied to
                        # the moving retainer. Its lower seat stays fixed.
                        pts=[]
                        for t in np.linspace(0,1,106):
                            a=t*TAU*6.2
                            h=.5*(1-math.cos(t*math.pi))
                            h=.86*t+.14*h
                            q=low*(1-h)+high*h+d*1.59*(1-2*h)
                            pts.append(q+u*dx+(u*math.cos(a)+v*math.sin(a))*11)
                        tube('spring',pts,1.55,STEEL,G,8,transport=True)
        with part(f'Spark plug tubes {L}', G, 'estimated', 30, 'pressed in', '', (0, s*Q, Q), f'Cylinder head cover {L}'):
            from lc_ignition import radial
            for x in CYL:
                radial('tube',s,x,[(265.85,12.4),(265.85,13.6),(425.6,13.6),
                       (425.6,12.4)],STEEL,22,True)
def oil():
    import lc_cast_pan, lc_oil_pump
    lc_oil_pump.pump()
    lc_cast_pan.pickup()
    # Oil cooler, union bolt and pressure sender seat share this casting.
    from lc_cooling import OC as c,OD as d
    from lc_elec import OPS,OPD
    with part('Oil filter bracket', G, 'estimated', 50, out=tuple(d),
              move='Oil filter; Engine oil cooler; Oil pressure sender'):
        turn('seat',c,d,[(-39,10),(-39,38),(-30,38),(-30,10),(-39,10)],ALU,34)
        loft('arm',[[tuple(P_(x,y,z)) for x,z in ((-286,CZ-48),(-263,CZ-56),
               (-225,CZ-54),(-206,CZ-39),(-236,CZ-17),(-285,CZ-16))]
               for y in (110,131)],ALU,G)
        turn('boss',OPS,OPD,[(-23,5.6),(-23,12),(-9,14),(0,14),(0,5.6),(-23,5.6)],ALU,20)
        pipe('gallery',[(-259,127,623),(-236,130,620),tuple(OPS-OPD*9)],9,ALU,G,15)
def start():
    import lc_starter
    lc_starter.internals()
SECTIONS = [crank, pistons, cams, oil, start]
